"""Decode the supported owner's title backgrounds into local preparation inputs.

Outputs include game-derived images and must stay private. Requires Python 3 only.
"""
import argparse
import hashlib
import struct
import zlib
from pathlib import Path

ROM_BASE = 0x08000000
MAX_OUTPUT = 1024 * 1024
EXPECTED_SHA1 = "fb5662172fadebf4577f6f6f163741fc041c11e6"

class BitReader:
    def __init__(self, data, offset):
        self.data = data
        self.offset = offset
        self.word = 0x80000000

    def bit(self):
        carry = self.word >> 31
        self.word = (self.word << 1) & 0xFFFFFFFF
        if self.word == 0:
            if self.offset + 4 > len(self.data):
                raise EOFError("compressed bitstream ended before its end marker")
            word = struct.unpack_from("<I", self.data, self.offset)[0]
            self.offset += 4
            self.word = ((word << 1) | carry) & 0xFFFFFFFF
            carry = word >> 31
        return carry

    def bits(self, count):
        result = 0
        for _ in range(count):
            result = (result << 1) | self.bit()
        return result

    def gamma(self):
        width = 1
        while self.bit():
            width += 1
            if width == 8:
                return 0x80 | self.bits(7)
        return (1 << (width - 1)) | (self.bits(width - 1) if width > 1 else 0)


def decode_codec3(data, offset, encoded_bytes):
    stream_end = offset + encoded_bytes
    header = struct.unpack_from("<I", data, offset)[0]
    table_bytes = header & 0xFF
    escape = (header >> 8) & 0xFF
    extra_distance_bits = (header >> 16) & 0xFF
    escape_width = (header >> 24) & 0xFF
    literal_width = 8 - escape_width
    rank_start = offset + 4
    rank_table = data[rank_start : rank_start + table_bytes]
    if table_bytes % 4:
        raise ValueError(f"rank table size is not word aligned: {table_bytes}")
    reader = BitReader(data, rank_start + table_bytes)
    output = bytearray()

    def append(value):
        output.append(value & 0xFF)
        if len(output) > MAX_OUTPUT:
            raise ValueError("decoded output exceeds safety limit")

    while True:
        prefix = reader.bits(escape_width)
        if prefix != escape:
            append((prefix << literal_width) | reader.bits(literal_width))
            continue

        code = reader.gamma()
        if code >> 1:
            length = code + 1
            distance_high = reader.gamma()
            if distance_high == 255:
                break
            distance_high -= 1
            if extra_distance_bits:
                distance_high = (distance_high << extra_distance_bits) | reader.bits(extra_distance_bits)
            distance = (distance_high << 8) | reader.bits(8)
            source = len(output) - distance - 1
            if source < 0:
                raise ValueError(f"backreference before output start: {source}, length={len(output)}")
            for _ in range(length):
                append(output[source])
                source += 1
            continue

        if reader.bit() == 0:
            distance = reader.bits(8)
            source = len(output) - distance - 1
            if source < 0:
                raise ValueError(f"short backreference before output start: {source}")
            append(output[source])
            append(output[source + 1] if source + 1 < len(output) else output[source])
            continue

        if reader.bit() == 0:
            old_escape = escape
            escape = reader.bits(escape_width)
            append((old_escape << literal_width) | reader.bits(literal_width))
            continue

        low_length = reader.gamma()
        high_length = 0
        if low_length >= 128:
            high_length = low_length - 1
            low_length = ((low_length << 1) | reader.bit()) & 0xFF
            high_length = reader.gamma() - 1
        byte_code = reader.gamma()
        if byte_code < 32:
            # The ARM routine indexes its rank table through an SP+3 offset;
            # the table itself begins at SP+4, so the effective index is n-1.
            rank_index = byte_code - 1
            if rank_index >= len(rank_table):
                raise ValueError(f"rank-table index outside table: {rank_index}/{len(rank_table)}")
            value = rank_table[rank_index]
        else:
            value = ((byte_code << 3) | reader.bits(3)) & 0xFF
        run_length = low_length + 1 + (high_length << 8)
        if len(output) + run_length > MAX_OUTPUT:
            raise ValueError("RLE output exceeds safety limit")
        output.extend(bytes((value,)) * run_length)

    return bytes(output), {
        "header": f"{header:08x}",
        "rank_table_bytes": table_bytes,
        "escape": escape,
        "escape_width": escape_width,
        "literal_width": literal_width,
        "extra_distance_bits": extra_distance_bits,
        "encoded_bytes": encoded_bytes,
        "stream_consumed": min(reader.offset - offset, encoded_bytes),
        "decoded_bytes": len(output),
        "stream_end": stream_end,
    }


def parse_resource(data, address, label):
    start = address - ROM_BASE
    flags, palette_bank = data[start : start + 2]
    cursor = start + 2
    palette = None
    if flags & 1:
        palette = data[cursor : cursor + 512]
        cursor += 512
    elif flags & 2:
        palette = data[cursor : cursor + 32]
        cursor += 32
    if flags & 4:
        byte_count = struct.unpack_from("<H", data, cursor)[0]
        cursor += 2 + byte_count
    if not flags & 0x10:
        raise ValueError(f"{label}: resource does not include tile graphics")
    if not flags & 8:
        raise ValueError(f"{label}: expected a mapped background resource")
    width, height = struct.unpack_from("<HH", data, cursor)
    entries = width * height
    padded_entries = entries + (entries & 1)
    map_offset = cursor + 4
    tile_stream_length_offset = map_offset + padded_entries * 2
    encoded_bytes = struct.unpack_from("<H", data, tile_stream_length_offset)[0]
    stream_offset = tile_stream_length_offset + 2
    tile_data, details = decode_codec3(data, stream_offset, encoded_bytes)
    tilemap = struct.unpack_from(f"<{entries}H", data, map_offset)
    return {
        "label": label,
        "address": address,
        "flags": flags,
        "palette_bank": palette_bank,
        "width": width,
        "height": height,
        "map": tilemap,
        "palette": palette,
        "tiles": tile_data,
        "details": details,
    }


def palette_rgb(palette, index):
    color = palette[index * 2] | (palette[index * 2 + 1] << 8)
    return tuple(((color >> shift) & 31) * 255 // 31 for shift in (0, 5, 10))



def png(path, width, height, rgb):
    def chunk(tag, payload):
        return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", zlib.crc32(tag + payload))
    rows = b"".join(b"\0" + rgb[y*width*3:(y+1)*width*3] for y in range(height))
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width,height,8,2,0,0,0))
    path.write_bytes(data + chunk(b"IDAT", zlib.compress(rows,9)) + chunk(b"IEND", b""))

def render(resource, palette):
    width, height = resource["width"] * 8, resource["height"] * 8
    pixels = bytearray(width * height * 3)
    for cy in range(resource["height"]):
        for cx in range(resource["width"]):
            entry = resource["map"][cy*resource["width"]+cx]
            start = (entry & 1023) * 64
            if start + 64 > len(resource["tiles"]):
                raise ValueError("Tile index outside decoded data")
            for py in range(8):
                sy = 7-py if entry & 0x800 else py
                for px in range(8):
                    sx = 7-px if entry & 0x400 else px
                    index = resource["tiles"][start+sy*8+sx]
                    color = (0,0,0) if index == 0 else palette_rgb(palette,index)
                    offset = ((cy*8+py)*width+cx*8+px)*3
                    pixels[offset:offset+3] = bytes(color)
    return pixels

def compose(base, patch, x, y, patch_side):
    result = bytearray(base)
    for row in range(patch_side):
        pos = ((row+y)*240+x)*3
        result[pos:pos+patch_side*3] = patch[row*patch_side*3:(row+1)*patch_side*3]
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data = args.rom.read_bytes()
    if len(data) != 0x1000000 or hashlib.sha1(data).hexdigest() != EXPECTED_SHA1:
        parser.error("Unsupported ROM: size or SHA-1 differs")
    args.output.mkdir(parents=True, exist_ok=True)
    for kind, base_address, table, x, y, side in (("splash",0x08fc7210,0xd741cc,64,16,112),("menu",0x08fa3cc0,0xd741b4,88,8,64)):
        base = parse_resource(data,base_address,kind+"-base")
        palette = bytearray(base["palette"] or b"")
        if len(palette)!=512 or base["width"]!=30 or base["height"]!=20:
            raise ValueError("Unexpected title base resource")
        # The game overlays the first palette bank with a shared UI palette.
        # The menu swaps the orange/yellow entries while the splash does not.
        palette[:32] = data[0xede3ba:0xede3da]
        if kind == "menu":
            palette[8:12] = palette[10:12] + palette[8:10]
        (args.output/(kind+".palette.bin")).write_bytes(palette)
        background=render(base,palette)
        for i, lang in enumerate(("en","nl","fr","de","it","es")):
            address=struct.unpack_from("<I",data,table+i*4)[0]
            item=parse_resource(data,address,kind+"-"+lang)
            if item["width"]*8!=side or item["height"]*8!=side:
                raise ValueError("Unexpected localized title resource dimensions")
            decoded=render(item,palette)
            png(args.output/("decoded-"+kind+"-"+lang+".png"),side,side,decoded)
            if i==0:
                png(args.output/(kind+"-background.png"),240,160,compose(background,decoded,x,y,side))
    print("Prepared private title inputs from the supported ROM")

if __name__ == "__main__":
    main()

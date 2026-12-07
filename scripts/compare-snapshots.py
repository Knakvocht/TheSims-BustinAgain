"""Read-only comparison of GBARecomp v7 snapshots and ARM register windows."""

import argparse
from pathlib import Path
import struct


def sections(path):
    data = Path(path).read_bytes()
    if data[:4] != b"GBAS" or struct.unpack_from("<I", data, 4)[0] != 7:
        raise ValueError("Expected GBARecomp snapshot version 7")
    count = struct.unpack_from("<I", data, 48)[0]
    pos, result = 52, {}
    for _ in range(count):
        tag, size = struct.unpack_from("<4sI", data, pos)
        pos += 8
        if tag in result or pos + size > len(data):
            raise ValueError("Duplicate or truncated snapshot section")
        result[tag] = data[pos:pos + size]
        pos += size
    if pos != len(data):
        raise ValueError("Unframed snapshot bytes")
    return data[8:48], result


def compare(left, right):
    identity_a, a = sections(left)
    identity_b, b = sections(right)
    if identity_a != identity_b or a.keys() != b.keys():
        raise ValueError("Different ROM identities or snapshot section layouts")
    cpu_matches = a[b"CPU0"] == b[b"CPU0"]
    print("CPU0: " + ("identical (registers, return stack and SWI ledger)" if cpu_matches else "different"))
    for tag in a:
        if a[tag] != b[tag]:
            print(f"{tag.decode()}: differs ({len(a[tag])}/{len(b[tag])} bytes)")
    names = [f"r{i}" for i in range(16)] + ["cpsr"]
    names += [f"{bank}[{i}]" for bank in ("sp", "lr", "spsr") for i in range(6)]
    names += [f"{bank}[{i}]" for bank in ("r8_12_user", "r8_12_fiq") for i in range(5)]
    for i, name in enumerate(names):
        va = struct.unpack_from("<I", a[b"CPU0"], i * 4)[0]
        vb = struct.unpack_from("<I", b[b"CPU0"], i * 4)[0]
        if va != vb:
            print(f"{name}: {va:08X} -> {vb:08X}")
    if b"TIME" in a:
        for i, name in enumerate(("cycles", "vblank_starts", "yielded_vblank", "pending_cycles", "event_budget")):
            va = struct.unpack_from("<Q", a[b"TIME"], i * 8)[0]
            vb = struct.unpack_from("<Q", b[b"TIME"], i * 8)[0]
            if va != vb:
                print(f"{name}: {va} -> {vb}")
    return cpu_matches


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("left")
    parser.add_argument("right")
    parser.add_argument("--require-cpu-match", action="store_true",
                        help="Return failure if the complete CPU0 section differs; does not validate other sections")
    args = parser.parse_args()
    cpu_matches = compare(args.left, args.right)
    raise SystemExit(1 if args.require_cpu_match and not cpu_matches else 0)

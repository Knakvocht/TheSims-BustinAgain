"""Check reviewed RAM mappings against original ROM and an actual v7 snapshot.

This verifies entry prefixes only, not whole function correctness, reachability,
self-modifying states or hardware parity. Runtime guards and replay tests remain
required. No input file is modified.
"""

import argparse
import hashlib
import importlib.util
from pathlib import Path
import tomllib


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rom", type=Path, required=True)
    parser.add_argument("--snapshot", type=Path, required=True)
    parser.add_argument("--overlay", type=Path, required=True)
    args = parser.parse_args()
    rom = args.rom.read_bytes()
    if hashlib.sha1(rom).hexdigest() != "fb5662172fadebf4577f6f6f163741fc041c11e6":
        raise ValueError("ROM does not match the reviewed multilingual rev0 identity")
    spec = importlib.util.spec_from_file_location("snapshot_reader", Path(__file__).with_name("compare-snapshots.py"))
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    identity, sections = reader.sections(args.snapshot)
    if identity.decode() != hashlib.sha1(rom).hexdigest():
        raise ValueError("Snapshot and ROM identities differ")
    iwram = sections[b"BUS0"][256 * 1024:256 * 1024 + 32 * 1024]
    with args.overlay.open("rb") as file:
        overlay = tomllib.load(file)
    count = 0
    for entry in overlay.get("extra_func", []):
        addr = entry["addr"]
        spans = [span for span in overlay.get("code_copy", [])
                 if span["runtime_start"] <= addr and addr + 16 <= span["runtime_start"] + span["size"]]
        if len(spans) != 1 or not 0x03000000 <= addr < 0x03008000 - 15:
            raise ValueError(f"Entry lacks exactly one IWRAM mapping: {addr:08X}")
        span = spans[0]
        source = span["source_start"] + addr - span["runtime_start"] - 0x08000000
        if not 0 <= source <= len(rom) - 16:
            raise ValueError("Mapping source outside verified ROM")
        if iwram[addr - 0x03000000:addr - 0x03000000 + 16] != rom[source:source + 16]:
            raise ValueError(f"Live entry prefix differs: {addr:08X}; review instead of bypassing guards")
        count += 1
    if not count:
        raise ValueError("No mapped entries to check")
    print(f"Verified rev0 identity and {count} live 16-byte entry prefixes; not a whole-body qualification")


if __name__ == "__main__":
    main()

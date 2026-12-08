"""Require exact replay plus an enforced qa-stop build and zero fallback.

This qualifies only the supplied recording, not whole-game static coverage.
Uses private replay staging and never modifies the owner's player/save.
"""

import argparse
from pathlib import Path
import re
import subprocess
import sys


def require_static_log(log, bios_free=False):
    if bios_free and "bios_backend=HLE (no firmware image)" not in log:
        raise ValueError("Expected BIOS-free native firmware services")
    startup = re.findall(r"\[GBA-PATH-AUDIT\] phase=startup ([^\r\n]+)", log)
    if not startup or any("execution=qa-stop " not in row or
                          not re.search(r"\bstop_on_miss=1\b", row) for row in startup):
        raise ValueError("An enforced qa-stop executable is required; environment flags are insufficient")
    matches = re.findall(r"replay MATCHED: all ([1-9][0-9]*) recorded frames", log)
    if len(matches) != 1:
        raise ValueError("Expected one successful complete replay")
    summaries = re.findall(r"^self_heal_coverage=([^\r\n]+)", log, re.M)
    if len(summaries) != 1 or summaries[0].strip() != (
            "FULLY_STATIC dispatch_misses=0 interpreted_insns=0 healed_native=0"):
        raise ValueError("Missing or nonzero static-coverage counters")
    return int(matches[0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("replay", type=Path)
    for name in ("exe", "rom", "work"):
        parser.add_argument("--" + name, type=Path, required=True)
    firmware = parser.add_mutually_exclusive_group(required=True)
    firmware.add_argument("--bios", type=Path)
    firmware.add_argument("--bios-free", action="store_true")
    parser.add_argument("--clock-targets", type=Path)
    args = parser.parse_args()
    command = [sys.executable, str(Path(__file__).with_name("replay-session.py")),
               "replay", str(args.replay)]
    if args.bios_free:
        command.append("--bios-free")
    for name in ("exe", "rom", "bios", "work", "clock_targets"):
        value = getattr(args, name)
        if value is not None:
            command.extend(["--" + name.replace("_", "-"), str(value)])
    result = subprocess.run(command, check=False)
    if result.returncode:
        raise SystemExit(result.returncode)
    try:
        frames = require_static_log((args.work / "replay.log").read_text(encoding="utf-8"), args.bios_free)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Static acceptance rejected: {error}\n")
    print(f"Static acceptance passed: {frames} frames, qa-stop enforced, zero fallback; recording scope only")


if __name__ == "__main__":
    main()

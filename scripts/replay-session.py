"""Run GBARecomp replay tooling with its current runtime CLI value flags.

The pinned replay helper predates audio-rate/scaling options. Without this
adapter it drops their values and cannot reproduce the recorded launch.
All staging, replay comparisons and exit codes remain owned by GBARecomp.
"""

import importlib.util
import argparse
import os
from pathlib import Path
import re
import sys


def load_runner():
    root = Path(__file__).resolve().parents[1] / "external" / "gbarecomp"
    spec = importlib.util.spec_from_file_location(
        "gba_replay_runner", root / "tools" / "replay_diagnostic.py"
    )
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    source = (root / "src" / "runtime" / "runtime.cpp").read_text(encoding="utf-8")
    block = re.search(r"kCliValueFlags\[\]\s*=\s*\{(.*?)\};", source, re.S)
    if not block:
        raise RuntimeError("Cannot find runtime CLI value flags; review replay adapter")
    runner.VALUE_FLAGS.update(re.findall(r'"(--[a-z0-9-]+)"', block.group(1)))
    return runner


if __name__ == "__main__":
    clock_options = argparse.ArgumentParser(add_help=False)
    clock_mode = clock_options.add_mutually_exclusive_group()
    clock_mode.add_argument("--clock-capture", metavar="FILE")
    clock_mode.add_argument("--clock-targets", metavar="FILE")
    options, remaining = clock_options.parse_known_args()
    if options.clock_capture or options.clock_targets:
        if not remaining or remaining[0] != "replay":
            clock_options.error("Clock options require the replay command")
        os.environ.pop("SIMS_REPLAY_CLOCK_CAPTURE", None)
        os.environ.pop("SIMS_REPLAY_CLOCK_TARGETS", None)
        if options.clock_capture:
            os.environ["SIMS_REPLAY_CLOCK_CAPTURE"] = str(Path(options.clock_capture).resolve())
        else:
            os.environ["SIMS_REPLAY_CLOCK_TARGETS"] = str(Path(options.clock_targets).resolve(strict=True))
    sys.argv[1:] = remaining
    sys.exit(load_runner().main())

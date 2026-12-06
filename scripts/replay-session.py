"""Run GBARecomp replay tooling with its current runtime CLI value flags.

The pinned replay helper predates audio-rate/scaling options. Without this
adapter it drops their values and cannot reproduce the recorded launch.
All staging, replay comparisons and exit codes remain owned by GBARecomp.
"""

import importlib.util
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
    sys.exit(load_runner().main())

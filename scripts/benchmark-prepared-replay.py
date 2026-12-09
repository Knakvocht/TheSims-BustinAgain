"""Compare BIOS-free prepared players with exact replay and no fallback.

Times only the game process, excluding private staging/verification overhead.
This is a headless throughput check, not a frame-pacing or full-game benchmark.
"""
import argparse
import contextlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import statistics
import subprocess
import time
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]


def module(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / filename)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("reference-exe", "candidate-exe", "replay", "rom", "work"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--trials", type=int, default=3)
    args = parser.parse_args()
    if not 1 <= args.trials <= 10:
        parser.error("Use 1..10 trials")
    work = args.work.resolve()
    if not work.is_relative_to(ROOT / "out") or work == ROOT / "out":
        parser.error("Use a new private directory below out/")
    work.mkdir(parents=True, exist_ok=False)
    runner = module("replay_adapter", "replay-session.py").load_runner()
    validate = module("static_acceptance", "validate-static-replay.py").require_static_log
    prepared = {}
    for label, source in (("reference", args.reference_exe), ("candidate", args.candidate_exe)):
        source = source.resolve(strict=True)
        player = work / (label + "-player")
        player.mkdir()
        shutil.copy2(source, player / source.name)
        for dll in source.parent.glob("*.dll"):
            shutil.copy2(dll, player / dll.name)
        prepared[label] = player / source.name
    for key in ("SIMS_FRAME_TIMINGS", "SIMS_REPLAY_CLOCK_CAPTURE", "SIMS_REPLAY_CLOCK_TARGETS",
                "GBARECOMP_SAMPLE", "GBARECOMP_SAMPLE_LIVE_SECONDS", "GBARECOMP_PHASE_PROF"):
        os.environ.pop(key, None)
    os.environ["GBARECOMP_SELFHEAL_RECOMPILE"] = "0"
    measured = []

    def timed(command, **kwargs):
        started = time.perf_counter()
        result = subprocess.run([*command, "--bios", "", "--bios-skip-intro"], timeout=90, **kwargs)
        measured.append(time.perf_counter() - started)
        return result

    runner.subprocess = SimpleNamespace(run=timed, STDOUT=subprocess.STDOUT)
    rows = []
    for iteration in range(args.trials + 1):
        labels = ("reference", "candidate") if iteration % 2 == 0 else ("candidate", "reference")
        for label in labels:
            trial = work / f"{iteration}-{label}"
            call = SimpleNamespace(segment=str(args.replay.resolve(strict=True)), exe=str(prepared[label]),
                rom=str(args.rom.resolve(strict=True)), bios=None, work=str(trial), until=None,
                window=False, dump_frames=None)
            before = len(measured)
            with (work / f"{iteration}-{label}.runner.log").open("w", encoding="utf-8") as report:
                with contextlib.redirect_stdout(report):
                    status = runner.cmd_replay(call)
            if status or len(measured) != before + 1:
                raise RuntimeError(f"Replay process failed: {trial}")
            frames = validate((trial / "replay.log").read_text(encoding="utf-8"), bios_free=True)
            row = dict(iteration=iteration, player=label, warmup=iteration == 0,
                       seconds=measured[-1], frames=frames)
            rows.append(row)
            print(f"{label}: {measured[-1]:.3f}s, {frames} exact frames" +
                  (" (warmup)" if iteration == 0 else ""), flush=True)
    summary = {label: statistics.median(row["seconds"] for row in rows
               if row["player"] == label and not row["warmup"]) for label in prepared}
    result = dict(scope="Headless game process; exact BIOS-free qa-stop replay required",
                  rows=rows, median_seconds=summary,
                  candidate_ratio=summary["candidate"] / summary["reference"])
    (work / "summary.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({"median_seconds": summary, "candidate_ratio": result["candidate_ratio"]}))


if __name__ == "__main__":
    main()

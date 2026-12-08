"""Compare verified headless replay throughput, excluding player staging time.

This is not a GPU/frame-pacing or interactive transition benchmark. CPU sampling
and device profiling are disabled; all original replay hashes remain mandatory.
"""

import argparse
import contextlib
import csv
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import statistics
import subprocess
import time
from types import SimpleNamespace


def sha256(path):
    with Path(path).open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("segment", "reference-exe", "candidate-exe", "rom", "bios", "clock-targets", "work"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--trials", type=int, default=3)
    parser.add_argument("--warmups", type=int, default=1)
    args = parser.parse_args()
    if not 1 <= args.trials <= 10 or not 0 <= args.warmups <= 2:
        parser.error("Use 1..10 trials and 0..2 warmups")
    root = Path(__file__).resolve().parents[1]
    work = Path(args.work).resolve()
    if not work.is_relative_to(root / "out") or work == root / "out":
        parser.error("Use a new private work directory below project out/")
    work.mkdir(parents=True, exist_ok=False)

    spec = importlib.util.spec_from_file_location("sims_replay", root / "scripts/replay-session.py")
    adapter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(adapter)
    runner = adapter.load_runner()
    segment = Path(args.segment).resolve(strict=True)
    _, stats = runner.inspect(runner.chain(segment))
    if not stats["ended"] or stats["gaps"]:
        raise ValueError("Benchmark requires a complete, gap-free recording")

    staged = {}
    identities = {}
    for label, executable in (("reference", args.reference_exe), ("decoder", args.candidate_exe)):
        executable = Path(executable).resolve(strict=True)
        player = work / (label + "-player")
        player.mkdir()
        shutil.copy2(executable, player / executable.name)
        for dll in executable.parent.glob("*.dll"):
            shutil.copy2(dll, player / dll.name)
        staged[label] = player / executable.name
        identities[label] = {"path": str(executable), "sha256": sha256(executable)}

    # Process environment is private to this benchmark command, not the owner shell.
    for name in ("GBARECOMP_SAMPLE", "GBARECOMP_SAMPLE_LIVE_SECONDS", "GBARECOMP_PHASE_PROF",
                 "GBARECOMP_DIAGNOSTICS_DUMP_FRAMES", "SIMS_REPLAY_CLOCK_CAPTURE", "SIMS_DISCORD_DEBUG",
                 "SIMS_FRAME_TIMINGS"):
        os.environ.pop(name, None)
    clock_targets = Path(args.clock_targets).resolve(strict=True)
    os.environ["SIMS_REPLAY_CLOCK_TARGETS"] = str(clock_targets)

    measured = []

    class ProcessTimer:
        STDOUT = subprocess.STDOUT

        def run(self, *command, **kwargs):
            started = time.perf_counter()
            result = subprocess.run(*command, timeout=90, **kwargs)
            measured.append(time.perf_counter() - started)
            return result

    # Keep upstream staging/comparison code. Time only its single child process.
    runner.subprocess = ProcessTimer()
    rows = []
    modes = [("reference", "reference", "1"),
             ("reference_no_jit", "reference", "0"),
             ("decoder_no_jit", "decoder", "0")]
    for iteration in range(args.warmups + args.trials):
        # Alternate order to reduce systematic warm-cache/order bias.
        order = modes if iteration % 2 == 0 else list(reversed(modes))
        for mode, player, healing in order:
            trial = work / f"{iteration:02d}-{mode}"
            os.environ["GBARECOMP_SELFHEAL_RECOMPILE"] = healing
            os.environ["GBARECOMP_HEAL_CACHE"] = str(trial / "private-cache")
            before = len(measured)
            call = SimpleNamespace(segment=str(segment), exe=str(staged[player]),
                rom=str(Path(args.rom).resolve(strict=True)), bios=str(Path(args.bios).resolve(strict=True)),
                work=str(trial), until=None, window=False, dump_frames=None)
            with (work / f"{iteration:02d}-{mode}.runner.log").open("w", encoding="utf-8") as report:
                with contextlib.redirect_stdout(report):
                    status = runner.cmd_replay(call)
            log = (trial / "replay.log").read_text(encoding="utf-8", errors="replace")
            expected_match = f"all {stats['frames']} recorded frames reproduced bit-identically"
            if status != 0 or expected_match not in log or len(measured) != before + 1:
                raise RuntimeError(f"Replay failed for {mode}; inspect {trial / 'replay.log'}")
            row = dict(iteration=iteration, mode=mode, warmup=iteration < args.warmups,
                       seconds=measured[-1], frames=stats["frames"])
            rows.append(row)
            print(f"{mode}: {row['seconds']:.3f}s, {stats['frames']} frames MATCHED"
                  + (" (warmup)" if row["warmup"] else ""), flush=True)
            with (work / "measurements.csv").open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=row.keys())
                writer.writeheader()
                writer.writerows(rows)

    summary = {mode: {"median_seconds": statistics.median(values), "min_seconds": min(values),
                     "max_seconds": max(values)} for mode, _, _ in modes
               if (values := [row["seconds"] for row in rows if row["mode"] == mode and not row["warmup"]])}
    result = dict(scope="Headless replay process time; staging excluded; hashes and clock alignment enabled",
                  recording=str(segment), frames=stats["frames"], builds=identities,
                  clock_sha256=sha256(clock_targets), summary=summary)
    (work / "summary.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

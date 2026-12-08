"""Compare passive CSV frame gaps around a selected bidirectional doorway.

Windows are frame intervals around raw scene changes, not exact load durations.
Only complete, contiguous windows without state/frame-counter resets qualify.
"""

import argparse
import csv
import json
import math
from pathlib import Path
import statistics


def analyze(path, outside, inside, radius, threshold):
    with Path(path).open(newline="", encoding="utf-8-sig") as file:
        frames = [{"frame": int(row["frame"]), "previous_scene": int(row["previous_scene"]),
                   "scene": int(row["scene"]), "delta_ms": float(row["delta_ms"]),
                   "reset": int(row["frame_reset"])} for row in csv.DictReader(file)]
    transitions = []
    for index, row in enumerate(frames):
        pair = row["previous_scene"], row["scene"]
        if pair not in ((outside, inside), (inside, outside)):
            continue
        window = frames[max(0, index - radius):index + radius + 1]
        if (len(window) != 2 * radius + 1 or any(item["reset"] for item in window)
                or any(right["frame"] != left["frame"] + 1 for left, right in zip(window, window[1:]))):
            raise ValueError(f"Incomplete/reset window at {path}, frame {row['frame']}")
        if any(not math.isfinite(item["delta_ms"]) or item["delta_ms"] < 0 for item in window):
            raise ValueError("Non-finite or negative frame interval")
        values = sorted(item["delta_ms"] for item in window)
        p95 = values[(len(values) * 95 + 99) // 100 - 1]
        transitions.append(dict(frame=row["frame"], from_scene=pair[0], to_scene=pair[1],
                                start_frame=window[0]["frame"], end_frame=window[-1]["frame"],
                                samples=len(values), max_ms=max(values), p95_ms=p95,
                                above_threshold=sum(value > threshold for value in values),
                                window_ms=sum(values)))
    if not transitions:
        raise ValueError(f"No matching doorway transitions in {path}")
    if any(right["start_frame"] <= left["end_frame"] for left, right in zip(transitions, transitions[1:])):
        raise ValueError("Transition windows overlap; choose a smaller radius")
    return dict(csv=str(Path(path).resolve()), transitions=transitions,
                total_samples=sum(row["samples"] for row in transitions),
                total_above_threshold=sum(row["above_threshold"] for row in transitions),
                max_ms=max(row["max_ms"] for row in transitions),
                median_window_max_ms=statistics.median(row["max_ms"] for row in transitions))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", required=True)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--outside", type=int, required=True)
    parser.add_argument("--inside", type=int, required=True)
    parser.add_argument("--radius", type=int, default=30)
    parser.add_argument("--threshold-ms", type=float, default=25.0)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not 1 <= args.radius <= 120 or args.threshold_ms <= 0:
        parser.error("Use radius 1..120 and a positive threshold")
    baseline = analyze(args.baseline, args.outside, args.inside, args.radius, args.threshold_ms)
    candidate = analyze(args.candidate, args.outside, args.inside, args.radius, args.threshold_ms)
    pairs = lambda data: [(row["from_scene"], row["to_scene"]) for row in data["transitions"]]
    if pairs(baseline) != pairs(candidate):
        raise ValueError("The two captures do not contain the same ordered doorway transitions")
    result = dict(scope="Passive frame gaps around raw scene changes; not exact map loading times",
                  radius_frames=args.radius, threshold_ms=args.threshold_ms,
                  baseline=baseline, candidate=candidate)
    text = json.dumps(result, indent=2)
    if args.output:
        args.output.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()

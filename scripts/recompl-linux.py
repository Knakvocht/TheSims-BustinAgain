"""RecompLauncher's windowless entry point for the portable Linux bundle."""
import configparser
import os
from pathlib import Path
import re
import subprocess
import sys

BUNDLE = Path(__file__).resolve().parents[1]


def prepare(rom, data):
    data.mkdir(parents=True, exist_ok=True)
    marker = data / "prepared-player.txt"
    marker.unlink(missing_ok=True)
    environment = dict(os.environ, SIMS_LAUNCHER_DATA=str(data))
    print("progress 0 Checking your ROM", flush=True)
    ready = None
    with subprocess.Popen(
        ["bash", str(BUNDLE / "scripts/launch-linux.sh"), "--build-only", rom],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        encoding="utf-8", errors="replace", env=environment,
    ) as process:
        for line in process.stdout:
            line = line.rstrip("\r\n")
            if line.startswith("ready\t"):
                ready = Path(line[6:])
            elif match := re.match(r"\[(\d+)/(\d+)\]", line):
                done, total = map(int, match.groups())
                print(f"progress {min(done / max(total, 1), 0.99):.2f} Building native game", flush=True)
            else:
                print(line, flush=True)
        status = process.wait()
    if status or not ready or not ready.is_file():
        raise RuntimeError("Preparation failed. Check the build output above.")
    temporary = marker.with_suffix(".tmp")
    temporary.write_text(str(ready) + "\n", encoding="utf-8")
    temporary.replace(marker)
    print("progress 1 Ready", flush=True)


def play(data):
    player = Path((data / "prepared-player.txt").read_text(encoding="utf-8").strip())
    if not player.is_file() or not player.resolve().is_relative_to(data / "cache"):
        raise RuntimeError("Prepare the game before playing.")
    settings = configparser.ConfigParser(interpolation=None)
    settings.read(data / "config.ini", encoding="utf-8")
    section = settings["Launcher"] if settings.has_section("Launcher") else {}

    def number(key, default, low, high):
        try:
            return str(max(low, min(high, int(section.get(key, default)))))
        except (ValueError, TypeError):
            return str(default)

    screen = section.get("screen", "raw")
    if screen not in ("raw", "unlit", "frontlit", "backlit", "classic"):
        screen = "raw"
    audio = settings.get("Sound", "AudioFreq", fallback="48000")
    try:
        audio = str(max(8000, min(96000, int(audio))))
    except ValueError:
        audio = "48000"
    args = [str(player), "--config", str(player.parent / "game.toml"), "--no-launcher",
            "--scale", number("scale", 3, 1, 8), "--volume", number("volume", 100, 0, 100),
            "--audio-rate", audio, "--linear-filter", number("linear_filter", 0, 0, 1),
            "--integer-scale", number("integer_scale", 0, 0, 1),
            "--scanlines", number("scanlines", 0, 0, 1),
            "--scanline-strength", number("scanline_strength", 35, 0, 100), "--screen", screen]
    fullscreen = number("fullscreen", 0, 0, 2)
    if fullscreen != "0":
        args.append("--fullscreen=" + fullscreen)
    environment = dict(os.environ, SIMS_DATA_DIRECTORY=str(data),
                       SIMS_TITLE_RESOURCE_DIR=str(player.parent / "title-resources"))
    os.execve(player, args, environment)


def main():
    options = dict(arg.split("=", 1) for arg in sys.argv[1:] if "=" in arg)
    data = Path(options["--data"]).resolve()
    if "--prepare" in options:
        prepare(options["--prepare"], data)
    elif "--play" in sys.argv:
        play(data)
    else:
        raise ValueError("Expected --prepare or --play")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, RuntimeError) as error:
        print(str(error), file=sys.stderr, flush=True)
        sys.exit(1)

"""Run a real prepared Windows player headless against the fake launcher.

Private inputs stay outside Git: pass a locally prepared player, the owner's
ROM and existing diagnostic recordings. Every case gets its own player copy,
save and pipe below --work. No window, audio device, account or real launcher.
The fake launcher checks traffic only; Ranked/Casual is decided elsewhere.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import importlib.util
import json
import os
from pathlib import Path
import shutil
import statistics
import subprocess
import threading
import time
from types import SimpleNamespace
import uuid

from fake_launcher import receive, send, serve_windows

ROOT = Path(__file__).resolve().parents[2]
DRAFT = json.loads((ROOT / "config/achievements.json").read_text(encoding="utf-8"))
# Drop anything that could reach a real session, save folder or debug feature.
DROPPED = ("RL_SESSION", "RL_ACH_TEST", "RL_ACH_TEST_LOG", "GBARECOMP_CHEATS", "SIMS_DATA_DIRECTORY",
           "SIMS_TITLE_RESOURCE_DIR", "SIMS_FRAME_TIMINGS", "SIMS_REPLAY_CLOCK_CAPTURE",
           "SIMS_REPLAY_CLOCK_TARGETS", "GBARECOMP_SAMPLE", "GBARECOMP_PHASE_PROF")
# Harmless constant write; these cases only check the Casual report.
CHEAT = "03003954:32:C351"
MANIFEST = """format_version = 1
id = "test.cheat"
version = "1.0.0"
name = "Synthetic cheat"
author = "Local test"
description = "Private fixture"
license = "MIT"
resolver = "declarative"
save_compatibility = "shared"

[[target]]
game_id = "sims-bustin-out-us-eu"
rom_sha1 = "fb5662172fadebf4577f6f6f163741fc041c11e6"

[[feature]]
id = "money"
name = "Money"
description = "Private fixture"
group = "Cheats"
default_enabled = false

[[cheat]]
feature = "money"
format = "codebreaker"
codes = ["83003954 C351", "83003956 0000"]
"""
STATE = """format_version = 1

[[package]]
id = "test.cheat"
version = "1.0.0"

[[feature]]
package_id = "test.cheat"
id = "money"
enabled = true
"""


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def environment(session=None, **extra):
    env = {key: value for key, value in os.environ.items() if key not in DROPPED}
    # An invalid application ID makes a running Discord client refuse the
    # handshake, so tests never publish an activity on the owner's profile.
    env.update(SIMS_DISCORD_CLIENT_ID="0", GBARECOMP_SELFHEAL_RECOMPILE="0", SDL_AUDIODRIVER="dummy", **extra)
    if session:
        env["RL_SESSION"] = session
    return env


def stage(exe, folder):
    folder.mkdir(parents=True)
    for path in (exe, *exe.parent.glob("*.dll")):
        shutil.copy2(path, folder / path.name)
    return folder / exe.name


def collect(stream, messages):
    """One session: list handshake, then record everything until shutdown."""
    messages.append(receive(stream))
    send(stream, {"t": "quiet"})
    send(stream, {"t": "list", "achievements": DRAFT["achievements"], "unlocked": []})
    while True:
        try:
            line = stream.readline()
        except OSError as error:
            if error.winerror not in (109, 232, 233):
                raise
            return
        if not line:
            return
        messages.append(json.loads(line))


def with_launcher(run):
    """Call run(session) while a private pipe records the player's messages."""
    session = r"\\.\pipe\SimsPlayerTest-" + uuid.uuid4().hex
    ready, errors, messages = threading.Event(), [], []

    def serve():
        try:
            serve_windows(session, ready, lambda stream, index: collect(stream, messages), 1)
        except BaseException as error:
            errors.append(error)
            ready.set()

    thread = threading.Thread(target=serve, daemon=True)
    thread.start()
    assert ready.wait(3), "Fake launcher failed to start"
    result = run(session)
    thread.join(5)
    if errors:
        raise errors[0]
    assert not thread.is_alive(), "Player never connected"
    return result, messages


def replay(exe, recording, work, session=None):
    """Exact replay on private copies; returns (frames, seconds)."""
    runner = load("replay_adapter", "replay-session.py").load_runner()
    validate = load("static_acceptance", "validate-static-replay.py").require_static_log
    taken = []

    def run(command, **kwargs):
        env = dict(kwargs.pop("env"))
        for name in DROPPED:
            env.pop(name, None)
        env.update({k: v for k, v in environment(session).items() if k.startswith(("SIMS_", "RL_", "SDL_", "GBARECOMP_SELF"))})
        started = time.perf_counter()
        result = subprocess.run([*command, "--bios", "", "--bios-skip-intro"], env=env, timeout=120, **kwargs)
        taken.append(time.perf_counter() - started)
        return result

    runner.subprocess = SimpleNamespace(run=run, STDOUT=subprocess.STDOUT)
    runner.print = lambda *args, **kwargs: None
    status = runner.cmd_replay(SimpleNamespace(
        segment=str(recording), exe=str(exe), rom=str(ROM), bios=None, work=str(work),
        until=None, window=False, dump_frames=None))
    assert status == 0, f"Replay status {status}: {work / 'replay.log'}"
    return validate((work / "replay.log").read_text(encoding="utf-8", errors="replace"), bios_free=True), taken[0]


def boot(exe, work, session, frames=600, **extra):
    """Plain boot with an empty private save."""
    config = work / "game.toml"
    config.write_text('[game]\nname = "The Sims Bustin\' Again"\n[video]\nscreen = "raw"\n[audio]\nshadow = false\n',
                      encoding="utf-8")
    with (work / "boot.log").open("wb") as log:
        result = subprocess.run(
            [str(exe), "--no-launcher", "--no-window", "--config", str(config), "--rom", str(ROM), "--bios", "",
             "--bios-skip-intro", "--save-path", str(work / "private.sav"), "--frames", str(frames)],
            cwd=work, env=environment(session, GBARECOMP_DIAGNOSTICS="0", **extra),
            stdout=log, stderr=subprocess.STDOUT, timeout=120)
    assert result.returncode == 0, f"Boot status {result.returncode}: {work / 'boot.log'}"
    return (work / "boot.log").read_text(encoding="utf-8", errors="replace")


def check(messages, *casual):
    hello = messages[0]
    assert (hello["t"], hello["game"], hello["console"], hello["memory"]) == ("hello", DRAFT["game"], "gba", True), hello
    assert [m for m in messages if m["t"] == "list_ok" and m["rules"] == 0], messages
    assert not [m for m in messages if m["t"] in ("event", "unlock", "broken")], messages
    reasons = [m["reason"] for m in messages if m["t"] == "casual"]
    assert reasons == list(casual), messages
    return " ".join(m["t"] + (":" + m["reason"] if "reason" in m else "") for m in messages)


def benchmark(candidate, reference, recording, work, trials):
    """Uncapped replay time, one process at a time in rotating order. The first
    round warms caches. Throughput only; frame pacing needs a visible session."""
    players = {"candidate": candidate, "connected": candidate}
    if reference:
        players["reference"] = reference
    times = {label: [] for label in players}
    for trial in range(trials + 1):
        order = list(players)
        for label in order[trial % len(order):] + order[:trial % len(order)]:
            folder = work / f"bench-{trial}-{label}"
            exe = stage(players[label], folder / "player")
            if label == "connected":
                (_, seconds), _ = with_launcher(lambda session: replay(exe, recording, folder / "run", session))
            else:
                _, seconds = replay(exe, recording, folder / "run")
            if trial:
                times[label].append(seconds)
    for label, values in times.items():
        print(f"BENCH {label}: median {statistics.median(values):.3f}s, "
              f"range {min(values):.3f}-{max(values):.3f}s, {trials} trials", flush=True)


def main():
    global ROM
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("exe", "rom", "work"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--replay", type=Path, action="append", default=[])
    parser.add_argument("--benchmark", type=int, default=0, metavar="TRIALS", help="time the last --replay instead")
    parser.add_argument("--reference", type=Path, help="older player to compare in --benchmark")
    args = parser.parse_args()
    ROM = args.rom.resolve(strict=True)
    work = args.work.resolve()
    work.mkdir(parents=True, exist_ok=False)
    source = args.exe.resolve(strict=True)

    if args.benchmark:
        benchmark(source, args.reference and args.reference.resolve(strict=True),
                  args.replay[-1].resolve(strict=True), work, args.benchmark)
        return False

    def standalone(folder, recording):
        frames, _ = replay(stage(source, folder / "player"), recording, folder / "run")
        return f"{frames} exact frames without a session"

    def connected(folder, recording):
        exe = stage(source, folder / "player")
        (frames, _), messages = with_launcher(lambda session: replay(exe, recording, folder / "run", session))
        restored = any(m["t"] == "casual" for m in messages)
        return f"{frames} exact frames with observer; " + check(messages, *(["save_state"] if restored else []))

    def plain(folder):
        exe = stage(source, folder / "player")
        _, messages = with_launcher(lambda session: boot(exe, folder, session))
        return check(messages)

    def cheats(folder):
        exe = stage(source, folder / "player")
        log, messages = with_launcher(lambda session: boot(exe, folder, session, GBARECOMP_CHEATS=CHEAT))
        assert "cheats=ENABLED count=1" in log
        return check(messages, "cheats")

    def mod_cheats(folder):
        exe = stage(source, folder / "player")
        package = exe.parent / "mods/packages/test.cheat/1.0.0"
        package.mkdir(parents=True)
        (package / "manifest.toml").write_text(MANIFEST, encoding="utf-8")
        (exe.parent / "mods/state.toml").write_text(STATE, encoding="utf-8")
        log, messages = with_launcher(lambda session: boot(exe, folder, session))
        assert "mod cheats ENABLED count=1" in log, "Fixture package was not active"
        return check(messages, "mod_cheats")

    cases = {"plain": (plain,), "cheats": (cheats,), "mod_cheats": (mod_cheats,)}
    for index, recording in enumerate(args.replay):
        recording = recording.resolve(strict=True)
        cases[f"standalone{index}"] = (standalone, recording)
        cases[f"connected{index}"] = (connected, recording)
    failed = False
    with ThreadPoolExecutor(4) as pool:
        jobs = {name: pool.submit(case[0], work / name, *case[1:]) for name, case in cases.items()}
        for name, job in jobs.items():
            try:
                print("PASS player", name + ":", job.result(), flush=True)
            except Exception as error:
                failed = True
                print("FAIL player", name + ":", repr(error)[:1500], flush=True)
    return failed


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    raise SystemExit(main())

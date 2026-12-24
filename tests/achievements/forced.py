"""Earn goals through real game code from edited copies of recorded checkpoints.

Each case copies one checkpoint of a private diagnostic recording, changes a
few guest RAM values to just below (or beside) a goal, and feeds the inputs the
owner pressed next, or a short button script. The game itself then performs the money, skill, relation or
job update. Nothing sends an event directly. The fake launcher receives the
messages; no window, account, real save or official launcher is involved.
This proves the detection of a real update from an edited starting point, not
that the goal is reachable that way in a normal playthrough.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import struct
import subprocess

import player

ROOT = Path(__file__).resolve().parents[2]
IWRAM = 0x40000  # The BUS0 section stores 256 KiB EWRAM first.
MONEY, SKILLS, RELATIONS, RANKS = 0x3954, 0x39E8, 0x3989, 0x4085
GROUPS, MENU = 0x3D94, 0x2198
MECHANICAL, UNCLE, BIGBUCKS, MOWER = 1, 12, 4, 0
FRIENDS = ("dusty willy eddie bucki daddy dan phil ephram misty chet salty nicki uncle giuseppi duane daschell "
           "vernon mel claire maximilian nora vera hester lottie").split()
JOBS = "mower diving smoothie fishing pizza lab music weights".split()
SKILL_NAMES = "cooking mechanical creativity body logic charisma".split()
CHAPTERS = ("simvalley_chapter_one", "simvalley_chapter_two", "simvalley_chapter_three", "simvalley_chapter_four",
            "simvalley_finale")


class Recording:
    def __init__(self, first):
        stem = first.name[:-len("000001.replay")]
        assert first.name == stem + "000001.replay", "Pass the first segment"
        self.segments = sorted(first.parent.glob(stem + "*.replay"))
        self.states = [Path(str(path) + ".state").read_bytes() for path in self.segments]

    def before(self, read, accept):
        """Last checkpoint before the first recorded change that accept() takes."""
        values = [read(memory(state)) for state in self.states]
        for index in range(len(values) - 1):
            if accept(values[index], values[index + 1]):
                return index
        raise ValueError("This recording has no such update")

    def inputs(self, index, offset, frames):
        lines = []
        for path in self.segments[index:]:
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.startswith("I "):
                    _, frame, keys = line.split()[:3]
                    lines.append(f"{frame},0x{keys}")
            if len(lines) >= offset + frames:
                break
        assert len(lines) >= offset + frames, "The recording is too short"
        return lines[offset:offset + frames]


def base(state):
    return state.index(b"BUS0") + 8


def memory(state):
    at = base(state) + IWRAM
    return state[at:at + 0x8000]


def edit(state, edits):
    """Return a copy with (guest address, bytes) edits applied."""
    state = bytearray(state)
    for address, data in edits:
        at = base(state) + (address - 0x02000000 if address < 0x03000000 else IWRAM + address - 0x03000000)
        state[at:at + len(data)] = data
    return bytes(state)


def run(exe, rom, folder, state, inputs):
    """Continue a checkpoint with recorded inputs; return events and end state."""
    folder.mkdir(parents=True)
    (folder / "start.state").write_bytes(state)
    (folder / "input.csv").write_text("\n".join(inputs) + "\n", encoding="utf-8")
    config = folder / "game.toml"
    config.write_text('[game]\nname = "The Sims Bustin\' Again"\n[video]\nscreen = "raw"\n[audio]\nshadow = false\n',
                      encoding="utf-8")

    def launch(session):
        with (folder / "run.log").open("wb") as log:
            return subprocess.run(
                [str(exe), "--no-launcher", "--no-window", "--config", str(config), "--rom", str(rom), "--bios", "",
                 "--bios-skip-intro", "--save-path", str(folder / "private.sav"),
                 "--state-dir", str(folder), "--load-state", str(folder / "start.state"),
                 "--dump-state", str(folder / "end.state"), "--frames", str(len(inputs))],
                cwd=folder, stdout=log, stderr=subprocess.STDOUT, timeout=120,
                env=player.environment(session, GBARECOMP_DIAGNOSTICS="0",
                                       GBARECOMP_INPUT_REPLAY=str(folder / "input.csv")))
    result, messages = player.with_launcher(launch)
    assert result.returncode == 0, f"Player status {result.returncode}: {folder / 'run.log'}"
    assert [m for m in messages if m["t"] == "casual" and m["reason"] == "save_state"], messages
    return [m["name"] for m in messages if m["t"] == "event"], (folder / "end.state").read_bytes()


def buttons(script, first):
    """Turn "A:4 _:20" (button and frames) into input lines from frame first."""
    bits = {"_": 0, "A": 1, "RIGHT": 16, "LEFT": 32, "UP": 64}
    lines = []
    for step in script.split():
        button, frames = step.split(":")
        lines += [0x3FF ^ bits[button]] * int(frames)
    return [f"{first + index},0x{keys:x}" for index, keys in enumerate(lines)]


def u32(ram, offset):
    return struct.unpack_from("<I", ram, offset)[0]


def money(ram):
    return u32(ram, MONEY)


def skill(ram):
    return u32(ram, SKILLS + 4 * MECHANICAL)


def relation(ram, index):
    return struct.unpack_from("b", ram, RELATIONS + 4 * index)[0]


def uncle(ram):
    return relation(ram, UNCLE)


def average(ram):
    return struct.unpack_from("<h", ram, 0x3982)[0]


def rank(ram, job=MOWER):
    return ram[RANKS + job]


def goal_dialogs(rom):
    """Read which conversation finishes each goal group from the game itself."""
    word = lambda address: struct.unpack_from("<I", rom, address - 0x08000000)[0]
    table, found = 0x0805FAB4, {}
    while word(table) != 119:
        kind = word(table)
        actor = word(0x0805F860 + 4 * kind) - 18
        records = word(0x08D715C8 + 4 * actor)
        choice = next(i for i in range(200) if word(records + 24 * i + 20) == 2)
        found[rom[table - 0x08000000 + 4], rom[table - 0x08000000 + 5]] = kind, actor, choice
        table += 8
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("exe", "rom", "work", "recording", "argument"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    exe, rom = args.exe.resolve(strict=True), args.rom.resolve(strict=True)
    work = args.work.resolve()
    work.mkdir(parents=True, exist_ok=False)
    first = Recording(args.recording.resolve(strict=True))
    second = Recording(args.argument.resolve(strict=True))
    exe = player.stage(exe, work / "player")  # One private copy; every run has its own folder.
    pool = ThreadPoolExecutor(6)

    def until(recording, index, ready, name, steps=(100, 20), limit=1200):
        """Let the game continue unedited and keep the last state before ready()."""
        state, offset = recording.states[index], 0
        for step in steps:
            while offset < limit:
                events, after = run(exe, rom, work / f"{name}-{step}-{offset}", state,
                                    recording.inputs(index, offset, step))
                if ready(memory(after), after):
                    break
                state, offset = after, offset + step
            else:
                raise ValueError("Not reached: " + name)
        return state, index, offset

    at = lambda offset, layout, *values: (0x03000000 + offset, struct.pack("<" + layout, *values))
    cash = lambda value: [at(MONEY, "I", value)]
    level = lambda value: [at(SKILLS + 4 * MECHANICAL, "I", int(value * 2 ** 24))]
    friend = lambda index, value: at(RELATIONS + 4 * index, "b", value)

    paid = first.before(money, lambda a, b: b > a)
    wage = money(memory(first.states[paid + 1])) - money(memory(first.states[paid]))
    trained = first.before(skill, lambda a, b: a >> 24 == 0 and b >> 24 == 1)
    liked = first.before(uncle, lambda a, b: -100 <= a < b)
    goal = first.before(lambda ram: ram[GROUPS + 1], lambda a, b: b > a)
    fought = second.before(uncle, lambda a, b: b >= -100 and a - b >= 5)
    likes = uncle(memory(first.states[goal]))
    hates = uncle(memory(second.states[fought]))

    def shift_ends(ram, state):
        # The promotion test follows a 20-frame countdown. Start inside it, so
        # the session has seen a frame before the test runs.
        work_state = base(state) + u32(ram, 0x43F4) - 0x02000000
        return rank(ram) == 1 or (state[work_state + 20] == 3 and u32(ram, 0x4364) <= 12)

    jobs = [
        pool.submit(until, first, goal, lambda r, s: uncle(r) > likes, "find-talk"),
        pool.submit(until, second, fought, lambda r, s: uncle(r) < hates, "find-argument"),
        pool.submit(until, first, goal, lambda r, s: r[GROUPS + 1] == 1, "find-goal"),
        pool.submit(until, first, paid, shift_ends, "find-shift", (100, 20, 5))]
    talk, argument, done, shift = (job.result() for job in jobs)

    plain = lambda recording, index: (recording, (recording.states[index], index, 0))
    work_state = u32(memory(shift[0]), 0x43F4)
    assert shift[0][base(shift[0]) + work_state - 0x02000000 + 20] == 3, "The shift is not ending here"

    # Buy, use and pick up with scripted buttons, from the last recorded moment.
    last = first.states[-1]
    clock = int(first.inputs(len(first.states) - 1, 0, 1)[0].split(",")[0])
    request = lambda kind, target: at(0x4390, "8I", kind | 0x80, 0, target, 0, 0, 0, 0, 0)
    stock = lambda kind: [request(21, 11), at(0x3C20, "B", kind)]  # First article at Heidi Shadows.
    buy = "_:240 " + "RIGHT:4 _:12 " * 4 + "A:4 _:60 "
    _, sewer = run(exe, rom, work / "find-chair", edit(last, [request(1, 43)]), buttons("_:600", clock))
    assert memory(sewer)[0x4334] == 43, "The sewers did not load"
    word = lambda address: struct.unpack_from("<I", sewer, base(sewer) + address - 0x02000000)[0]
    actor = chair = u32(memory(sewer), 0x40E0)
    while word(chair + 8) != 82 << 16 | 5:  # Object class 5, kind 82, in the game's own object list.
        chair = word(chair + 4)
    spot = [word(chair + 0x18) - (30 << 16), word(chair + 0x1C) + (4 << 16)]
    beside = (actor + 0x18, struct.pack("<4I", *spot, *spot))
    choose = "_:30 RIGHT:40 _:20 A:4 _:60 {}A:4 _:240"
    bag = lambda ram: ram[0x3D28]
    full = [at(0x3AB8, "B", 8), at(0x3D28, "32B", *[26, 0, 0, 0] * 8)]

    # name: (recording, position), edits, frames, expected events, final value check
    cases = {
        "money_50001": (plain(first, paid), cash(50001 - wage), 1100, ["simvalley_savings_crossed"],
                        lambda r: money(r) == 50001),
        "money_50000": (plain(first, paid), cash(50000 - wage), 1100, [], lambda r: money(r) == 50000),
        "money_rich": (plain(first, paid), cash(60000), 1100, [], lambda r: money(r) == 60000 + wage),
        "skill_9": (plain(first, trained), level(9.999), 1100, ["skill_mechanical"], lambda r: skill(r) >> 24 == 10),
        "skill_8": (plain(first, trained), level(8.999), 1100, [], lambda r: skill(r) >> 24 == 9),
        "popular_98": ((first, talk), [friend(i, 98 if i == UNCLE else 99) for i in range(24)], 60,
                       ["simvalley_popularity_99", "friend_uncle"], lambda r: average(r) == 99),
        "popular_97": ((first, talk), [friend(i, 50 if i == UNCLE else 100) for i in range(24)], 60, [],
                       lambda r: average(r) < 99 and uncle(r) > 50),
        "rival_90": ((second, argument), [at(MENU + 4, "I", BIGBUCKS), friend(BIGBUCKS, -90)], 60, [],
                     lambda r: -100 < relation(r, BIGBUCKS) < -90),
        "rival_99": ((second, argument), [at(MENU + 4, "I", BIGBUCKS), friend(BIGBUCKS, -99)], 60,
                     ["simvalley_bigbucks_rival"], lambda r: relation(r, BIGBUCKS) == -100),
    }
    # Here the inputs are a button script and its first frame instead of a recording.
    shop, room = (None, (last, clock, 0)), (None, (sewer, clock + 600, 0))
    cases.update({
        "llama_3200": (shop, [request(21, 5)] + cash(3200), buy, ["simvalley_llama"],
                       lambda r: money(r) == 0 and bag(r) == 200),
        "llama_3199": (shop, [request(21, 5)] + cash(3199), buy, [], lambda r: money(r) == 3199 and bag(r) == 255),
        "other_pet": (shop, [request(21, 5), at(0x3B60, "B", 196)] + cash(9000), buy, [], lambda r: bag(r) == 196),
        "paper_813": (shop, stock(210) + cash(813), buy, ["simvalley_ninja_paper"],
                      lambda r: money(r) == 0 and bag(r) == 210),
        "paper_812": (shop, stock(210) + cash(812), buy, [], lambda r: money(r) == 812 and bag(r) == 255),
        "chair_taken": (room, [beside], choose.format("UP:4 _:16 "), ["simvalley_secret_recliner"],
                        lambda r: bag(r) == 82),
        "chair_seated": (room, [beside], choose.format(""), [], lambda r: bag(r) == 255),
        "chair_full_bag": (room, [beside] + full, choose.format("UP:4 _:16 "), [], lambda r: bag(r) == 26),
    })
    for i, (name, kind) in enumerate(zip(SKILL_NAMES, (212, 213, 216, 214, 215, 211))):
        for start in (9, 8):
            cases[f"drink_{name}_{start}"] = (
                shop, stock(kind) + cash(20000) + [at(SKILLS, "6I", *[start << 24] * 6)], buy + "_:900",
                ["skill_" + name] if start == 9 else [], lambda r, i=i, start=start: r[SKILLS + 4 * i + 3] == start + 1)
    for i, name in enumerate(FRIENDS):
        target = at(MENU + 4, "I", i)
        cases[f"friend_{name}_99"] = ((first, talk), [target, friend(i, 99)], 60, ["friend_" + name],
                                      lambda r, i=i: relation(r, i) == 100)
        cases[f"friend_{name}_90"] = ((first, talk), [target, friend(i, 90)], 60, [],
                                      lambda r, i=i: 90 < relation(r, i) < 100)
    for i, name in enumerate(JOBS):
        for option in (3, 2):
            edits = [(work_state + 18, bytes([i, option])), (work_state + 8, struct.pack("<h", 30000)),
                     at(0x4354, "II", i, option), at(RANKS + i, "B", option),
                     at(SKILLS, "6I", *[10 << 24] * 6)]
            cases[f"job_{name}_{option + 1}"] = ((first, shift), edits, 100, ["job_" + name] if option == 3 else [],
                                                 lambda r, i=i, option=option: rank(r, i) == option + 1)
    for (row, column), (kind, actor, choice) in goal_dialogs(rom.read_bytes()).items():
        count = 5 if row == 0 else 6
        bits = bytearray(15)
        bits[kind >> 3] = 1 << (kind & 7)
        for missing in (None, (column + 1) % count):
            if row == 4 and column == 5 and missing is not None:
                missing = 0
            edits = [(0x03001E00, bytes(bits)), at(MENU + 8, "I", actor), at(MENU + 37, "B", choice)]
            for other in range(count):
                complete = other not in (column, missing) and not (row == 4 and other == 5)
                edits.append(at(GROUPS + 144 * row + 24 * other, "BB", 1, complete))
            expected = ["simvalley_first_goals"] if (row, column) == (0, 0) else []
            if missing is None and (row != 4 or column == 5):
                expected.append(CHAPTERS[row])
            cases[f"goal_{row + 1}_{column + 1}_{'last' if missing is None else 'not_last'}"] = (
                (first, done), edits, 60, expected,
                lambda r, row=row, column=column: r[GROUPS + 144 * row + 24 * column + 1] == 1)

    def check(name):
        (recording, (state, index, offset)), edits, frames, expected, final = cases[name]
        inputs = recording.inputs(index, offset, frames) if recording else buttons(frames, index)
        events, end = run(exe, rom, work / name, edit(state, edits), inputs)
        ram = memory(end)
        detail = f"events={events} money={money(ram)} skill={skill(ram) / 2 ** 24:.2f} uncle={uncle(ram)} " \
                 f"average={average(ram)} ranks={ram[RANKS:RANKS + 8].hex()}"
        assert final(ram), "Game did not make the update: " + detail
        assert sorted(events) == sorted(expected), f"Expected {expected}: {detail}"
        return f"events={events}"

    failed = 0
    results = {name: pool.submit(check, name) for name in cases}
    for name, job in results.items():
        try:
            print("PASS forced", name + ":", job.result(), flush=True)
        except Exception as error:
            failed += 1
            print("FAIL forced", name + ":", repr(error)[:500], flush=True)
    print(f"{len(cases) - failed} of {len(cases)} forced cases passed", flush=True)
    return failed > 0


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    raise SystemExit(main())

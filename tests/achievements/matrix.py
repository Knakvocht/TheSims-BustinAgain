"""Verify the full event stream against the draft, without a launcher account."""
from pathlib import Path
import sys
import tomllib

from fake_launcher import main
from story import draft, items, expect, start, earned


def catalog():
    root = Path(__file__).resolve().parents[2]
    manifest = tomllib.loads((root / "game.toml").read_text(encoding="utf-8"))
    assert draft["copies"] == ["sha1:" + manifest["rom"]["sha1"]]
    assert draft["source"] == "events"
    assert list(items) == list(range(1, 51))
    assert sum(item["points"] for item in items.values()) == 400
    plan = (root / "docs/ACHIEVEMENTS_PLAN.md").read_text(encoding="utf-8")
    references = set()
    for row in plan.splitlines():
        cells = [cell.strip() for cell in row.strip("|").split("|")]
        if len(cells) == 9 and cells[0].isdigit():
            references.add(cells[2].casefold())
    assert len(references) == 50, len(references)
    for field in ("title", "description", "event"):
        values = {item[field].strip().casefold() for item in items.values()}
        assert len(values) == 50 and "" not in values
        if field == "title":
            assert values.isdisjoint(references)


def exchange(stream, index, case):
    expect(stream, "hello", game=draft["game"], console=draft["console"], sdk=1, memory=True)
    if case in ("cheats", "mod_cheats"):
        expect(stream, "casual", reason=case)
    ids = list(items)
    if case != "reconnect" or not index:
        start(stream, ids if case == "restart" else [])
        if case == "reconnect":
            return
    if case in ("slot", "restart"):
        expect(stream, "save_loaded")
        if case == "restart":
            return
    if case == "load":
        for _ in ids:
            expect(stream, "save_loaded")
            expect(stream, "casual", reason="save_state")
            expect(stream, "save_loaded")
        expect(stream, "save_loaded")
    if case == "rewind":
        expect(stream, "casual", reason="save_state")
        expect(stream, "save_loaded")
    frames = [earned(stream, number) for number in ids]
    assert frames[0] > 0 and all(a < b for a, b in zip(frames, frames[1:])), frames
    if case == "reconnect":
        start(stream, ids)
    expect(stream, "save_loaded")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    catalog()
    for case in ("clean", "slot", "cheats", "mod_cheats", "rewind", "load", "restart", "reconnect"):
        main(str(Path(sys.argv[1]).resolve()), handler=lambda stream, index: exchange(stream, index, case),
             rounds=2 if case == "reconnect" else 1, scenario="matrix_" + case)
        print("PASS matrix", case)

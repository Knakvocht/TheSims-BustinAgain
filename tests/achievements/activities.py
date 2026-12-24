"""Isolated rev0 job and inventory transitions over real SDK IPC."""
from pathlib import Path
import sys

from fake_launcher import main
from story import draft, items, expect, start, earned


def verify(stream, index):
    expect(stream, "hello", game=draft["game"])
    if not index:
        start(stream, [])
        expect(stream, "save_loaded")
        expect(stream, "save_loaded")
        expect(stream, "save_loaded")
        expect(stream, "casual", reason="save_state")
        expect(stream, "save_loaded")
        return
    # Scene order comes from the eight game menu labels, not the draft order.
    jobs = [41, 47, 42, 44, 46, 48, 45, 43]
    frames = [earned(stream, number) for number in jobs]
    start(stream, jobs)
    frames.extend(earned(stream, number) for number in (40, 49, 50))
    assert all(a < b for a, b in zip(frames, frames[1:])), frames
    expect(stream, "save_loaded")


def restart(stream, index):
    expect(stream, "hello", game=draft["game"])
    start(stream, list(range(40, 51)))
    expect(stream, "save_loaded")


if __name__ == "__main__":
    client = str(Path(sys.argv[1]).resolve())
    assert set(items) == set(range(1, 51))
    assert [items[i]["points"] for i in range(40, 51)] == [10] * 10 + [5]
    assert sum(item["points"] for item in items.values()) == 400
    main(client, handler=verify, scenario="activities")
    main(client, handler=restart, rounds=1, scenario="activities_restart")
    print("PASS: eight promotions, llama, paper, secret recliner, slot load, restore, reconnect, restart")

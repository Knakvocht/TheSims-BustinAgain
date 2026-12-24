"""Phase 4: isolated SDK transport, synthetic skills, relationships and popularity."""
import sys
from pathlib import Path

from fake_launcher import main
from story import items, expect, start, earned


def verify(stream, index):
    expect(stream, "hello")
    if not index:
        start(stream, [])
        expect(stream, "save_loaded")
        expect(stream, "save_loaded")
        expect(stream, "casual", reason="save_state")
        expect(stream, "save_loaded")
        return
    for number in range(7, 13):
        earned(stream, number)
    start(stream, list(range(7, 13)))
    earned(stream, 38)
    for number in range(13, 36):
        earned(stream, number)
    expect(stream, "save_loaded")
    earned(stream, 37)
    earned(stream, 36)
    expect(stream, "save_loaded")


def restart(stream, index):
    expect(stream, "hello")
    start(stream, list(range(7, 39)))
    expect(stream, "save_loaded")


if __name__ == "__main__":
    client = str(Path(sys.argv[1]).resolve())
    assert set(range(1, 40)) <= items.keys()
    assert sum(items[i]["points"] for i in range(7, 39)) == 205
    main(client, handler=verify, scenario="stats")
    main(client, handler=restart, rounds=1, scenario="stats_restart")
    print("PASS: 6 skills, 24 friendships, rival, popularity, slot loads, state restore, reconnect, restart")

"""Story transitions in synthetic IWRAM with the official SDK and isolated IPC."""
import json
from pathlib import Path
import sys

from fake_launcher import list_accepted, main, receive, send

draft = json.loads((Path(__file__).resolve().parents[2] / "config/achievements.json").read_text())
items = {item["id"]: item for item in draft["achievements"]}
assert len(items) == len(draft["achievements"])
assert {1, 2, 3, 4, 5, 6, 39} <= items.keys()
assert len({item["title"] for item in items.values()}) == len(items)
assert len({item["event"] for item in items.values()}) == len(items)
assert [items[i]["type"] for i in range(1, 7)] == ["progression"] * 5 + ["win"]
assert [items[i]["points"] for i in range(1, 7)] == [5, 5, 10, 10, 10, 25]


def expect(stream, kind, **fields):
    message = receive(stream)
    assert message["t"] == kind and fields.items() <= message.items(), message
    return message


def start(stream, unlocked):
    send(stream, {"t": "list", "achievements": draft["achievements"], "unlocked": unlocked})
    list_accepted(stream)
    send(stream, {"t": "quiet"})


def earned(stream, number):
    event = expect(stream, "event", name=items[number]["event"])
    assert not event.get("earlier"), event
    return event["frame"]


def story(stream, index):
    expect(stream, "hello", game=draft["game"])
    if not index:
        start(stream, [])
        expect(stream, "save_loaded")
        expect(stream, "save_loaded")
        expect(stream, "casual", reason="save_state")
        expect(stream, "save_loaded")
        return
    # SDK replays the three offline events after hello, before the next list.
    frames = [earned(stream, i) for i in (1, 2, 3)]
    start(stream, [1, 2, 3])
    frames.extend(earned(stream, i) for i in (4, 5))
    expect(stream, "save_loaded")
    frames.append(earned(stream, 6))
    assert all(a < b for a, b in zip(frames, frames[1:])), frames
    expect(stream, "save_loaded")


def restart(stream, index):
    expect(stream, "hello", game=draft["game"])
    start(stream, list(range(1, 7)))
    expect(stream, "save_loaded")


if __name__ == "__main__":
    client = str(Path(sys.argv[1]).resolve())
    main(client, handler=story, scenario="story")
    main(client, handler=restart, rounds=1, scenario="story_restart")
    print("PASS: six story events once each, boot, slot load, restore, reconnect, restart")

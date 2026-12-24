"""Exercise draft 39 with synthetic GBA RAM and the real SDK transport."""
import json
from pathlib import Path
import sys

from fake_launcher import main, receive, send

root = Path(__file__).resolve().parents[2]
draft = json.loads((root / "config/achievements.json").read_text())
achievement, = [item for item in draft["achievements"] if item["id"] == 39]
assert draft["source"] == "events" and achievement["id"] == 39
assert achievement["title"] == "A Nest Egg in SimValley"


def verify(stream, index):
    hello = receive(stream)
    assert hello["t"] == "hello" and hello["game"] == draft["game"]
    assert hello["console"] == draft["console"]
    if index:
        # A retained event follows the reconnect hello, before the next list.
        event = receive(stream)
        assert event["t"] == "event" and event["name"] == achievement["event"], event
        assert not event.get("earlier") and event["frame"] > 0
    send(stream, {"t": "list", "achievements": draft["achievements"],
                  "unlocked": [achievement["id"]] if index else []})
    reply = receive(stream)
    assert reply["t"] == "list_ok" and reply["rules"] == 0, reply
    send(stream, {"t": "quiet"})
    load = receive(stream)
    assert load["t"] == "save_loaded", load
    if not index:
        casual = receive(stream)
        assert casual["t"] == "casual" and casual["reason"] == "save_state", casual
        assert receive(stream)["t"] == "save_loaded"
        # Barrier: consume the negative cases before deliberately dropping IPC.
        send(stream, {"t": "peek", "address": 0x03003954, "size": 4, "seq": 39})
        reply = receive(stream)
        assert reply["t"] == "mem" and reply["seq"] == 39, reply


def restart(stream, index):
    assert receive(stream)["t"] == "hello"
    send(stream, {"t": "list", "achievements": draft["achievements"], "unlocked": [39]})
    assert receive(stream)["t"] == "list_ok"
    send(stream, {"t": "quiet"})
    assert receive(stream)["t"] == "save_loaded"


def online(stream, index, cheats=False):
    assert receive(stream)["t"] == "hello"
    if cheats:
        message = receive(stream)
        assert message["t"] == "casual" and message["reason"] == "cheats", message
    send(stream, {"t": "list", "achievements": draft["achievements"], "unlocked": []})
    assert receive(stream)["t"] == "list_ok"
    send(stream, {"t": "quiet"})
    event = receive(stream)
    assert event["t"] == "event" and event["name"] == achievement["event"], event
    assert not event.get("earlier")


if __name__ == "__main__":
    client = str(Path(sys.argv[1]).resolve())
    main(client, handler=online, rounds=1, scenario="online")
    main(client, handler=lambda stream, index: online(stream, index, True), rounds=1, scenario="cheats")
    main(client, handler=verify, scenario="money")
    main(client, handler=restart, rounds=1, scenario="restart")
    print("PASS: ID 39, 49999/50000/50001, load, state restore, cheats, reconnect, restart; one event per earning session")

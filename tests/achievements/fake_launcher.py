"""Phase 1: isolated empty-list handshake, byte reads, and reconnect."""
import ctypes
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import uuid
import weakref

_deferred = weakref.WeakKeyDictionary()


def send(stream, message):
    stream.write(json.dumps(message).encode() + b"\n")
    stream.flush()


def receive(stream):
    if _deferred.get(stream):
        return _deferred[stream].pop(0)
    return read_message(stream)


def list_accepted(stream):
    """Wait for list_ok. After a reconnect the game may legitimately send its next
    messages before it has read the list; keep those, in order, for receive()."""
    early = _deferred.setdefault(stream, [])
    while (message := read_message(stream))["t"] != "list_ok":
        early.append(message)
    assert message["rules"] == 0, message
    return message


def read_message(stream):
    line = stream.readline()
    if not line:
        raise RuntimeError("Connection closed before expected message")
    return json.loads(line)


def exchange(stream):
    hello = receive(stream)
    assert hello == {"t": "hello", "sdk": 1, "console": "gba", "memory": True,
                     "game": "thesims-bustinagain", "version": "0.2.0-phase1-test"}, hello
    send(stream, {"t": "quiet"})
    send(stream, {"t": "list", "achievements": [], "unlocked": []})
    reply = receive(stream)
    assert reply == {"t": "list_ok", "rules": 0, "boards": 0, "presence": False}, reply
    for seq, address, size, expected in (
        (1, 0x02000000, 2, "1234"), (2, 0x03007FFF, 1, "ab"),
        (3, 0x03007FFF, 2, ""), (4, 0x04000000, 1, ""),
        (5, 0xFFFFFFFF, 2, ""),
    ):
        send(stream, {"t": "peek", "address": address, "size": size, "seq": seq})
        reply = receive(stream)
        assert reply == {"t": "mem", "seq": seq, "hex": expected}, reply


def serve_windows(session, ready, handler, rounds):
    import msvcrt
    from ctypes import wintypes

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateNamedPipeW.argtypes = [wintypes.LPCWSTR] + [wintypes.DWORD] * 6 + [wintypes.LPVOID]
    kernel.CreateNamedPipeW.restype = wintypes.HANDLE
    kernel.ConnectNamedPipe.argtypes = [wintypes.HANDLE, wintypes.LPVOID]
    kernel.ConnectNamedPipe.restype = wintypes.BOOL
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    for index in range(rounds):
        if index:
            time.sleep(0.25)  # Keep the endpoint down across client frames.
        handle = kernel.CreateNamedPipeW(session, 3, 0, 1, 4096, 4096, 0, None)
        if handle == ctypes.c_void_p(-1).value:
            raise ctypes.WinError(ctypes.get_last_error())
        ready.set()
        if not kernel.ConnectNamedPipe(handle, None) and ctypes.get_last_error() != 535:
            kernel.CloseHandle(handle)
            raise ctypes.WinError(ctypes.get_last_error())
        fd = msvcrt.open_osfhandle(handle, os.O_RDWR | os.O_BINARY)
        with os.fdopen(fd, "r+b", buffering=0) as stream:
            handler(stream, index)
            assert not _deferred.get(stream), _deferred[stream]
            if index == rounds - 1:
                # The client closes at shutdown; no unlocks or other messages allowed.
                try:
                    extra = stream.readline()
                except OSError as error:
                    if error.winerror not in (109, 232):
                        raise
                    extra = b""
                assert not extra, extra


def serve_unix(session, ready, handler, rounds):
    for index in range(rounds):
        if index:
            os.unlink(session)
            time.sleep(0.25)
        with socket.socket(socket.AF_UNIX) as server:
            server.bind(session)
            server.listen(1)
            ready.set()
            connection, _ = server.accept()
            with connection, connection.makefile("rwb", buffering=0) as stream:
                handler(stream, index)
                assert not _deferred.get(stream), _deferred[stream]
                if index == rounds - 1:
                    assert not stream.readline()


def main(executable, launcher=None, handler=None, rounds=2, scenario=None):
    environment = dict(os.environ)
    for name in ("RL_SESSION", "RL_ACH_TEST", "RL_ACH_TEST_LOG", "SIMS_ACH_CASE", "GBARECOMP_CHEATS"):
        environment.pop(name, None)
    if scenario:
        environment["SIMS_ACH_CASE"] = scenario
    if scenario in ("cheats", "matrix_cheats"):
        # Only the synthetic client consumes this flag. No emulator or writes.
        environment["GBARECOMP_CHEATS"] = "synthetic"
    if handler is None:
        handler = lambda stream, index: exchange(stream)
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run([executable], env=environment, cwd=folder, check=True, timeout=5)
        command = [executable]
        if launcher:
            data = Path(folder) / "data"
            cache = data / "cache"
            cache.mkdir(parents=True)
            player = cache / Path(executable).name
            shutil.copy2(executable, player)
            (data / "prepared-player.txt").write_text(str(player) + "\n", encoding="utf-8", newline="\n")
            command = [launcher, "--play", f"--data={data}"]
            if launcher.endswith(".py"):
                command.insert(0, sys.executable)
        session = (r"\\.\pipe\SimsAchievementsTest-" + uuid.uuid4().hex
                   if os.name == "nt" else str(Path(folder) / "launcher.sock"))
        ready = threading.Event()
        errors = []

        def serve():
            try:
                (serve_windows if os.name == "nt" else serve_unix)(session, ready, handler, rounds)
            except BaseException as error:
                errors.append(error)
                ready.set()

        thread = threading.Thread(target=serve, daemon=True)
        thread.start()
        assert ready.wait(3), "Fake launcher failed to start"
        result = subprocess.run(command, env=dict(environment, RL_SESSION=session),
                                cwd=folder, timeout=18)
        thread.join(3)
        assert not thread.is_alive(), "Fake launcher did not finish"
        if errors:
            raise errors[0]
        result.check_returncode()
        if scenario:
            return
        path = "via --play" if launcher else "direct client"
        print(f"PASS ({path}): standalone, hello, empty list, quiet, memory bounds, reconnect, shutdown; zero unlocks")


if __name__ == "__main__":
    main(str(Path(sys.argv[1]).resolve()), str(Path(sys.argv[2]).resolve()) if len(sys.argv) > 2 else None)

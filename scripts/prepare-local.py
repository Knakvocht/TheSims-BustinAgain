"""Offline, one-time static recompilation from a player's verified local ROM.

No shell commands, network, BIOS, or generated retail code are bundled here.
Only a completed executable matching this recipe is reusable. Saves/settings
live outside the versioned cache. stdout is a small progress IPC protocol.
"""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

ROM_SHA1 = "fb5662172fadebf4577f6f6f163741fc041c11e6"
ARTIFACTS = ("TheSimsBustinAgain.exe", "SDL2.dll", "libstdc++-6.dll", "libgcc_s_seh-1.dll", "libwinpthread-1.dll")
sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I leaves this folder out
from build_player import SHARDS as CODEGEN_SHARDS, available_memory, build_jobs, build_player


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_rom(path):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha1").hexdigest() != ROM_SHA1:
            raise ValueError("ROM not supported: choose the original multilingual USA/Europe rev0 ROM")


def progress(fraction, message):
    message = message.replace("\t", " ").replace("\r", " ").replace("\n", " ")
    print(f"progress\t{fraction}\t{message}", flush=True)


def atomic_json(path, value):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2), encoding="utf-8")
    temporary.replace(path)


def cache_key(recipe):
    return hashlib.sha256(json.dumps(recipe, sort_keys=True).encode()).hexdigest()


def cached_player(folder, key):
    marker = folder / "ready.json"
    if not marker.is_file():
        return None
    try:
        value = json.loads(marker.read_text(encoding="utf-8"))
        build = folder / "build"
        if value["key"] != key or set(value["artifacts"]) != set(ARTIFACTS):
            return None
        for name in ARTIFACTS:
            if not (build / name).is_file() or digest(build / name) != value["artifacts"][name]:
                return None
        return build / ARTIFACTS[0]
    except (ValueError, KeyError, TypeError, OSError):
        return None  # incomplete/corrupt caches are never reported as ready


@contextlib.contextmanager
def build_lock(path):
    import msvcrt
    with path.open("a+b") as stream:
        stream.seek(0, os.SEEK_END)
        if stream.tell() == 0:
            stream.write(b"\0")
            stream.flush()
        stream.seek(0)
        try:
            msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as error:
            raise RuntimeError("Another launcher is preparing this ROM; wait for it to finish") from error
        try:
            yield
        finally:
            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)


def run(command, environment, log, *, building=False, cwd=None):
    log.write("\nCOMMAND " + subprocess.list2cmdline([str(x) for x in command]) + "\n")
    log.flush()
    with subprocess.Popen([str(x) for x in command], stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                          errors="replace", env=environment, cwd=cwd,
                          creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)) as process:
        for line in process.stdout:
            log.write(line)
            log.flush()
            match = re.match(r"\[(\d+)/(\d+)\]", line)
            if building and match:
                done, total = map(int, match.groups())
                progress(.30 + .65 * done/max(total, 1), f"Building native game ({done}/{total})")
        status = process.wait()
    if status:
        raise RuntimeError(f"Local build failed (exit {status}); see {log.name}")


def prepare_title(bundle, rom, folder, environment):
    """Prepare private native title resources from this ROM and local artwork."""
    art = bundle / "assets/img"
    inputs = (art / "title_wordmark.png", art / "title-clean-background.png")
    if not any(path.exists() for path in inputs):
        return
    if not all(path.is_file() for path in inputs):
        raise ValueError("Both local title artwork files are required")
    verify_rom(rom)
    result = folder / "title-resources"
    names = ("title-splash.resource", "title-menu.resource")
    marker = result / "ready.json"
    identity = [digest(path) for path in inputs]
    if marker.is_file():
        try:
            state = json.loads(marker.read_text(encoding="utf-8"))
            if state["inputs"] == identity and all(
                    (result / name).is_file() and digest(result / name) == state["outputs"][name]
                    for name in names):
                return
        except (OSError, KeyError, TypeError, ValueError):
            pass
    progress(-1, "Preparing title screen from your ROM")
    work = folder / "title-work"
    work.mkdir(parents=True, exist_ok=True)
    source = bundle / "payload/project"
    tools = bundle / "tools/bin"
    shutil.copyfile(inputs[0], work / "wordmark.png")
    shutil.copyfile(inputs[1], work / "clean-background.png")
    with (folder / "title-preparation.log").open("w", encoding="utf-8") as log:
        run([tools / "python3.14.exe", "-I", source / "scripts/extract-title-inputs.py", rom, work], environment, log)
        encoder = bundle / "engine/encode-title.exe"
        if not encoder.is_file():
            encoder = work / "encode-title.exe"
            run([tools / "g++.exe", "-std=c++20", "-O2", "--sysroot=" + str(bundle / "tools"),
                 "-I" + str(source / "external/recomp-ui/src/third_party"),
                 source / "scripts/encode-title-resources.cpp", "-o", encoder], environment, log)
        run([encoder], environment, log, cwd=work)
    if any((work / name).stat().st_size != expected for name, expected in zip(names, (12944, 4232))):
        raise ValueError("Prepared title resources have incorrect sizes")
    verify_rom(rom)
    if identity != [digest(path) for path in inputs]:
        raise ValueError("Title artwork changed during preparation")
    result.mkdir(parents=True, exist_ok=True)
    for name in names:
        temporary = result / (name + ".tmp")
        shutil.copyfile(work / name, temporary)
        temporary.replace(result / name)
    atomic_json(marker, {"inputs": identity, "outputs": {name: digest(result / name) for name in names}})


def write_runtime_config(build, rom, data):
    # This file is entirely local. JSON string syntax is a valid TOML basic string.
    encode = lambda path: json.dumps(str(path).replace("\\", "/"), ensure_ascii=False)
    text = (f'[game]\nname = "The Sims Bustin\' Again"\nshort_name = "sims_bustin_out"\n'
            f'[rom]\npath = {encode(rom)}\nsha1 = "{ROM_SHA1}"\n'
            f'[save]\npath = {encode(data / "saves/game.sav")}\n'
            '[runtime]\nwindow_title = "The Sims Bustin\' Again"\n'
            '[video]\nscreen = "raw"\n[audio]\nshadow = false\n')
    (build / "game.toml").write_text(text, encoding="utf-8")


def prepare(bundle, rom, data):
    started = time.monotonic()
    progress(0, "Checking your ROM")
    verify_rom(rom)
    recipe = json.loads((bundle / "recipe.json").read_text(encoding="utf-8"))
    if recipe.get("rom_sha1") != ROM_SHA1 or recipe.get("format") != 1:
        raise ValueError("Unsupported local preparation recipe")
    # A moved bundle gets a distinct CMake tree: cached build paths are absolute.
    identity = {"recipe": recipe, "bundle": str(bundle), "rom_sha1": ROM_SHA1}
    key = cache_key(identity)
    folder = data / "cache" / key[:24]
    folder.mkdir(parents=True, exist_ok=True)
    (data / "saves").mkdir(parents=True, exist_ok=True)
    with build_lock(folder / "build.lock"):
        tools = bundle / "tools/bin"
        environment = dict(os.environ)
        environment["PATH"] = str(tools) + os.pathsep + os.environ.get("SystemRoot", r"C:\Windows") + r"\System32"
        environment.pop("PYTHONHOME", None)
        environment.pop("PYTHONPATH", None)
        prepare_title(bundle, rom, folder, environment)
        exe = cached_player(folder, key)
        if exe:
            write_runtime_config(exe.parent, rom, data)
            progress(1, "Using your prepared native game")
            return exe
        engine = bundle / "engine"
        prebuilt = (engine / "build.json").is_file()
        required = ("g++.exe", "python3.14.exe", "gba_recompile.exe")
        if not prebuilt:
            required += ("cmake.exe", "ninja.exe", "gcc.exe")
        for name in required:
            if not (tools / name).is_file():
                raise FileNotFoundError(f"Local build tools are missing: {name}")
        source = bundle / "payload/project"
        if not prebuilt and not (source / "external/gbarecomp/third_party/tomlpp/toml.hpp").is_file():
            raise FileNotFoundError("Offline build component toml++ is missing from this package")
        build = folder / "build"
        memory = available_memory()
        jobs = build_jobs(os.cpu_count(), memory)
        configure_seconds = 0
        with (folder / "build.log").open("w", encoding="utf-8") as log:
            log.write(f"Compiler tasks: {jobs}; source partitions: {CODEGEN_SHARDS}; available memory: {memory}\n")
            progress(-1, "Recompiling your ROM into native source")
            phase_started = time.monotonic()
            if prebuilt:
                def step(done, total):
                    if total > 1:
                        progress(.05 + .93 * done / total, f"Building native game ({done}/{total})")
                build_player(source, bundle / "tools", engine, tools / "gba_recompile.exe",
                             tools / "python3.14.exe", rom, build, jobs, log, environment, step)
            else:
                command = [tools / "cmake.exe", "-S", source, "-B", build, "-G", "Ninja",
                           "-DCMAKE_BUILD_TYPE=Release", f"-DCMAKE_C_COMPILER={tools / 'gcc.exe'}",
                           "-DCMAKE_DISABLE_FIND_PACKAGE_Git=ON",
                           f"-DCMAKE_SYSROOT={bundle / 'tools'}",
                           "-DCMAKE_OBJECT_PATH_MAX=180",
                           f"-DCMAKE_CXX_COMPILER={tools / 'g++.exe'}", f"-DCMAKE_MAKE_PROGRAM={tools / 'ninja.exe'}",
                           f"-DPython3_EXECUTABLE={tools / 'python3.14.exe'}", f"-DCMAKE_PREFIX_PATH={bundle / 'tools'}",
                           f"-DGBARECOMP_ROM={rom}", "-DGBARECOMP_BIOS=", "-DSIMS_BIOS_FREE=ON",
                           f"-DGBARECOMP_RECOMPILER={tools / 'gba_recompile.exe'}",
                           f"-DGBARECOMP_MINGW_RUNTIME_BIN={tools}",
                           f"-DGBARECOMP_MINGW_PREFIX_UNIX={bundle / 'tools'}",
                           "-DGBARECOMP_BUILD_PROFILE=release", "-DGBARECOMP_EXECUTION_PROFILE=qa-stop",
                           f"-DGBARECOMP_CODEGEN_SHARDS={CODEGEN_SHARDS}",
                           "-DGBARECOMP_COMPILER_CACHE=OFF", "-DSIMS_RUNTIME_RECOMPILATION=OFF",
                           "-DSIMS_RECOMP_CONFIG=" + str(source / "config/sims_rev0_decoders_experimental.toml"),
                           "-DSIMS_RECOMP_OVERLAYS=config/sims_rev0_audio_experimental.toml;config/sims_rev0_collision_experimental.toml"]
                run(command, environment, log)
                configure_seconds = time.monotonic() - phase_started
                progress(.30, "Compiling your native game")
                phase_started = time.monotonic()
                run([tools / "cmake.exe", "--build", build, "--target", "TheSimsBustinAgain", "--parallel", str(jobs)],
                    environment, log, building=True)
            build_seconds = time.monotonic() - phase_started
        # Re-read identity after the long build; never mark changed input ready.
        verify_rom(rom)
        exe = build / "TheSimsBustinAgain.exe"
        if not exe.is_file():
            raise RuntimeError("Build ended without a native executable")
        write_runtime_config(build, rom, data)
        artifacts = {name: digest(build / name) for name in ARTIFACTS}
        atomic_json(folder / "preparation-timing.json", dict(jobs=jobs, shards=CODEGEN_SHARDS,
            configure_seconds=configure_seconds, build_seconds=build_seconds,
            total_seconds=time.monotonic() - started))
        atomic_json(folder / "ready.json", {"key": key, "artifacts": artifacts})
        progress(1, "Native game ready")
        return exe


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--rom", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True)
    args = parser.parse_args()
    try:
        exe = prepare(args.bundle.resolve(), args.rom.resolve(), args.data.resolve())
        print(f"ready\t{exe}", flush=True)
    except Exception as error:
        print("error\t" + str(error).replace("\n", " ").replace("\t", " "), flush=True)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

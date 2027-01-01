"""Build the native player from one ROM and the release's prebuilt engine.

Everything that does not depend on the ROM was compiled when the release was
made (see harvest-engine.py). This compiles only the code generated from the
player's own ROM and links it, with the exact options of the full CMake build.
"""
import argparse
import concurrent.futures
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

SHARDS = 32
CONFIGS = ("sims_rev0_decoders_experimental.toml", "sims_rev0_audio_experimental.toml",
           "sims_rev0_collision_experimental.toml")
WINDOWS = os.name == "nt"
# Stay responsive: the compilers use idle processor time next to other programs.
QUIET = {"creationflags": subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS} if WINDOWS else {}


def available_memory():
    if not WINDOWS:
        try:
            lines = Path("/proc/meminfo").read_text().splitlines()
            return next(int(line.split()[1]) * 1024 for line in lines if line.startswith("MemAvailable:"))
        except (OSError, StopIteration, ValueError):
            return None
    import ctypes
    from ctypes import wintypes
    class MemoryStatus(ctypes.Structure):
        _fields_ = [("length", wintypes.DWORD), ("load", wintypes.DWORD)] + [
            (name, ctypes.c_ulonglong) for name in ("total", "available", "page_total", "page_available",
                                                   "virtual_total", "virtual_available", "extended")]
    status = MemoryStatus()
    status.length = ctypes.sizeof(status)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
        return None
    return status.available


def build_jobs(cpus, available_bytes):
    """Keep one logical CPU and 2 GiB free; budget 1 GiB per compiler task."""
    cpu_budget = max(1, (cpus or 1) - 1)
    memory_budget = 2 if available_bytes is None else max(1, int(available_bytes / 2**30) - 2)
    return min(SHARDS, cpu_budget, memory_budget)


def run(command, log, environment, cwd):
    result = subprocess.run([str(part) for part in command], cwd=cwd, env=environment,
                            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, **QUIET)
    log.write(subprocess.list2cmdline([str(part) for part in command]) + "\n"
              + result.stdout.decode("utf-8", "replace"))
    log.flush()
    if result.returncode:
        raise RuntimeError(f"Local build failed (exit {result.returncode}); see {log.name}")


def generate(project, recompiler, python, rom, output, log, environment):
    command = [python, "-I", project / "external/gbarecomp/tools/generate_game.py", "--rom", rom,
               "--producer", recompiler, "--out", output, "--codegen-shards", SHARDS,
               "--symbols", project / "out/symbols/sims_rev0_symbols.tsv"]
    for name in CONFIGS:
        command += ["--config", project / "config" / name]
    run(command, log, environment, project)


def build_player(project, tools, engine, recompiler, python, rom, build, jobs, log, environment, step):
    """Return the finished executable; `step(done, total)` reports progress."""
    recipe = json.loads((engine / "build.json").read_text(encoding="utf-8"))
    build.mkdir(parents=True, exist_ok=True)
    generated = build / "generated/TheSimsBustinAgain"
    step(0, 1)
    generate(project, recompiler, python, rom, generated, log, environment)
    places = {"project": project, "tools": tools, "build": build, "engine": engine}

    def expand(arguments):
        for argument in arguments:
            for name, folder in places.items():
                argument = argument.replace("{" + name + "}", folder.as_posix())
            yield argument

    objects = build / "objects"
    shutil.rmtree(objects, ignore_errors=True)
    objects.mkdir()
    # Starting with the largest files keeps every task busy until the end.
    sources = sorted(generated.glob("*.cpp"), key=lambda path: path.stat().st_size, reverse=True)
    expected = {f"recompiled_{index:03}.cpp" for index in range(SHARDS)} | {"dispatch_table.cpp", "symbol_map.cpp"}
    if {path.name for path in sources} != expected:
        raise RuntimeError("The ROM did not produce the expected game sources")
    compiler = list(expand(recipe["compile"]))
    done, total = 0, len(sources) + 1
    step(done, total)
    with concurrent.futures.ThreadPoolExecutor(jobs) as pool:
        pending = [pool.submit(run, [*compiler, "-o", objects / (path.stem + ".o"), "-c", path],
                               log, environment, build) for path in sources]
        try:
            for task in concurrent.futures.as_completed(pending):
                task.result()
                done += 1
                step(done, total)
        except BaseException:
            for task in pending:
                task.cancel()
            raise
    link = []
    for argument in expand(recipe["link"]):
        link += [objects / (path.stem + ".o") for path in sorted(sources)] if argument == "{objects}" else [argument]
    executable = build / ("TheSimsBustinAgain" + (".exe" if WINDOWS else ""))
    run([*link, "-o", executable], log, environment, build)
    shutil.copytree(engine / "runtime", build, dirs_exist_ok=True)
    if WINDOWS:
        for name in ("SDL2.dll", "libstdc++-6.dll", "libgcc_s_seh-1.dll", "libwinpthread-1.dll"):
            shutil.copyfile(tools / "bin" / name, build / name)
    shutil.rmtree(objects, ignore_errors=True)
    step(total, total)
    return executable


def main():
    """Linux entry point, called by launch-linux.sh."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--rom", type=Path, required=True)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--jobs", type=int)
    args = parser.parse_args()
    project, build = args.project.resolve(), args.build.resolve()
    jobs = args.jobs or build_jobs(os.cpu_count(), available_memory())
    os.nice(5)
    build.mkdir(parents=True, exist_ok=True)
    with (build / "build.log").open("w", encoding="utf-8") as log:
        log.write(f"Compiler tasks: {jobs}\n")
        build_player(project, project / "toolchain", project / "engine",
                     project / "external/gbarecomp/build-linux/gba_recompile", sys.executable, args.rom.resolve(),
                     build, jobs, log, dict(os.environ),
                     lambda done, total: print(f"[{done}/{total}] Building native game", flush=True))


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError) as error:
        sys.exit(str(error))

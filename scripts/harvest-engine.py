"""Collect the ROM-independent part of a finished CMake player build.

Run this once per platform on the build that a release bundle without `engine`
produced. The result holds compiled engine, launcher and achievement code,
never code generated from a ROM, plus the compiler options and the list of
toolchain files that the remaining local build needs.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess

WINDOWS = os.name == "nt"
GENERATED = "generated/TheSimsBustinAgain/"


def split(command):
    if not WINDOWS:
        return shlex.split(command)
    import ctypes
    from ctypes import wintypes
    parse = ctypes.windll.shell32.CommandLineToArgvW
    parse.restype = ctypes.POINTER(wintypes.LPWSTR)
    parse.argtypes = [wintypes.LPCWSTR, ctypes.POINTER(ctypes.c_int)]
    count = ctypes.c_int()
    values = parse(command, ctypes.byref(count))
    return [values[index] for index in range(count.value)]


def source_digest_of(names, read):
    """Identity of the sources that decide what the engine contains."""
    result = hashlib.sha256()
    for name in sorted(names):
        if re.match(r"CMakeLists\.txt$|(src|config|external|out/symbols)/", name) \
                and not re.search(r"/(__pycache__|build-linux)/", name):
            result.update(name.encode() + b"\0" + hashlib.sha256(read(name)).digest())
    return result.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True, help="Finished CMake player build")
    parser.add_argument("--project", type=Path, required=True, help="Project sources inside the bundle")
    parser.add_argument("--tools", type=Path, required=True, help="Toolchain inside the bundle")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    build, project, tools, output = (path.resolve() for path in (args.build, args.project, args.tools, args.output))
    binaries = tools / ("bin" if WINDOWS else "usr/bin")
    suffix = ".exe" if WINDOWS else ""
    environment = dict(os.environ)
    if WINDOWS:
        environment["PATH"] = str(binaries) + os.pathsep + os.environ.get("SystemRoot", r"C:\Windows") + r"\System32"
    places = sorted(((str(path).replace("\\", "/"), "{" + name + "}") for name, path in
                     (("build", build), ("project", project), ("tools", tools))), key=lambda item: -len(item[0]))

    def portable(argument):
        if any(folder in argument.replace("\\", "/") for folder, _ in places):
            argument = argument.replace("\\", "/")
            for folder, name in places:
                argument = argument.replace(folder, name)
        return argument

    def ninja(*arguments):
        return subprocess.run([str(binaries / ("ninja" + suffix)), *arguments], cwd=build, env=environment,
                              check=True, capture_output=True, text=True, encoding="utf-8", errors="replace").stdout

    commands = ninja("-t", "commands", "TheSimsBustinAgain" + suffix).splitlines()
    output.mkdir(parents=True)
    compiles, sources, generated_objects = [], [], set()
    for command in commands:
        arguments = split(command) if " -c " in command else []
        if "-c" not in arguments or GENERATED not in arguments[-1].replace("\\", "/"):
            continue
        sources.append(Path(arguments[-1]).name)
        kept, skip = [], False
        for argument in arguments[:-2]:
            if skip:
                skip = False
            elif argument in ("-MT", "-MF", "-o"):
                generated_objects.update([arguments[arguments.index("-o") + 1]])
                skip = True
            elif argument != "-MD":
                kept.append(portable(argument))
        compiles.append(kept)
    if not compiles or any(compile != compiles[0] for compile in compiles):
        raise ValueError("Generated sources do not share one set of compiler options")

    command = next(line for line in reversed(commands) if "-o TheSimsBustinAgain" + suffix in line)
    linker = split(command.split(" && ")[1])
    position = linker.index("-o")
    del linker[position:position + 2]
    linker = [argument for argument in linker if not argument.startswith("-Wl,--out-implib")]
    traced = subprocess.run([*linker, "-Wl,--trace", "-o", str(output / "trace")], cwd=build, env=environment,
                            check=True, capture_output=True, text=True).stdout
    for path in output.glob("trace*"):
        path.unlink()
    link = []
    for argument in linker:
        path = build / argument
        if argument in generated_objects:
            if "{objects}" not in link:
                link.append("{objects}")
        elif not argument.startswith("-") and not Path(argument).is_absolute() and path.is_file():
            name = path.name if path.suffix == ".a" else path.name.split(".")[0] + ".o"
            target = output / "lib" / name
            if target.is_file() and target.read_bytes() != path.read_bytes():
                raise ValueError(f"Two different engine files are named {name}")
            target.parent.mkdir(exist_ok=True)
            shutil.copyfile(path, target)
            link.append("{engine}/lib/" + name)
        else:
            link.append(portable(argument))

    # Headers of the generated code and every library the linker opened.
    needed = set()

    def need(path):
        path = Path(os.path.normpath(path))
        if path.is_relative_to(tools) and path.is_file():
            needed.add(path.relative_to(tools).as_posix())

    inside = False
    for line in ninja("-t", "deps").splitlines():
        if line and not line[0].isspace():
            inside = GENERATED in line.split(": #deps")[0].replace("\\", "/")
        elif inside and line.strip():
            need(build / line.strip())
    for line in traced.splitlines():
        line = line.strip()
        archive = re.fullmatch(r"\((.+)\)\S+|(.+?)\(\S+\)", line)
        need(build / ((archive[1] or archive[2]) if archive else line))

    encoder = output / ("encode-title" + suffix)
    title = [str(binaries / ("g++" + suffix)), "--sysroot=" + str(tools)]
    if not WINDOWS:
        title.append("-B" + str(binaries) + "/")
    subprocess.run([*title, "-std=c++20", "-O2", "-s",
                    "-ffile-prefix-map=" + project.as_posix() + "=.",
                    "-I" + (project / "external/recomp-ui/src/third_party").as_posix(),
                    (project / "scripts/encode-title-resources.cpp").as_posix(), "-o", str(encoder)], env=environment, check=True)
    shutil.copytree(build / "assets", output / "runtime/assets")
    local = [str(path).encode() for path in (project, build, Path.home())]
    local += [path.replace(b"\\", b"/") for path in local]
    for path in output.rglob("*"):
        if path.is_file() and any(name in path.read_bytes() for name in local if len(name) > 6):
            raise ValueError(f"Local path in engine file: {path.name}")
    (output / "build.json").write_text(json.dumps({
        "source_sha256": source_digest_of(
            [path.relative_to(project).as_posix() for folder in ("src", "config", "external", "out/symbols")
             for path in (project / folder).rglob("*") if path.is_file()] + ["CMakeLists.txt"],
            lambda name: (project / name).read_bytes()),
        "sources": sorted(sources), "compile": compiles[0],
        "link": link, "toolchain": sorted(needed)}, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"Engine: {sum(path.stat().st_size for path in output.rglob('*') if path.is_file())} bytes, "
          f"{len(needed)} toolchain files for {len(sources)} generated sources")


if __name__ == "__main__":
    main()

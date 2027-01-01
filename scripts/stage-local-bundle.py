"""Assemble an ignored, offline development bundle without retail game code.

Copies reviewed source inputs and an existing compiler toolchain. This creates
a local test candidate, not an approved public release or a license clearance.
Never copy a native game executable, original ROM/BIOS, saves or generated code.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

from toolchain_contents import WINDOWS_PROGRAMS, windows_needed

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN = {".gba", ".agb", ".bin", ".sav", ".exe", ".dll", ".replay", ".state", ".resource", ".zip", ".png", ".tga", ".jpg"}
# MIT-licensed recomp-ui interface assets referenced by its build rules.
# This exact allowlist never includes game or owner-provided artwork.
RECOMP_UI_BUILD_ASSETS = {
    "assets/common/img/brand_mark.tga", "assets/common/img/flags.png",
    "assets/common/img/verdict_ok.tga", "assets/common/img/verdict_warn.tga",
    "assets/common/img/verdict_bad.tga", "assets/common/img/verdict_none.tga",
    "assets/consoles/gba/img/pad_gba.tga",
}
TOMLPP_SHA256 = {
    "toml.hpp": "6b5172ad4dd6519aec67b919181fa7a38a2234131e5b2afa232dfe444819783e",
    "LICENSE": "529bc3900a9571e49db285b0df432397e70b881cc3bf48de6667ae74ff4b06d8",
}


def stage_tomlpp(destination, checkout):
    """Include the pinned header and MIT notice for an offline CMake configure."""
    for name, expected in TOMLPP_SHA256.items():
        path = checkout / name
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Pinned toml++ v3.4.0 input missing or unexpected: {name}")
    for name in TOMLPP_SHA256:
        copy(checkout / name, destination / "external/gbarecomp/third_party/tomlpp" / name)


def copy(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not destination.exists() or source.stat().st_size != destination.stat().st_size or \
       source.stat().st_mtime_ns != destination.stat().st_mtime_ns:
        shutil.copy2(source, destination)


def tool_tree(source, tools, folder):
    for path in (source / folder).rglob("*"):
        name = path.relative_to(source).as_posix()
        if path.is_file() and windows_needed(name):
            copy(path, tools / name)


def tree(source, destination, excluded=()):
    for path in source.rglob("*"):
        relative = path.relative_to(source)
        if path.is_file() and not any(part in excluded for part in relative.parts):
            copy(path, destination / relative)


def tracked(repo):
    result = subprocess.run(["git", "-C", str(repo), "ls-files", "--recurse-submodules", "-z"],
                            capture_output=True, check=True)
    return [Path(name) for name in result.stdout.decode("utf-8").split("\0") if name]


def source_files(destination):
    # Source/data boundaries are explicit. Working-tree modifications implement
    # our committed engine patches; untracked generated/build output is excluded.
    root_files = [Path(name) for name in ("CMakeLists.txt", "game.toml")]
    for folder in ("bootstrap", "src", "scripts", "config", "licenses", "assets/launcher", "patches"):
        root_files += [path.relative_to(ROOT) for path in (ROOT / folder).rglob("*") if path.is_file()]
    for relative in root_files:
        if "__pycache__" in relative.parts or relative.suffix == ".pyc":
            continue
        if relative.suffix.lower() in FORBIDDEN:
            raise ValueError(f"Forbidden source input: {relative}")
        copy(ROOT / relative, destination / relative)
    for name in ("gbarecomp", "recomp-ui", "RecompAchievements"):
        repo = ROOT / "external" / name
        for relative in tracked(repo):
            source = repo / relative
            allowed_ui_asset = name == "recomp-ui" and relative.as_posix() in RECOMP_UI_BUILD_ASSETS
            if not source.is_file() or (source.suffix.lower() in FORBIDDEN and not allowed_ui_asset):
                continue
            copy(source, destination / "external" / name / relative)
    # Symbol names/addresses only; never original instruction or asset bytes.
    symbols = ROOT / "out/symbols/sims_rev0_symbols.tsv"
    copy(symbols, destination / "out/symbols/sims_rev0_symbols.tsv")
    stage_tomlpp(destination, ROOT / "external/gbarecomp/build-mingw/_deps/tomlplusplus-src")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--toolchain", type=Path, default=Path(r"C:\msys64\mingw64"))
    parser.add_argument("--launcher", type=Path, default=ROOT / "build-bootstrap/TheSimsBustinAgainLauncher.exe")
    parser.add_argument("--private-artwork", action="store_true", help="Include local owner art; never publish this candidate")
    args = parser.parse_args()
    output = args.output.resolve()
    if not output.is_relative_to(ROOT / "out"):
        raise ValueError("Development bundles must stay below ignored out/")
    private_names = ("boxart.tga", "brand_game.tga", "title_wordmark.png", "title-clean-background.png",
                     "title-splash.resource", "title-menu.resource")
    if not args.private_artwork and any((output / "assets/img" / name).exists() for name in private_names):
        raise ValueError("Output contains private artwork; explicitly use --private-artwork or a fresh output folder")
    tools = output / "tools"
    source = output / "payload/project"
    source_files(source)
    print("Staged reviewed sources without generated game code", flush=True)
    for path in (args.toolchain / "bin").iterdir():
        if path.suffix == ".dll" or path.suffix == ".exe" and path.stem in WINDOWS_PROGRAMS:
            if windows_needed("bin/" + path.name):
                copy(path, tools / "bin" / path.name)
    for folder in ("include", "lib/gcc", "lib/cmake", "share/cmake", "share/licenses"):
        tool_tree(args.toolchain, tools, folder)
    for path in (args.toolchain / "lib").iterdir():
        if path.is_file() and windows_needed("lib/" + path.name):
            copy(path, tools / "lib" / path.name)
    tree(args.toolchain / "lib/python3.14", tools / "lib/python3.14",
         excluded=("site-packages", "__pycache__", "test", "tests", "idlelib", "tkinter", "turtledemo", "ensurepip"))
    copy(ROOT / "external/gbarecomp/build-mingw/gba_recompile.exe", tools / "bin/gba_recompile.exe")
    copy(args.launcher, output / "TheSimsBustinAgainLauncher.exe")
    copy(ROOT / "recomplauncher.json", output / "recomplauncher.json")
    tree(ROOT / "build-bootstrap/assets", output / "assets", excluded=() if args.private_artwork else private_names)
    if args.private_artwork:
        # Stage only the owner's design inputs. Game-derived backgrounds and
        # output resources are made locally from each player's verified ROM.
        wordmark = ROOT / "assets/branding/title-wordmark.png"
        background = ROOT / "out/title-screen-study/native-route/title-clean-background-concept.png"
        if wordmark.exists() != background.exists():
            raise ValueError("Both private title design inputs must be present")
        if wordmark.is_file() and background.is_file():
            copy(wordmark, output / "assets/img/title_wordmark.png")
            copy(background, output / "assets/img/title-clean-background.png")
    for name in ("SDL2.dll", "libstdc++-6.dll", "libgcc_s_seh-1.dll", "libwinpthread-1.dll"):
        copy(args.toolchain / "bin" / name, output / name)
    fingerprint = hashlib.sha256()
    for path in sorted(source.rglob("*")):
        if path.is_file():
            fingerprint.update(path.relative_to(source).as_posix().encode())
            fingerprint.update(hashlib.sha256(path.read_bytes()).digest())
    fingerprint.update(hashlib.sha256((tools / "bin/gba_recompile.exe").read_bytes()).digest())
    compiler = subprocess.run([str(tools / "bin/g++.exe"), "--version"], capture_output=True, check=True)
    recipe = {"format": 1, "rom_sha1": "fb5662172fadebf4577f6f6f163741fc041c11e6",
              "source_sha256": fingerprint.hexdigest(), "compiler": compiler.stdout.decode().splitlines()[0]}
    (output / "recipe.json").write_text(json.dumps(recipe, indent=2), encoding="utf-8")
    (output / "LOCAL-CANDIDATE.txt").write_text(
        "Offline development candidate. No ROM/BIOS/game executable was packaged.\n"
        "Local generated game code is written only under userdata/cache after ROM selection.\n"
        "Do not redistribute userdata or this candidate without completing toolchain/source license review.\n",
        encoding="utf-8")
    print(f"Staged offline local candidate: {output}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

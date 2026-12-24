"""Refresh the published v0.2.0-alpha.2 bundles with this checkout's sources.

The base bundles supply unchanged toolchains, prebuilt tools, launchers, engine
sources, licenses and approved artwork. The project's own tracked sources and
the pinned RecompAchievements SDK come from a clean checkout. No player data is
taken from the working tree.
"""
import argparse
import copy
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import time
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
WINDOWS_SHA = "b8542f7176ead9bdf3177d4ecc30ef646f1af09c0078969eea071dc657b8e2ba"
LINUX_SHA = "857904b9586917e5af2d056c8e5e7cf6a814cecfa329993aaece445964529f32"
LINUX_SOURCES_SHA = "c3115ff97aa731af7b929f2dff24a75029eb7d261e762375e03c15eb997da36d"
SDK = "external/RecompAchievements"
SDK_COMMIT = "493eca89f4951a6055008bcdba83e00ed39aeae5"
PROJECT_PATHS = ("CMakeLists.txt", "game.toml", "bootstrap", "src", "scripts", "config", "licenses", "patches")
LINUX_PATHS = (*PROJECT_PATHS, "README.md", "docs", "tests")
FORBIDDEN = {".gba", ".agb", ".sav", ".srm", ".resource", ".replay", ".state", ".exe",
             ".dll", ".a", ".o", ".so", ".rom", ".bin", ".bios", ".zip"}
EMPTY_VERSION = b'set(SIMS_ACHIEVEMENTS_VERSION "" CACHE'
SCREENSHOTS = {".png", ".jpg", ".tga"}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def source_bytes(name):
    data = (ROOT / name).read_bytes()
    if Path(name).suffix in (".sh", ".py", ".cpp", ".txt", ".json", ".md"):
        data = data.replace(b"\r\n", b"\n")
    return data


def git(repo, *arguments):
    return subprocess.run(["git", "-C", str(repo), *arguments], capture_output=True, check=True).stdout.decode()


def sources(paths, version):
    """Committed project and SDK sources, by path in the bundle's project root."""
    if git(ROOT, "status", "--porcelain") or git(ROOT / SDK, "status", "--porcelain"):
        raise ValueError("Commit or remove local changes before assembling a release")
    if git(ROOT / SDK, "rev-parse", "HEAD").strip() != SDK_COMMIT:
        raise ValueError("RecompAchievements is not at its pinned commit")
    result = {}
    names = git(ROOT, "ls-files", "-z", "--", *paths).split("\0")
    names += [f"{SDK}/{name}" for name in git(ROOT / SDK, "ls-files", "-z").split("\0") if name]
    for name in filter(None, names):
        suffix = Path(name).suffix.lower()
        if suffix in FORBIDDEN:
            raise ValueError(f"Forbidden source input: {name}")
        data = (ROOT / name).read_bytes()
        result[name] = data if suffix in SCREENSHOTS else data.replace(b"\r\n", b"\n")
    if result["CMakeLists.txt"].count(EMPTY_VERSION) != 1:
        raise ValueError("Cannot set the release version in CMakeLists.txt")
    result["CMakeLists.txt"] = result["CMakeLists.txt"].replace(
        EMPTY_VERSION, EMPTY_VERSION.replace(b'""', f'"{version.removeprefix("v")}"'.encode()))
    return result


def windows(base, output, version):
    prefix = "TheSimsBustinAgain/"
    project = prefix + "payload/project/"
    replacements = {project + name: data for name, data in sources(PROJECT_PATHS, version).items()}
    replacements[prefix + "recomplauncher.json"] = source_bytes("recomplauncher.json")
    with zipfile.ZipFile(base) as original:
        names = original.namelist()
        if len(set(names)) != len(names):
            raise ValueError("Duplicate paths in Windows base")
        # The Windows notices have their own toolchain text; add the SDK entry.
        heading, notice = source_bytes("docs/THIRD_PARTY_NOTICES.md").split(b"\n\n")[:2]
        notices = original.read(prefix + "THIRD_PARTY_NOTICES.md").replace(b"\r\n", b"\n")
        if b"RecompAchievements" not in notice or not notices.startswith(heading + b"\n\n"):
            raise ValueError("Review the third-party notices")
        replacements[prefix + "THIRD_PARTY_NOTICES.md"] = heading + b"\n\n" + notice + notices[len(heading):]
        # Match the fingerprint algorithm used by stage-local-bundle.py.
        source_names = {n[len(project):]: n for n in names if n.startswith(project) and not n.endswith("/")}
        source_names.update({n[len(project):]: n for n in replacements if n.startswith(project)})
        fingerprint = hashlib.sha256()
        for relative in sorted(source_names, key=lambda n: n.casefold()):
            name = source_names[relative]
            content = replacements[name] if name in replacements else original.read(name)
            fingerprint.update(relative.encode())
            fingerprint.update(hashlib.sha256(content).digest())
        fingerprint.update(hashlib.sha256(original.read(prefix + "tools/bin/gba_recompile.exe")).digest())
        recipe = json.loads(original.read(prefix + "recipe.json"))
        recipe["source_sha256"] = fingerprint.hexdigest()
        replacements[prefix + "recipe.json"] = (json.dumps(recipe, indent=2) + "\n").encode()
        with zipfile.ZipFile(output, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as result:
            for entry in original.infolist():
                if entry.filename in replacements:
                    result.writestr(entry, replacements.pop(entry.filename))
                else:
                    with original.open(entry) as src, result.open(entry, "w") as dst:
                        shutil.copyfileobj(src, dst, 1024 * 1024)
            for name, content in replacements.items():
                result.writestr(name, content)


def linux(base, output, version):
    prefix = "TheSimsBustinAgain-Linux/"
    replacements = {prefix + name: data for name, data in sources(LINUX_PATHS, version).items()}
    replacements[prefix + "recomplauncher.json"] = source_bytes("recomplauncher.json")
    replacements[prefix + "TheSimsBustinAgainLauncher"] = source_bytes("scripts/start-linux-bundle.sh")
    # launch-linux.sh keeps one prepared player per bundle identity.
    identity = hashlib.sha256(LINUX_SHA.encode())
    for name in sorted(replacements):
        identity.update(name.encode() + b"\0" + hashlib.sha256(replacements[name]).digest())
    replacements[prefix + "bundle-id"] = f"{version} {identity.hexdigest()}\n".encode()
    now = int(time.time())
    with tarfile.open(base, "r|gz") as original, tarfile.open(output, "w|gz", compresslevel=3) as result:
        for entry in original:
            if entry.name in replacements:
                content = replacements.pop(entry.name)
                updated = copy.copy(entry)
                updated.size = len(content)
                if content != original.extractfile(entry).read():
                    updated.mtime = now
                result.addfile(updated, io.BytesIO(content))
            else:
                result.addfile(entry, original.extractfile(entry) if entry.isfile() else None)
        for name, content in replacements.items():
            entry = tarfile.TarInfo(name)
            entry.size = len(content)
            entry.mode = 0o644
            entry.mtime = now
            result.addfile(entry, io.BytesIO(content))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--windows-base", required=True, type=Path)
    parser.add_argument("--linux-base", required=True, type=Path)
    parser.add_argument("--windows-sources", required=True, type=Path)
    parser.add_argument("--linux-sources", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"v\d+\.\d+\.\d+-alpha\.\d+", args.version):
        parser.error("Expected an alpha version")
    for path, expected in ((args.windows_base, WINDOWS_SHA), (args.linux_base, LINUX_SHA),
                           (args.linux_sources, LINUX_SOURCES_SHA)):
        if digest(path) != expected:
            raise ValueError(f"Unexpected base checksum: {path.name}")
    with zipfile.ZipFile(args.windows_base) as bundle, zipfile.ZipFile(args.windows_sources) as sources:
        if json.loads(bundle.read("TheSimsBustinAgain/TOOLCHAIN-SOURCES.json")) != json.loads(
                sources.read("TOOLCHAIN-SOURCES.json")):
            raise ValueError("Windows toolchain sources do not match the bundle")
        if sources.testzip() is not None:
            raise ValueError("Corrupt Windows source archive")
    args.output.mkdir(parents=True, exist_ok=True)
    names = [f"TheSimsBustinAgain-{args.version}-{suffix}" for suffix in (
        "Windows-x64.zip", "Linux-x86_64.tar.gz", "Windows-Toolchain-Sources.zip", "Linux-Toolchain-Sources.tar")]
    checksum_name = f"SHA256SUMS-{args.version}.txt"
    if any((args.output / name).exists() for name in [*names, checksum_name]):
        raise ValueError("Refusing to overwrite release artifacts")
    with tempfile.TemporaryDirectory(dir=args.output) as temporary:
        folder = Path(temporary)
        windows(args.windows_base, folder / names[0], args.version)
        linux(args.linux_base, folder / names[1], args.version)
        shutil.copyfile(args.windows_sources, folder / names[2])
        shutil.copyfile(args.linux_sources, folder / names[3])
        (folder / checksum_name).write_text(
            "".join(f"{digest(folder / name)}  {name}\n" for name in names), encoding="utf-8", newline="\n")
        for name in [*names, checksum_name]:
            (folder / name).replace(args.output / name)
    print(f"Release artifacts written to {args.output}")


if __name__ == "__main__":
    main()

"""Refresh the verified alpha.1 portable bundles with the current launcher integration.

Run after building build-bootstrap. The base bundles supply unchanged toolchains,
licenses and approved artwork. No player data is taken from the working tree.
"""
import argparse
import copy
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import tarfile
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
WINDOWS_SHA = "c2b554e5ca965a4ed2a49ec569244c568da2b89df04334aa1a6bf0da286ac113"
LINUX_SHA = "50071c802becaeec79c164184605286b033209332c08892ca91574c1ad043821"
LINUX_SOURCES_SHA = "c3115ff97aa731af7b929f2dff24a75029eb7d261e762375e03c15eb997da36d"
SOURCE_FILES = (
    "bootstrap/CMakeLists.txt", "src/local_launcher.cpp",
    "scripts/create-release-archives.py", "scripts/stage-local-bundle.py",
    "scripts/package-linux.py", "scripts/launch-linux.sh", "scripts/start-linux-bundle.sh",
    "scripts/recompl-linux.py", "scripts/test-recompl-linux.py",
    "scripts/audit-publication.py", "scripts/test-publication-audit.py",
    "scripts/assemble-release-from-bases.py",
)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def source_bytes(name):
    data = (ROOT / name).read_bytes()
    if Path(name).suffix in (".sh", ".py", ".cpp", ".txt", ".json", ".md"):
        data = data.replace(b"\r\n", b"\n")
    return data


def windows(base, output):
    prefix = "TheSimsBustinAgain/"
    project = prefix + "payload/project/"
    replacements = {project + name: source_bytes(name) for name in SOURCE_FILES}
    replacements[prefix + "recomplauncher.json"] = source_bytes("recomplauncher.json")
    replacements[prefix + "TheSimsBustinAgainLauncher.exe"] = (
        ROOT / "build-bootstrap/TheSimsBustinAgainLauncher.exe").read_bytes()
    with zipfile.ZipFile(base) as original:
        names = original.namelist()
        if len(set(names)) != len(names):
            raise ValueError("Duplicate paths in Windows base")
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


def linux(base, output):
    prefix = "TheSimsBustinAgain-Linux/"
    replacements = {prefix + name: source_bytes(name) for name in SOURCE_FILES}
    for name in ("README.md", "recomplauncher.json", "docs/screenshots/launcher-current.jpg",
                 "docs/screenshots/farm-gameplay.jpg", "docs/screenshots/barn-gameplay.jpg"):
        replacements[prefix + name] = source_bytes(name)
    replacements[prefix + "TheSimsBustinAgainLauncher"] = source_bytes("scripts/start-linux-bundle.sh")
    with tarfile.open(base, "r|gz") as original, tarfile.open(output, "w|gz", compresslevel=3) as result:
        for entry in original:
            if entry.name in replacements:
                content = replacements.pop(entry.name)
                updated = copy.copy(entry)
                updated.size = len(content)
                result.addfile(updated, io.BytesIO(content))
            else:
                result.addfile(entry, original.extractfile(entry) if entry.isfile() else None)
        for name, content in replacements.items():
            entry = tarfile.TarInfo(name)
            entry.size = len(content)
            entry.mode = 0o644
            result.addfile(entry, io.BytesIO(content))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--windows-base", required=True, type=Path)
    parser.add_argument("--linux-base", required=True, type=Path)
    parser.add_argument("--windows-sources", required=True, type=Path)
    parser.add_argument("--linux-sources", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--version", default="v0.2.0-alpha.2")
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
        windows(args.windows_base, folder / names[0])
        linux(args.linux_base, folder / names[1])
        shutil.copyfile(args.windows_sources, folder / names[2])
        shutil.copyfile(args.linux_sources, folder / names[3])
        (folder / checksum_name).write_text(
            "".join(f"{digest(folder / name)}  {name}\n" for name in names), encoding="utf-8")
        for name in [*names, checksum_name]:
            (folder / name).replace(args.output / name)
    print(f"Release artifacts written to {args.output}")


if __name__ == "__main__":
    main()

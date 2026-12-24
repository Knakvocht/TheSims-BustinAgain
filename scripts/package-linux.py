"""Build the Linux x86_64 release archive from a prepared source checkout."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile

PROJECT = Path(__file__).resolve().parents[1]
PACKAGE = "TheSimsBustinAgain-Linux"
ARCHIVE_CONTENT_EXCLUSIONS = {
    ".gba", ".agb", ".sav", ".srm", ".resource", ".replay", ".state", ".exe",
    ".dll", ".a", ".o", ".so", ".rom", ".bin", ".bios",
}


def stage_file(source, destination):
    if not source.is_file() or source.is_symlink():
        raise ValueError(f"Expected a regular release input: {source}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def stage_tracked(checkout, destination, *paths):
    entries = subprocess.check_output(
        ["git", "-C", checkout, "ls-files", "-z", "--recurse-submodules", "--", *paths]
    )
    for entry in entries.decode().split("\0"):
        if not entry:
            continue
        relative = Path(entry)
        if relative.suffix.lower() not in ARCHIVE_CONTENT_EXCLUSIONS:
            source = (checkout / relative).resolve(strict=True)
            if not source.is_relative_to(checkout):
                raise ValueError(f"Tracked path escapes the checkout: {relative}")
            target = destination / relative
            if (checkout / relative).is_symlink():
                target.parent.mkdir(parents=True, exist_ok=True)
                target.symlink_to(os.path.relpath(destination / source.relative_to(checkout), target.parent))
            else:
                stage_file(source, target)


def stage_bundle(bundle):
    stage_file(PROJECT / "recomplauncher.json", bundle / "recomplauncher.json")
    stage_tracked(PROJECT, bundle, "CMakeLists.txt", "README.md", "game.toml",
                  "bootstrap", "src", "scripts", "config", "licenses", "docs", "assets", "patches", "tests")
    for name in ("gbarecomp", "recomp-ui", "RecompAchievements"):
        relative = Path("external") / name
        stage_tracked(PROJECT / relative, bundle / relative)

    for name in ("title-wordmark.png", "title-clean-background.png"):
        relative = Path("assets/branding") / name
        stage_file(PROJECT / relative, bundle / relative)
    symbols = Path("out/symbols/sims_rev0_symbols.tsv")
    stage_file(PROJECT / symbols, bundle / symbols)
    recompiler = Path("external/gbarecomp/build-linux/gba_recompile")
    stage_file(PROJECT / recompiler, bundle / recompiler)
    tomlpp = recompiler.parent / "_deps/tomlplusplus-src"
    for name in ("toml.hpp", "LICENSE"):
        stage_file(PROJECT / tomlpp / name, bundle / "external/gbarecomp/third_party/tomlpp" / name)

    bootstrap = PROJECT / "build-bootstrap-linux"
    for path in sorted((bootstrap / "assets").rglob("*")):
        if path.is_file():
            stage_file(path, bundle / "assets" / path.relative_to(bootstrap / "assets"))
    for name in ("fonts/LatoLatin-Regular.ttf", "img/github.tga", "img/flags.png", "img/boxart.tga"):
        if not (bundle / "assets" / name).is_file():
            raise ValueError(f"Missing launcher asset in the bootstrap build: {name}")
    stage_file(bootstrap / "TheSimsBustinAgainLauncher", bundle / "TheSimsBustinAgainLauncher.bin")
    launcher = bundle / "TheSimsBustinAgainLauncher"
    stage_file(PROJECT / "scripts/start-linux-bundle.sh", launcher)
    launcher.chmod(0o755)
    identity = hashlib.sha256()
    for path in sorted(path for path in bundle.rglob("*") if path.is_file()):
        identity.update(path.relative_to(bundle).as_posix().encode() + b"\0")
        identity.update(hashlib.sha256(path.read_bytes()).digest())
    (bundle / "bundle-id").write_text(identity.hexdigest() + "\n")
    subprocess.run([sys.executable, PROJECT / "scripts/stage-linux-toolchain.py", bundle / "toolchain"], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Output .tar.gz path")
    args = parser.parse_args()
    output = args.archive.resolve()
    checksum = output.with_name(output.name + ".sha256")
    if not output.name.endswith(".tar.gz") or output.exists() or checksum.exists():
        parser.error("Provide a new .tar.gz output path")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="sims-linux-", dir=output.parent) as temp:
        temp = Path(temp)
        bundle = temp / PACKAGE
        stage_bundle(bundle)
        candidate = temp / output.name
        with tarfile.open(candidate, "w:gz", compresslevel=3) as archive:
            archive.add(bundle, arcname=PACKAGE)
        with candidate.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        candidate.rename(output)
        checksum.write_text(f"{digest}  {output.name}\n")
    print(output)


if __name__ == "__main__":
    main()

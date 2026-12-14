"""Stage the installed Ubuntu 24.04 x86-64 build tools in a local test bundle."""
import argparse
from pathlib import Path
import re
import shutil
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("destination", type=Path)
args = parser.parse_args()
root = args.destination.resolve()
root.mkdir(parents=True, exist_ok=True)
if any(root.iterdir()):
    parser.error("Use an empty toolchain destination")

triplet = "x86_64-linux-gnu"
library = Path("/usr/lib") / triplet
gcc_version = subprocess.check_output(["gcc", "-dumpversion"], text=True).strip()

def copy_file(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)

inputs = set()
for name in ("cmake", "ninja", "python3.12", "gcc", "g++", "ar", "ranlib", "as", "ld", "nm", "objcopy", "strip"):
    executable = Path("/usr/bin") / name
    inputs.add(executable.resolve())
    copy_file(executable, root / "usr/bin" / name)
(root / "usr/bin/python3").symlink_to("python3.12")
for directory in ("/usr/share/cmake-3.28", "/usr/lib/python3.12", f"/usr/lib/gcc/{triplet}/{gcc_version}",
                  f"/usr/libexec/gcc/{triplet}/{gcc_version}"):
    shutil.copytree(directory, root / directory.lstrip("/"), ignore=shutil.ignore_patterns("__pycache__"))

packages = ("libc6-dev", "linux-libc-dev", "libstdc++-13-dev", "libsdl2-dev",
            "libgl-dev", "libglx-dev", "libegl-dev", "libx11-dev", "libxext-dev", "x11proto-dev", "zlib1g-dev")
for package in packages:
    for entry in subprocess.check_output(["dpkg-query", "-L", package], text=True).splitlines():
        path = Path(entry)
        if path.is_file() and entry.startswith(("/usr/include/", f"/usr/lib/{triplet}/")):
            copy_file(path, root / entry.lstrip("/"))
    notice = Path("/usr/share/doc") / package / "copyright"
    if notice.is_file():
        copy_file(notice, root / "notices" / package)

# GNU linker scripts use absolute sysroot paths.
(root / "lib").symlink_to("usr/lib")
(root / "lib64").mkdir()
copy_file(Path("/lib64/ld-linux-x86-64.so.2"), root / "lib64/ld-linux-x86-64.so.2")
for name in ("libc.so.6", "libm.so.6", "libmvec.so.1", "libgcc_s.so.1"):
    copy_file(library / name, root / library.relative_to("/") / name)

# Keep the host glibc and loader in use when running tools and desktop apps.
glibc = re.compile(r"^(lib(c|m|mvec|dl|rt|pthread|resolv|util|anl|BrokenLocale)\.so\.|ld-linux)")
executables = list((root / "usr/bin").iterdir())
executables += list((root / f"usr/libexec/gcc/{triplet}/{gcc_version}").iterdir())
executables += list((root / "usr/lib/python3.12/lib-dynload").glob("*.so"))
executables += [library / name for name in ("libSDL2.so", "libGL.so", "libz.so")]
providers = set()
# ldd lists dependencies of these libraries, but omits their own SONAMEs.
for name in ("libSDL2-2.0.so.0", "libGL.so.1"):
    path = library / name
    copy_file(path, root / "runtime" / name)
    copy_file(path, root / library.relative_to("/") / name)
    inputs.add(path.resolve())
    providers.add(path.resolve().name)
inputs.update(library / name for name in ("libc.so.6", "libm.so.6", "libmvec.so.1", "libgcc_s.so.1"))
inputs.add(Path("/lib64/ld-linux-x86-64.so.2").resolve())
for executable in executables:
    result = subprocess.run(["ldd", executable], capture_output=True, text=True)
    for name, path in re.findall(r"^\s*(\S+) => (/\S+)", result.stdout, re.M):
        if not glibc.match(name):
            copy_file(Path(path), root / "runtime" / name)
            copy_file(Path(path), root / library.relative_to("/") / name)
            inputs.add(Path(path).resolve())
            providers.add(Path(path).resolve().name)
(root / "runtime-libraries.txt").write_text("\n".join(sorted(providers)) + "\n")

query_paths = sorted({str(path) for path in inputs} |
                     {str(path).removeprefix("/usr") for path in inputs if path.is_relative_to("/usr/lib")})
owners = subprocess.run(["dpkg-query", "-S", *query_paths], capture_output=True, text=True)
binary_packages = set(packages)
binary_packages.update(("gcc-13-x86-64-linux-gnu", "g++-13-x86-64-linux-gnu", "libgcc-13-dev",
                        "libpython3.12-stdlib", "libpython3.12-minimal", "cmake-data"))
for line in owners.stdout.splitlines():
    names, separator, _ = line.partition(": ")
    if separator and not names.startswith("diversion by "):
        binary_packages.update(names.split(", "))
inventory = subprocess.check_output(
    ["dpkg-query", "-W", "-f=${binary:Package}\t${Version}\t${source:Package}\t${source:Version}\n",
     *sorted(binary_packages)], text=True)
(root / "package-versions.tsv").write_text("Binary package\tVersion\tSource package\tSource version\n" + inventory)
for package in binary_packages:
    name = package.split(":")[0]
    notice = Path("/usr/share/doc") / name / "copyright"
    if notice.is_file():
        copy_file(notice, root / "notices" / name)

"""Decide which bundled toolchain files the player's local build needs.

`windows_needed` and `linux_needed` describe the full CMake build. Releases also
carry a prebuilt engine; `windows_player_tools` and `linux_player_tools` then
keep only what compiling and linking the generated game code takes, using the
list that harvest-engine.py recorded. A missing file stops the build loudly.
"""
import re

WINDOWS_PROGRAMS = {"ar", "as", "cmake", "g++", "gcc", "gba_recompile", "ld", "ninja", "python3.14", "ranlib", "windres"}
WINDOWS_UNUSED_DLLS = {
    "edit", "libasprintf-0", "libatomic-1", "libbrotlienc", "libcares-2", "libcharset-1", "libformw6",
    "libgmpxx-4", "libgnutls-30", "libgnutls-openssl-27", "libgnutlsxx-30", "libgomp-1", "libhistory8",
    "libhogweed-7", "libmenuw6", "libmpdec++-4", "libncurses++w6", "libncursesw6", "libnettle-9",
    "libngtcp2_crypto_gnutls-8", "libp11-kit-0", "libpanelw6", "libpcre2-16-0", "libpcre2-32-0",
    "libpcre2-8-0", "libpcre2-posix-3", "libpkgconf-8", "libpython3", "libquadmath-0", "libreadline8",
    "libsqlite3-0", "libsystre-0", "libtasn1-6", "libtermcap-0", "libtre-5", "libxxhash", "tcl86", "tk86",
    "vulkan-1",
}
WINDOWS_LIBRARIES = {
    "libSDL2.dll.a", "libSDL2main.a", "libadvapi32.a", "libcomdlg32.a", "libd2d1.a", "libdwrite.a",
    "libgcc_s.a", "libgdi32.a", "libkernel32.a", "libm.a", "libmingw32.a", "libmingwex.a", "libmoldname.a",
    "libmsvcrt.a", "libole32.a", "liboleaut32.a", "libopengl32.a", "libpthread.dll.a", "libshell32.a",
    "libstdc++.dll.a", "libuser32.a", "libuuid.a", "libwindowscodecs.a", "libwinmm.a", "libwinspool.a",
    "libws2_32.a", "libz.dll.a",
}
WINDOWS_HEADER_FOLDERS = {"GL", "KHR", "SDL2", "c++", "gdiplus", "psdk_inc", "sys", "wrl"}
# Link-time optimization is never used, so its 36 MiB compiler is not needed.
LTO = re.compile(r"/(lto1|lto-wrapper|g\+\+-mapper-server)(\.exe)?$")
PYTHON_UNUSED = re.compile(r"/lib-dynload/(_tkinter|_sqlite3|_curses|_curses_panel|_ssl|_test\w*|_xxtestfuzz|"
                           r"_codecs_(cn|hk|iso2022|jp|kr|tw)|xx\w+)\.")


def windows_needed(name):
    """`name` is a slash-separated path below the bundle's tools folder."""
    parts = name.split("/")
    file = parts[-1]
    if "__pycache__" in parts or LTO.search("/" + name) or PYTHON_UNUSED.search("/" + name):
        return False
    if parts[0] == "bin":
        stem, _, suffix = file.rpartition(".")
        return stem in WINDOWS_PROGRAMS if suffix == "exe" else stem not in WINDOWS_UNUSED_DLLS
    if parts[0] == "x86_64-w64-mingw32":
        return False  # a second copy of bin/ and of the linker scripts built into ld
    if parts[0] == "include":
        return not file.endswith(".idl") and (len(parts) == 2 or parts[1] in WINDOWS_HEADER_FOLDERS)
    if parts[0] == "share":
        return not name.startswith("share/cmake/Help/")
    if parts[:2] == ["lib", "cmake"]:
        return parts[2] == "SDL2" and not file.startswith(("SDL2static", "SDL2test"))
    if parts[0] == "lib" and len(parts) == 2:
        return file in WINDOWS_LIBRARIES or file.endswith(".o")
    return True


def linux_needed(name):
    """`name` is a slash-separated path below the Linux bundle folder."""
    if name.startswith(("external/gbarecomp/platform/android/", "docs/screenshots/")):
        return False
    if re.match(r"external/recomp-ui/assets/consoles/(?!gba/)", name):
        return False
    if not name.startswith("toolchain/"):
        return True
    if "/__pycache__/" in name or LTO.search(name) or PYTHON_UNUSED.search(name):
        return False
    if re.search(r"/python3\.12/(config-3\.12-[^/]+|test|idlelib|tkinter|turtledemo|ensurepip|lib2to3)/", name):
        return False
    if name.startswith("toolchain/usr/share/cmake-3.28/Help/"):
        return False
    if re.search(r"/lib(asan|hwasan|lsan|tsan|ubsan)(_preinit)?\.(a|so|o)[.\d]*$", name):
        return False
    return not re.search(r"/x86_64-linux-gnu/lib(SDL2|SDL2_test|X11|Xext|mvec|m-2\.39|m)\.a$", name)


def with_libraries(roots, libraries, read):
    """Names of the shared libraries that `roots` mention, directly or not."""
    found, pending = set(), [read(name) for name in roots]
    while pending:
        data = pending.pop()
        for library, name in libraries.items():
            if name not in found and library.encode() in data:
                found.add(name)
                pending.append(read(name))
    return found


def windows_player_tools(names, read, recorded):
    gcc = "lib/gcc/x86_64-w64-mingw32/"
    programs = {f"bin/{name}.exe" for name in ("as", "g++", "gba_recompile", "ld", "python3.14")}
    keep = {name for name in names if windows_needed(name) and (
        name in programs or name.startswith(("lib/python3.14/", "share/licenses/"))
        or name.startswith(gcc) and name.endswith(("/cc1plus.exe", "/collect2.exe", "/liblto_plugin.dll")))}
    libraries = {name.split("/")[-1]: name for name in names if re.fullmatch(r"bin/[^/]+\.dll", name)}
    # The player itself uses these four; the local build copies them next to it.
    keep |= {"bin/SDL2.dll", "bin/libstdc++-6.dll", "bin/libgcc_s_seh-1.dll", "bin/libwinpthread-1.dll"}
    keep |= with_libraries([name for name in keep if name.endswith((".exe", ".dll", ".pyd"))], libraries, read)
    missing = (keep | set(recorded)) - set(names)
    if missing:
        raise ValueError(f"Missing toolchain files: {sorted(missing)[:5]}")
    return keep | set(recorded)


def linux_player_tools(names, read, recorded, programs):
    """`programs` are the executables outside the toolchain that use its libraries."""
    triplet = "usr/lib/x86_64-linux-gnu/"
    libexec = "usr/libexec/gcc/x86_64-linux-gnu/"
    listed = {re.sub(r"^lib/", "usr/lib/", name) for name in recorded}
    keep = {name for name in names if linux_needed("toolchain/" + name) and (
        name in {f"usr/bin/{program}" for program in ("as", "g++", "ld", "python3", "python3.12")}
        or name.startswith(("usr/lib/python3.12/", "notices/", "lib64/")) or "/" not in name
        or name.startswith(libexec) and name.endswith(("/cc1plus", "/collect2", "/liblto_plugin.so")))}
    runtime = {name.split("/")[-1]: name for name in names if name.startswith("runtime/")}
    desktop = {runtime["libSDL2-2.0.so.0"], runtime["libGL.so.1"]}
    desktop |= with_libraries(desktop, runtime, read)
    tools = [name for name in keep if name.startswith(("usr/bin/", libexec)) or "/lib-dynload/" in name]
    libraries = desktop | with_libraries([*tools, *programs], runtime, read)
    # The linker follows the desktop libraries through the compiler's own folder.
    linked = {triplet + name.split("/")[-1] for name in desktop} & set(names)
    missing = listed - set(names)
    if missing:
        raise ValueError(f"Missing toolchain files: {sorted(missing)[:5]}")
    return keep | libraries | linked | listed

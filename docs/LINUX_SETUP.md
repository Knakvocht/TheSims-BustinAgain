# Linux local launcher

The Linux launcher selects and verifies the supported multilingual USA/Europe
rev0 ROM, builds a native player locally, then starts it. ROMs and generated
players stay in ignored local folders.

## Packaged launcher

Extract the Linux x86_64 archive and start `./TheSimsBustinAgainLauncher`.
Choose **Load ROM**, select the multilingual USA/Europe rev0 ROM and press
**Play**. The first preparation may take a few minutes. The archive includes
the compiler, build tools, Python, headers and libraries used for the build.
It targets Ubuntu 24.04 compatible desktops with working OpenGL drivers.

## Building the launcher from source

Install CMake, Ninja, GCC/G++, SDL2 and OpenGL development files, Python 3.11+ and Pillow.
Fetch the pinned dependencies and symbol map using the revisions in `docs/SOURCE_SETUP.md`, then apply the reviewed patches. Build the
host recompiler with:

```sh
cmake -S external/gbarecomp -B external/gbarecomp/build-linux -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build external/gbarecomp/build-linux --target gba_recompile --parallel 4
```

Place the alpha.2 artwork in `assets/branding/title-wordmark.png` and
`assets/branding/title-clean-background.png`. Both files come from the release
ZIP under `TheSimsBustinAgain/assets/img/` (the wordmark there uses an underscore).
Build the ROM-free graphical launcher from the repository root:

```sh
cmake -S . -B build-bootstrap-linux -G Ninja -DSIMS_BOOTSTRAP_ONLY=ON -DSIMS_LAUNCHER_ARTWORK="$PWD/assets/branding/bustin-again.png"
cmake --build build-bootstrap-linux --parallel 4
./scripts/launch-linux.sh
```

Choose **Load ROM**, select the supported ROM, then press **Play**.
Preparation generates the splash and menu graphics and builds the native player.
Later launches reuse those files. This development launcher uses this checkout
and the host compiler. For command-line preparation only, run
`./scripts/launch-linux.sh --build-only "/path/to/your/game.gba"`.

## Packaging the Linux release

Build the bootstrap launcher and host recompiler using the commands above.
Use an Ubuntu 24.04 compatible x86_64 packaging host with GCC 13, CMake 3.28,
Python 3.12 and the development packages listed in
`scripts/stage-linux-toolchain.py`. The two title PNGs and generated symbol
map must be present. The host recompiler build should provide the pinned
toml++ checkout under its `_deps` directory.

From the project root, choose a new output path and run:

```sh
python3 scripts/package-linux.py out/TheSimsBustinAgain-Linux-x86_64.tar.gz
```

The packager stages tracked project and dependency inputs, using the checked
out copies with the reviewed patches applied. It adds the ROM-free launcher,
its staged artwork and fonts, and its own compiler, tools and libraries. It
writes a tarball and a SHA-256 checksum. ROMs, saves and generated game builds
stay outside the archive.

For public distribution, use the bundle's `toolchain/package-versions.tsv` to
identify the exact corresponding source package versions. The published
alpha.3 release includes a separate source archive for its bundled toolchain.

# Linux local launcher

## Testing the updated launcher

The latest launcher changes are available in the repository's `main` branch.
The alpha.3 download predates these changes, so testing the new layout requires
a development build from the current source checkout. A Linux source build
and native title/menu startup have been verified. See `docs/PROGRESS.md` for
the test scope and remaining checks.

On the Linux test machine, open this repository and follow the source build
instructions below. Check the launcher at normal and maximized sizes, including
the restore button and GitHub button. Select the supported ROM, start the game,
and check the Bustin' Again title screen, controller, audio and save/load.
Keep an existing save backed up before testing.

Report the distribution, desktop environment, repository commit and any errors
through [GitHub Issues](https://github.com/Knakvocht/TheSims-BustinAgain/issues).
Keep ROMs, BIOS files and private saves out of reports.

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

## GitHub Actions release build (planned)

The intended workflow runs on an Ubuntu 24.04 x86_64 runner when a GitHub
release is published. It should prepare the pinned dependencies and symbol map,
apply the reviewed patches, build the host recompiler and ROM-free launcher,
then run `scripts/package-linux.py`. The workflow should calculate or verify
the SHA-256 checksum and attach the Linux archive and checksum to that release
with `GITHUB_TOKEN` and `contents: write` permission. It must leave the Windows
ZIP untouched.

The package build does not need a ROM or a generated game executable. It does
need the build inputs used by the launcher and packager. In particular,
`assets/branding/title-wordmark.png` and
`assets/branding/title-clean-background.png` are ignored local files and are
not available to a clean GitHub Actions checkout. The source instructions
identify the existing Windows alpha.2 ZIP as their source under
`TheSimsBustinAgain/assets/img/` (the wordmark uses an underscore there). The
workflow should retrieve that already-published asset, extract or convert the
exact inputs, and verify that both expected PNGs are present before packaging.
If the exact inputs are not in the ZIP, provide them through another
authorized, versioned artifact source. Do not silently substitute different
title artwork or modify the Windows ZIP.

The runner's GCC, CMake, Python and Ubuntu package versions must also match the
assumptions in `scripts/stage-linux-toolchain.py`. The current alpha.3
toolchain-source archive is a separate release asset; decide whether future
automated releases should regenerate that archive as well.

# Linux local launcher

The Linux launcher selects and verifies the supported multilingual USA/Europe
rev0 ROM, builds a native player locally, then starts it. ROMs and generated
players stay in ignored local folders.

Install CMake, Ninja, GCC/G++, SDL2 and OpenGL development files, Python 3.11+ and Pillow. Fetch the pinned dependencies and symbol map using the
revisions in `docs/SOURCE_SETUP.md`, then apply the reviewed patches. Build the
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

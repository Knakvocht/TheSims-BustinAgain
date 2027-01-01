# Local ROM preparation

The player flow is ROM -> local static recompilation -> cached native player.
Windows alpha.2 and Linux alpha.3 are published. See [LINUX_SETUP.md](LINUX_SETUP.md)
for Linux packaging. The Windows frontend is a separate executable, built with
`SIMS_BOOTSTRAP_ONLY=ON`. It links recomp-ui, Discord IPC and title-owned chrome;
it never calls `gbarecomp_add_game` or links generated cartridge/BIOS sources.
The existing developer player remains available for comparisons.

## Developer build

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build-local-launcher.ps1 -StageBundle
.\out\local-recomp-dev\TheSimsBustinAgainLauncher.exe
```

The developer machine needs the existing MSYS2 toolchain, reviewed external
checkouts, built `gba_recompile.exe` and imported symbol names/addresses. The
staged candidate carries those source inputs, a relocated compiler, CMake,
Ninja, Python and their existing notices. It performs no automatic downloads.
GCC needs an explicit `CMAKE_SYSROOT` after relocation; using its configured
`/mingw64` prefix failed the first isolated build and is no longer relied on.
This command stages a local development candidate. Published packages are
assembled separately with toolchain source archives and notices. Review
provenance and license obligations for each new distribution.
`-LauncherArtwork <local-cover.tga>` optionally includes a local cover in this
development launcher. Verify permission for any additional artwork before
publishing. Omit it for an artwork-free source/tool pack.

## Player flow and storage

- Load ROM checks the supported multilingual rev0 SHA-1. Play starts the real
  shared UI rebuild worker, which runs `prepare-local.py` via an inherited
  progress pipe. Code generation and native compilation have separate status
  messages. Ninja's actual completed/total counts drive the compile progress.
- The helper verifies the ROM again before building and before marking success.
  No BIOS is supplied or generated. Runtime compilation/self-healing is off;
  prepared players use enforced `qa-stop` static execution.
- `userdata/cache/<recipe-key>/build` contains private generated C++ and the
  locally linked native player. Keep it ignored and never redistribute it.
  `ready.json` is written atomically only after successful compilation. Cache
  hits require matching recipe identity and hashes of the EXE/runtime DLLs.
  Failed/incomplete/mismatched caches are not launched as completed builds.
- The recipe covers packaged sources, generator and compiler version, plus
  the bundle location. Updates to this recipe use a different cache directory;
  old results stay available. Moving the bundle triggers preparation again
  because CMake caches absolute paths. Selecting the same ROM at a new path
  reuses valid code and rewrites only the local runtime config.
- `userdata/config.ini`, `keybinds.ini`, `rom.cfg` and `saves/game.sav` remain
  outside the versioned cache. The prepared game receives `SIMS_DATA_DIRECTORY`
  and starts with `--no-launcher`, preserving the shared GBA settings/bindings.
  Existing development saves are not imported or overwritten automatically.
  GBA's settings require `local_settings.h`: unlike SNES/Wii, the shared C ABI
  does not persist this host's settings format. The adapter reads the native
  GBA keys and writes through the shared INI editor, checking the result.
- A Windows byte-range lock rejects concurrent preparation of the same cache.
  Closing during a build currently waits for the shared worker to finish;
  immediate cancellation is not implemented.

The framework gates rebuild callbacks behind `setup_wizard_supported`. This
frontend enables that capability but uses the title-owned Home surface in
place of its extra first-run wizard. Play stays gated on real ROM verification;
the actual framework worker and progress/error state remain in use. The
portable recipe also overrides the engine's MinGW runtime-DLL staging path;
the developer machine's default `C:/msys64` must not supply package inputs.

## Prebuilt engine and release assembly (2027-01-01)

Release bundles carry an `engine` folder with everything that does not depend
on the ROM: the compiled engine, launcher UI and achievement code, the title
encoder, runtime assets and `build.json`. The last one holds the exact compiler
and linker options of the full CMake build. `scripts/build_player.py` generates
the game code from the player's ROM, compiles those 34 files and links them.
CMake, Ninja, the C compiler and most headers and libraries are then not
needed and are left out (`scripts/toolchain_contents.py`). Without an `engine`
folder both platforms still do the full CMake build.

`scripts/assemble-release-from-bases.py` therefore runs twice from the same
commit and with the same version:

1. Without engines. Prepare the game once with the Windows and the Linux result
   and run `scripts/harvest-engine.py` on each finished build, on its own platform.
2. With `--windows-engine` and `--linux-engine`. The script refuses an engine
   that was built from other sources than the ones in the bundle.

## Preparation performance (2026-12-09)

The local helper requests 32 translated-code partitions instead of eight.
Ninja uses up to eight compiler tasks, leaving one logical CPU and budgeting
2 GiB of available memory plus 1 GiB per task. This is a conservative scheduling
estimate, not a hard memory cap; unknown available memory limits concurrency
to two. Windows memory availability is queried without administrator access.
Release optimization remains unchanged for both cartridge code and runtime.

The first cold comparison on this 12-thread machine improved from 4m19s
to 3m08s (27%). It excludes tool-package creation/downloads; no compiler cache
or previously compiled objects supplied the new build. Each successful cold
preparation records jobs, partitions and phase durations in
`userdata/cache/<key>/preparation-timing.json`. Cache hits keep this record and
the build log unchanged. A source/recipe update can still require preparation
once more; later Play clicks reuse the validated EXE/DLL cache.
The final repeated cold build completed in 182.820 s (3m03s, 29% below baseline).
Its strict replay benchmark shows no measured headless throughput regression;
cache reuse took 0.181 s. See TESTING.md for evidence and scope.

An experimental lower-optimization variant built in 2m19s but took 7.2% longer
in the existing headless replay benchmark. It was rejected; the shipped local
recipe keeps the original optimization. This work concerns preparation time,
not the previously reported in-game location-transition lag.

## Validation

Run `powershell -ExecutionPolicy Bypass -File scripts/test-local-preparation.ps1`
for the synthetic preparation/staging/icon cases and the native GBA settings
contract test. It needs no ROM/BIOS and propagates compilation/test failures.

`python scripts/test-local-preparation.py` uses synthetic inputs to check wrong
ROM rejection before output, recipe invalidation, missing/corrupt runtime
artifacts, concurrent-builder rejection and selected-ROM staging independent
of the developer's ROM path. No synthetic fixture is used as a game runtime.

Current real build/UI/replay results are recorded in TESTING.md. Do not equate
a successful local build with complete game progression or release clearance.

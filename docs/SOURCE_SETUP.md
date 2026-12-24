# Source checkout on Windows

This is an experimental source repository, not a ready-to-play download.
ROM-derived executables, local preparation caches and the private development
tool pack are not release assets. No ROM, BIOS or cover is supplied.

The developer uses MSYS2 MinGW64 under `C:\msys64\mingw64`, with GCC/G++,
CMake, Ninja, SDL2 development files and Python 3.14. Git and PowerShell are
also required. The local bundle scripts currently expect that Python version.
A fresh Windows machine without these dependencies has not been validated.
Visual Studio Build Tools alone do not satisfy these MinGW-specific scripts.

## Fetch the pinned source dependencies

Run from the root of a fresh project clone. These commands download source,
including upstream submodules, not game files. Stop if a command fails; do not
replace existing developer checkouts or discard local framework modifications.

```powershell
git clone https://github.com/Knakvocht/TheSims-BustinAgain.git
cd TheSims-BustinAgain
git clone --no-checkout https://github.com/mstan/gbarecomp.git external/gbarecomp
git -C external/gbarecomp checkout --detach 776b0faf70c25cebd52680525084a0691df82a84
git -C external/gbarecomp submodule update --init --recursive
git clone --no-checkout https://github.com/mstan/recomp-ui.git external/recomp-ui
git -C external/recomp-ui checkout --detach f0a6c7d6a096513223cd490467490c01f41d291d
git -C external/recomp-ui submodule update --init --recursive
git clone --no-checkout https://github.com/DaBrown95/tsbodp.git external/tsbodp
git -C external/tsbodp checkout --detach 44d92642817d5e590c82f787d9e359f307001790
git clone --no-checkout https://github.com/elripalda/RecompAchievements.git external/RecompAchievements
git -C external/RecompAchievements checkout --detach 493eca89f4951a6055008bcdba83e00ed39aeae5
powershell -ExecutionPolicy Bypass -File scripts/apply-runtime-patches.ps1
powershell -ExecutionPolicy Bypass -File scripts/import-tsbodp-symbols.ps1
```

`scripts/setup-environment.ps1 -CloneGbaRecomp` is an older unpinned helper;
use the pinned sequence above for this revision. Existing reviewed framework
changes are supplied in `patches/`, rather than committing third-party trees.
Symbol import writes names/addresses to ignored `out/symbols`.

## Build the ROM-free frontend

With the dependencies installed at the expected location:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build-local-launcher.ps1
powershell -ExecutionPolicy Bypass -File scripts/test-local-preparation.ps1
```

This builds the frontend without cartridge code. It does not by itself create
the offline preparation tool pack: see LOCAL_RECOMPILATION.md. No cover is
needed. Use your own local artwork only if you have the required rights.

## Build the local recompiler and player

The recompiler itself is a build tool, not the game. With the patched source:

```powershell
$env:Path = "C:\msys64\mingw64\bin;$env:Path"
cmake -S external/gbarecomp -B external/gbarecomp/build-mingw -G Ninja `
  -DCMAKE_C_COMPILER=C:/msys64/mingw64/bin/gcc.exe `
  -DCMAKE_CXX_COMPILER=C:/msys64/mingw64/bin/g++.exe `
  -DCMAKE_BUILD_TYPE=Release
cmake --build external/gbarecomp/build-mingw --target gba_recompile --parallel 4
```

Release tools need `GBARECOMP_CPU_TIMING_IMPLEMENTATION=HLE`, the default for a
fresh directory. An older `CMakeCache.txt` may still hold `LLE`; check it before
staging a release. Diagnostic replays only match the timing they were made with.

The upstream build may fetch toml++ if its headers are unavailable. Supply
your legally obtained multilingual USA/Europe rev0 ROM locally at the path
expected by `scripts/build-native.ps1`; verify it with `scripts/inspect-rom.ps1`.
The required SHA-1 is `fb5662172fadebf4577f6f6f163741fc041c11e6`.

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build-native.ps1 `
  -Configuration Release -BuildProfile release -ExecutionProfile qa-stop `
  -BuildDirectory build-local-player `
  -RecompConfig config/sims_rev0_decoders_experimental.toml `
  -ConfigOverlays 'config/sims_rev0_audio_experimental.toml;config/sims_rev0_collision_experimental.toml'
```

That command uses native BIOS services; no BIOS file is required. Generated
code and the resulting player remain local. The full fresh-clone sequence
above is documented from the working developer setup, not yet validated
end-to-end on another Windows machine. See TESTING.md for actual test scope.

## Publication check

```powershell
C:\msys64\mingw64\bin\python3.14.exe scripts/test-publication-audit.py
C:\msys64\mingw64\bin\python3.14.exe scripts/audit-publication.py
```

The audit checks all reachable Git history, not ignored local files. It rejects
private/generated paths, binary content and common credential signatures.
It is a technical check, not a complete rights or secret audit.

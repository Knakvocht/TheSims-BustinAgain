# Progress

## 2026-12-06

### Completed

- Inspected the initially empty project directory.
- Found the owner-supplied ROM under `ROM/`; it is ignored by Git.
- Verified size: 16 MiB.
- Verified SHA-1: `FB5662172FADEBF4577F6F6F163741FC041C11E6`.
- Verified this is the multilingual USA/Europe `rev0` target documented by
  `DaBrown95/tsbodp`.
- Reviewed GBARecomp's static-recompiler boundary, Windows setup path, BIOS
  requirements, architecture and license restrictions.
- Added the initial repository documentation and reproducibility scripts.
- Installed MSYS2 MinGW64 packages required by the current GBARecomp Windows
  player build: GCC/G++, CMake, Ninja and SDL2.
- Cloned GBARecomp with submodules at the local ignored path
  `external/gbarecomp`.
- Built `gba_recompile.exe` successfully with GNU 16.2 and Ninja.
- Verified the BIOS config against the local BIOS and generated 735 BIOS
  functions into ignored output.
- Ran an initial ROM analysis successfully: 12,172 discovered functions, 8
  generated C++ shards and 386 native-RAM-copy templates.
- Added a post-parity RecompLauncher packaging and achievements plan based on
  the current public SDK guide.
- Added the first conservative ROM identity config at
  `config/sims_rev0.toml`; it contains no unverified manual symbol seeds.
- Added `scripts/import-tsbodp-symbols.ps1`, importing 2,565 named ARM/Thumb
  entries from the matching `rev0` ROM map into ignored TSV output.
- Re-ran GBARecomp with those seeds: 20,380 functions were emitted, including
  863 entries not found by the unseeded walk. This is a coverage improvement,
  not a runtime-completeness claim.

### Not yet tested

- GBARecomp code generation for this ROM.
- Native compilation or runtime execution.
- BIOS boot, rendering, audio, input, saving, or gameplay parity.

### Blockers

- MinGW tools are installed under MSYS2 but are not globally discoverable in a
  normal PowerShell session; builds must activate `C:\msys64\mingw64\bin` or
  use the MSYS2 shell.
- A compatible local GBA BIOS is required for runtime validation and must be
  supplied by the owner; it must never be committed.
- GBARecomp's beta status and game-specific host requirements need validation
  against this title before claiming suitability beyond Phase 1.

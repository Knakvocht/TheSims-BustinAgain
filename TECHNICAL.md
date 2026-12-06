# Technical notes

## Target identity

The supplied file is 16 MiB and has SHA-1
`FB5662172FADEBF4577F6F6F163741FC041C11E6`. This exactly matches the
USA/Europe multilingual `rev0` SHA-1 published by `DaBrown95/tsbodp`.

The ROM header title begins `THE SIMS ADV`; the internal game code is `ASIE`,
version byte `0`. The filename and reference project identify the supported
languages as English, French, German, Spanish, Italian and Dutch. The language
menu and all runtime text still need validation from the running game.

## Framework assessment

GBARecomp is suitable in principle: it lifts ARM7TDMI ARM and Thumb code to
native C++ and supplies a modeled GBA runtime. Its documented Windows workflow
generates cartridge code first; a playable program additionally needs a
game-specific host connected to the runtime, display, audio, input and saves.

The framework documentation explicitly keeps the BIOS and unresolved/runtime
paths in the correctness loop. Therefore the project will preserve the
interpreter fallback and use the original 240x160 view as the first validation
target.

## Local build result

The initial game host is defined by the root `CMakeLists.txt`, `game.toml` and
the metadata-only `src/game_entry.cpp`. `scripts/build-native.ps1` configures
GBARecomp with the local ROM/BIOS and imported symbol TSV, then builds
`TheSimsBustinAgain.exe` with MinGW64 and Ninja. A Debug build completed
successfully and the runtime initialized SDL video/audio during a smoke test.
This does not yet prove that the game boots or that gameplay matches the GBA
reference.

The current Windows player profile rejects MSVC and requires MinGW GCC/G++ with
Ninja. MSYS2 MinGW64 is installed locally with GCC 16.2, CMake 4.4, Ninja 1.13
and SDL2. The framework's `gba_recompile.exe` builds successfully using that
toolchain.

The retail BIOS config verifies the local BIOS SHA-1 and produces 735 BIOS
functions. An unconfigured first cartridge pass discovers 12,172 functions and
writes 8 C++ shards. These outputs are analysis artifacts and remain ignored;
they do not constitute a game host or playable executable.

## Proposed layers

1. GBARecomp analyzer/emitter and generated cartridge code (ignored output).
2. Pinned GBARecomp runtime for CPU, bus, PPU, audio, DMA, timers, IRQ, BIOS,
   saves and input.
3. Game-specific configuration and host integration in this repository.
4. Windows presentation and input adapters, initially faithful to 240x160.
5. Optional enhancements only after baseline parity is repeatable.

## Reference evidence

`tsbodp` reports 2,559 matching C functions for `rev0`, 4,068 bytes of
assembly-origin routines, and a ROM map with one known unresolved routine.
These are useful address/name/layout inputs, not a replacement for testing the
static recompiler and runtime.

## Symbol import boundary

`scripts/import-tsbodp-symbols.ps1` imports only `mapped_code` rows with an
explicit ARM/Thumb mode and `entry_rom_offset` from `tsbodp`'s matching `rev0`
ROM map. The map's reference SHA-256 is checked before import. The result is a
generated TSV passed through `--symbols`; it provides names and review
candidates while GBARecomp still decodes the original ROM bytes.

The seeded pass produced 20,380 functions versus 12,173 in the conservative
unseeded pass. The 863 seed-only functions must be validated progressively;
they are not automatically treated as runtime-reachable truth.

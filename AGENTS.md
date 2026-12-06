# Agent instructions

This repository is an unofficial native Windows x64 recompilation project for
the Game Boy Advance version of *The Sims: Bustin' Out*. The goal is static
recompilation with GBARecomp, not packaging an emulator or rewriting gameplay.

## Rules

- Communicate with the project owner in Dutch.
- Never download, commit, publish, or redistribute ROM or BIOS bytes.
- Treat the user-provided ROM as a local build input and keep it ignored by Git.
- Verify the ROM identity and checksum before generating code.
- Use GBARecomp's runtime as the hardware-behaviour boundary. Do not invent
  silent stubs for CPU, BIOS, interrupts, graphics, audio, input, or saves.
- Use decompilation projects for symbol and layout evidence, not as a substitute
  for runtime validation.
- Keep generated sources outside version control.
- Record tested, assumed, and unverified behaviour separately.

## Workflow

1. Inspect relevant code and documentation.
2. Make a focused change.
3. Build and run tests where the environment permits.
4. Update the project documentation.
5. Commit only validated, non-copyrighted project files locally.

The ROM and BIOS remain local inputs. A clean checkout must still explain how
the owner supplies those inputs and reproduces the build.

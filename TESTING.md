# Testing

## Completed

- Repository inventory: passed; only the owner-supplied ROM was present.
- ROM file size: passed; 16 MiB.
- ROM SHA-1: passed; `FB5662172FADEBF4577F6F6F163741FC041C11E6`.
- BIOS SHA-1: passed; `300c20df6731a33952ded8c436f7f186d25d3492`.
- GBARecomp BIOS generation: passed; 735 BIOS functions emitted.
- GBARecomp conservative ROM analysis: passed; 12,173 functions emitted.
- GBARecomp seeded ROM analysis: passed; 20,380 functions emitted from 2,565
  reviewed-map symbol seeds.
- Host CMake configure: passed with MinGW64, Ninja, local ROM/BIOS and the
  seeded symbol TSV.
- Native host build: passed; `build-sims/TheSimsBustinAgain.exe` linked.
- Runtime smoke test: partially passed; SDL video/audio initialized and a
  240x160 logical viewport was created. The test was stopped intentionally
  before claiming boot or gameplay parity.
- Manual owner test: passed for launcher startup and in-game Xbox controller
  input. This result was reported by the project owner; detailed gameplay
  parity and save testing remain outstanding.
- Discord Rich Presence build test: passed; optional IPC bridge compiles into
  the native host. Display test is pending a project-owned Discord Application
  ID and a running Discord desktop client.
- Discord scene-state build test: passed; the host compiles the per-frame
  scene-reader. Live scene-ID-to-location mapping remains pending manual play.
- Toolchain discovery: passed; Git, PowerShell, MSYS2 MinGW64, CMake, Ninja,
  SDL2 and Visual Studio Build Tools 2022 are available.

## Commands

```powershell
powershell -File scripts\check-environment.ps1
powershell -File scripts\inspect-rom.ps1
```

Future tests must distinguish automated results, manual comparisons against a
trusted GBA reference, reverse-engineering assumptions, and untested paths.
No native runtime or gameplay claim is made until those tests exist.

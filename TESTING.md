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
- Toolchain discovery: passed as a diagnostic; Git and PowerShell are present,
  while CMake/Ninja/Clang/MSBuild are not discoverable.

## Commands

```powershell
powershell -File scripts\check-environment.ps1
powershell -File scripts\inspect-rom.ps1
```

Future tests must distinguish automated results, manual comparisons against a
trusted GBA reference, reverse-engineering assumptions, and untested paths.
No native runtime or gameplay claim is made until those tests exist.

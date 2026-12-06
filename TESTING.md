# Testing

## Completed

- Repository inventory: passed; only the owner-supplied ROM was present.
- ROM file size: passed; 16 MiB.
- ROM SHA-1: passed; `FB5662172FADEBF4577F6F6F163741FC041C11E6`.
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

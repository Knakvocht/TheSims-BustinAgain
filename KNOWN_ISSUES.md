# Known issues

- The initial native host builds successfully, but BIOS boot and gameplay parity
  are not yet validated.
- MinGW/CMake/Ninja are available through MSYS2, but are not globally exposed
  in ordinary PowerShell sessions yet.
- GBARecomp is beta software; the current title-specific host still needs
  runtime validation before it can be called playable.
- The ROM has been hash-identified, but region/language claims are based on the
  ROM filename and matching-project metadata; full in-game language selection
  validation remains outstanding.

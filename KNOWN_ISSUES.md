# Known issues

- No build system or native host exists yet; this is a Phase 1 research tree.
- MinGW/CMake/Ninja are available through MSYS2, but are not globally exposed
  in ordinary PowerShell sessions yet.
- GBARecomp is beta software and its generic generated cartridge library still
  needs a title-specific host for a playable executable.
- The ROM has been hash-identified, but region/language claims are based on the
  ROM filename and matching-project metadata; full in-game language selection
  validation remains outstanding.

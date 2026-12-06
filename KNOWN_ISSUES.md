# Known issues

- No build system or native host exists yet; this is a Phase 1 research tree.
- The local machine currently lacks PATH entries for CMake, Ninja, Clang and
  MSBuild.
- GBARecomp is beta software and its generic generated cartridge library still
  needs a title-specific host for a playable executable.
- The ROM has been hash-identified, but region/language claims are based on the
  ROM filename and matching-project metadata; full in-game language selection
  validation remains outstanding.

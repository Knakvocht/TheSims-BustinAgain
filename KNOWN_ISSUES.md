# Known issues

- Owner reports slow location transitions after completing early missions.
  Quick-profile overhead was confirmed by inspecting build policy and caches;
  its contribution to this specific slowdown has not yet been measured.
  Compare the optimized HLE build and capture `scripts/profile-transitions.ps1`
  output if transitions remain slow.

- The native host boots and early missions have been completed by the owner;
  full gameplay parity and complete progression are not yet validated.
- MinGW/CMake/Ninja are available through MSYS2, but are not globally exposed
  in ordinary PowerShell sessions yet.
- GBARecomp is beta software; early gameplay works according to owner testing,
  but broader runtime regression testing is still needed.
- The ROM has been hash-identified, but region/language claims are based on the
  ROM filename and matching-project metadata; full in-game language selection
  validation remains outstanding.

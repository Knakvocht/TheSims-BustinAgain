# TODO

## Current transition work

- Normal-game Biker Bar doorway measurements completed and improved. Follow
  remaining RAM coverage work with other location pairs when available.
- Headless benchmark and normal-game Biker Bar frame-gap measurements completed;
  use scripts/measure-transitions.ps1 for additional doorways when available.
- Extend ordinary-play qualification beyond the Biker Bar route; its new native
  recording now reproduces all 1,926 frames without clock-target overrides.
- Investigate 14 remaining RAM dispatch misses from aligned replay.
- Keep full static acceptance separate from discovery runs with interpreter
  fallback; preserve the real-BIOS LLE reference and original recordings.

## Historical setup backlog (some items completed; see PROGRESS.md)

- Install or expose Visual Studio 2022 C++/CMake tools.
- Decide whether to use Ninja or the Visual Studio generator and pin the choice.
- Add a pinned GBARecomp checkout as an external dependency or documented path.
- Create the ROM-specific `game.toml` from analyzer evidence.
- Compare generated symbol roots with `tsbodp`'s ROM map.
- Define the first cold-boot smoke test and trusted-emulator comparison.
- Obtain a user-supplied BIOS path for runtime testing.

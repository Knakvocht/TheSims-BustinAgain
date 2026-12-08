# TODO

## Current transition work

- Headless replay benchmark completed; measure actual doorway/frame gaps using
  scripts/measure-transitions.ps1 with the same route/save in each player.
- Qualify ordinary-play input/frame phase for the opt-in decoder build; exact
  clock-aligned replay of the captured 2,200 frames now passes.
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

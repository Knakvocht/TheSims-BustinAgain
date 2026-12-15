# TODO

## Next playtest

- Continue beyond the biker. Record the platform, release, locations, missions,
  minigames and any problems encountered.
- Check saving, quitting and loading in additional locations. Keep a backup
  of existing saves. Farm save/load on the second Windows PC passed.
- Check audio and controller behaviour during later gameplay and transitions.
- Capture a reproducible route and logs for any crash or visual issue.
- Verify Linux on another environment and Windows without developer tools.
- Implement and validate the planned Linux release workflow in LINUX_SETUP.md.
- Review RecompLauncher integration after gameplay qualification; defer
  achievement triggers until progression events are verified.

## Title-screen branding

- Audit possible computed references into ROM storage `0xfe2808`; a zero-filled
  range and absence of aligned literal values do not prove it is never read.
- Test the final cleaned-up resources through the actual launcher Play flow,
  physical controller navigation, transitions and resized windows. Scripted
  root-menu and Options captures passed for all six languages.
- Expand gameplay validation beyond the new 2,399-frame branded boot-to-save
  recording; old recordings reject the changed in-memory ROM identity.
- Verify the approved design inputs in each release bundle. They are included
  in the published releases; a source checkout still needs the inputs locally.
- Keep the current original-logo BIOS-free build as the known-good fallback.

## ROM-driven preparation

- Investigate reusable ROM-independent runtime objects and a smaller tool pack
  after release/provenance checks; avoid unnecessary cache invalidation for
  changes that cannot affect the prepared player. Preserve strict replay checks.

- Expand gameplay paths beyond the existing doorway replay after this local
  pipeline milestone. Cold preparation, cached Play and settings handoff pass.
- Check a clean Windows machine without developer tools; audit all bundled
  toolchain licenses/source obligations and reduce the tool pack before release.
- Add immediate cancellation, improve busy-window chrome and validate physical
  Xbox navigation. Save import and portable-folder migration need manual checks.
- Literal ROM drag-and-drop is not connected on Home; Load ROM is the current
  selection path. Keep this explicit until implemented and tested.

## Launcher

- Owner review of the Frutiger Aero implementation and real Xbox navigation.
- Check narrow windows and alternate Windows DPI scales; refine to feedback.
- Owner confirmation of the edge/restore repair; test alternate DPI/monitors.
- Complete fresh-machine validation and select an original-project license
  after source publication. Resolve game-code/tool-pack release obligations
  separately before offering any binary download.
- Keep ROM-derived game artwork private. The owner-approved project cover and
  title design inputs are permitted for the documented publication paths.

## BIOS-free play

- Manually launch build-sims-bios-free with the BIOS field empty. Verify fresh
  or loaded game, music, controller, Discord, cartridge save/reload and maps.
- Add BIOS-free recordings of new paths; keep firmware-boot snapshots tied
  to the original BIOS reference. Investigate remaining cross-build replay
  checkpoint limitations separately, preserving strict hashes.

## Current transition work

- Normal-game Biker Bar doorway measurements completed and improved. Follow
  remaining RAM coverage work with other location pairs when available.
- Headless benchmark and normal-game Biker Bar frame-gap measurements completed;
  use scripts/measure-transitions.ps1 for additional doorways when available.
- Extend ordinary-play qualification beyond the Biker Bar route; its new native
  recording now reproduces all 1,926 frames without clock-target overrides.
- Audio/collision candidate eliminates the 14 observed misses in two aligned
  recordings; enforced qa-stop acceptance and headless boot passed. Check audio,
  controller/Discord, saves and transitions in additional locations.
- Broaden static coverage to minigames and later missions; zero misses in
  these recordings is not proof of whole-game coverage.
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

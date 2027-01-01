# Known issues

## Current release limitations

- Discord Rich Presence does not work on Linux yet. The current IPC bridge
  uses Windows named pipes. Linux socket support is planned.

- Full story and minigame coverage remain unverified. The owner reports
  successful play through to the biker and basic save/load on a second PC.
- Location transitions can still be slow. Measurements for the Biker Bar route
  do not establish performance in every location.
- The Windows and Linux packages are early releases. See the README
  for supported inputs and platform requirements.

## Historical and development findings

- The first `v0.1.0-alpha.1` package can fail on PCs without Git during
  preparation. The `v0.1.0-alpha.2` package includes the missing build input.

- Native title resource replacement has been tested through scripted menu and
  initial gameplay paths, but not through complete gameplay. A local ROM and
  the two included design inputs are needed to prepare the new logo; without
  the inputs the original title is used. Computed references to the selected
  ROM storage range cannot yet be ruled out. The earlier overlay is disabled.

- On Windows, preparation fails when the folder name contains a letter outside
  plain English, such as é. Use a simple path like `C:\Games\BustinAgain`.
- The release's build tools can fail when the installation directory is deeply
  nested. Extract to a short path such as `C:\Games\BustinAgain`. The package
  has not been tested on a clean Windows installation.

- The game window now uses a borderless presentation and a narrow top drag
  strip. Its runtime Esc menu is wired in existing code, but a physical-key
  test and owner visual acceptance are pending. Resize/fullscreen with the
  new frame should also be checked in normal play.

- First local preparation still compiles the runtime and translated cartridge
  code. More source partitions/parallel tasks reduced the final measured cold
  build to 3m03s; duration depends on hardware and free memory. Recipe/source
  changes or moving the bundle can require another preparation. This change
  does not address in-game location-transition performance.

- Local recompilation has a separate ignored development candidate. Its CLI
  and UI cold builds/replays pass, including handoff to the language menu. The
  tool pack is not size-optimized or clean-machine/release-license qualified.
  Closing during preparation waits for the build worker. Home uses Load ROM;
  literal file drag-and-drop is not yet wired. Existing saves are not migrated
  automatically into the new userdata folder.

- Aero edge/corner resize and restore are fixed in the 2026-12-09 follow-up:
  automated right-edge/corner drags and button restore pass. Alternate DPI and
  monitor arrangements still need testing; see TESTING.md for exact scope.

- New Aero launcher follows the owner's wireframe; final visual acceptance and
  physical Xbox navigation remain pending. The GitHub control opens the
  owner-provided repository URL; external browser opening was tested.
- Optional cover artwork is a local input; clean checkouts contain its theme
  and layout but no copyrighted image. Narrow-window/DPI variants need tests.

- BIOS-free player passes fresh 1,200-frame headless boot and 1,326 frames of
  the owner's doorway recording with zero fallback. Firmware logo/chime is
  skipped; BIOS-intro snapshots require the original BIOS reference. Full
  fresh-game, controller, audio, saves and later paths still need manual tests.
- Older segment-3 recording diverges at CPU frame 1299 in both preserved
  BIOS-backed and BIOS-free players, with identical CPU0 failure snapshots.
  The ordinary doorway segment-2 replay passes; do not generalize its result
  to every cross-build recording or full game compatibility.

- I found that the latest audio/collision candidate does not noticeably
  improve location transitions. The previous doorway CSV comparison applies
  to baseline versus decoder only; it does not qualify this newer change.

- Normal-game evidence now supports smoother scene 1↔20 transitions: three
  round trips/build, worst local frame gap 37.09→20.34 ms. Exact loading/fade
  duration and other location pairs remain unqualified; do not generalize the
  startup 604 ms hitch to these doorway transitions.

- Headless replay throughput and normal-game scene 1↔20 frame gaps are measured.
  Exact loading duration, other routes and broader GPU/frame pacing remain open.
- Starting clock-target replay directly at segment 3 rejected frame 1202;
  start the validated full chain at segment 1 for this test mode.
- Runtime compilation defaults OFF. HLE discovery builds still permit loud
  interpreter fallback for uncovered paths. The opt-in audio/collision build
  now has zero fallback in two clock-aligned recordings; other missions,
  minigames and maps remain unqualified. Preserve the reference builds.
- Historical original recording still requires exact clock targets for
  cross-build comparison: native instruction checkpoints and interpreter
  bridge returns have different granularity (first difference at frame 654).
  All 2,200 original fingerprints pass at reference clocks. The owner's newer
  1,926-frame decoder recording passes without overrides on its own build;
  its audio/collision cross-build replay passes at captured reference clocks.
  This does not establish real-hardware parity or arbitrary replay support.
- `GBARECOMP_STRICT_STATIC` environment/banner alone does not enforce abort
  on this pinned runtime. Use a compiled qa-stop player and the acceptance
  script, which requires stop_on_miss=1 and zero counters.
- New candidate audio has five matching AUD0 snapshots and exact CPU/memory
  replay evidence, but listening, controller, Discord, saves and live doorway
  measurements still need manual qualification on this new executable.

- The native host boots, and I have completed the early missions;
  full gameplay parity and complete progression are not yet validated.
- MinGW/CMake/Ninja are available through MSYS2, but are not globally exposed
  in ordinary PowerShell sessions yet.
- GBARecomp is beta software; early gameplay works according to owner testing,
  but broader runtime regression testing is still needed.
- The ROM has been hash-identified, but region/language claims are based on the
  ROM filename and matching-project metadata; full in-game language selection
  validation remains outstanding.

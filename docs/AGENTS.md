# Agent instructions

At the owner's request, README.md is the only Markdown document at the project
root. All project documentation, including these instructions, lives in docs/.
Start future work by reading docs/AGENTS.md and docs/PROGRESS.md; maintain the
status, testing and technical documents here. Keep README player-facing.

Local cleanup on 2026-12-09 removed disposable out/ test binaries and older
generated C++/objects. Logs and original recordings remain; current bundle and
its cache, developer launcher and BIOS-free reference build stay intact. Older
build directories need reconfiguration before rebuilding; build-native.ps1 does
this. Never delete saves/recordings, the active preparation cache or local
toolchain to reclaim space. See docs/PROGRESS.md for the retained paths.

This repository is an unofficial native Windows x64 recompilation project for
the Game Boy Advance version of *The Sims: Bustin' Out*. The goal is static
recompilation with GBARecomp, not packaging an emulator or rewriting gameplay.

## Rules

- Communicate with the project owner in Dutch.
- Never download, commit, publish, or redistribute ROM or BIOS bytes.
- Treat the user-provided ROM as a local build input and keep it ignored by Git.
- Verify the ROM identity and checksum before generating code.
- Use GBARecomp's runtime as the hardware-behaviour boundary. Do not invent
  silent stubs for CPU, BIOS, interrupts, graphics, audio, input, or saves.
- Use decompilation projects for symbol and layout evidence, not as a substitute
  for runtime validation.
- Keep generated sources outside version control.
- Launcher cover/logo images are owner-supplied local inputs, staged under
  ignored output. Commit only the layout/theme/staging code, never the artwork.
  Exception explicitly requested by the owner on 2026-12-09: publish the supplied
  project cover at `assets/branding/bustin-again.png` for the README. This single
  documented exception does not authorize publishing any other game assets.
- The owner's wireframe is the launcher reference: cover, narrow left rail,
  bottom-left Play/Load ROM, bottom-right settings gear. The owner authorized
  source publication at https://github.com/Knakvocht/TheSims-BustinAgain.
  This does not authorize publishing private tool packs or generated players.
  The launcher GitHub button opens that URL; the owner explicitly requested it.
- Keep the requested Frutiger Aero styling, including the custom titlebar.
  The committed MIT Bootstrap GitHub SVG is separate from private game artwork;
  retain its license. Test native window controls when changing the chrome.
- Record tested, assumed, and unverified behaviour separately.
- The owner chose ROM-driven local static preparation. The ROM-free frontend
  is built with SIMS_BOOTSTRAP_ONLY; never link generated cartridge code into
  that distributable launcher. See docs/LOCAL_RECOMPILATION.md. Generated players
  and caches remain private, including after a successful preparation test.
- Static acceptance requires an `ExecutionProfile qa-stop` build, startup
  `stop_on_miss=1`, exact replay and zero fallback counters. An environment
  variable/banner alone is insufficient on the pinned runtime. Preserve
  original recording hashes and use reference clocks for cross-build checks.
- Keep reviewed engine/compiler changes in `patches/`; apply them through
  `scripts/apply-runtime-patches.ps1` and rebuild the host recompiler before
  regenerating game code. Never hand-edit generated output to fix coverage.

## Workflow

1. Inspect relevant code and documentation.
2. Make a focused change.
3. Build and run tests where the environment permits.
4. Update the project documentation.
5. Commit only validated, non-copyrighted project files locally.

The ROM remains a local input. Native BIOS-free builds must not link generated
retail firmware; keep the owner's optional BIOS and existing reference builds
for comparisons. A clean checkout must explain the ROM input and how to opt
into a BIOS-backed reference build. Never claim old firmware-boot snapshots
work across BIOS backends unless replayed successfully without changed hashes.

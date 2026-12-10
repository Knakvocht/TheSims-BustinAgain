# Progress

## 2026-12-10 — Title-screen wordmark

- Added a presentation-only SDL overlay for the owner-approved “The Sims
  Bustin' Again” wordmark. It activates on the multilingual title scene and
  leaves the cartridge's language selection, translated START prompt, game
  state and ROM data untouched. The artwork is local and Git-ignored.
- The BIOS-free native Windows game target rebuilt and linked. The ROM-free
  launcher rebuilt, and the offline development bundle now contains the
  implementation source and local wordmark for Play-time preparation.
- English and Dutch captures from the preceding visual iteration showed the
  new title with the original translated prompt. A capture of the latest
  backdrop color adjustment did not complete, so that exact visual tweak and
  all six language variants still need a live check. See TESTING.md.
- Owner's screenshot confirmed that simply hiding the wordmark on START leaves
  the old logo in the title menu. The overlay now detects menu state through
  `0x03004360` and switches to a smaller version above the menu options. This
  layout needs visual confirmation in the owner's live build.
- Owner's next screenshot showed the old logo also returned on the nested
  Options screen. That screen changes the scene request phase, so request word
  `0x03004350` no longer gates the overlay; menu requests select the compact
  header layout instead. This fix is built and packaged locally.

## 2026-12-09 — Launcher corners

- Applied the Windows 11 DWM round-corner preference to the custom launcher
  frame. Built and replaced the local launcher executable only. A live GUI
  check showed rounded corners; maximize and restore both worked. The game
  build and private assets were not changed.

## 2026-12-09 — Launcher GitHub link

- Connected the rail icon to the owner-provided repository URL via SDL_OpenURL.
  Built the ROM-free frontend and replaced only its executable in the local
  bundle. The existing verified player/cache remains reusable without another
  static recompilation. An actual click opened the correct repository in Opera.

## 2026-12-09 — Esc menu Exit Game

- The runtime already had a confirmed quit action, but registered its menu row
  only on Android. Enabled the same action for this Windows title and labeled
  it Exit Game. Two selections within three seconds send a normal quit request;
  the existing save flush runs at exit. Developer and portable builds compile.
  Strict 1,326-frame replay passes; cached preparation takes 0.184 s.
  Physical Esc/menu selection remains for owner testing; see TESTING.md.

## 2026-12-09 — Game window frame

- Owner reported that the colored Windows caption and generic icon remained.
  Replaced the caption-color patch with a borderless SDL game window scoped to
  this title. Esc already opens/closes the game's runtime menu. Top drag and
  resizable-edge hit tests retain window handling. Portable player rebuilt;
  strict 1,326-frame replay passes. A live screenshot showed no title bar.
  Esc/resize need physical owner testing; see TESTING.md.

## 2026-12-09 — Local storage cleanup

- Measured 12.03 GB (11.205 GiB), mostly repeated test executables and old
  generated/build output. Removed 3,269 regenerable files (8.124 GiB).
  Verification measured 3.319 GB remaining before the final replay check.
  Final size including retained test evidence: 3.321 GB (3.093 GiB), a net
  reduction of 8.710 GB after backup/manifests and post-cleanup testing.
- All 30,546 retained files verified byte-identical by SHA-256, including ROM,
  BIOS, saves, recordings, artwork, source, current tools and current players.
  Current save/settings copied to ignored out/cleanup-backup-20261209 as well.
- Retained the complete active bundle/cache 6a6524e043861a849ca4ba16, developer
  launcher build, BIOS-free reference build, external sources/tools and every
  root build's native player/DLLs/data. Other older builds need configuration
  again to regenerate removed C++/objects before rebuilding (build-native.ps1
  already does this). Old test app binaries are gone; logs/reports remain.
- Cached preparation still succeeds in 0.190 s. A post-cleanup BIOS-free
  qa-stop replay matches all 1,326 frames with zero fallback. Temporary native
  copies from this final check were removed again; replay logs were retained.
  Manifests/results: out/cleanup-plan.json, cleanup-result.json and
  cleanup-verification.json. No ROM-derived files are Git publication inputs.

## 2026-12-09 — Documentation layout

- Owner chose to keep only README.md at the repository root. Moved all other
  17 Markdown documents into docs/, retaining their content and history.
- Updated README links and the decoder-config test reference; README links to
  docs/AGENTS.md for future development sessions. No native source changed.

## 2026-12-09 — Player-facing README

- Rewrote README in plain English around the project, observed early gameplay,
  local preparation flow, release availability and next steps. Kept the cover,
  credits, supported-ROM scope and clear unverified-gameplay limitations.
- Preserved previous build/diagnostic commands in DEVELOPMENT_NOTES.md and
  linked the current SOURCE_SETUP.md. Eleven local document/image links resolve.
  Documentation only; no native build or additional gameplay test was needed.

## 2026-12-09 — README cover

- Owner explicitly requested the supplied recomp logo/cover in the README.
  Added the unchanged PNG at assets/branding/bustin-again.png, centered at
  420 px display width. This is a documented exception to the private-art rule.
- Publication audit permits only that exact path/hash; all other private
  images, ROMs, BIOS files and generated players remain rejected/ignored.

## 2026-12-09 — Source publication

- First source push succeeded to `origin/main` at `fdf5e50`, retaining both
  project history and the remote's original README commit. Local main tracks
  origin/main. Final pre-push audit: 38 commits / 308 unique blobs, no findings.
  No GitHub Release, game executable or private tool pack was uploaded.

- Owner authorized source upload to Knakvocht/TheSims-BustinAgain. Its initial
  main branch contains only a README; preserve that commit when joining history.
- Added all-history path/binary/common-credential audit and four synthetic
  rejection tests. Initial check: 36 commits / 293 unique blobs, no findings.
- Broadened ignores for private game inputs, outputs, artwork and credentials.
  Retained full framework license/permissions texts and documented pinned source
  checkout/build steps. No original-project license was chosen on behalf of
  the owner; README states that reuse permission is not additionally granted.
- Publication is source only. Private offline tool pack, ROM-derived players,
  original game inputs, cover, saves and replay files remain local. Fresh-machine
  setup and the complete checkout build sequence remain unverified.

## 2026-12-09 — Faster local preparation

- Split translated code into 32 partitions and select up to eight compiler
  tasks according to CPU/available RAM; preserve original Release optimization.
- First cold build: 4m19s baseline -> 3m08s (27% less waiting). Its generated
  dispatch table is byte-identical to baseline and its BIOS-free strict replay
  matches all 1,326 frames, with zero fallback.
- Rejected a 2m19s lower-optimization experiment: exact replay passed, but the
  median headless game-process duration increased 7.2% (3.006 -> 3.222 s).
  No lower-optimization policy remains in project build scripts.
- Added per-build timing records and a strict alternating replay benchmark.
  Eight preparation, three staging, two icon and native settings tests pass.
  This does not resolve in-game transition lag or establish full gameplay parity.
- Final bundle cold build: 182.820 s (3m03s, 29% below the earlier 4m19s).
- Final strict alternating benchmark: all eight runs match 1,326 frames with
  zero fallback; median process duration 2.926 s reference vs 2.914 s candidate
  (no measured throughput regression). Cache reuse: 0.181 s, build log and
  timing record unchanged. Bundle remains at `out/local-recomp-dev`.

## 2026-12-09 — ROM-driven preparation

- Built a separate `SIMS_BOOTSTRAP_ONLY` frontend without generated game/runtime
  objects; audited its Ninja graph. Existing integrated players remain available.
- Implemented real ROM verification, shared rebuild-worker progress, offline
  relocated tools, recipe cache and atomic completion with runtime DLL hashes.
  Player data lives outside the cache; no original BIOS or ROM is packaged.
- First complete CLI preparation succeeded under ignored `out/local-recomp-dev`.
  Its native player matches all 1,326 doorway frames, zero fallback, BIOS-free:
  `out/local-prepared-player-regression/replay.log`. Cache reuse took 0.17 s
  in the CLI check and left its build log unchanged.
- Fixed two integration findings: GCC needs the staged sysroot, and recomp-ui
  only retains rebuild callbacks when its setup capability is enabled. The
  title keeps Home/Load ROM/Play instead of a redundant setup wizard.
- A second cold build completed through actual UI Play in 4m19s, overriding
  the engine's developer DLL-staging path with bundled tools. It automatically
  opened the rendered language menu. Its player also reproduces 1,326 frames:
  `out/local-ui-prepared-regression/replay.log`. This configure cache contains
  no C:/msys64 references. A cached CLI run completes in 0.17 s without building.
- Added the required GBA settings adapter: shared UI only owns persistence for
  SNES/Wii. The adapter uses the shared surgical INI writer, verifies its writes
  and preserves other sections. Its native INI contract test passes.
- Final GUI check: volume 100 -> 95 survives closing/reopening. A second Play
  launches the same cached player without changing build.log; native recorded
  arguments contain `--volume 95` and `--audio-rate 48000`. Diagnostics go under
  userdata, confirming the runtime receives the external player-data directory.
- Six synthetic preparation tests, three staging tests and two icon tests
  pass. The PowerShell bootstrap build wrapper succeeds. Full clean-machine
  validation, package-size reduction, cancellation and release licensing remain.

## 2026-12-09 — Aero launcher

- Follow-up after owner's resize report: fixed native tracking constraints and
  centralized maximize/restore via WM_SYSCOMMAND with physical normal bounds.
  Right-edge/corner resizing, enforced 760x500 minimum and restore after
  maximize pass in the actual window. Strict 1,326-frame replay still passes:
  `out/launcher-restore-fix-regression/replay.log`.
- Assessed GitHub readiness in PUBLICATION.md. Source publication can precede
  full gameplay parity after source/license/build preparation; current EXE
  contains translated game code and is not approved for redistribution.
  No remote, repository publication or release has been created.

- Replaced the dark appearance with sky gradients, glass buttons/bubbles,
  a matching titlebar and an actual MIT-licensed GitHub icon. Cover stays local.
- Explicit footer prompt without ROM: `Load a ROM to play`. Confirmed in a
  private player with an empty ROM path and no cached selection.
- Release qa-stop build passes; icon/staging tests pass (2 + 3). Aero build
  reproduces all 1,326 doorway frames, zero fallback, BIOS-free:
  `out/launcher-aero-accepted-regression/replay.log`. This does not resolve transition lag.
- Initial Aero pass: maximize/restore, titlebar movement and close observed;
  Play reaches language selection. Edge resize did not respond to automated
  drags and needs further investigation/manual checking.
- GitHub linking remains deferred. Physical Xbox navigation and alternate
  DPI/monitor configurations remain manual checks.

## 2026-12-08

- Owner confirms BIOS-free play works very well; individual manual checks were
  not enumerated. Requested launcher visual/usability work next.
- Owner rejected the first card-based visual pass and supplied a wireframe.
  Implemented the final scope around that drawing: full cover, narrow left
  rail, bottom-left Play/Load ROM and bottom-right settings gear. Existing
  display/audio/controls/save/mod widgets remain behind Settings.
- Removed the horizontal divider above the bottom bar at the owner's request.
- Fixed generated runtime ROM paths for Explorer/shortcut launch. Added local
  artwork conversion/staging and theme; no image/ROM/BIOS pixels enter Git.
- New `build-sims-launcher` built successfully. Its sketch-layout binary
  reproduced all 1,326 doorway frames in enforced BIOS-free qa-stop, zero
  fallback (`out/launcher-sketch-regression/replay.log`).
- Real-window checks: cover layout, settings gear, native ROM-picker open/cancel
  and correct prefilled ROM verification. Earlier same-widget test confirmed
  volume persistence, control editor and boot to language selection; final
  sketch launch check is recorded in TESTING.md. GitHub is deferred by owner;
  its control is intentionally inactive. No repository published.

- BIOS-free qa-stop player built at `build-sims-bios-free`: no generated retail
  BIOS linked, no BIOS build input. Native fresh boot passed 1,200 headless
  frames with zero fallback. Final player reproduced all 1,326 remaining
  doorway frames from segment 2/frame 602 without clocks, BIOS image, misses,
  interpreter instructions or healed code. Original hashes unchanged.
- Connected BIOS-free Halt/IntrWait/VBlankIntrWait to the existing native
  firmware ABI. Native IRQ/wait tests pass, also on the no-firmware build.
  BIOS-backed contract oracles: CpuFastSet 576 cases and math 1,064 cases pass.
- HLE/qa-stop build script now defaults to BIOS-free; `-WithBios` and LLE
  preserve optional original-BIOS references. Launch/timing/replay helpers
  support no BIOS. Correct runtime game.toml is staged beside the player.
- Original early recording is not fully qualified across backends: BIOS-boot
  snapshots need firmware, mid-chain clock mode rejects bootstrap deadlines,
  and segment-3 ordinary replay diverges at frame 1299 identically in the
  preserved BIOS-backed control (full CPU0 matches the BIOS-free failure).
  No replay hashes were weakened. Manual fresh game/launcher/audio/save testing
  of the BIOS-free player remains next. Existing user saves were not changed.

- Owner reports no meaningful additional transition improvement from the new
  audio/collision build. Do not equate zero interpreter work with smoother
  interactive play. Current priority is BIOS-free play, requested by owner.

- Added opt-in audio and collision IWRAM overlays, with verified rev0 ROM
  identity and 14 live entry-prefix checks. Generated game code stays ignored.
- Extended guarded native ARM LDRB/ASR handling to read only the five live
  shift-count bits. Fixed cold template lookup for this new mask. All opcode,
  register and control bits remain guarded; unsupported changes still fail.
- Candidate `build-sims-audio` matches the original 2,200-frame recording and
  the owner's 1,926-frame doorway recording at their reference clock targets:
  zero dispatch misses, zero interpreted instructions and zero healed code.
  AUD0 snapshot payloads match the reference at frames 650 through 654.
- Native RAM tests pass: 166 instruction cases, 960 ROM wait-state runs,
  67,584 live-parameter differential runs and 86,978 live-view comparisons.
- Existing `build-sims-hle` and `build-sims-baseline` remain unchanged.
  Separate `build-sims-qa` enforced acceptance passed both full recordings
  (2,200 and 1,926 frames, stop_on_miss=1, zero fallback). A fresh 300-frame
  headless boot also passed with zero fallback. Manual audio/doorway checks
  are next; recording coverage does not establish full-game completeness.

- The owner's two new normal-play recordings also replayed exactly without
  reference clock-target overrides: 2,005 reference frames and 1,926 decoder
  frames matched. Biker Bar doorway work has a measured normal-play result;
  other locations and remaining RAM coverage are still outstanding.
- Owner completed both normal-game measurement runs. Logs identify reference
  CSV `20261208-215835-258` and decoder CSV `20261208-215935-167`. Both contain
  three 1→20→1 cycles (outside Biker Bar / Biker Bar).
- Analyzed six non-overlapping ±30-frame windows per run (366 samples each):
  reference 46 intervals >25 ms, decoder zero; worst 37.0867 vs 20.3422 ms.
  ±15-frame sensitivity check likewise shows 38 vs zero intervals >25 ms.
  This supports improved frame consistency at this doorway; it does not
  measure exact map-loading/fade duration or qualify every location.
- Added reproducible CSV analysis with route/window checks. Next: investigate
  remaining RAM code coverage and later validate additional location pairs.
- Both new HLE players built successfully with runtime compilation disabled by
  default and passed full clock-aligned replay again. Actual runtime frame CSV
  callback tested with a matching 20-frame replay; manual doorway timing pending.
- Measured full 2,200-frame replay with no CPU sampling/phase profiling. All
  twelve runs (one warmup plus three measured runs per variant) matched all
  original fingerprints at the same clock targets. Medians: reference 14.080 s,
  reference without runtime compilation 13.453 s, decoder without runtime
  compilation 5.565 s. Scope is headless replay process time, not interactive
  map-load time, GPU rendering, FPS or frame pacing.
- Runtime compilation alone has no clearly isolated throughput benefit given
  the measured spread. Disabled compiler spawning by default as title policy;
  missing static code remains explicitly reported/interpreted. Development
  opt-in and upstream environment override remain available.
- Added reproducible replay benchmark and optional passive frame/scene CSV
  capture for ordinary gameplay. CSV smoke checks and PowerShell syntax passed.
- Next manual check: measure the same doorway three times in each newly built
  player with scripts/measure-transitions.ps1. This requires the owner's route
  and controller input. Coverage and normal-play timing remain incomplete.

## 2026-12-07

- Added opt-in replay clock capture/target synchronization. With the original
  reference's CPU-clock checkpoints, the decoder build reproduced all 2,200
  frames bit-identically, exit 0. No region hashes or guest instructions changed.
- Interpreter work fell from 27,373,212 to 15,218,599 instructions in that
  controlled replay (about 44.4% fewer interpreted instructions, not a measured
  frame-time improvement). Fourteen dispatch misses remain; zero healed code.
- Default diagnostic mode, target deadlines, duplicate HALT/frame boundaries,
  missing targets, overshoots and malformed schedules have focused C++ tests.
- Normal unsynchronized candidate replay still rejects frame 654. Keep the
  conservative default and decoder config opt-in pending ordinary-play timing
  and input/frame-phase qualification. Next: measure transition speed without
  sampling overhead, then inspect remaining RAM code coverage.

- Isolated first decoder replay failure: exact same state at frames 650–653;
  frame 654 differs in PC and three cycles. Running the candidate's single
  compiled BX LR makes its full CPU0 snapshot match the control exactly.
- Found a checkpoint granularity difference between per-instruction generated
  yield checks and the missing-code subtree bridge. Full replay still fails;
  next work is defining/testing consistent frame boundaries before enabling
  decoder AOT. No speculative runtime fix or weakened replay hash applied.

- Controlled replay: independent optimized HLE build without decoder mappings
  reproduced all 2,200 recorded frames exactly (exit 0). Decoder candidate
  reproducibly fails at frame 654. This establishes a regression associated
  with the new mappings, not merely an unverified cross-build warning.
- Restored conservative config as the default. Preserved decoder mappings in
  `config/sims_rev0_decoders_experimental.toml` for investigation. Existing
  `build-sims-hle` binary is still experimental; `build-sims-baseline` is the
  replay-validated reference. Neither binary was deleted.
- Added explicit config overrides and a replay CLI argument adapter. Next:
  compare native vs interpreter CPU state around frame 654 before enabling
  decoder AOT in normal builds again.

- Decoder candidate HLE build passed; replay matched 651 frames before a
  CPU-only mismatch at frame 654. Full replay validation failed, so runtime
  correctness and speed remain open. See TESTING.md for the attempted control.

- Analyzed owner's transition capture: 27,367,074 interpreted instructions,
  19 missing dispatch entries, failed runtime compilation, five frame hitches.
- Added reviewed static ROM-to-IWRAM mappings for background/tile-run decoders.
  Generated dispatch entries now cover the observed background-helper misses.
- Excluded local `recomp_cache/` from Git; it contains generated game code.
  Runtime performance/correctness of the decoder build remains unverified.

- Owner reports completing the first few missions, working controller input,
  and apparently correct live Discord stats/location display. Full progression
  and saved playtime remain unverified.
- Owner still reports slow transitions between locations.
- Both CMake Release builds used engine quick: `-O1`, development rings enabled.
  Added explicit `-BuildProfile release` support (`-O3`, rings disabled).
- Corrected `builtin_game_name`, which overrides the runtime window-title
  setting, to `The Sims Bustin' Again`.
- Added opt-in transition profiling with timestamped stdout/stderr logs and
  restoration of process environment settings. Runtime capture remains manual.
- LLE title build and optimized HLE release build succeeded. Script syntax and
  whitespace checks passed. In-game title and transition speed need owner testing.

## 2026-12-06

### Completed

- Inspected the initially empty project directory.
- Found the owner-supplied ROM under `ROM/`; it is ignored by Git.
- Verified size: 16 MiB.
- Verified SHA-1: `FB5662172FADEBF4577F6F6F163741FC041C11E6`.
- Verified this is the multilingual USA/Europe `rev0` target documented by
  `DaBrown95/tsbodp`.
- Reviewed GBARecomp's static-recompiler boundary, Windows setup path, BIOS
  requirements, architecture and license restrictions.
- Added the initial repository documentation and reproducibility scripts.
- Installed MSYS2 MinGW64 packages required by the current GBARecomp Windows
  player build: GCC/G++, CMake, Ninja and SDL2.
- Cloned GBARecomp with submodules at the local ignored path
  `external/gbarecomp`.
- Built `gba_recompile.exe` successfully with GNU 16.2 and Ninja.
- Verified the BIOS config against the local BIOS and generated 735 BIOS
  functions into ignored output.
- Ran an initial ROM analysis successfully: 12,172 discovered functions, 8
  generated C++ shards and 386 native-RAM-copy templates.
- Added a post-parity RecompLauncher packaging and achievements plan based on
  the current public SDK guide.
- Added the first conservative ROM identity config at
  `config/sims_rev0.toml`; it contains no unverified manual symbol seeds.
- Added `scripts/import-tsbodp-symbols.ps1`, importing 2,565 named ARM/Thumb
  entries from the matching `rev0` ROM map into ignored TSV output.
- Re-ran GBARecomp with those seeds: 20,380 functions were emitted, including
  863 entries not found by the unseeded walk. This is a coverage improvement,
  not a runtime-completeness claim.
- Added the initial CMake game host, runtime configuration and metadata-only
  `game_entry()` for the title.
- Configured the host successfully with MinGW64, Ninja, the supplied ROM and
  BIOS; GBARecomp generated 20,380 game functions and 735 BIOS functions.
- Built `build-sims/TheSimsBustinAgain.exe` successfully (233,367,462 bytes).
- Started the executable in an automated smoke test: SDL video/audio
  initialized and a 240x160 logical GBA viewport was created. The process was
  stopped intentionally; gameplay parity is not yet established.
- Project owner manually confirmed that the native launcher opens, the game
  starts from it, and an Xbox controller works in-game.
- Added an optional Windows Discord Rich Presence bridge using Discord IPC;
  it activates only when `SIMS_DISCORD_CLIENT_ID` is set and has no effect on
  normal startup when Discord is absent or unconfigured.
- Rebuilt the native executable successfully after adding the bridge.
- Added presence state tracking: it starts at `In launcher` and reads the
  decompilation's `g_scene_id` value (`0x03004334`) at the runtime frame seam.
  Until the scene-name table is verified, game states are reported as
  `At scene N` rather than guessed location names.

### Not yet tested

- BIOS boot, rendering, audio, input, saving, or gameplay parity.
- Discord Rich Presence display with a real application ID.

### Blockers

- MinGW tools are installed under MSYS2 but are not globally discoverable in a
  normal PowerShell session; builds must activate `C:\msys64\mingw64\bin` or
  use the MSYS2 shell.
- A compatible local GBA BIOS is required for runtime validation and must be
  supplied by the owner; it must never be committed.
- GBARecomp's beta status and game-specific host requirements need validation
  against this title before claiming suitability beyond Phase 1.

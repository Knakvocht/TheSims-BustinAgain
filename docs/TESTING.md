# Testing

## Title-screen wordmark (2026-12-10)

- `cmake --build build-sims-bios-free --target TheSimsBustinAgain --parallel 4`
  completed and linked the BIOS-free Windows game executable. The build emitted
  warnings from the existing stb_image header and an existing audio diagnostic
  variable; no build errors occurred. The local wordmark is present beside the
  executable.
- The launcher build and `stage-local-bundle.py` completed using the already
  staged TGA cover. The ignored offline bundle includes the local wordmark and
  source patch, while the ROM-derived game executable remains generated locally
  after selecting the owner's ROM.
- Earlier English and Dutch captures displayed the new logo and retained their
  original localized START prompts. A fresh capture after the last gradient
  color correction did not finish, so the latest backdrop change is not yet
  visually verified. No claim is made for all six languages or full gameplay.
- Owner's screenshot confirmed the previous menu correction removed the new
  wordmark from the title menu, leaving the original Sims logo. The overlay now
  retains the wordmark at a smaller size in the header above the menu options,
  using the observed menu flag at `0x03004360`. This new menu layout still needs
  visual verification in the live window.
- A later owner screenshot showed the original logo on the nested Options
  screen. The scene request word can change on submenu navigation; the overlay
  now follows the title scene sentinel alone and uses request words to choose
  the large title or compact menu logo. Rebuild and local bundle staging pass;
  the owner still needs to visually confirm the nested Options screen.

## Launcher window corners (2026-12-09)

- ROM-free launcher compiled and linked. Replaced only the executable in the
  existing local bundle, preserving the prepared game cache.
- Live Windows 11 check: all four outer corners visibly rounded; maximizing
  fills the screen and restoring returns to the previous 1100×880 window.
  Other Windows versions and DPI settings were not tested.

## Launcher GitHub link (2026-12-09)

- ROM-free frontend compiled and linked. Updated bundle executable matches the
  build hash; the bundle recipe hash stayed unchanged. Cached preparation reused
  the existing game build without compilation.
- GUI check: clicked the GitHub icon in the actual launcher; the default Opera
  window opened `Knakvocht/TheSims-BustinAgain`. The launcher was closed after
  the test. This checks desktop URL opening, not other browsers/OS versions.

## Esc menu Exit Game (2026-12-09)

- Reviewed runtime quit callback and normal exit/save flush path. Previously,
  the menu row was Android-only; the Windows title now registers the same action
  as **Exit Game**. Developer game build passes. Automated physical Esc/menu
  interaction remains unverified because the prior native key-injection smoke
  did not deliver inputs reliably; owner should check the live menu.
- Portable player built successfully in fresh cache
  `out/local-recomp-dev/userdata/cache/19f9688dd80893b25e61f440`.
  Strict BIOS-free qa-stop replay matched all 1,326 frames with zero fallback:
  `out/exit-menu-replay/replay.log`. Cached preparation reused this build in
  0.184 s without compilation. This recording does not exercise the menu row.

## Borderless game window (2026-12-09)

- Replaced the previous caption-color patch with a title-scoped SDL borderless
  window; the developer player rebuilds and links. On the actual Windows HWND,
  WS_CAPTION is absent and WM_NCHITTEST reports HTCAPTION for the top drag strip.
  A live screenshot showed the game image from the top edge with no caption or
  top-left default icon.
- The existing runtime UI code routes Esc to open its menu when closed and to
  Back/close when open. Automated key injection did not visibly advance the
  temporary test game, so physical Esc/menu behavior is still unverified.
  Alt+F4 closed the temporary test window. Resize/fullscreen need owner testing.
- Portable player preparation succeeded in a fresh cache at
  `out/local-recomp-dev/userdata/cache/4f4f6d9f0ab292800e28c442`.
  Strict BIOS-free qa-stop replay matches all 1,326 recorded frames with zero
  fallback: `out/borderless-replay/replay.log`. This validates the game path
  covered by the recording, not Esc or every mission.

## Native game window caption (2026-12-09)

- Scoped Windows DWM color calls compile and link in the developer game build.
  The locally prepared player was rebuilt in a new recipe cache at
  `out/local-recomp-dev/userdata/cache/2c1322678aaf484892234413`.
- A separate-data interactive smoke opened the actual native game window
  `The Sims Bustin' Again`; Windows accepted DWM attributes 34 (border),
  35 (caption) and 36 (text) with HRESULT 0 on that HWND. DwmGetWindowAttribute
  returned E_INVALIDARG for those write-only values, so no readback color
  assertion is claimed. User visual review remains useful.
- Strict BIOS-free qa-stop replay matched all 1,326 recorded frames with zero
  dispatch misses, interpreted instructions or healed code:
  `out/window-caption-replay/replay.log`. Launcher/gameplay input and physical
  window resize/fullscreen were not manually rechecked here.

## Local cleanup (2026-12-09)

- Planned deletions exclude tracked files and all saves/state/replays, ROM,
  BIOS, source and current bundle/tool/player paths. PowerShell checked all
  3,269 absolute target paths, directory reparse points, sizes and timestamps
  before deleting individual files. No running game/compiler was detected.
- Rehashed 30,546 retained files: zero missing/changed files. Current cartridge
  save matches its extra backup. All deletion targets are absent. Inventory
  completed without filesystem errors; see out/cleanup-verification.json.
- Real cached preparation: 0.190 s, successful reuse without recompilation.
  Strict BIOS-free qa-stop replay after cleanup: 1,326 exact frames, zero
  dispatch misses/interpreted/healed instructions, exit 0. Evidence:
  out/cleanup-check-replay/replay.log. Native test copies were removed after
  acceptance; logs, replay state and original recording remain available.
- No fresh compile was run: this would recreate the removed intermediates.
  Physical controller/Discord/manual gameplay were not repeated this session.

## Documentation layout (2026-12-09)

- All 18 project Markdown documents checked: 13 relative document/image links
  resolve, and README.md is the only Markdown file at the project root.
  The other 17 documents retain their content under docs/. The config change
  only updates a comment referring to test documentation; no runtime build
  or gameplay test was repeated for this documentation change.

## README readability (2026-12-09)

- Checked all eleven local document/image links in README and the preserved
  developer notes; all resolve. Build commands remain in DEVELOPMENT_NOTES.md.
  Reviewed public feature/release wording against recorded project status.
- Documentation only: no native build or additional gameplay validation.

## README cover (2026-12-09)

- Supplied PNG decodes with System.Drawing (1254x1254), copied without byte changes;
  SHA-256 d1d07b5db05224cde61e2b34c454b812e9fb7a717d0c00c1e8d92377a73fffb8.
  README uses its relative path at 420 px display width.
- Five publication-rule tests pass, including rejection of modified cover
  bytes and other PNG paths. The owner-authorized exception matches path/hash.
  No game/UI code changed; native compilation and gameplay were not repeated.

## Source publication (2026-12-09)

- Initial history audit including fetched GitHub README: 36 commits, 293 unique
  source blobs, no forbidden paths/binary/common-credential findings. This is
  not a complete rights or secret audit. Re-run after the final merge/commit.
- Four synthetic publication-rule tests pass: private paths/generated outputs,
  permitted sources/licenses, binary/private-key rejection and token detection.
- Existing preparation/staging/icon suites (8 + 3 + 2) and native settings
  contract pass. Publication changes do not modify native gameplay/UI code.
  No new native build or gameplay claim accompanies this source upload.
- Final pre-push audit: 38 commits / 308 unique blobs, no findings. The initial
  remote README commit is an ancestor of the published main; push succeeded
  at `fdf5e50` without force, with upstream tracking configured.

## Local preparation performance (2026-12-09)

- Baseline cold UI preparation: 4m19s, eight cartridge partitions/four jobs.
  First cold 32-partition/eight-job build: 188.002 s total, including 8.679 s
  configuration/generation and 178.936 s native compilation. Compiler cache
  off, original Release optimization retained. Timings are local single-run
  observations; the baseline comes from the earlier UI build.
- Final cold bundle build repeats the improvement: 182.820 s total, including
  8.544 s configuration/generation and 173.929 s native compilation.
  Evidence: `out/fast-preparation-final-build.log` and
  `out/local-recomp-dev/userdata/cache/6a6524e043861a849ca4ba16/preparation-timing.json`.
- Generated dispatch table is byte-identical to baseline. Strict BIOS-free
  qa-stop replay matches all 1,326 frames with zero misses/interpreted/healed
  instructions: `out/fast-preparation-o3-replay/replay.log`.
- Rejected cartridge-only lower-optimization experiment: 139.027 s cold build,
  eight exact replays passed, but three alternating timed pairs after a warmup
  gave reference median 3.006 s vs candidate 3.222 s (+7.2% process duration).
  Evidence: `out/preparation-throughput-o1/summary.json`. This headless benchmark
  does not measure rendered frame pacing or every gameplay path.
- `scripts/test-local-preparation.ps1` passes: eight preparation tests, three
  staging tests, two icon tests and the native INI/settings contract. Invalid
  partition count fails before output; CPU/RAM limits include unknown/low RAM.
  All reviewed runtime patches reapply idempotently.
- Final candidate vs original baseline: eight BIOS-free qa-stop replay runs
  each match all 1,326 frames with zero fallback. Three alternating timed pairs
  after a warmup yield median 2.926 s reference vs 2.914 s candidate (ratio
  0.9959); no measured headless throughput regression. Evidence:
  `out/preparation-throughput-final/summary.json` and its per-run replay logs.
- Final cache hit: 0.181 s, exit 0, unchanged build.log and timing timestamps:
  `out/fast-preparation-final-cache-hit.log`. The launcher UI was not repeated
  in this performance session; its worker/protocol/frontend are unchanged.

## Local preparation (2026-12-09)

- `SIMS_BOOTSTRAP_ONLY=ON` configured/built a separate 3 MB frontend without
  a ROM build input. Ninja graph contains no generated cartridge objects or
  GBA runtime.cpp. Real window opens without a ROM and shows the required
  missing-ROM prompt; native picker opens/cancels. Prefill test used an actual
  ROM path in the private rom.cfg (not an automated successful picker choice).
- First CLI native preparation used staged Python/CMake/Ninja/GCC and reviewed
  sources; no existing native player was a build input. A missing relocated
  sysroot failed loudly initially, then the explicit sysroot build succeeded.
  That native player matches 1,326 exact doorway frames under BIOS-free
  enforced qa-stop, no misses/interpreted/healed instructions:
  `out/local-prepared-player-regression/replay.log`.
- CLI cache-hit check: exit 0 in 0.17 s; build.log timestamp unchanged
  (`out/local-cache-hit-test.log`). Completion hashes cover the EXE and four
  runtime DLLs. A second cold UI build also overrides the engine's default
  developer DLL path; its configure cache has no C:/msys64 references.
- Actual UI Play now runs the shared worker with live Ninja completed/total
  progress. Cold build 00:39:30 -> 00:43:49 (4m19s) automatically opens the
  real language menu. That exact prepared EXE reproduces all 1,326 frames:
  `out/local-ui-prepared-regression/replay.log`, enforced BIOS-free qa-stop,
  zero fallback. Final CLI cache reuse: 0.17 s, unchanged build.log timestamp
  (`out/local-final-cache-hit-test.log`).
- GBA settings adapter native test passes against the actual shared INI writer:
  settings round-trip, sample rate/screen/fullscreen retained and unrelated
  KeyMap/Other sections preserved. Actual UI volume 100 -> 95 writes the
  expected userdata/config.ini on Quit. Reopening shows 95%; second GUI Play
  starts the same rendered language menu, build.log remains 201986 bytes with
  its 00:43:49 timestamp, and native recorded arguments carry `--volume 95`
  and `--audio-rate 48000`. Runtime diagnostics live in userdata/diagnostics.
  This verifies handoff/settings, not physical audio/controller/game completion.
- Synthetic tests (not substitute gameplay): 6 preparation tests, 3 launcher
  staging tests and 2 icon tests pass. PowerShell bootstrap build wrapper
  succeeds. Private owner cover is staged locally only; package artwork is
  excluded by default and an existing private-art folder requires an explicit
  flag before any staging mutation. No external publication, clean-machine or
  physical Xbox claim.
- The original integrated player's compatibility rebuild initially hit a
  Windows output-file lock: the prior review launcher was still open. No old
  executable was deleted; compilation itself reached linking. Closing that
  launcher normally resolved the lock; incremental retry succeeds:
  `out/integrated-launcher-compat-build-retry.log`.

## Aero window resize/restore repair (2026-12-09 follow-up)

- Incremental Release/qa-stop build succeeds (`out/launcher-restore-fix-build.log`).
  Its native, BIOS-free player matches all 1,326 doorway frames, zero misses,
  interpreted instructions or healed entries, exit 0:
  `out/launcher-restore-fix-regression/replay.log`.
- Actual window, private executable/save: right edge 1100x880 -> 1000x880;
  bottom-right corner -> enforced minimum 760x500; maximize -> 2560x1408
  monitor work area; restore -> exact 760x500 at original (730,264) position.
  Double-clicking the titlebar also maximizes; restored size remains tracked
  outside the state transition. The previous edge-drag failure is resolved in
  these cases. No game code or saves were changed.
- Computer-use rejects drag destinations outside the current captured bounds;
  that attempted outward drag was not a game failure and was not counted as
  a successful manual enlargement. Other DPI/monitor layouts remain untested.

## GitHub preparation check (2026-12-09)

- Enumerated tracked files and all reachable Git object paths. No ROM/BIOS,
  saves, cover raster files, generated-build directories or native binaries
  matched the checked filename categories. This inventory does not establish
  complete content/rights clearance. There is no remote or root project license.
- Read pinned framework LICENSE/PERMISSIONS and upstream README. Local EXE
  includes ROM-derived translated game code; a source repo and a binary release
  need separate preparation. No push/repository creation/release was attempted.

## Frutiger Aero launcher (2026-12-09)

- Latest Release/release/qa-stop BIOS-free executable builds successfully.
  Final window-control binary reproduces all 1,326 doorway frames, exact
  hashes, misses/interpreted/healed all zero, exit 0:
  `out/launcher-aero-accepted-regression/replay.log`.
- Icon rasterizer tests: 2 pass (real licensed path, deterministic BGRA TGA,
  alpha coverage/cutout and unsupported-command rejection). Staging tests:
  3 pass. Existing runtime patches reverse-check as already applied.
- Actual window, private copied executable and smoke.sav only: full cover,
  glossy buttons, GitHub silhouette, matching caption and settings page.
  Maximize reaches the 2560x1408 monitor work area; restore returns to
  1100x880 at its prior position. Earlier SDL-only maximize/restore failed;
  native tracking bounds plus explicit restore geometry fix that observed case.
  Minimize button invoked and window successfully reactivated.
  Dragging the titlebar moved the window by the requested 60x40 pixels.
  Play reached the rendered language-selection menu including Dutch; private
  smoke save only, then closed normally. No BIOS picker was needed.
- Separate private package with empty ROM path/no cached selection visibly
  shows `Load a ROM to play`; verified input shows `Ready to play`.
  Invalid-input wording is implemented but not yet checked in a real window.
- Other DPI settings, multiple monitors and physical Xbox navigation remain
  unverified. No new transition-performance improvement is claimed.
- Automated edge/corner drags did not change dimensions despite native hit
  handling. Manual edge resizing remains unresolved; do not report it as
  working. Maximize/restore and titlebar dragging were observed separately.

## Launcher wireframe implementation (2026-12-08)

- Built `build-sims-launcher`, Release/release/qa-stop, BIOS-free with reviewed
  decoder/audio/collision overlays. Final sketch shell replay: all 1,326
  doorway frames match with zero interpreter/healed/missing dispatch work,
  exit 0 (`out/launcher-sketch-regression/replay.log`).
- Computer-use checks on a private copied player/save under out/: main cover
  layout, Play/Load ROM/gear placement, native ROM-picker open and cancel,
  ROM remains verified after cancel, settings opened by the gear with no BIOS
  panel. The art is fitted without cropping or distortion.
  The new bottom-left Play button started the actual rendered language menu
  using the private smoke.sav; the game was then closed normally.
  Final cosmetic build passed and the divider-free bottom bar was visually
  checked in the actual build-sims-launcher executable, left open for review.
- Before the wireframe revision, the same native settings/model integration
  passed volume 100→95, close/reopen persistence, controls-page navigation and
  Play→rendered language-selection screen. Recorded launch args carried 95
  volume and an explicit empty BIOS despite a valid BIOS cache. Private
  `smoke.sav` only. That fresh GUI session replayed all 1,973 frames exactly,
  zero fallback (`out/launcher-native-boot-replay/replay.log`). These are widget/
  model checks, not owner approval of the superseded card layout.
- `scripts/test-launcher-staging.py`: three tests pass for rebasing paths with
  spaces/apostrophes/Unicode, rejecting wrong input hashes before output and
  preserving source/input bytes without copying a ROM. Actual staged nested
  ROM path also resolves to the supplied hash. PNG→TGA decoded pixels match.
- Eleven upstream theme parser fixtures pass via an ignored test-source copy
  whose Linux-only /tmp name is changed to a relative Windows temp filename.
  The unadapted fixture fails its temp-file case on Windows; no assertions or
  theme behavior were removed. Initial CMake PNG staging lacked Pillow in
  MSYS Python; resolved by converting once with the available Pillow Python
  and staging TGA through the standard library.
- Physical Xbox navigation, arbitrary resize/DPI layouts, save import/clear
  and owner acceptance of the wireframe implementation remain unverified.
  No new transition-performance improvement is claimed.

## BIOS-free player (2026-12-08)

- Built `build-sims-bios-free` with qa-stop/release/Release and the decoder,
  audio and collision metadata. GBARECOMP_BIOS is empty, source path is the
  deliberately empty build-local bios-free-no-firmware directory. Build graph
  contains no bios_recompiled.cpp, bios_dispatch_table.cpp or HAVE_BIOS_RECOMP.
  Startup confirms `bios_backend=HLE (no firmware image)` and stop_on_miss=1.
- Native fresh boot: 1,200 headless frames, no restored state, private save,
  exit 0, zero unmapped/IO errors and zero interpreter/healed/missing dispatch
  work (`out/bios-free-release-boot.log`). This does not exercise a window/controller.
- Final replay acceptance: owner's 20261208-215941 recording, starting at
  segment 2/frame 602, all 1,326 remaining frames matched exactly without
  clock targets or a BIOS image. Covers the recorded scene 1/20 transitions.
  `out/bios-free-release-doorway/replay.log`: enforced qa-stop, no-firmware
  banner, zero dispatch misses/interpreted instructions/healed code, exit 0.
- The first 600 fingerprinted frames of that session start inside firmware
  boot and are deliberately not counted as BIOS-free replay coverage.
- Native IRQ/wait regression suite passed both BIOS-backed and no-firmware
  linkage. Extends existing fixtures to no-image VBlankIntrWait/IntrWait and
  three ARM/Thumb/IME/CPSR Halt cases. Verifies wake/acknowledgement, flags,
  preserved registers/stacks and protected reads; no silent wait replacement.
  Reproduce with `powershell -File scripts/test-bios-services.ps1`, optionally
  adding `-BiosPath .\BIOS\gba_bios.bin` for the original-BIOS oracles.
- Local original-BIOS oracles passed: CpuFastSet 576 cases / 31,248 reference
  instructions, including two unsupported alignment declines; math 1,064
  cases / 124,226 instructions, zero failures. Firmware stays local.
- LLE plus BIOS-free CMake combination rejects with the expected error.
  Conflicting --bios-free/--bios flags reject explicitly. PowerShell syntax
  passes. Correct runtime settings are copied to the player directory.
- Retained failed experiments: full clock schedule with doorway segment 2
  rejects bootstrap frame 2; trimmed original schedule still rejects frame
  602. Mid-chain target mode remains unsupported. Ordinary original segment 3
  matches 96 frames then rejects CPU at 1299; preserved BIOS-backed qa-stop
  control rejects the same frame and has identical CPU0 and AUD0 snapshots.
  This is not a new BIOS-free-only CPU difference. Neither run counts as a
  replay pass; their logs are under out/bios-free-original-segment3 and
  out/bios-backed-original-segment3-control. Full older replay coverage is open.
- Manual BIOS-free launcher play, fresh/load game, music, controller, Discord,
  save/reload and later missions remain unverified. Cartridge progress was
  not modified: all automated player saves/states are under ignored out/.

## Guarded audio/collision AOT (2026-12-08)

- Candidate: `build-sims-audio`, Release/release/HLE, decoder config plus
  audio and collision experimental overlays, runtime recompilation OFF.
- Verified local ROM SHA-1 and snapshot identity; all 13 audio entry prefixes
  and the collision prefix match 16 original bytes. Wrong source mapping
  negative control rejected. Prefix equality is not full-body validation.
- `powershell -File scripts/test-native-ram.ps1`: passed. Includes 166
  instruction corpus cases, 960 cartridge wait-state runs and 67,584
  live-parameter interpreter comparisons (2,048 new LDRB/ASR runs across all
  32 counts, signed operands, flags, waits and region placements). Live RAM
  view tests pass 86,978 comparisons; template generation tests also pass.
- Cold lookup resets cache for every shift count. Changed fixed opcode,
  register/control fields are rejected, including unsupported LDRB shapes.
- Original recording: 2,200 frames match with `out/reference-frame-clocks.txt`;
  log `out/ram-cold-replay/replay.log`. Owner's decoder doorway recording:
  1,926 frames match with `out/decoder-doorway-clocks.txt`; log
  `out/doorway-ram-native/replay.log`. Both report FULLY_STATIC, zero dispatch
  misses, zero interpreted instructions, zero healed functions.
- Doorway clocks were captured with the preserved decoder executable, whose
  own replay matched all 1,926 frames (`out/doorway-clock-reference/replay.log`).
  Exact clock delivery is required for cross-build checkpoint comparison;
  no original state hash was changed or omitted.
- Exported AUD0 payloads at frames 650..654 match the saved reference byte
  for byte. Audio is not part of the ordinary replay fingerprints; this adds
  five state samples, not a listening test or a complete waveform comparison.
- Development sequence: metadata reduced 14 misses to three, then one
  converter miss; live ASR codegen exposed a separate cold lookup miss at
  0x030007DC. Fixed index lookup and strengthened cold-cache tests before
  obtaining zero fallback. Prior intermediate runs are not acceptance passes.
- `GBARECOMP_STRICT_STATIC=1` alone did not enforce abort in this pinned
  runtime. Only a built qa-stop player plus stop_on_miss=1 qualifies enforced
  acceptance. New `validate-static-replay.py` checks this and exact counters;
  its negative control rejects the successful HLE candidate log.
- Manual candidate music, input, Discord, saves and additional maps remain
  untested. Existing playable and reference executables are preserved.
- Separate Release/release/qa-stop build completed successfully. Enforced
  acceptance passed all 2,200 original and all 1,926 doorway frames, both
  with exact reference clocks and zero fallback. Logs:
  `out/qa-native-original/replay.log`, `out/qa-native-doorway/replay.log`.
  `validate-static-replay.py` returned success for both; actual startup audit
  confirms execution=qa-stop and stop_on_miss=1. Parser fixtures also reject
  missing replay success, nonzero interpreter work and duplicate summaries.
- Fresh headless boot (no restored checkpoint, private save, 300 frames)
  passed in qa-stop: zero misses/interpreted/healed instructions, exit 0,
  end_frame=300. Log `out/qa-native-cold-boot.log`. No window/audio playback
  or interactive input was exercised; this is a boot-path smoke test.

## Owner's normal-game Biker Bar captures (2026-12-08)

- Both new recordings replayed without clock-target overrides against their
  respective exact executables: reference all 2,005 frames matched; decoder all
  1,926 matched, both exit 0. Logs: `out/doorway-replay-reference-20261208/replay.log`
  and `out/doorway-replay-decoder-20261208/replay.log`. This validates reproduction
  of these normal-play sessions; it is not an independent hardware oracle.
- Confirmed build identity from adjacent stderr logs: reference uses 895 RAM
  templates; decoder uses 905. Both Release/HLE, development rings off, same
  720x480 output, OpenGL/AMD renderer and 48 kHz audio; runtime compilation off.
- Reference: `out/frame-timings/20261208-215835-258.csv`. Candidate:
  `out/frame-timings/20261208-215935-167.csv`. Matching route order in each:
  1→20→1 repeated three times. These are separate manual sessions, not identical
  input recordings or a statistically broad hardware benchmark.
- Measured host frame intervals in complete ±30-frame windows at each raw
  scene change (61 samples; six windows; 366 samples/build). No overlap, reset
  or missing-frame windows accepted. Threshold fixed at >25 ms.
- Reference transition frames: 1226,1331,1456,1615,1726,1868. Worst intervals:
  27.4815,33.0589,26.7651,34.2560,28.0209,37.0867 ms. Total above threshold: 46.
- Decoder transition frames: 1242,1338,1423,1545,1630,1769. Worst intervals:
  20.3422,18.6087,19.3336,18.6798,19.8061,18.6000 ms. Above threshold: zero.
- Cross-checked an independent PowerShell calculation with the Python analyzer.
  ±15-frame windows: reference 38 intervals >25 ms, decoder zero. A 45-frame
  radius correctly rejects overlap in this route; absent route 1↔49 rejects.
- Summary: `out/frame-timings/comparison-20261208.json`. Reproduce with
  `scripts/analyze-transitions.py --baseline <reference.csv> --candidate
  <decoder.csv> --outside 1 --inside 20 --radius 30 --output <summary.json>`.
- Reference 604 ms runtime hitch occurs at startup around frame 85/86, before
  gameplay route. CSV includes initial/exit intervals; excluded from doorway
  windows. Do not present full-session maxima as location-loading latency.
- The tested doorway's frame consistency improved. Exact map-load/fade duration,
  all locations, full progression and remaining interpreter coverage remain open.

## Replay performance and passive frame measurement (2026-12-08)

- Final reference and decoder player builds succeeded with upstream runtime
  compilation default FALSE. Both matched all 2,200 frames again using clock
  targets, without the environment override: runtime logs report `build default`,
  zero healed functions/calls and zero failed compile attempts. Remaining
  interpreted coverage is still reported (19 reference/14 decoder misses).
- Actual runtime frame callback smoke: exported CSV while replaying the first
  20 frames. All 20 fingerprints matched; at least 20 real callback rows were
  produced. This verifies integration, not visible gameplay timing.
- Benchmark output: `out/benchmark-20261208-full/{summary.json,measurements.csv}`.
  Measured child process only; player/save staging excluded. Private player and
  save per run; one warmup, then three measured runs in alternating order.
  No CPU sampler, device phase profiler or frame-state export. Strict original
  fingerprints and reference clock synchronization remain active in all runs.
- Reference: median 14.080 s (range 13.091–16.452 s); reference without runtime
  compilation: 13.453 s (13.345–17.382 s); decoder without runtime compilation:
  5.565 s (5.303–5.862 s). All 12 runs matched 2,200 frames. The decoder takes
  about 58.6% less process time than the no-compilation reference in this test.
  This includes startup, input replay and hash verification, and excludes GPU
  display/pacing. It is not a measured improvement of doorway wait times.
- A first benchmark wrapper missed upstream's STDOUT constant; fixed before
  timing. A segment-3-only trial rejected clock target 1202 on bootstrap; not
  counted. Used the full validated chain. Mid-chain clock synchronization
  remains an unsupported control-plane case and is not silently bypassed.
- Passive frame logger smoke passed: disabled mode opens no file, duplicate
  frame skipped, scene change captured, decreasing frame counter marked with
  `frame_reset=1`, no negative intervals. PowerShell syntax checks passed.
- Actual normal-game doorway CSV capture still requires manual controller
  testing. CSV intervals include normal pacing/rendering/recording and show raw
  scene IDs; they are not exact load-start/load-complete markers.

## Equal-clock decoder validation (2026-12-07)

- Rebuilt reference with a local diagnostic patch, captured its frame clocks
  while replaying the owner's session. Full reference replay still matched all
  2,200 frames. Schedule: `out/reference-frame-clocks.txt`; full log:
  `out/clock-reference-replay/replay.log`.
- Rebuilt decoder candidate; replay at those exact clock targets matched all
  2,200 recorded frames with unchanged CPU, RAM, IO, graphics and save hashes.
  Final confirmation: `out/clock-final-aligned/replay.log`, exit 0.
- Target synchronization defers an early checkpoint; it never restores,
  changes, ignores or rewrites a guest state/hash. Missing targets and crossed
  deadlines fail. Bootstrap and duplicate boundaries are handled explicitly.
- Negative control: same final executable, no clock-target option, still
  fails at 654 (`out/clock-final-ordinary/replay.log`, runtime exit 3). The
  original strict test has not been weakened.
- A first target-mode prototype rejected the bootstrap boundary; the next
  rejected an already-serviced HALT frame at 273. Fixed both control-plane
  cases and covered them in the standalone contract test.
- `powershell -File scripts/test-replay-clock.ps1`: passed default mode,
  valid schedule/deadline/duplicate handling and truncated-schedule rejection.
- Local runtime patch reverse-check/idempotence passed; it is preserved under
  `patches/` and applied by the native build script. Native HLE build passed.
- Counts in aligned run: 15,218,599 interpreted instructions, 14 dispatch
  misses, zero healed functions/calls, 79.81% native guest instructions. Control
  interpreted 27,373,212. Hardware SWI/DMA/tick counts agree. These are execution
  counts, not a transition wall-time benchmark. Full static qualification and
  normal-play timing remain outstanding.

## Frame-654 CPU boundary isolation (2026-12-07)

- Reran control and decoder replays with `--dump-frames 650-654` in private
  reproduction directories. Control again matched all 2,200 frames; decoder
  again failed at 654. Snapshots at 650, 651, 652 and 653 are byte-identical.
- At 654 all ARM registers/banked state/flags except PC match. PC differs by a
  return instruction (candidate 0x03003448; control 0x030034A0), not a contiguous
  byte offset. Candidate is three master cycles behind.
- Actual native single-step from candidate snapshot: one compiled BX LR,
  zero interpretation, zero misses. After stepping, complete CPU0 matches
  control. CPU0 mismatch check rejects unstepped candidate and accepts stepped
  candidate. This is not a pass of full-machine or full-session replay.
- Source review found generated per-instruction yield checks absent from the
  missing-code subtree loop, explaining different checkpoint boundaries.
  Experimental mappings remain disabled by default; no hash filtering added.

## Independent control comparison (2026-12-07)

- Built `build-sims-baseline` with HLE/release, zero decoder code-copy mappings,
  same original ROM/BIOS and unchanged gameplay source. Both identities verified.
- Replayed owner's four-segment session using a private player and copied save:
  all 2,200 frames reproduced bit-identically, exit 0. Log:
  `out/baseline-replay-ab/replay.log`.
- Repeated decoder candidate replay using corrected recorded arguments:
  same CPU-only divergence at frame 654, exit 3. Log:
  `out/candidate-replay-ab/replay.log`. Thus full-session regression persists
  with the adapter and does not occur in the independent control.
- Replay adapter regression check passed on actual recorded args: audio-rate
  48000, integer-scale 0, scanlines 0 and scanline-strength 35 all preserved.
- Normal HLE build also relinked successfully after config override support;
  PowerShell syntax check passed. Automatic comparisons do not verify perceived
  transition speed, all gameplay, or complete progression.

## Static decoder candidate (2026-12-07)

- Generation verified the supplied ROM and BIOS identities; two reviewed code
  copies accepted. ARM dispatch entries checked for decoder roots and six
  observed background helper misses. Optimized HLE build passed.
- Owner replay chain passed structural validation: four segments, 2,200 frames,
  no gaps and normal termination.
- Replay of the candidate matched 651 frames, then failed at frame 654 with
  CPU/call-stack differences; EWRAM, IWRAM, IO, VRAM, palette, OAM and save matched.
  This is a FAILED full-session regression test, not gameplay validation.
- The bundled replay runner dropped values for newer CLI flags (audio rate,
  integer scaling and scanlines). Retried directly with the recorded values in
  a private reproduction directory and separate save. No real save overwritten.
- A temporary decoder-interpreter hook was tried as a control; it diverged
  earlier at frame 465, including IO/VRAM. It is not equivalent to the original
  missing-dispatch path and does not establish a baseline. Hook removed.
- Logs are local under `out/decoder-replay/`; CPU-only divergence still needs
  investigation. Candidate remains experimental; original LLE build untouched.
  Owner should compare a normal launch and capture a fresh profile if testing.

## Transition performance and title validation (2026-12-07)

- Automated checks passed: LLE incremental build, optimized HLE release build,
  PowerShell syntax parsing for both scripts, and Git whitespace checks.
  HLE cache confirms `GBARECOMP_BUILD_PROFILE=release` and debug rings OFF;
  generated Ninja flags confirm `-O3`. No live transition timing was captured.
- Manual owner result: first few missions completed; Discord stats appear
  correct. Slow location transitions remain reproducible for the owner.
- Source/cache inspection: both previous builds used engine `quick`, `-O1`
  and enabled development rings despite CMake `Release`.
- Window-title source inspection: `builtin_game_name` takes precedence over
  `GBARECOMP_WINDOW_TITLE` in SDL window creation.
- Manual comparison: use the same save and location pair, compare the previous
  quick build with optimized HLE. Record seconds from leaving the first map
  until control returns, and repeat three times. Verify title, audio, input,
  Discord stats and save/load. No measured improvement is claimed yet.
- If still slow: run `.\scripts\profile-transitions.ps1`, cross the boundary
  several times, then close normally. Inspect `out/profiles/*.stderr.log` for
  `[sample]` and `[phase]` entries. The sampler is cumulative and device work
  may be charged to the current guest PC; use phase data alongside PC samples.

## Completed

- Repository inventory: passed; only the owner-supplied ROM was present.
- ROM file size: passed; 16 MiB.
- ROM SHA-1: passed; `FB5662172FADEBF4577F6F6F163741FC041C11E6`.
- BIOS SHA-1: passed; `300c20df6731a33952ded8c436f7f186d25d3492`.
- GBARecomp BIOS generation: passed; 735 BIOS functions emitted.
- GBARecomp conservative ROM analysis: passed; 12,173 functions emitted.
- GBARecomp seeded ROM analysis: passed; 20,380 functions emitted from 2,565
  reviewed-map symbol seeds.
- Host CMake configure: passed with MinGW64, Ninja, local ROM/BIOS and the
  seeded symbol TSV.
- Native host build: passed; `build-sims/TheSimsBustinAgain.exe` linked.
- Runtime smoke test: partially passed; SDL video/audio initialized and a
  240x160 logical viewport was created. The test was stopped intentionally
  before claiming boot or gameplay parity.
- Manual owner test: passed for launcher startup and in-game Xbox controller
  input. This result was reported by the project owner; detailed gameplay
  parity and save testing remain outstanding.
- Discord Rich Presence build test: passed; optional IPC bridge compiles into
  the native host. Display test is pending a project-owned Discord Application
  ID and a running Discord desktop client.
- Discord scene-state build test: passed; the host compiles the per-frame
  scene-reader. Live scene-ID-to-location mapping remains pending manual play.
- Toolchain discovery: passed; Git, PowerShell, MSYS2 MinGW64, CMake, Ninja,
  SDL2 and Visual Studio Build Tools 2022 are available.

## Commands

```powershell
powershell -File scripts\check-environment.ps1
powershell -File scripts\inspect-rom.ps1
```

Future tests must distinguish automated results, manual comparisons against a
trusted GBA reference, reverse-engineering assumptions, and untested paths.
No native runtime or gameplay claim is made until those tests exist.

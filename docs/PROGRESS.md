# Progress

## Linux launcher test (2026-12-16)

- Built the updated launcher from source on Linux and prepared the supported
  ROM in an isolated test directory. The native player started and displayed
  the custom title and main menu. Window maximize and restore worked.
- The initial test environment used Mesa llvmpipe. Menu frame pacing dropped
  to around 23–25 FPS in short runs with both custom and original title art.
  The subsequent Linux user report says the menu now runs smoothly. The cause
  of the earlier slowdown has not been established.
- The user's OpenGL output reports accelerated Intel RPL-U graphics on an
  i5-1335U. Physical controller, audio, save/load and the GitHub button still
  need explicit verification on that machine.

## Launcher development bundle refresh (2026-12-16)

- Restaged the Windows development bundle with the current launcher, source
  payload and approved title design inputs. A fresh ROM preparation completed,
  and a second run reused the prepared game. The two generated title resources
  match the previously accepted test resources by SHA-256. The existing save
  hash remained unchanged. Normal Play and visual confirmation remain pending.
- Linux shell and packaging scripts passed syntax checks on Windows. A Linux
  build and runtime test were pending on the Windows development machine.

## Playtest through the biker (2026-12-15)

- The owner reports playing through to the biker with no problems on the
  tested route. The release version, platform and exact scene were not specified
  in this update. Later progression remains unverified.

## Linux release automation planning (2026-12-15)

- Recorded the proposed GitHub Actions flow in `docs/LINUX_SETUP.md`: build
  the Linux bundle on Ubuntu 24.04 when a release is published, generate its
  SHA-256 checksum and attach both assets without replacing the Windows ZIP.
- The workflow is not implemented yet. The Linux packager requires two
  ignored title-art inputs that a clean Actions runner cannot access:
  `assets/branding/title-wordmark.png` and
  `assets/branding/title-clean-background.png`. Choose an authorized source
  for those files before enabling automated release builds.
- Confirm the runner's compiler/tool versions against
  `scripts/stage-linux-toolchain.py` and decide whether the separate Linux
  toolchain-source archive should also be regenerated for each release.

## Second-PC alpha.2 playtest

- I tested the published Windows alpha.2 release on a second PC. It works on
  the farm and shows the title screens correctly. I also confirmed that saving
  and loading work. The full game and later missions remain unverified.

## Git-free preparation fix

- A test PC's alpha.1 build log showed CMake failing because Git was absent
  while configuring the optional toml++ dependency. The development machine's
  installed Git had hidden this issue. ROM identification and code generation
  had already succeeded; the failure was not caused by the supplied ROM.
- Stage the exact toml++ v3.4.0 single-header file and MIT license alongside
  the game-build sources, verify both inputs by SHA-256, and explicitly disable
  CMake's Git package discovery during offline preparation. The matching
  upstream toml++ source was already provided in the alpha.1 toolchain sources.
- The alpha.2 candidate built successfully with a PATH containing only packaged
  tools and Windows System32 and with CMake Git discovery disabled. Its
  windowed startup showed the approved logo without runtime fault counters.
  I subsequently confirmed the corrected release works on the test PC.
- The actual alpha.2 ZIP was independently extracted and passed the same full
  preparation and 2,001-frame startup check under the no-Git configuration.

## Project storage cleanup

- Removed two disposable release test bundles and retained their 48 recording
  and save sidecars under `out/release-test-recordings`, verified by SHA-256.
  Deleted release packaging copies only after verifying all 63 source archives
  against the retained release ZIP, preserving 26 build logs and checking the
  original title artwork remains available. Removed compiler intermediates
  from three older replay test copies while retaining and hashing their players.
- The active `out/local-recomp-dev` installation and its preparation caches,
  the BIOS-free reference build, ROM, BIOS, saves, release ZIPs and recordings
  remain. Project size after cleanup was about 8.62 GB (8.03 GiB), measured
  without following directory junctions.

## First public alpha

- Published [v0.1.0-alpha.1](https://github.com/Knakvocht/TheSims-BustinAgain/releases/tag/v0.1.0-alpha.1)
  as a pre-release with the Windows launcher, separate toolchain sources and
  SHA-256 checksums. GitHub's uploaded asset digests matched the local files.
  The package includes the approved title design inputs; it contains no ROM,
  BIOS, save or prepared game executable.
- The alpha was tested on the development machine, including preparation from
  a separately extracted ZIP and the new title screen. A clean Windows machine,
  the full game, later missions and physical controller operation with the
  release package remain to be tested. Use a short extraction path.

## First alpha release preparation

- Assembled a ROM-free Windows launcher candidate from a clean copy of the
  committed project and pinned dependencies. The owner authorized shipping
  the supplied wordmark and cover together with the generated background
  design. Game title resources are generated locally from the player's ROM.
- A packaged launcher prepared a player from the supported ROM, and its
  2,001-frame windowed startup showed the custom splash with zero unmapped or
  unhandled IO accesses and no interpreted instructions or dispatch misses.
  A deeply nested test directory caused an archive-tool path error; a shorter
  location succeeded. A separate clean-machine test remains outstanding.
- The package inventory identifies the shipped MSYS2 component versions and
  their upstream source packages; the matching source archives and toml++
  source are supplied separately. Release archives exclude userdata, ROM,
  BIOS and generated game binaries. The player archive passed ZIP integrity,
  forbidden-path and sampled ROM-byte checks. These are not a complete rights
  audit or proof of full gameplay compatibility.
- Extracted the actual player ZIP to a separate directory and prepared the game
  through the packaged launcher. A 2,001-frame windowed startup showed the
  supplied logo, matched the approved splash-resource hash, and reported zero
  unmapped/IO accesses, misses and interpreted instructions.

## Native title integration: local work in progress

- The owner approved the cleaned-up title appearance for integration. The
  runtime integration under development accepts the exact supported ROM and
  optionally loads two private, locally staged native title resources. The
  original ROM file is not modified; missing resources fall back to the
  original title. The public alpha now supplies the required design inputs.
- The first storage candidate intersected the startup EWRAM image and caused
  54 unmapped audio reads. The current candidate at `0xfe2808` is outside
  that copy; an aligned ROM-word scan finds no values into its full range.
  This scan cannot rule out computed references. A windowed 2,001-frame
  startup of a freshly prepared player reported zero unmapped accesses,
  unhandled IO, dispatch misses and interpreted instructions.
- Title inputs can now be extracted from the verified ROM using bundled Python.
  A local encoder combines them with the private wordmark and clean-background
  design. Both results match the approved local prototype byte for byte.
  Preparation checks its cache and can regenerate damaged resources. The
  launcher passes the local cache location to the game.
- An isolated clean preparation produced a player after repairing a previously
  missing allowlist of seven MIT-licensed recomp-ui build images. The compiled
  launcher `--prepare-only` path reused that player. The fresh player showed
  the splash, and scripted navigation plus visual captures showed the final
  small logo and translated text in the root menu and Options in all six
  languages. The original 1,326-frame replay matches with title resources absent;
  it rejects the branded copy because the patched in-memory ROM hash differs.
- Owner art and game-derived resources are not committed. The public alpha
  includes the authorized owner design inputs; locally generated game-derived
  resources stay private. Without the inputs the original title is used.
  Full launcher Play-to-game
  interaction, physical controller testing, resized windows and comprehensive
  gameplay remain outstanding. A copied save loaded successfully, and one
  gameplay screenshot was pixel-identical with and without the new title
  resources. A newly recorded branded boot-to-gameplay session replayed all
  2,399 frames exactly; this is not a full gameplay comparison.

## Small logo speck cleanup

- In the isolated 64×64 menu resource only, suppressed very low-coverage
  downsampled alpha and mapped dark, unoccupied pixels near the logo to the
  original menu's neutral dark palette color. This removes colored near-black
  dots while leaving stronger wordmark coverage intact. The splash resource's
  SHA-256 remained unchanged from the prior version.
- Rebuilt the isolated resources and observed the English menu in the probe.
  The owner responded enthusiastically to the new result. Capture:
  `out/title-screen-study/logo-menu-speck-cleaned.jpg`. This remains a private
  probe; Options, other languages, transition frames, release integration and
  full gameplay have not been retested for this exact revision.

## Small menu background transition

- Continued the isolated small-logo experiment by recovering dark pixels in
  the bottom six resource rows when at least four of six localized source
  images agree. This replaces the flat rectangle edge with original texture;
  agreement alone is not proof of every hidden background pixel.
- The updated English main-menu screenshot is
  `out/title-screen-study/logo-menu-seam-v3.jpg`. The candidate remains local;
  Options, other languages and transition frames must be rechecked.

## Small title logo noise cleanup probe

- For the isolated 64×64 menu resource, used pixels from the decoded original
  menu base background instead of the locale-recovery heuristic, disabled
  background dithering, and removed source-logo alpha below 24/255. The large
  splash generation is unchanged. This reduces isolated speckles and dark
  strokes in the visually inspected English main menu.
- The updated game was launched with a separate test save; screenshot:
  `out/title-screen-study/logo-menu-clean.jpg`. Options, other languages,
  transitions and visual acceptance remain to be checked for this revision.

## Native title logo: language check

- I accepted the latest English splash and changed the probe to Dutch and
  French for menu inspection. The new small logo and translated labels appeared
  in both. Subtle dark streaks remain under the small logo. English Options was
  also checked. German, Italian and Spanish look the same in the main menu and
  Options. Transition frames and full gameplay remain outstanding.

## Native title background side-seam probe

- Adjusted the isolated resource generator to blend the left/right boundary
  against the original background at the same coordinates (with a guard to
  avoid taking clearly logo-colored original pixels). Captured a new splash at
  `out/title-screen-study/logo-background-seam-v2.png`.
- On the 200 sampled side-boundary pixels from y=20..119, mean summed absolute
  RGB difference from the captured original layer fell from 13.03 to 0.38;
  maximum fell from 58 to 2. This only measures the selected boundary, not the
  whole image, all languages, animation or the shared menu resource.

## Native title background dithering probe

- Applied ordered palette dithering to background pixels with low wordmark
  coverage in the isolated 8bpp encoder; the wordmark itself is not dithered.
  Captured 2,000 BIOS-free GPU frames with the isolated save. The result is a
  subjective visual candidate, not an exact recovery of the original gradient.
- The updated splash capture is `out/title-screen-study/logo-background-dithered.png`.
  Menu/Options and other languages in this revision remain unverified.

## Native title background: locale recovery experiment

- The isolated encoder now compares the six original locale patches with a
  clean-background estimate and reuses matching pixels when at least two
  variants agree and the color is close to that estimate. It then composes the
  supplied wordmark and blends the patch boundary. The heuristic selected
  8,142 splash and 2,672 menu pixels before blending/composition; agreement is
  not proof that all selected pixels are original background.
- Ran a 2,000-frame BIOS-free GPU capture with a test save and zero reported
  static dispatch misses. See `logo-background-recovered.png`. The English
  splash is the only visually reviewed screen for this revision; remnants,
  menu/Options, other languages and transitions remain unverified.

## Native title background smoothing probe

- Applied a small weighted neighborhood to the generated clean background
  before palette conversion, while leaving the supplied wordmark sampling and
  placement unchanged. Rebuilt isolated local resources and captured the
  BIOS-free splash after 2,000 frames. Some pixel steps remain at 240×160;
  the owner has not yet assessed this revision. Menu/Options and other
  languages in this revision remain unverified.

## Native title background: blended concept probe

- Replaced the row-by-row interpolation that caused visible stripes with a
  generated clean-background concept, blended toward the original BG pixels
  immediately outside the title patch. The supplied transparent wordmark is
  composited in the same position; this remains a 5-bit palette approximation.
- Ran a 2,000-frame BIOS-free splash capture with the isolated save and GPU;
  `out/title-screen-study/logo-background-blended.png` shows fewer obvious
  horizontal stripes. It is an approximation, not an original-pixel recovery.
  Menu/Options and other languages in this revision remain unverified.

## Native title background reconstruction attempt

- Replaced the generated full-screen art in the isolated resource generator
  with the owner's transparent wordmark and an interpolated background based
  on the original screen pixels immediately beside the logo rectangle. The
  logo position remains centered, with 84×84 splash and 48×48 menu sampling.
- The BIOS-free isolated game loaded the new resources and produced a 2,000
  frame splash capture with zero static dispatch misses. Visual inspection
  shows visible horizontal banding / an artificial area in the reconstructed
  background, so the owner request to match the background is not complete.
  The menu resource has not yet been visually reviewed in this revision.

## Native title logo concept probe

- Converted the two owner-approved generated concepts into local 8bpp resource
  experiments using captured English palettes. An isolated BIOS-free player
  loads them via process-local ROM preparation. A 2,000-frame splash capture
  succeeded with zero dispatch misses; original ROM SHA-1 remained unchanged.
- After the owner reported clipping, adjusted the sample scale to 90% and moved
  it down by 7 native pixels on the splash and 4 on the menu. A new splash
  capture and an Options view show the adjusted logo; dark pixel artifacts are
  visible around the smaller logo. This is a private visual experiment using
  generated approximations, not a finished replacement or a production build.
- English splash and Options were observed. Other languages, detailed frame
  transitions, full gameplay, user-save preservation and storage safety remain
  unverified. Keep the existing working launcher and game unchanged.

## Title artwork concepts

- Generated separate 1536×1024 visual concepts for the splash and the shared
  menu/Options background, stored locally under `out/title-screen-study/native-route`
  as `title-splash-concept.png` and `title-menu-concept.png`. They are generated
  approximations, not original-pixel-preserving GBA resources. The actual logo
  conversion and integration into the game remain outstanding.

## Native title fallback fixture

- Implemented and tested a missing-diagnostic-assets fallback in the isolated
  runtime fixture. It leaves the image and effective identity unchanged. This
  behavior is not yet integrated into the launcher or production player.
- The 29 possible tail references are outside the partial decompilation's
  known function ranges; their meanings and tail safety remain unresolved.

## Title wordmark palette inspection

- Compared 54,181 regularly sampled near-opaque source wordmark pixels against
  the captured English splash and menu palettes. 50,683 samples were within a
  Euclidean distance of four in 5-bit RGB in each capture. This is a rough
  source-color diagnostic only: edge blending, downscaling, palette sharing and
  transitions require validation before drawing any quality conclusion.
- No final replacement graphics or game integration were produced in this
  pass. The white/gray resource remains a diagnostic probe.

## Native title probe: owner Options check

- The owner confirmed the synthetic patch is also visible in Options and
  provided a screenshot. Splash, main menu and Options have now been observed
  in English using the native resource probe. Actual logo/background artwork,
  transitions, other languages and storage-safety audit remain outstanding.

## Native title probe: main menu

- In the isolated game, Return opened the English main menu and the smaller
  synthetic background patch appeared above the original dynamic menu. This
  confirms the selected resource is visible on the splash and main menu.
- Automated Down presses did not move the selection in this session; Options,
  all other languages and transition frames remain untested. No conclusion
  about physical controller behavior can be drawn from that automation result.

## Isolated native title loading game probe

- Compiled an isolated game entry with the synthetic title resource callback
  and linked `out/title-screen-study/TheSimsTitleProbe.exe` against retained
  native game objects. This is a private diagnostic executable, not a release.
- Ran a 2,000-frame BIOS-free GPU windowed capture with a separate test save.
  The START screen shows a white rectangular test tile region and the original
  dynamic START prompt; the runtime reports the prepared image and no dispatch
  misses or interpreted instructions. The original ROM SHA-1 remained intact.
- Main-menu/Options navigation, other languages, transition frames, candidate
  storage safety, replacement artwork and save behavior are not yet verified.
  An earlier `--help` invocation unexpectedly opened the game with default
  settings and was interrupted; its save path was not explicitly isolated, so
  do not claim that session verified preservation of the regular save.

## Native title runtime preparation probe

- Built and ran an isolated standalone C++ probe using the actual GBARecomp
  ROM-data preparation function and the owner ROM. Synthetic resources and all
  language pointers were staged in memory, effective identity updated and the
  original ROM verified unchanged. This is not a game build; guest loader,
  actual images, candidate storage safety and visual transitions remain open.

## Native title resource layout prototype

- Prepared a local synthetic uncompressed resource probe and checked all 18
  language table entries against the in-memory resource structures. This is
  an offline layout check only; no player was built and no title was rendered.
  Candidate storage safety, replacement art and guest loading remain open.

## Title resource storage investigation

- Verified the owner ROM SHA-1 and read all three six-entry title pointer
  tables. Menu and Options point to the same six image resources. A read-only
  local inspection found 143,252 aligned zero bytes at the end of the image;
  one uncompressed 14×14 splash resource and one 8×8 menu resource require
  17,176 bytes including headers/maps. This only establishes capacity: zeros
  do not prove the area is unused or safe for generated code and ROM mappings.
- Original assets and ROM were not modified. Asset preparation, memory usage,
  reference audit and title-specific loading tests remain outstanding.

## ROM-data test follow-up

- Built and ran upstream `mod_rom_data_tests` successfully outside the sandbox;
  sandboxed compiler and executable exited without diagnostics. This resolves
  the generic fixture test issue, but title-specific resources, artwork and a
  testable game build remain outstanding.

## Title-screen plan (2026-12-12)

- Added `docs/TITLE_SCREEN_PLAN.md` with graphics, resource placement,
  process-local loading, transition/language verification and manual acceptance
  gates. Re-ran nine prior ROM extraction comparisons successfully.
- The targeted upstream ROM-data test did not build in this session: CMake
  reconfiguration stalled after detection of previously cleaned generated
  files; a direct compiler invocation failed without a diagnostic. No new game
  executable or title replacement is available yet.

## Native title resource preparation

- Analyzed a potential uncompressed tile layout using the captured Dutch VRAM.
  The candidate splash range is `0x3900..0x69ff`, the root-menu range is
  `0x7d40..0x8d3f`, and Options is `0x47c0..0x57bf`, relative to VRAM. A scan
  of enabled other backgrounds' visible 30×20 tilemaps found no tile-data
  overlap in these three snapshots. This is not a full memory-safety proof:
  offscreen tiles, sprites, palette use and transition frames remain unchecked.
- The existing ROM bus override supports 16/32-bit reads but the 8-bit path
  also needs review before considering injection. Replacement artwork and a
  testable native player have not been built.

## Title background concept (2026-12-12)

- Generated a visual concept of the splash background without the old logo.
  This generated image is an approximation, not the original pixel data or a
  production-ready game asset. The native replacement remains unimplemented.
- Compared all six decoded language images: 5,618 of 12,544 splash pixels and
  1,749 of 4,096 menu pixels have identical RGB values across all six images.
  Identical colors alone do not prove that a pixel is background; further
  reconstruction and visual verification are required.

## 2026-12-10 — Title-screen background investigation

- Disabled the experimental host overlay again after the owner screenshot
  showed a large black game area with the logo in the wrong composition. The
  previous 240×160 captures did not reveal the resized-window failure.
- Rebuilt the BIOS-free executable without `SIMS_TITLE_OVERLAY`. Headless
  captures at 240×160 and 720×480 now show the original GBA splash/background
  with no black overlay; this safe build does not yet include the new logo.
- Next: identify the title logo/background in the GBA-rendered layers and make
  a source-level replacement that leaves the original menu pipeline intact.
  No overlay is enabled in the current build while this is investigated.

## 2026-12-11 — Title logo rollback and next investigation

- Confirmed the recent host-composited logo attempts do not satisfy the request:
  the owner observed the old logo/menu underneath or an oversized black region.
  The host overlay remains disabled; no new logo replacement is claimed.
- Kept the restored original-logo build and baseline captures at
  `out/title-screen-study/rollback-240` and `rollback-720`.
- Source inspection found a practical diagnostic route: `GbaNativeDrawFrame`
  captures per-line display registers, palette, OAM and VRAM deltas. Next session
  should use this data to identify the GBA background/sprite layer that owns the
  splash logo, then trace its initializer/resource in `external/tsbodp`.
- Temporary image-only captures from failed host-render experiments were
  removed. Logs, source, saves and rollback captures were retained.
- Build status: BIOS-free game executable had already been rebuilt successfully
  with the overlay disabled. No additional build or live GUI test was run during
  this documentation/cleanup pass.

## 2026-12-12 — Native title rendering routes investigated

- Confirmed the old SDL title patch ran in `HostWindow::present`, after game
  composition; it is unsuitable and remains disabled.
- Identified two possible lower-level routes in the pinned runtime: replace the
  logo's original GBA tile/resource data, or use the PPU's bounded screen
  overlay. The latter is only 64×64 native pixels and composites over guest BGs
  before OBJ sprites, so it may obscure dynamic BG text and cannot remove a
  logo baked into the background. Neither route is implemented or validated.
- `GbaNativeDrawFrame` contains per-line display registers, palette, OAM and
  VRAM deltas. Next: capture/reconstruct these for splash, root menu and
  Options, then trace the actual logo resource before choosing a route.
- Matching decomp source separates root-menu content partly by layer:
  `scene_default_menu_initialize.c` loads a background resource on BG2 and
  draws translated menu rows onto BG0. This is a candidate separation boundary,
  not proof that the logo is in that BG2 resource. The splash resource and
  initializer are still unidentified.
- No source/runtime code or build changed in this investigation. The original
  logo remains in the known-good build.

## 2026-12-12 — Native background layer confirmed

- Used the existing development build's TCP interface and a dedicated isolated
  save to capture the French splash, root menu and Options in a live game run.
  The user's regular save and ROM were not modified.
- Captured PPU state, VRAM, palette and OAM for each screen. Independently
  decoded the visible text BGs from their 8bpp tilemaps/tiles and matched the
  resulting images to the screenshots.
- Confirmed the logo and gradient share a native GBA background layer: BG2 on
  the splash; BG1 on the root menu and Options. Dynamic prompt/menu text is BG0;
  menu button artwork is a separate BG2 on the menus. Thus native replacement
  is feasible without baking menu text/buttons into a static image.
- The old logo is part of the background artwork, not a standalone sprite.
  Exact ROM resources, cleanup of pixels beneath the old logo and all language
  variants are not mapped yet. No game code, ROM or user asset was changed.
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
- Updated README links and the decoder-config test reference. No native source
  changed.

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

- I did not notice a meaningful additional transition improvement from the new
  audio/collision build. Do not equate zero interpreter work with smoother
  interactive play. My current priority is BIOS-free play.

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

- I completed the first few missions, confirmed controller input works and
  found that live Discord stats and location display appear correct. Full
  progression and saved playtime remain unverified.
- I still experience slow transitions between locations.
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
- A compatible local GBA BIOS is required for runtime validation. I supply it
  locally; it must never be committed.
- GBARecomp's beta status and game-specific host requirements need validation
  against this title before claiming suitability beyond Phase 1.

## 2026-12-12 — Source/resource trace continued

- Captured and decoded the title art in isolated language runs. French, Dutch,
  English, German, Italian and Spanish title/root captures were inspected; not
  every language was captured at every menu state.
- Traced the splash base resource to `0x08FC7210` with six language-specific
  14×14-tile images. Traced the root-menu/Options base to shared address
  `0x08FA3CC0`; both screens share the same six language-specific 8×8-tile
  images. Captured BG maps and pixels confirm the Options screen does include
  the old logo; an earlier visual reading that it did not was incorrect.
- The language images are opaque patches containing both logo and local
  gradient. The 30×20 base background resource is loaded first, but its pixels
  are covered inside the patches; decoding confirms those base-map regions
  are flat `RGB(16,16,16)`, not a clean gradient. Added a local codec-3 decoder
  and reconstructed base-plus-language BG images; they match available live
  captures with zero differing pixels. Exact hidden pixels beneath the old
  logos are absent, so a visually matched background patch must be reconstructed
  from the six locale variants and surrounding background. No game code or ROM
  bytes were changed.
- Next: make an offline-only clean-background/logo mock-up at 112×112 for the
  splash and 64×64 for the shared menu/Options image. Review background and
  palette fit before choosing any runtime injection approach.
- Feasibility is established for a native GBA background-resource change that
  keeps menu labels, buttons, and input dynamically rendered. No ROM, source
  game code, or runtime behavior was changed. The development process exited
  normally and used an isolated save path.

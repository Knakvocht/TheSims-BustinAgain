# Changelog

## v0.3.1

- The 50 achievements are live in RecompLauncher.
- Smaller downloads and a faster first preparation. The release now carries the
  ROM-independent part of the game already compiled and only the tools that the
  remaining local build needs.
- Preparation uses more processor cores, at a lower priority so other programs
  stay responsive.

## v0.3.0-alpha.1

- Added RecompLauncher achievement support with 50 goals. The list is still a
  draft, so goals reached now are not awarded and are not added afterwards.
- The custom title screen, saves, settings, mods and Discord Rich Presence are
  unchanged. The game is prepared once more after updating.
- Linux preparation no longer needs Git on the PC, and updating the package
  now always prepares the new version instead of keeping the previous one. Folder names with
  spaces now work.

## Unreleased — documentation

- Refreshed the roadmap, launcher and title-screen notes to reflect published
  alpha releases and the latest manual playtest.

## Unreleased — documentation

- Recorded the successful second-PC Windows save/load playtest and refreshed
  the roadmap and remaining validation priorities.

## v0.1.0-alpha.2

- Include the pinned toml++ header and license so preparation does not require
  Git or an external download. The first alpha could fail during configuration
  on a PC without Git.

## v0.1.0-alpha.1

- Prepared the first Windows x64 alpha package with the launcher, local ROM
  preparation and owner-supplied title design inputs. The ROM and BIOS are
  not distributed. Includes corresponding toolchain source archives separately.

## Unreleased — local title preparation

- Added local extraction and generation of native title resources from the
  supported ROM and private design inputs, with cache validation and fallback.
  This remains under integration testing and is not a distributable release.
- Included seven required, MIT-licensed recomp-ui build assets in isolated
  source staging; original game assets remain excluded.

## Unreleased — 2026-12-10

- Disabled the experimental host-drawn title logo after the owner's resized
  window showed a large black play area. A source-level GBA background/logo
  replacement remains under investigation.
## Unreleased — 2026-12-09

- Rounded the custom Windows launcher's outer corners to match its glass
  buttons; Windows keeps maximized corners square.

- Connected the launcher's GitHub icon to the owner's repository and verified
  the page opens in the default browser.

- Added **Exit Game** to this title's Esc menu on Windows, using the existing
  two-select quit action and normal save/exit path.

- Removed the native game's Windows caption. The game's existing Esc menu
  remains available, and the borderless window keeps drag/resize hit tests.

- Reclaimed 8.124 GiB of local duplicate test binaries and regenerable build
  output, retaining current tools/players, all private inputs and recorded
  diagnostics. Verified preserved-file hashes, cached Play preparation and
  a strict post-cleanup gameplay replay.

- Moved project documentation into docs/ at the owner's request, leaving only
  the player-facing README at the repository root. Updated document links.

- Rewrote the README for players in plain English, with clear development and
  download status. Moved detailed build/diagnostic instructions to developer notes.

- Added the owner-supplied project cover to the README at the owner's explicit
  request, with a path/hash-specific publication exception and artwork notice.

- Prepared the owner-authorized source publication: history audit and rejection
  tests, stronger private-file ignores, pinned checkout instructions and full
  framework license/permissions notices. No game/tool-pack release is included.

- Reduced local preparation time using smaller generated source partitions
  and CPU/memory-aware compilation, retaining Release optimization. Added
  build timing records, scheduling checks and strict replay benchmarking.

- Added a ROM-free frontend and offline local static recompilation pipeline,
  including verified selected-ROM staging, real build progress, versioned
  caches, completion hashes, concurrent-build lock and separate player data.
  Added development tool/source staging and a PowerShell build wrapper.

- Fixed Aero edge/corner resize constraints and preserved normal window bounds
  across native maximize/restore commands, including titlebar double-clicks.
- Documented source-only GitHub readiness separately from the current local
  EXE, which contains translated game code. No repository was published.

- Added Frutiger Aero gradients, glossy controls, bubbles and matching native
  window chrome to the launcher. Added a licensed GitHub icon and offline
  conversion without extra build dependencies.
- Added explicit missing-ROM and invalid-ROM footer guidance.

## Unreleased — 2026-12-08

- Implemented the owner's launcher wireframe with full cover, narrow rail,
  bottom Play/ROM actions and settings gear backed by real shared controls.
- Added local artwork/theme staging, verified/rebased runtime input paths and
  BIOS-picker visibility policy for native packages. Preserved existing players.

- Added BIOS-free build/launch support without generated retail firmware,
  preserving optional BIOS-backed references. Connected existing native wait
  services and added no-image regression coverage. Passed 1,200-frame boot and
  1,326 exact doorway replay frames with enforced zero fallback.
- Added explicit BIOS-free replay acceptance, optional BIOS launch/timing
  arguments and correct runtime configuration staging. Transition performance
  remains unresolved according to the owner's latest play test.

- Added reviewed opt-in audio/collision RAM metadata and native support for
  self-modified ARM LDRB/ASR counts with fixed-bit guards and cold dispatch
  lookup. Both tested recordings now match with zero interpreter work.
- Added RAM placement checks, targeted native tests, qa-stop build support,
  strict replay acceptance checks and reproducible engine/ARM-core patches.
- Passed enforced zero-fallback acceptance for both recordings and a fresh
  300-frame headless boot; manual play of this candidate remains pending.

- Analyzed owner's six doorway transitions per build and confirmed lower
  frame gaps for scene 1↔20. Added repeatable CSV analysis with overlap/reset
  rejection and kept startup/shutdown gaps separate from gameplay results.
- Added repeatable headless replay benchmark with warmups, alternating trial
  order, executable identities and mandatory replay verification.
- Disabled runtime compiler spawning by default; retained explicit development
  opt-in, loud fallback coverage and existing hardware semantics.
- Added optional passive frame/scene CSV logging and a normal-game measurement
  script to investigate doorway stalls without CPU sampling.

## Unreleased — 2026-12-07

- Added opt-in, exact-clock replay synchronization and validated all 2,200
  captured frames with decoder AOT while retaining the unsynchronized failure.
- Added schedule contract tests and reproducible application of the local
  runtime instrumentation patch; ordinary launches leave this mode disabled.

- Added read-only v7 snapshot section/register comparison and isolated the first
  decoder replay failure to a BX LR frame-capture boundary using native stepping.

- Isolated decoder mappings in an experimental config after controlled replay
  proved a regression; restored conservative default and kept both builds.
- Added config overrides for independent builds and a replay argument adapter.

- Added reviewed static IWRAM mappings for background and tile-run decoders
  after examining owner-captured missing dispatch entries.
- Ignored runtime-generated recompilation cache files.

- Corrected the game window title to The Sims Bustin' Again.
- Exposed the engine quick/release build policy in the native build script.
- Added an opt-in transition profiling script with local, timestamped logs.
- Recorded owner's successful early missions and ongoing transition slowdown.

## Unreleased — 2026-12-06

- Initialized project documentation.
- Added Git rules excluding the user ROM, BIOS and generated output.
- Recorded the supplied ROM identity and SHA-1.
- Added read-only Windows environment and ROM inspection scripts.
- Documented the initial GBARecomp suitability and licensing assessment.

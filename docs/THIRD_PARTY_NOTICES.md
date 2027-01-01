# Third-party notices

- RecompAchievements SDK is pinned to `493eca89f4951a6055008bcdba83e00ed39aeae5`,
  Copyright (c) 2026 Ripalda, Recomp Achievements License 1.0. Its source and
  license, including bundled rcheevos and cJSON MIT notices, are staged
  with the offline preparation sources. RetroAchievements client support is disabled.
- The `engine` folder holds compiled copies of GBARecomp, arm-recomp-core, recomp-ui
  (with Dear ImGui), the RecompAchievements SDK (with rcheevos and cJSON) and this
  project's own sources. Their complete sources, local changes, licenses and notices
  are in this package's project folder. It contains no code generated from a ROM.

- `patches/gbarecomp-sims-exit-menu.patch` records a 2026-12-09 local change
  to display the existing GBARecomp quit action on this Windows title's runtime
  menu. Original GBARecomp terms and notices still apply.

- `patches/gbarecomp-sims-borderless-window.patch` records a 2026-12-09 local
  title-scoped borderless Windows window change to GBARecomp host_window.cpp.
  Original framework terms and notices still apply.

- Local modifications dated 2026-12-09 in
  `patches/gbarecomp-local-codegen-shards.patch` expose the existing producer's
  source-partition option through GBARecomp's CMake/Python wrapper and cache
  identity. Original framework terms and notices continue to apply.

- The local preparation candidate copies existing MSYS2 GCC/binutils, CMake,
  Ninja, Python and runtime DLLs from the developer's installation, retaining
  their installed notices under `tools/share/licenses`. GCC's GPLv3 and Runtime
  Library Exception and Python's license were inspected for this local work.
  The resulting toolchain package is a private development candidate; full
  dependency/source/provenance obligations must be reviewed before publishing.
  The ROM-derived player/cache must never be included in that tool package.

- The GitHub mark in `assets/launcher/github.svg` is from
  [Bootstrap Icons](https://icons.getbootstrap.com/icons/github/), copyright
  2019–2024 The Bootstrap Authors, MIT. The full notice is retained in
  `licenses/bootstrap-icons-MIT.txt`. The build rasterizes it offline to a
  transparent TGA; the source shape is retained, with a launcher-colored fill.
  This icon license does not apply to the owner's game cover or trademarks.

- recomp-ui is MIT licensed, Copyright (c) 2026 Matthew Stanley; full notice
  is retained in `licenses/recomp-ui-MIT.txt`. The optional title-shell hook
  and custom-chrome integration are recorded in
  `patches/recomp-ui-title-shell.patch` (2026-12-08/09); the
  corresponding game-owned layout is `src/sims_launcher_shell.h`.
- `patches/gbarecomp-launcher-bios-visibility.patch` records local 2026-12-08
  changes to the engine launcher metadata/seam under its original terms.
  Owner-supplied cover art is staged only in ignored local output and is not
  included in repository sources or granted a new license by these notices.

- BIOS-free wait-service integration dated 2026-12-08 is retained in
  `patches/gbarecomp-bios-free-waits.patch`, including regression tests.
  GBARecomp `bios_hle.cpp` is derived from mGBA BIOS HLE by Jeffrey Pfau and
  contributors and licensed MPL-2.0 at file scope, as its source notice and
  upstream THIRD_PARTY_ATTRIBUTION.md specify. The MPL-2.0 text is retained in
  `licenses/MPL-2.0.txt`. Source modifications remain available as this patch;
  the rest of the framework retains its applicable upstream terms.

- Local modifications dated 2026-12-08 by The Sims Bustin' Again project:
  `patches/gbarecomp-live-memory-shift.patch` changes GBARecomp's RAM template
  code generation, runtime matching and tests under its original terms.
  `patches/arm-core-live-memory-shift.patch` modifies the ARMv4T generator
  from arm-recomp-core, Copyright (c) 2026 Matthew Stanley, MIT licensed.
  The full MIT notice is retained in `licenses/arm-recomp-core-MIT.txt`.
  Keep both upstream notices and the patch modification dates with derivatives.
- Audio/collision placements and function labels use tsbodp rev0 metadata as
  research evidence. No Krawall driver source is copied; that reference driver
  has separate LGPL provenance. Actual game instructions are decoded locally
  from the owner's ignored ROM and are not distributed in this repository.

- Local modifications dated 2026-12-07 by The Sims Bustin' Again project:
  GBARecomp `src/runtime/diagnostic_replay.cpp` and
  `src/runtime/runtime_bus_bridge.cpp` have opt-in replay-clock instrumentation.
  The reproducible diff is `patches/gbarecomp-replay-clock-sync.patch`; original
  GBARecomp license terms/notices continue to apply to those runtime files.

- GBARecomp is licensed under PolyForm Noncommercial 1.0.0 with additional
  permissions published in its repository. Those terms do not grant rights to
  the original game, ROM, BIOS, assets or trademarks.
  Copies of both texts are retained in
  `licenses/gbarecomp-PolyForm-Noncommercial-1.0.0.md` and
  `licenses/gbarecomp-PERMISSIONS.md`; they apply to the framework patches,
  not as a blanket license for original project code.
- `DaBrown95/tsbodp` publishes its own source/tools under MIT, but its README
  explicitly excludes original game code, assets and trademarks from that
  license.
- `SimsAdvanceRet/BustinOutGBADecomp` is used as a public research reference.
  Its repository contains only a WIP README at the time of this assessment.
- Any future bundled dependency must retain its upstream license and notices.

The owner supplied and explicitly requested publication of the README cover
`assets/branding/bustin-again.png` on 2026-12-09. It is included unchanged as
project presentation artwork. No ownership of the depicted game characters,
branding or trademarks is claimed; no reuse license for this image is granted
by the project's code/dependency notices.

For the first alpha launcher package, the owner also requested inclusion of the
supplied title wordmark and the generated background design. These design
inputs are not source-game graphics or a ROM; rights to the underlying game
branding and trademarks remain with their respective owners. Exact versions,
license identifiers and corresponding source links for the packaged MSYS2
tools are listed in the package's `TOOLCHAIN-SOURCES.json`.

This repository does not redistribute the supplied ROM, a GBA BIOS, extracted
gameplay assets or generated ROM-derived source.

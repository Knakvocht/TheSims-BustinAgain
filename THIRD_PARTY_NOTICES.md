# Third-party notices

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
- `DaBrown95/tsbodp` publishes its own source/tools under MIT, but its README
  explicitly excludes original game code, assets and trademarks from that
  license.
- `SimsAdvanceRet/BustinOutGBADecomp` is used as a public research reference.
  Its repository contains only a WIP README at the time of this assessment.
- Any future bundled dependency must retain its upstream license and notices.

This repository does not redistribute the supplied ROM, a GBA BIOS, extracted
assets, generated ROM-derived source, or original trademarks.

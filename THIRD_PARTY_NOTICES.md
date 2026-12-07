# Third-party notices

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

# Known issues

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

- The native host boots and early missions have been completed by the owner;
  full gameplay parity and complete progression are not yet validated.
- MinGW/CMake/Ninja are available through MSYS2, but are not globally exposed
  in ordinary PowerShell sessions yet.
- GBARecomp is beta software; early gameplay works according to owner testing,
  but broader runtime regression testing is still needed.
- The ROM has been hash-identified, but region/language claims are based on the
  ROM filename and matching-project metadata; full in-game language selection
  validation remains outstanding.

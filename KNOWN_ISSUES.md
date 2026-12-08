# Known issues

- Normal-game evidence now supports smoother scene 1↔20 transitions: three
  round trips/build, worst local frame gap 37.09→20.34 ms. Exact loading/fade
  duration and other location pairs remain unqualified; do not generalize the
  startup 604 ms hitch to these doorway transitions.

- Headless replay throughput and normal-game scene 1↔20 frame gaps are measured.
  Exact loading duration, other routes and broader GPU/frame pacing remain open.
- Starting clock-target replay directly at segment 3 rejected frame 1202;
  start the validated full chain at segment 1 for this test mode.
- Default runtime compilation is disabled, but missing RAM coverage still
  uses the interpreter and is reported. This is not a fully static acceptance.

- Decoder validation now passes all 2,200 original frames when checkpoints and
  inputs are delivered at the reference CPU clocks. Ordinary replay still has
  the frame-654 boundary mismatch; neither that test nor its hashes are ignored.
  Normal-play transition speed/input timing remains unqualified. Decoder config
  stays opt-in. Aligned candidate still has 14 interpreter dispatch misses.

- Frame-654 decoder failure is narrowed to a frame checkpoint around BX LR:
  candidate is one return instruction/three cycles earlier; actual native
  execution of that instruction makes the complete CPU0 match. This does not
  resolve the full-session failure or prove parity. Frame-yield consistency
  between missing-code bridge and generated code needs further validation.

- Controlled comparison confirms a decoder-AOT replay regression: control
  matches all 2,200 frames, decoder candidate diverges at frame 654. Decoder
  mappings are now opt-in via the experimental config. Existing build-sims-hle
  remains the experimental binary until rebuilt; build-sims-baseline is the
  replay-validated control. Native decoder CPU semantics remain under review.

- Experimental static decoder build does not reproduce the entire original
  recording: first divergence at frame 654 (CPU/call-stack only; memory and save
  match). Build differences and execution-boundary timing remain hypotheses.
  It must not be reported as a verified performance or compatibility fix.

- Owner's optimized HLE capture still used interpreter fallback: 19 distinct
  missing RAM entries and 27,367,074 interpreted instructions. Static decoder
  mappings address the background helpers; other RAM misses remain. A repeat
  profile is required to establish improvement and identify remaining work.

- Owner reports slow location transitions after completing early missions.
  Quick-profile overhead was confirmed by inspecting build policy and caches;
  its contribution to this specific slowdown has not yet been measured.
  Compare the optimized HLE build and capture `scripts/profile-transitions.ps1`
  output if transitions remain slow.

- The native host boots and early missions have been completed by the owner;
  full gameplay parity and complete progression are not yet validated.
- MinGW/CMake/Ninja are available through MSYS2, but are not globally exposed
  in ordinary PowerShell sessions yet.
- GBARecomp is beta software; early gameplay works according to owner testing,
  but broader runtime regression testing is still needed.
- The ROM has been hash-identified, but region/language claims are based on the
  ROM filename and matching-project metadata; full in-game language selection
  validation remains outstanding.

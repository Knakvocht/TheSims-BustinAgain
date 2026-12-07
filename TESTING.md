# Testing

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

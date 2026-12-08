# The Sims: Bustin' Again

Unofficial native Windows x64 recompilation research project for the Game Boy
Advance version of *The Sims: Bustin' Out*.

The project targets static recompilation through
[GBARecomp](https://github.com/mstan/gbarecomp). The original ROM and GBA BIOS
are required local inputs and are deliberately excluded from Git. No
copyrighted game assets are distributed here.

## Current status

The initial host build is complete. The supplied ROM is identified as the
multilingual USA/Europe `rev0` release and matches the reference SHA-1
documented by the matching decompilation project. The native executable now
builds locally. The owner has completed the first few missions and reports
working controller input and Discord stats. Measured frame gaps improved at
the Biker Bar doorway. An opt-in audio/collision candidate reproduces two
recordings with zero interpreter work; full gameplay parity, complete static
coverage and progression are still unverified.

See [PROGRESS.md](PROGRESS.md), [ROADMAP.md](ROADMAP.md), and
[KNOWN_ISSUES.md](KNOWN_ISSUES.md) for the current state.

The long-term distribution target is [RecompLauncher](RECOMPLAUNCHER.md), with
optional Recomp Achievements support after gameplay parity is established.
Optional Discord Rich Presence setup is documented in [DISCORD.md](DISCORD.md).

## Local checks

Run `powershell -File scripts\check-environment.ps1` to inspect the machine.
Run `powershell -File scripts\inspect-rom.ps1` to verify the ROM identity.
Run `powershell -File scripts\build-native.ps1` to configure and build the
native host after the local ROM, BIOS, symbols and GBARecomp checkout exist.
Do not place a BIOS in this repository; configure a local BIOS path when
GBARecomp is available.

The first conservative ROM configuration is
`config/sims_rev0.toml`; generated code remains ignored under `out/`.

## References

Build the experimental audio/collision candidate separately from the owner's
existing player and reference builds:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build-native.ps1 `
  -BuildDirectory build-sims-audio -Configuration Release -BuildProfile release `
  -ExecutionProfile hle -RecompConfig config/sims_rev0_decoders_experimental.toml `
  -ConfigOverlays 'config/sims_rev0_audio_experimental.toml;config/sims_rev0_collision_experimental.toml'
powershell -ExecutionPolicy Bypass -File scripts/test-native-ram.ps1
```

For enforced static acceptance use a separate `build-sims-qa` directory and
`-ExecutionProfile qa-stop` with the same config/overlays. Then use Python 3.11+
to run `scripts/validate-static-replay.py <first-segment.replay> --exe <qa.exe>
--rom <local.gba> --bios <local.bin> --work <new-private-directory>` and, when
comparing checkpoint granularities across builds, `--clock-targets <schedule>`.
The gate requires exact replay, `stop_on_miss=1` and zero fallback counters.
This establishes coverage of that recording only. Manual audio, saves and
other locations still require testing; see TESTING.md for the current results.

For the optimized HLE player (compiler Release alone is insufficient):

```powershell
.\scripts\build-native.ps1 -Configuration Release -ExecutionProfile hle -BuildDirectory build-sims-hle -BuildProfile release
```

The engine `release` profile uses `-O3` and disables development trace rings.
The default `quick` profile uses `-O1` even with CMake Release. Keep the LLE
build as a compatibility reference. Performance improvement during scene
transitions still requires an in-game comparison with the same save.
To capture slow transitions, run `.\scripts\profile-transitions.ps1`, cross
the affected boundary several times and close normally. Logs go to ignored
`out/profiles/`. Sampling adds overhead; use normal launches to judge speed.

For isolated comparisons, `scripts/build-native.ps1 -RecompConfig <file>`
overrides the recompilation config (`SIMS_RECOMP_CONFIG` in CMake). Always use
a separate `-BuildDirectory` for the control build.

Use `scripts/replay-session.py` with the same arguments as GBARecomp's
`tools/replay_diagnostic.py` for local diagnostic replays. The adapter reads the
runtime's value-option list so audio and scaling values are preserved. Replay
state comparisons and failure exit codes remain unchanged. The upstream runner
stages a private player and save under `--work`; choose an ignored `out/` path.

The native build automatically applies the reviewed local runtime diagnostic
patch in `patches/`; it refuses conflicting engine changes. For differential
tests only, replay a reference with `--clock-capture out/reference-clocks.txt`,
then the candidate with `--clock-targets out/reference-clocks.txt` to compare at
the same CPU clocks. Original hashes are still checked. Do not use this mode
to claim normal-play timing or complete game parity. Decoder mappings remain
opt-in through `config/sims_rev0_decoders_experimental.toml`.
Run `powershell -File scripts/test-replay-clock.ps1` for the focused schedule
contract tests. Clock synchronization is inactive during normal launches.

Runtime compiler spawning now defaults off. `-EnableRuntimeRecompilation`
enables it when building for development. Missing static code remains logged
and counted through the interpreter; this is not full static qualification.

For normal-game timing without CPU sampling, run:

```powershell
.\scripts\measure-transitions.ps1 -Executable .\build-sims-baseline\TheSimsBustinAgain.exe
.\scripts\measure-transitions.ps1 -Executable .\build-sims-hle\TheSimsBustinAgain.exe
```

Use the same save/doorway three times per run and close normally. The second
player uses the experimental decoder config. CSV/logs go to `out/frame-timings`.
These are frame gaps around raw scene changes, not exact loading-duration
markers. Normal launch without the script does not record frame timings.

Analyze a matching doorway pair with `scripts/analyze-transitions.py --baseline
<reference.csv> --candidate <decoder.csv> --outside 1 --inside 20`. IDs 1/20 are
outside/inside the Biker Bar. The analyzer compares complete windows around raw
scene changes and rejects overlaps or missing/reset frames; results describe
frame consistency, not exact loading-screen duration.

`scripts/benchmark-replay.py --help` describes the separate verified headless
benchmark. Use a new work folder under `out/`; it makes private save copies,
excludes staging time, and refuses runs that do not match the replay.

- [GBARecomp](https://github.com/mstan/gbarecomp)
- [tsbodp matching decompilation](https://github.com/DaBrown95/tsbodp)
- [BustinOutGBADecomp](https://github.com/SimsAdvanceRet/BustinOutGBADecomp)

This is an unofficial project and is not affiliated with Electronic Arts,
Maxis, Griptonite Games, Nintendo, or the reference-project authors.

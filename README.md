# The Sims: Bustin' Again

<p align="center">
  <img src="assets/branding/bustin-again.png" alt="The Sims: Bustin' Again project cover" width="420">
</p>

Unofficial native Windows x64 recompilation research project for the Game Boy
Advance version of *The Sims: Bustin' Out*.

The project targets static recompilation through
[GBARecomp](https://github.com/mstan/gbarecomp). The original ROM is a required
local input. Native builds can run without a BIOS image; an original BIOS is
optional for reference builds. Both inputs are excluded from Git. No ROM,
firmware or extracted gameplay assets are distributed here. The project cover
above was supplied by the owner for the README; see THIRD_PARTY_NOTICES.md.

## Current status

**Experimental source snapshot.** There is no downloadable game release yet.
See [SOURCE_SETUP.md](SOURCE_SETUP.md) for pinned dependencies, Windows source
setup and the distinction between the ROM-free launcher and local game builds.
Complete progression and fresh-machine installation remain unverified.

A separate ROM-free launcher and local preparation pipeline are under active
validation. See [LOCAL_RECOMPILATION.md](LOCAL_RECOMPILATION.md) for the developer
build and storage contract. The original integrated player remains available.
Local preparation now splits translated code into 32 files and sizes parallel
compilation to CPU/available memory (up to eight tasks). The final measured
cold build fell from 4m19s to 3m03s; compiler optimization remains unchanged.
Completed builds are reused on subsequent Play clicks.

The initial host build is complete. The supplied ROM is identified as the
multilingual USA/Europe `rev0` release and matches the reference SHA-1
documented by the matching decompilation project. The native executable now
builds locally. The owner has completed the first few missions and reports
working controller input and Discord stats. Measured frame gaps improved at
the Biker Bar doorway. An opt-in audio/collision candidate reproduces two
recordings with zero interpreter work; full gameplay parity, complete static
coverage and progression are still unverified. The owner reports no meaningful
additional transition improvement from the latest audio/collision build.

See [PROGRESS.md](PROGRESS.md), [ROADMAP.md](ROADMAP.md), and
[KNOWN_ISSUES.md](KNOWN_ISSUES.md) for the current state.

The long-term distribution target is [RecompLauncher](RECOMPLAUNCHER.md), with
optional Recomp Achievements support after gameplay parity is established.
Optional Discord Rich Presence setup is documented in [DISCORD.md](DISCORD.md).
The launcher layout follows the owner's wireframe; build/asset instructions
are in [LAUNCHER.md](LAUNCHER.md). Current local player: `build-sims-launcher`.
Source/release readiness and remaining distribution questions are recorded in
[PUBLICATION.md](PUBLICATION.md). The current local EXE is not a release package.
Its Frutiger Aero shell includes a matching titlebar, glossy controls, a GitHub
icon and an explicit **Load a ROM to play** prompt when no ROM is selected.

## Local checks

Run `powershell -File scripts\check-environment.ps1` to inspect the machine.
Run `powershell -File scripts\inspect-rom.ps1` to verify the ROM identity.
Run `powershell -File scripts\build-native.ps1` to configure and build the
native host after the local ROM, symbols and GBARecomp checkout exist.
HLE is the script default and does not require or generate retail BIOS code.
Use `-WithBios` for an HLE reference with the local dump; `-ExecutionProfile lle`
also requires the owner's BIOS automatically. Use separate build directories.

The first conservative ROM configuration is
`config/sims_rev0.toml`; generated code remains ignored under `out/`.

## References

Licensing: no general license has been selected for the project's own original
code; publication does not grant an additional reuse license. Third-party code,
patches and icons retain their respective terms in
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and `licenses/`.

Current BIOS-free strict test build (keeps existing players intact):

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build-native.ps1 `
  -BuildDirectory build-sims-bios-free -Configuration Release -BuildProfile release `
  -ExecutionProfile qa-stop -RecompConfig config/sims_rev0_decoders_experimental.toml `
  -ConfigOverlays 'config/sims_rev0_audio_experimental.toml;config/sims_rev0_collision_experimental.toml'
powershell -ExecutionPolicy Bypass -File scripts/launch.ps1 `
  -Executable .\build-sims-bios-free\TheSimsBustinAgain.exe
```

Select the original ROM in the launcher if needed. The BIOS field is optional;
leave it empty for native services. The GBA firmware logo/chime is skipped.
ROM language content and game code are unchanged. Existing launcher save slots
and cross-backend savestates are not assumed compatible. Normal cartridge saves
remain local and should be tested separately on this player.

Run `powershell -File scripts/test-bios-services.ps1` for the native IRQ/wait
fixtures. Optional `-BiosPath .\BIOS\gba_bios.bin` additionally runs the local
original-BIOS math/copy oracles; the player build itself never needs this file.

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
--rom <local.gba> --bios-free --work <new-private-directory>` and, when
comparing checkpoint granularities across builds, `--clock-targets <schedule>`.
The gate requires exact replay, `stop_on_miss=1` and zero fallback counters.
This establishes coverage of that recording only. Manual audio, saves and
other locations still require testing; see TESTING.md for the current results.
Use `--bios <local.bin>` instead of `--bios-free` for BIOS-backed recordings
and a player built with `-WithBios`. Full recordings starting inside the original
BIOS intro need that reference. A successful BIOS-free doorway test starts at
segment 2 (frame 602), reproducing 1,326 frames without clock overrides.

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
.\scripts\measure-transitions.ps1 -Executable .\build-sims-baseline\TheSimsBustinAgain.exe -BiosPath .\BIOS\gba_bios.bin
.\scripts\measure-transitions.ps1 -Executable .\build-sims-hle\TheSimsBustinAgain.exe -BiosPath .\BIOS\gba_bios.bin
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

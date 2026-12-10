# Technical notes

## Title-screen branding overlay (2026-12-10)

`src/sims_title_overlay.h` draws a host-side SDL overlay after the game frame
while the non-playable title/menu scene sentinel is active
(`0x03004334 == 50`). Nested menu screens can change request word
`0x03004350`, so it no longer gates whether branding is drawn. START sets
`0x03004360`; any other request phase or that menu flag switches to a smaller
wordmark and shorter matching backdrop above the menu. It does not patch
ROM data or guest memory. Consequently
the ROM's language selection and localized “Press START” prompt remain intact;
the same English project wordmark is used in each language. The startup scene
values were observed in the runtime and checked against the decomp symbols.

The private PNG is read from `assets/img/title_wordmark.png` next to the game
executable. The root build and ROM-free local launcher stage it only when the
owner's ignored `assets/branding/title-wordmark.png` exists. A clean checkout
without that file leaves the original in-game artwork visible. The runtime
patch lives in `patches/gbarecomp-sims-title-overlay.patch` and is applied by
`scripts/apply-runtime-patches.ps1`.

The logo occupies the original title-logo area. A generated gradient fill
covers the old lettering while feathered side edges blend with the game's
background; the original prompt below it is not covered. The new native target
build succeeds. The menu-sized logo placement still needs visual review in the
owner's live build.

## Native game window frame (2026-12-09)

The engine's SDL game window is borderless on Windows for this title, gated by
`SIMS_GAME_WINDOW_STYLE` and the reviewed
`patches/gbarecomp-sims-borderless-window.patch`. An SDL hit test keeps an
eight-pixel drag strip at the top and edge/corner resizing when the selected
presentation mode is resizable. The game's existing runtime menu opens and
closes with Esc; it offers the in-game way to leave play. Alt+F4 remains the
Windows close shortcut. The SDL game client still renders unchanged.

## Exit action in the Esc menu (2026-12-09)

The engine already owns `system.quit`: its callback requires a second activation
within three seconds, then sets `pending_quit`; the main loop handles the request
at the normal dispatch boundary and runs the existing save flush on exit. The
item was only added to the menu on Android. The title-scoped patch
`patches/gbarecomp-sims-exit-menu.patch` also installs that item for this
Windows title, labeled **Exit Game**. No direct process termination or new save
path is introduced.

## ROM-free frontend and local preparation (2026-12-09)

`SIMS_BOOTSTRAP_ONLY` returns before GbaGame integration. Its executable links
the existing ImGui/SDL2 UI and Discord IPC, with no cartridge or GBA runtime
objects. Play uses recomp-ui's actual rebuild worker; `setup_wizard_supported`
must be enabled for the model to retain that callback. The title Home replaces
the extra wizard; verification and the real progress/error model stay active.

The worker starts staged Python through CreateProcessW with CRT-compatible
quoting and an inherited progress pipe. The helper verifies the ROM, runs the
real generator/compiler offline and atomically marks a hash-checked EXE/DLL
cache ready. GCC sysroot and runtime-DLL staging must both point at the staged
tools. Cache identity covers the preparation recipe and installation location.
Player configuration/saves stay in userdata; the child gets SIMS_DATA_DIRECTORY
and --no-launcher. A title adapter persists GBA settings using the native host's
INI keys and shared surgical writer; the generic C ABI only persists SNES/Wii.
See LOCAL_RECOMPILATION.md and TESTING.md for exact commands and qualified scope.

## Local compiler scheduling (2026-12-09)

`gbarecomp-local-codegen-shards.patch` forwards an explicit cartridge partition
count through GbaGame and generate_game.py to the existing producer feature.
Nondefault counts participate in the generation identity; zero preserves the
old identity and automatic producer partition policy. Counts outside 2..256
(except automatic zero) fail before touching inputs/output. The local helper
uses 32 partitions and up to eight Ninja jobs, bounded by CPU and available RAM.
No CPU/runtime behavior or compiler optimization flags change.

`benchmark-prepared-replay.py` stages only the EXE/runtime DLLs, alternates
reference/candidate runs after a warmup, and requires exact BIOS-free qa-stop
replay with no fallback before reporting process-duration medians. It measures
headless throughput, not frame pacing, audio quality or full-game progression.

## Title launcher shell (2026-12-08)

`RECOMP_UI_CUSTOM_SHELL_HEADER` is a title-target-only compile definition. The
recomp-ui patch includes that header after shared widget/helper definitions and
offers it the draw call. The Sims header handles Home/Settings/Controls/Mods; other
views and in-session surfaces retain the shared renderer. The shell uses the
existing `press_play`, `request_rom_picker`, model validation, deferred commit
worker and settings/binding/save widgets. Cover fitting preserves aspect and
whole-image visibility. Footer/rail sizes use shared DPI scaling helpers.

`RECOMP_UI_CUSTOM_CHROME` selects a borderless SDL2 launcher window only for
this title. `sims_aero.h` provides glossy drawing and native hit testing.
On Windows a temporary WNDPROC removes the caption while retaining native
resize/minimize/maximize styles. The frame owns WM_GETMINMAXINFO with an
explicit 760x500 logical minimum and monitor work-area maximum; delegating
these constraints to SDL left edge resizing blocked. Native WM_SYSCOMMAND
handles both titlebar buttons and OS maximize/restore paths. Normal outer
bounds are tracked outside transitions; restore reapplies those physical
coordinates with SetWindowPos instead of mixing them with SDL client sizing.
The caption icon queries IsZoomed, matching the native command state.
The game window is
unaffected. The GitHub SVG is rasterized offline with the standard library.

`launcher_expose_bios` defaults true in RunOptions. The title clears it only
for BIOS-free packages. Required-image mode always retains the picker; native
mode ignores optional cached BIOS selections without deleting that cache.

At configure and post-link, `stage-launcher.py` stages runtime settings and
the theme. Local ROM/BIOS/save paths are rebased to the output directory; the
ROM identity is checked before emitting config. Original data is never copied.
The optional PNG-to-TGA conversion preserves RGB/RGBA pixels. Prepared TGA
staging uses the standard library, avoiding a Pillow dependency in MSYS Python.
Existing config.ini/keybinds and saves are not overwritten by staging.

## BIOS-free runtime (2026-12-08)

`SIMS_BIOS_FREE` marks the title's `RunOptions::bios_free_supported` capability.
The build helper defaults to HLE with no GBARECOMP_BIOS input. `-WithBios` opts
into generation/linking for a reference; LLE requires the image automatically.
BIOS-free CMake rejects LLE or a nonempty image input and selects an empty,
build-local firmware-source path so stale generated BIOS bodies cannot link.
The engine's empty dispatch table remains an explicit failure for unsupported
firmware execution, not a fake implementation of any BIOS service.

Native BIOS mode uses the existing runtime catalog and protected-read latch.
The missing native wait connection was in `dispatch_native`: SWIs 02/04/05
aborted before the existing firmware hook could service them. These now enter
the regular SVC frame; the hook handles 0x08/0x1B4/0x348 and ordinary IRQ entry/
return in C++, preserving guest stack, masks, wait flags and continuation.
No retail image or generated BIOS instructions are needed. Unsupported other
SWIs retain an explicit abort. `swi_bios_lle` in the legacy audit also counts
these SVC entries; it is not proof that retail instructions executed.

Generated SWI-site review finds IDs 05/06/0A/0B/0C/0F/11/12/13/14/15. This
includes conditional/discovery paths and is not reachability proof. These
map to existing wait, math, copy, affine and decompression implementations.
Game audio remains the original statically recompiled Krawall driver.

BIOS-free launch skips only the firmware logo/chime and establishes the
runtime's documented cartridge handoff. Firmware-intro savestates cannot run
without firmware. Game content and language bytes are unchanged. Existing
native saves and later game paths still require manual coverage.

Replay `--bios-free` passes an explicit empty --bios override after staged
recorded arguments/config, so caches cannot silently load an image. The
acceptance gate additionally requires the no-firmware backend banner. Original
sidecars/hashes remain intact. Disable argparse abbreviation in this adapter
so --bios cannot be mistaken for the new --bios-free flag.

The pinned engine copies the analysis CONFIG into the named RUNTIME_CONFIG
output. The title now stages the actual runtime game.toml at configure and
post-build; this prevents analysis TOML from replacing launcher settings.

## Audio/collision native RAM coverage (2026-12-08)

Optional metadata overlays are passed through `SIMS_RECOMP_OVERLAYS`, exposed
as `-ConfigOverlays` in the build script. The audio overlay describes the
rev0 startup copy 0x08FDA478 -> 0x03000000, size 0x15B0. This contains code,
literals, tables and initial data; only 13 reviewed function entries are
explicit roots. Collision dispatch is the 0x280-byte ARM body copied from
0x0800B0E8 to 0x03002A20. Names/placements come from tsbodp's matching rev0
metadata; implementation bytes are read exclusively from the verified local ROM.
`verify-ram-entry-prefixes.py` verifies ROM/snapshot identity and 16 bytes at
each entry. This is placement evidence, not whole-function verification.

The mixer patches eight converter ASR counts (RAM offsets B70/B74/B8C/B90/
BB0/BB4/BCC/BD0). Supported native shape is unconditional pre-indexed additive
register-offset LDRB with immediate ASR, no writeback and no PC operands.
The code generator reads the live five-bit shift count; zero retains ARM's
ASR #32 semantics. Template and instruction guard masks are 0xFFFFF07F;
every other bit remains fixed. No audio driver implementation was copied.
The startup IRQ-tail patch still uses existing guarded fragment recognition.

Cold dispatch lookup now also searches opcode & ~0xF80, alongside exact and
existing MOV/ADD immediate keys. Full template matching is mandatory after
index lookup. Cold-cache tests reset registration for each of the 32 counts;
the initial warm-cache-only test missed this requirement. Unsupported shapes,
fixed-bit mutations and unavailable live views remain rejected.

Reproducible patches are `gbarecomp-live-memory-shift.patch` (engine runtime,
generator and tests) and `arm-core-live-memory-shift.patch` (ARM code generator).
The build script verifies/applies all three local patches and rebuilds the host
recompiler before generating cartridge code. Generated sources are not edited.

Static acceptance requires compile-time `ExecutionProfile qa-stop`, confirmed
by startup `stop_on_miss=1`, exact replay and zero coverage counters. The
upstream `GBARECOMP_STRICT_STATIC` environment/banner alone does not enforce
interpreter rejection in this pinned runtime. `validate-static-replay.py`
rejects an HLE-only log even when its counters are zero. HLE remains useful
for discovery/play; qa-stop turns missing coverage into an immediate error.

## Normal-game doorway evidence (2026-12-08)

Owner's two passive captures contain three round trips between scene 1 and 20.
`scripts/analyze-transitions.py` matches ordered bidirectional scene changes,
requires complete contiguous non-overlapping windows and rejects resets and
invalid frame intervals. Default analysis is ±30 frames, >25 ms threshold.
The reference has 46 above-threshold intervals among 366 doorway-window samples;
decoder has zero. Worst frame gap is 37.0867 vs 20.3422 ms. Separate manual
sessions and a single location pair limit extrapolation. CSV callbacks include
normal rendering, pacing and replay recording: the result qualifies frame
consistency near this doorway, not exact loading/fade start and end times.
Recorded startup and shutdown gaps are not included in the doorway windows.

## Runtime compile policy and frame timings (2026-12-08)

`SIMS_RUNTIME_RECOMPILATION` defaults OFF and controls the upstream
`GBARECOMP_SELFHEAL_RECOMPILE_DEFAULT` cache option before runtime target
creation. Missing AOT coverage still uses the loud discovery interpreter
bridge and reports counters; disabling compiler spawning does not make the
port fully static. `-EnableRuntimeRecompilation` enables it for development;
the upstream `GBARECOMP_SELFHEAL_RECOMPILE` environment override still works.
No CPU/device/save behavior is stubbed or suppressed.

`src/frame_timings.h` records host intervals at the existing extended-view
frame callback only when `SIMS_FRAME_TIMINGS` names a CSV. One steady-clock
sample and one ordinary IWRAM scene read per measured frame; buffered CSV
writes, flush on scene change/normal exit. Default launches open no timing
file. Columns: frame, previous_scene, scene, delta_ms, frame_reset. The first
sample and a counter reset have zero interval; 0xFFFFFFFF is unknown previous
scene. IDs outside 0..49 are raw boot/transient values. Gaps include pacing,
rendering and default replay recording, so scene changes are correlation
markers, not an asserted exact map-loading interval. File errors are logged.

`scripts/measure-transitions.ps1` clears sampling and clock-target diagnostic
variables only in its child launch scope, restores the owner's environment,
and stores CSV plus logs under ignored out/frame-timings. The normal replay
recording preference is retained. The headless benchmark is separately scoped
and does not substitute for this normal-game measurement.

## Clock-aligned replay validation (2026-12-07)

The first decoder mismatch is a recording/scheduling granularity difference.
An opt-in differential-test mode now captures the reference frame's master
clock and lets native execution reach that exact clock before servicing the
pending VBlank checkpoint. It does not change CPU instructions, state hashes,
or the device event clock. All 2,200 original frame fingerprints match with
this alignment; the unsynchronized replay still fails at 654 as a negative
control. This qualifies the decoder's observed execution at identical input
delivery points, not all inputs, arbitrary recordings or real-hardware parity.

`src/replay_clock_sync.h` owns the title's test-only schedule; environment
variables `SIMS_REPLAY_CLOCK_CAPTURE` and `SIMS_REPLAY_CLOCK_TARGETS` enable it.
The replay wrapper exposes mutually exclusive `--clock-capture FILE` and
`--clock-targets FILE` options and confines their environment changes to its
child process. Without either variable no file opens or scheduling deferrals
occur. Missing frames, malformed rows, non-monotonic schedules and overshoots
fail rather than silently accepting a new checkpoint. The startup boundary
before the first recorded frame and duplicate HALT/prologue boundaries are
explicit exceptions, corresponding to existing replay synchronization rules.

Local modifications to GBARecomp are a seven-line instrumentation patch in
`patches/gbarecomp-replay-clock-sync.patch`. The build script applies it only
after a clean check; an already-applied patch is detected by reverse-check.
Overlapping engine modifications fail and are preserved. No generated game
source is edited. Runtime license terms still apply to the patched files.

Interpreter instructions: control 27,373,212, aligned candidate 15,218,599.
Remaining coverage: 14 distinct misses, no successfully healed code. The
decoder mappings remain experimental/opt-in until normal-play input timing
and actual transition performance have been assessed.

## First decoder replay divergence isolated (2026-12-07)

Read-only snapshots of both actual executions are identical at frames 650–653.
At frame 654 the only differing architectural register is PC: reference
`0x030034A0`, candidate `0x03003448` (`BX LR`). Reference master cycles are
183,921,502; candidate 183,921,499. The pending device cycles differ by the same
three cycles; all other register/flag/banked values match. Original replay
hashes the full `g_cpu`, including PC (`runtime.cpp` diagnostic regions).

Loaded the candidate's actual frame-654 snapshot and resumed its compiled
`BX LR` with `--steps 1 --dump-state`. Runtime accounting reports exactly one
compiled instruction, zero interpreted instructions and zero misses. The
resulting **entire CPU0 section**, including return-stack and SWI continuation
ledger, matches the reference snapshot exactly. No opcode or test hash was
changed to obtain the match. Other sections are not all identical after this
standalone load/run: startup resets the reported master-cycle counter and
touches audio/metadata. This is a CPU-boundary test, not a full-machine pass.

Source inspection explains the capture boundary difference: generated code
checks `runtime_should_yield()` per instruction; the missing-code subtree loop
in `runtime_arm_default_aborts.cpp` does not. It completes the helper and returns
before the caller's next prologue services the pending frame. Native execution
can therefore expose a frame checkpoint before the helper's final BX, where
the original capture only exposed it afterward. The full-session test still
fails; this result narrows the first failure to capture/yield granularity and
does not validate other instructions or justify ignoring PC in replay hashes.

Local evidence: `out/baseline-cpu-dumps/recording/*frame-650..654*`,
`out/candidate-cpu-dumps/recording/*frame-650..654*`,
`out/candidate-cpu-dumps/after-bx.state` and `single-step.log`.
`scripts/compare-snapshots.py` compares v7 snapshot sections and decodes the
reviewed ARM CPU ABI. `--require-cpu-match` explicitly validates CPU0 only.

## Transition profile: RAM decoders (2026-12-07)

UPDATE: independent no-mapping control reproduced all 2,200 frames; decoder
candidate consistently diverged at frame 654. Decoder mappings are preserved
in `config/sims_rev0_decoders_experimental.toml`, not the default config.
The recorded RAM layout remains evidence, but correct layout alone does not
prove equivalent generated execution. CPU-state differences need isolation.

Owner capture `20261207-004339-182` confirms the optimized release/HLE build,
static-recompiled CPU, and zero debug rings. It records 27,367,074 interpreted
instructions, 19 distinct dispatch misses, zero healed functions and five frame
hitches (maximum 307.6 ms). This is evidence of missing static coverage, not
proof that all transition latency has one cause. The sampler is cumulative,
includes pacing/device time, and reports implausibly high sample counts;
its percentages must not be interpreted as measured CPU time.

The matching decompilation's `docs/RESOURCE_BACKGROUND_DECODER.md` identifies:

| Decoder | Runtime address | ROM source | Body bytes |
| --- | --- | --- | --- |
| Background | `0x03003370` | `0x080002EC` | `0x32C` |
| Tile runs | `0x030036D0` | `0x0800B36C` | `0x1F8` |

Installers copy additional bytes from adjacent functions; the reviewed mappings
intentionally stop at the decoder bodies. `config/sims_rev0.toml` now supplies
two `code_copy` mappings and ARM entry seeds. Generation still verifies the
original ROM hash, and emits original guest operations at their runtime PCs.
It does not replace the codecs with guessed C implementations or runtime JIT.
Background helper misses at `0x030033B8`, `0x03003424`, `0x03003430`,
`0x0300344C`, `0x03003464` and `0x03003690` now have generated dispatch entries.
Other misses (including audio RAM code below `0x030015B0`) remain to investigate.
In-game decoder correctness and transition timing must be checked after build.

## Target identity

The supplied file is 16 MiB and has SHA-1
`FB5662172FADEBF4577F6F6F163741FC041C11E6`. This exactly matches the
USA/Europe multilingual `rev0` SHA-1 published by `DaBrown95/tsbodp`.

The ROM header title begins `THE SIMS ADV`; the internal game code is `ASIE`,
version byte `0`. The filename and reference project identify the supported
languages as English, French, German, Spanish, Italian and Dutch. The language
menu and all runtime text still need validation from the running game.

## Framework assessment

GBARecomp is suitable in principle: it lifts ARM7TDMI ARM and Thumb code to
native C++ and supplies a modeled GBA runtime. Its documented Windows workflow
generates cartridge code first; a playable program additionally needs a
game-specific host connected to the runtime, display, audio, input and saves.

The framework documentation explicitly keeps the BIOS and unresolved/runtime
paths in the correctness loop. Therefore the project will preserve the
interpreter fallback and use the original 240x160 view as the first validation
target.

## Local build result

The initial game host is defined by the root `CMakeLists.txt`, `game.toml` and
the metadata-only `src/game_entry.cpp`. `scripts/build-native.ps1` configures
GBARecomp with the local ROM/BIOS and imported symbol TSV, then builds
`TheSimsBustinAgain.exe` with MinGW64 and Ninja. A Debug build completed
successfully and the runtime initialized SDL video/audio during a smoke test.
This does not yet prove that the game boots or that gameplay matches the GBA
reference.

The current Windows player profile rejects MSVC and requires MinGW GCC/G++ with
Ninja. MSYS2 MinGW64 is installed locally with GCC 16.2, CMake 4.4, Ninja 1.13
and SDL2. The framework's `gba_recompile.exe` builds successfully using that
toolchain.

The retail BIOS config verifies the local BIOS SHA-1 and produces 735 BIOS
functions. An unconfigured first cartridge pass discovers 12,172 functions and
writes 8 C++ shards. These outputs are analysis artifacts and remain ignored;
they do not constitute a game host or playable executable.

## Proposed layers

1. GBARecomp analyzer/emitter and generated cartridge code (ignored output).
2. Pinned GBARecomp runtime for CPU, bus, PPU, audio, DMA, timers, IRQ, BIOS,
   saves and input.
3. Game-specific configuration and host integration in this repository.
4. Windows presentation and input adapters, initially faithful to 240x160.
5. Optional enhancements only after baseline parity is repeatable.

## Reference evidence

`tsbodp` reports 2,559 matching C functions for `rev0`, 4,068 bytes of
assembly-origin routines, and a ROM map with one known unresolved routine.
These are useful address/name/layout inputs, not a replacement for testing the
static recompiler and runtime.

## Symbol import boundary

`scripts/import-tsbodp-symbols.ps1` imports only `mapped_code` rows with an
explicit ARM/Thumb mode and `entry_rom_offset` from `tsbodp`'s matching `rev0`
ROM map. The map's reference SHA-256 is checked before import. The result is a
generated TSV passed through `--symbols`; it provides names and review
candidates while GBARecomp still decodes the original ROM bytes.

The seeded pass produced 20,380 functions versus 12,173 in the conservative
unseeded pass. The 863 seed-only functions must be validated progressively;
they are not automatically treated as runtime-reachable truth.

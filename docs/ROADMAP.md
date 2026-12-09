# Roadmap

## Agreed distribution direction (2026-12-09)

- ROM-free native launcher, one-time offline static preparation from the
  player's verified ROM, then cached native play. Preserve saves/settings
  outside the cache. Validate this locally before any GitHub/RecompLauncher
  release; see LOCAL_RECOMPILATION.md and PUBLICATION.md.

## Phase 1 — Research and preparation

- [x] Inventory repository and local ROM input
- [x] Identify the reference ROM revision and checksum
- [x] Evaluate GBARecomp architecture and licensing
- [x] Record decompilation-project evidence
- [x] Install/pin the framework and Windows C++ toolchain
- [x] Create the first game configuration from this ROM only

## Phase 2 — Initial recompilation

- [x] Generate initial ARM/Thumb analysis output
- [x] Compile generated cartridge code
- [x] Implement the initial game-specific host
- [x] Produce the first native executable

## Phase 3 — Runtime compatibility

- [x] BIOS-free native boot and recorded doorway route (1,200 boot frames,
  1,326 exact replay frames); fresh interactive play and later paths pending
- [x] Enforce zero interpreter fallback in two captured sessions and a
  300-frame headless boot (opt-in audio/collision build; limited path coverage)
- [ ] Validate boot, BIOS/SWI, interrupts, DMA, timers and memory
- [ ] Validate PPU, audio, input and save hardware

## Phase 4 — Gameplay validation

- [ ] Validate title flow and first playable scene
- [ ] Validate progression, minigames, maps, audio and saves
- [ ] Establish regression evidence against a trusted GBA reference

## Phase 5 — Optional PC enhancements

- [ ] Owner approval and controller qualification of the wireframe launcher
- [ ] Configurable scaling, fullscreen and controls
- [ ] Optional controller, widescreen and frame-pacing improvements
- [ ] Steam Deck/ROG Ally evaluation

## Phase 6 — Distribution and achievements

- [ ] Stabilize a portable Windows x64 release archive
- [ ] Add and validate `recomplauncher.json`
- [ ] Implement launcher-safe data paths, clean quit and controller-first flow
- [ ] Define deterministic achievement events after campaign validation
- [ ] Integrate Recomp Achievements and submit the reviewed achievement set

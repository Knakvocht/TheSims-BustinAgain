# Title screen replacement plan

Current status: native resource replacement is implemented in the launcher
preparation flow. The owner accepted the title appearance, and the menu and
Options were checked in six languages. The original ROM remains unchanged.
Windows alpha.2 and Linux alpha.3 include the approved design inputs.
See `PROGRESS.md` and `TESTING.md` for evidence and remaining limits.
The investigation below is historical.

## Goal

Replace the old localized title artwork on the START splash and on the shared
main-menu/Options background. Keep the original game-rendered text, buttons,
transitions, input, audio, languages and save data. Never modify the ROM file.

## Evidence

- The splash uses a 14×14-tile opaque image over the background; the main menu
  and Options share an 8×8-tile opaque image. Each has six language resources.
- Original ROM graphics were decoded and reconstructed into background layers
  matching available screenshots pixel for pixel. The areas hidden under the
  old logo are not present in the base backgrounds and must be reconstructed.
- `prepare_mod_rom_data` stages a verified process-local cartridge image prior
  to execution. It provides a possible injection point for 8/16/32-bit reads,
  but the title-specific change and generated-code compatibility are untested.
- A candidate full-tile footprint did not intersect other visible background
  tiles in the three captured Dutch screens. This does not cover transitions,
  offscreen tiles, sprites, palette effects or other languages.

## Work and acceptance gates

1. **Clean graphics:** recover visible background pixels from the six locale
   images and reconstruct the obscured region. Generate a 112×112 splash and
   64×64 menu patch using the owner's wordmark, with original proportions.
   Compare boundaries to original backgrounds, inspect at native and enlarged
   sizes, and verify palette, tile count and available VRAM. Keep source images
   and generated private assets local and ignored.
2. **Resource layout:** determine bounded storage for replacement resources;
   don't assume uncompressed tiles fit the existing compressed slots. Map each
   of the six splash and six shared menu pointers, preserve original bytes for
   fallback, and confirm the data-only changes cannot touch generated code,
   literals or copied routines. Check all reads including DMA/fast paths.
3. **Isolated load prototype:** use the process-local preparation callback in
   a separate build, after verifying the original ROM identity. Validate bounds,
   resource identity and complete data before publication; on unsupported or
   missing artwork use a documented original-art fallback. Verify the ROM file
   hash and regular save remain unchanged and assess snapshot/cache identity.
4. **Automated visual and behavioral checks:** capture startup, START, main
   menu, Options, return and transitions for all six languages. Compare frames
   against reference UI outside the replacement region, including transition
   frames, and check no old logo, black patch, flash or logo drawn over UI.
   Check at native resolution and resized windows. Test both supported startup
   paths where applicable and verify no unsupported runtime fallback.
5. **Player validation:** give the owner the exact launcher path and ask them
   to check menu navigation, controller, audio, Options and save/load. Keep the
   known-good executable until this passes. Record results and commit only
   validated source/documentation without ROM, BIOS or private artwork.

Historical state at the start of the investigation: resource replacement,
final artwork and game-level tests had not yet been implemented.

Generic runtime preparation fixture: built and passed outside the sandbox;
it covers staged data and failure handling, not the title-specific loading path.

Storage lead: verified ROM ends in 143,252 aligned zero bytes. Two full-size
uncompressed resources require 17,176 bytes. A zero-filled range is not proof
of unused space: generated code, literals, copied code, mapper behavior and
all data references must be audited before the range is selected.

Candidate audit: scanning aligned 32-bit ROM words for addresses into the
first 17,176 bytes of that tail (including cartridge mirrors) found 29
potential references. They may be ordinary compressed data, but have not been
classified. The candidate must not be treated as free on the strength of the
zero run alone. This scan does not cover computed or unaligned references.
One retained generated corpus had no textual match for the searched tail
addresses; this does not establish safety for other builds or indirect reads.

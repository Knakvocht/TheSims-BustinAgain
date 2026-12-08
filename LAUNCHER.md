# Launcher

The ROM-driven variant is `TheSimsBustinAgainLauncher.exe`, built separately
with `SIMS_BOOTSTRAP_ONLY`. Load ROM -> Play starts local preparation when
needed and reuses a complete native cache on later starts. The integrated
developer player below is retained for comparison. See LOCAL_RECOMPILATION.md
for the offline candidate and its build/test commands. Private cover art stays
optional; default tool/source staging excludes it even if the build cache has
previously used artwork.

The owner's wireframe is the design reference: a large central cover, a narrow
left rail, Play and Load ROM at bottom left, and Settings at bottom right.
The full square cover is fitted without stretching/cropping; unused space
keeps a sky-blue gradient with glass bubbles. Glossy buttons and a title-owned
caption bring the Frutiger Aero style to the whole window. There is no divider
stroke above the bottom bar. The licensed GitHub icon is unavailable until the owner
creates a repository. No URL is invented and no repository is published.

Without a selected/present ROM, the footer says **Load a ROM to play**.
A verified ROM shows **Ready to play**; a present but invalid input shows
**ROM not recognized - load a valid ROM**. The framework still owns validation
and enables Play only through its real launch model.

The settings gear opens display/audio, controls, game/save management and
the existing mod catalog. These use the framework's actual settings, binding,
save and ROM-validation model. Play uses its deferred launch/preparation path.
The BIOS-free build hides the irrelevant BIOS picker and ignores an old
optional BIOS cache; required-image reference builds retain their picker.

## Local build

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build-native.ps1 `
  -BuildDirectory build-sims-launcher -Configuration Release -BuildProfile release `
  -ExecutionProfile qa-stop -RecompConfig config/sims_rev0_decoders_experimental.toml `
  -ConfigOverlays 'config/sims_rev0_audio_experimental.toml;config/sims_rev0_collision_experimental.toml'
powershell -ExecutionPolicy Bypass -File scripts/launch.ps1 `
  -Executable .\build-sims-launcher\TheSimsBustinAgain.exe
```

Artwork is optional and stays in ignored local output. With a Python that has
Pillow installed, convert the owner's RGB/RGBA PNG without changing its pixels:

```powershell
python scripts/stage-launcher.py --output out/branding --artwork "<local-cover.png>"
```

Add `-LauncherArtwork out/branding/assets/img/boxart.tga` to the build command.
The resulting local artwork path is retained in that build's CMake cache.
Using a prepared uncompressed RGB/RGBA TGA requires no Pillow in CMake's Python.
The current local build uses the owner's previously supplied cover. Never add
that image or converted assets to Git; the committed theme is only color data.

`stage-launcher.py` verifies the declared ROM checksum and rebases local input
paths relative to the output directory, so Explorer launches work in this
workspace. It copies no ROM/BIOS data and leaves config.ini/keybinds untouched.
A different installation still supplies its own original ROM through Load ROM.

## Implementation and checks

`src/sims_launcher_shell.h` owns the title's layout; `src/sims_aero.h` draws
procedural glass and connects drag/resize/minimize/maximize/close. On Windows,
a title-only frame handler removes the native caption and respects the monitor
work area. `RECOMP_UI_CUSTOM_CHROME` guards the shared backend integration.
Shared widgets,
picker, confirmation dialogs and launch worker remain in the upstream backend.
In-game surfaces use the existing renderer. Patches are applied reproducibly by
`scripts/apply-runtime-patches.ps1`; generated game sources are never edited.

Run `python scripts/test-launcher-staging.py` for path/identity/input-preservation
checks with synthetic fixtures, and `python scripts/test-launcher-icon.py` for
the offline SVG-to-TGA conversion. The GitHub mark comes from Bootstrap Icons
under MIT; see THIRD_PARTY_NOTICES.md. No network or Pillow is needed for it.
TESTING.md records real-window and replay results.
Physical Xbox navigation, alternate DPI layouts and owner approval
of the final look remain manual checks.

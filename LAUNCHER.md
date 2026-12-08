# Launcher

The owner's wireframe is the design reference: a large central cover, a narrow
left rail, Play and Load ROM at bottom left, and Settings at bottom right.
The full square cover is fitted without stretching/cropping; unused space
keeps the plain background. There is no divider stroke above the bottom bar.
GitHub is visibly unavailable until the owner
creates a repository. No URL is invented and no repository is published.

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

`src/sims_launcher_shell.h` owns the title's layout. A guarded, seven-line
recomp-ui hook includes it only for this launcher's target. Shared widgets,
picker, confirmation dialogs and launch worker remain in the upstream backend.
Other views use its existing renderer. Patches are applied reproducibly by
`scripts/apply-runtime-patches.ps1`; generated game sources are never edited.

Run `python scripts/test-launcher-staging.py` for path/identity/input-preservation
checks with synthetic fixtures. TESTING.md records real-window and replay
results. Physical Xbox navigation, narrow-window layouts and owner approval
of the final look remain manual checks.

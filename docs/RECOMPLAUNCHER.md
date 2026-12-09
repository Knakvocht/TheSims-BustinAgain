# RecompLauncher integration plan

See [PUBLICATION.md](PUBLICATION.md) before publishing any archive. The current
EXE links ROM-derived translated game code. A player-supplied ROM requirement
alone does not settle permission to distribute that EXE. The portable layout
below is a technical target, not clearance for the present local build.

RecompLauncher is a post-parity distribution target, not part of the first
boot milestone. The official SDK describes a portable GitHub release archive
with `recomplauncher.json` beside the executable. It supports player-provided
inputs, settings, preparation steps, save folders and verified input hashes.

## Planned release contract

- Publish a portable Windows x64 ZIP, not an installer.
- Put `recomplauncher.json` at the archive root beside the native executable.
- Keep saves, settings and caches below the launcher-provided data directory.
- Never ask RecompLauncher to distribute or share the GBA BIOS. If a BIOS input
  is required, request a player-supplied local file and verify its hash in our
  own preparation path.
- Add controller-first navigation, clean quit, and launcher mode detection
  before requesting catalog support.
- Add the launcher manifest only after the native host and packaging layout are
  stable; do not commit a fake manifest now.

## Achievements plan

Recomp Achievements is separate from `recomplauncher.json`. The current guide
describes a small library integrated into the recomp which reports unlocks to
RecompLauncher. For this GBA title, the likely model is event-based reporting:
define stable achievement IDs/events, then emit them from validated gameplay
events such as first boot, character creation, missions, minigames and story
completion.

Achievements must not change game behaviour. Each event needs a deterministic
trigger and a regression test or trace. The final achievement list should be
planned through the official list-builder/community process after the full
campaign has been validated.

References:

- [RecompLauncher SDK guide](https://recomplauncher.com/sdk-files/guide.md)
- [Recomp Achievements section](https://recomplauncher.com/sdk-files/guide.md#achievements)
- [Achievements page](https://recomplauncher.com/achievements)

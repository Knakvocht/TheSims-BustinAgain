# The Sims: Bustin' Again

<p align="center">
  <img src="assets/branding/bustin-again.png" alt="The Sims: Bustin' Again project cover" width="420">
</p>

**A fan project bringing the Game Boy Advance version of The Sims: Bustin' Out to Windows PCs.**

Return to SimValley, meet its residents, take on odd jobs and work your way
from the farm to a place of your own. Bustin' Again aims to preserve the
original gameplay, graphics, dialogue and music while making the game more
comfortable to play on a modern PC.

The project uses [GBARecomp](https://github.com/mstan/gbarecomp) to turn the
original game code into a native PC application.

## How far along is it?

The game is running in development, and the first few missions have been
completed during playtesting. Current development builds include:

- Xbox controller support, including the analogue stick.
- A custom Frutiger Aero launcher with ROM selection and settings.
- Discord Rich Presence showing your in-game location and status.
- Startup without a separate GBA BIOS file.

**It is still a work in progress.** Moving between locations can be slow,
and the full story, later missions, minigames and save/load behaviour still
need broader testing.

## How does playing work?

The current development launcher follows this flow:

1. Select your own legally obtained game ROM.
2. Let the launcher prepare the PC version on your computer. This takes a few minutes.
3. Press **Play**. Later launches reuse the prepared game.

Preparation is repeated when a relevant update requires it. Your saves and
settings are kept separately from the prepared game files.

Development currently uses the multilingual USA/Europe GBA version, which
includes English, French, German, Spanish, Italian and Dutch. Other ROM
versions are not currently supported.

## Can I download it yet?

**There is no ready-to-play public release yet.** This repository currently
shares the source code and development progress. The preparation flow above
is working locally, but packaging and testing on a fresh Windows setup are
still needed before a public download.

You will need your own game ROM. ROMs and BIOS files are not provided here.

## What's next?

- Improve the pauses when moving between locations.
- Test more missions, minigames, audio and saving/loading.
- Make the launcher and first-time setup ready for more players.
- Work towards RecompLauncher support and optional achievements once the game is stable.

Follow the [progress updates](docs/PROGRESS.md) or see the [roadmap](docs/ROADMAP.md)
and [known issues](docs/KNOWN_ISSUES.md) for more detail.

## Credits and development

Built with [GBARecomp](https://github.com/mstan/gbarecomp), with research help
from [tsbodp](https://github.com/DaBrown95/tsbodp) and
[BustinOutGBADecomp](https://github.com/SimsAdvanceRet/BustinOutGBADecomp).

Want to explore the code? Start with the [Windows source setup](docs/SOURCE_SETUP.md).
[Developer notes](docs/DEVELOPMENT_NOTES.md), [technical notes](docs/TECHNICAL.md) and
[test results](docs/TESTING.md) cover the implementation and its current limits.
Development agents should also read the [agent instructions](docs/AGENTS.md).

This is an unofficial fan project, unaffiliated with Electronic Arts, Maxis,
Griptonite Games or Nintendo. Game characters, branding and trademarks belong
to their respective owners. The project cover was supplied by the owner.

No general reuse license has been selected for the project's own code or cover.
Third-party components retain their own licenses; see
[third-party notices](docs/THIRD_PARTY_NOTICES.md).

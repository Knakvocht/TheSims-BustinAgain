# The Sims: Bustin' Again

<p align="center">
  <img src="assets/branding/bustin-again.png" alt="The Sims: Bustin' Again project cover" width="420">
</p>

<p align="center">
  <a href="https://playported.com/ports/3983-the-sims-bustin-out/"><img src="https://playported.com/badge.svg" alt="Listed on PlayPorted"></a>
  <a href="https://recomplauncher.com"><picture><source media="(prefers-color-scheme: dark)" srcset="https://recomplauncher.com/assets/press/launcher/badge-light.svg"><img alt="Get it on RecompLauncher" src="https://recomplauncher.com/assets/press/launcher/badge-dark.svg" height="48"></picture></a>
</p>

**A fan project bringing the Game Boy Advance version of The Sims: Bustin' Out to Windows and Linux.**

Return to SimValley, meet its residents, take on odd jobs and work your way
from the farm to a place of your own. Bustin' Again aims to preserve the
original gameplay, graphics, dialogue and music while making the game more
comfortable to play on a modern PC.

The project uses [GBARecomp](https://github.com/mstan/gbarecomp) to turn the
original game code into a native desktop application.

## Screenshots

<p align="center">
  <strong>Frutiger Aero launcher</strong><br>
  <img src="docs/screenshots/launcher.png" alt="Frutiger Aero launcher" width="650">
</p>

<p align="center">
  <strong>Bustin' Again title screen</strong><br>
  <img src="docs/screenshots/title-screen.png" alt="Bustin' Again title screen" width="480">
</p>

<p align="center">
  <strong>Gameplay at Hayseed Farm</strong><br>
  <img src="docs/screenshots/farm-gameplay.jpg" alt="Gameplay at Hayseed Farm" width="480">
</p>

<p align="center">
  <strong>Exploring the barn</strong><br>
  <img src="docs/screenshots/barn-gameplay.jpg" alt="Exploring the barn" width="480">
</p>

The launcher lets you select your own ROM. The title screen is prepared locally
from the supported ROM and the project artwork.

## How far along is it?

The game is running in development, and the first few missions have been
completed during playtesting. I also tested the alpha.2 release on a second PC.
The title screens look good, the game plays well on the farm, and saving and
loading worked in my playtest. Current
development builds include:

- Xbox controller support, including the analogue stick.
- A custom Frutiger Aero launcher with ROM selection and settings.
- Discord Rich Presence showing your in-game location and status on Windows.
  Linux support is planned.
- Startup without a separate GBA BIOS file.
- A custom Bustin' Again title screen in the launcher-prepared game.

**It is still a work in progress.** Moving between locations can be slow,
and the full story, later missions, minigames and save/load across more paths
still need broader testing. The new title screen has been checked in all six
languages.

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

## Download the early test release

Get the downloads and SHA-256 checksums from the [v0.1.0-alpha.3 pre-release](https://github.com/Knakvocht/TheSims-BustinAgain/releases/tag/v0.1.0-alpha.3).

- [Linux x86_64](https://github.com/Knakvocht/TheSims-BustinAgain/releases/download/v0.1.0-alpha.3/TheSimsBustinAgain-v0.1.0-alpha.3-Linux-x86_64.tar.gz). Extract the archive and run `./TheSimsBustinAgainLauncher`. The launcher includes its compiler, build tools, Python and development libraries. You do not need to install them separately. Tested on Linux Mint 22.3.
- [Windows x64](https://github.com/Knakvocht/TheSims-BustinAgain/releases/download/v0.1.0-alpha.3/TheSimsBustinAgain-v0.1.0-alpha.2-Windows-x64.zip). This is the original alpha.2 ZIP. Extract it to a short path such as `C:\Games\BustinAgain` and open the launcher.

Select your own supported ROM in the launcher. The first preparation can take a
few minutes. Both downloads include the title artwork and require no BIOS image.

This is an early test release. Please keep a backup of your saves.

## What's next?

- Improve the pauses when moving between locations.
- Test more missions, minigames, audio and additional save/load scenarios.
- Make the launcher and first-time setup ready for more players.
- Add optional achievements once the game is stable.

Follow the [progress updates](docs/PROGRESS.md) or see the [roadmap](docs/ROADMAP.md)
and [known issues](docs/KNOWN_ISSUES.md) for more detail.

## Credits and development

Built with [GBARecomp](https://github.com/mstan/gbarecomp).

Want to explore the code? Start with the [Windows source setup](docs/SOURCE_SETUP.md)
or the [Linux setup](docs/LINUX_SETUP.md).
[Developer notes](docs/DEVELOPMENT_NOTES.md), [technical notes](docs/TECHNICAL.md) and
[test results](docs/TESTING.md) cover the implementation and its current limits.

This is an unofficial fan project, unaffiliated with Electronic Arts, Maxis,
Griptonite Games or Nintendo. Game characters, branding and trademarks belong
to their respective owners. I supplied the project cover.

No general reuse license has been selected for the project's own code or cover.
Third-party components retain their own licenses; see
[third-party notices](docs/THIRD_PARTY_NOTICES.md).

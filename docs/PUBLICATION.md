# Source publication — 2026-12-09

## Current distribution

Windows alpha.2 and Linux alpha.3 are published as portable launchers with
local ROM preparation. Their archives omit ROMs, BIOS files, saves and prepared
game executables. The release includes the approved title design inputs.
See the release page for checksums and separate toolchain source archives.
The historical notes below describe the initial source-publication review.

The README gallery contains a cropped launcher screenshot and a title-screen
capture. Only their exact SHA-256 hashes at `docs/screenshots/launcher.png` and
`docs/screenshots/title-screen.png` are exempted by the publication audit.
The title capture contains game-rendered imagery. Confirm permission for its
public display if required before publishing; the audit does not establish rights.

The source repository can be prepared as an explicitly experimental development
project before full gameplay parity. A source publication and a downloadable
native player are different deliverables. The owner explicitly authorized
publishing the current source at
[Knakvocht/TheSims-BustinAgain](https://github.com/Knakvocht/TheSims-BustinAgain).
The existing remote main contained only an initial README commit; retain that
history when joining it to the local project. No binary release is included.
The first source push succeeded at `fdf5e50`; `main` tracks `origin/main`.
No force-push was used. No GitHub Release or binary asset was uploaded.
Subsequent owner request: the supplied README cover is published at
`assets/branding/bustin-again.png`. The publication audit allows only this
explicitly authorized path and SHA-256; other artwork remains private.

## Source repository

- Tracked paths and all reachable Git object paths were inspected. No paths
  ending in .gba/.bin/.sav/.png/.tga/.exe/.dll/.zip/.replay, or under generated
  build directories, were found. This is a filename/history inventory, not a
  complete content or rights audit.
- Original ROM, optional BIOS, owner's cover, generated code, native players,
  recordings and private saves stay local. Keep third-party license notices
  and reproducible patches. The Discord application ID is public metadata,
  not a client secret; do not add Discord credentials.
- Source snapshot checks: all 36 initially reachable commits, including the
  fetched remote README, passed the path/binary/common-credential audit (293
  unique blobs). Re-run `scripts/audit-publication.py` after the final commits
  and before pushing; synthetic rejection tests are in
  `scripts/test-publication-audit.py`. This does not establish rights or detect
  every secret. No ROM/BIOS/game artwork/builds are publication inputs.
- No general license has been selected for the project's own original code;
  do not invent one on the owner's behalf. README states that no additional
  reuse license is granted. Third-party patches retain upstream terms, with
  full GBARecomp license/permissions texts retained under licenses/.
- Current build scripts assume a local MSYS2 toolchain, built recompiler,
  imported symbols and external checkouts. A fresh-machine/clean-checkout build
  has not been validated. SOURCE_SETUP.md records pinned checkouts, commands
  and this limitation explicitly; fresh-machine validation remains outstanding.

Local reference versions (plus the committed patches):

| Component | Commit |
| --- | --- |
| GBARecomp | 776b0faf70c25cebd52680525084a0691df82a84 |
| recomp-ui | f0a6c7d6a096513223cd490467490c01f41d291d |
| tsbodp symbol reference | 44d92642817d5e590c82f787d9e359f307001790 |

## Downloadable player

The current executable statically links ROM-derived recompiled game code.
Requiring a ROM at launch does not remove that translated code from the EXE.
[GBARecomp's README](https://github.com/mstan/gbarecomp/blob/main/README.md)
explicitly cautions against redistribution of generated game code without
permission. Its framework license and
[additional permissions](https://github.com/mstan/gbarecomp/blob/main/PERMISSIONS.md)
do not grant original-game rights. Do not treat omission of the .gba file as
clearance to publish the current binary.

Before a player release, resolve the distribution basis for translated game
code. An alternative to investigate is supplying project/runtime tooling and
building the game code locally from each player's own ROM; that preparation
flow now has a separate frontend and an offline local development candidate;
see LOCAL_RECOMPILATION.md and TESTING.md for tested scope. It remains static
recompilation. This is not clearance to redistribute the candidate's toolchain
or the locally generated executable; finish the separate source/license review.
Also assemble the runtime/library notices and a package without original game
art, BIOS, ROM, local paths or saves, then validate on another Windows setup.
Follow the same requirement for any RecompLauncher release.

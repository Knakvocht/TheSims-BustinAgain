# GitHub publication readiness — 2026-12-09

The source repository can be prepared as an explicitly experimental development
project before full gameplay parity. A source publication and a downloadable
native player are different deliverables. Nothing has been pushed or published;
there is currently no Git remote. Owner permission is required for publication.

## Source repository

- Tracked paths and all reachable Git object paths were inspected. No paths
  ending in .gba/.bin/.sav/.png/.tga/.exe/.dll/.zip/.replay, or under generated
  build directories, were found. This is a filename/history inventory, not a
  complete content or rights audit.
- Original ROM, optional BIOS, owner's cover, generated code, native players,
  recordings and private saves stay local. Keep third-party license notices
  and reproducible patches. The Discord application ID is public metadata,
  not a client secret; do not add Discord credentials.
- Before public handoff: choose a license for the project's own original code,
  finish content/history review, and verify/document a clean source checkout
  build with owner-provided inputs. No root project LICENSE is present yet.
  Third-party patches retain their upstream terms regardless of that choice.
- Current build scripts assume a local MSYS2 toolchain, built recompiler,
  imported symbols and external checkouts. A fresh-machine/clean-checkout build
  has not been validated. Document this explicitly if sharing a WIP earlier.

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

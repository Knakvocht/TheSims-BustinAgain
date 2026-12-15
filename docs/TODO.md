# TODO

## Gameplay validation

- Continue beyond the biker. Record the platform, release, mission, location
  and any problems. Play through minigames and later story events.
- Check saving, quitting and loading in additional locations. Back up saves
  first. Basic save/load passed on the second Windows PC.
- Check audio, controller and Discord status during later gameplay.
- Capture reproduction steps and relevant redacted logs for failures.
- Extend strict static replay coverage to new routes. Keep discovery runs
  with interpreter fallback separate from strict acceptance runs.

## Runtime and preparation

- Investigate possible computed references into ROM storage `0xfe2808`.
  An aligned-word scan cannot rule them out.
- Expand the branded replay beyond the recorded boot-to-save route.
- Keep the original-title BIOS-free reference build available.
- Investigate reusable ROM-independent objects and tool-pack size after
  provenance and license review. Preserve cache and replay validation.
- Evaluate immediate preparation cancellation, save import and ROM
  drag-and-drop. Load ROM is the supported selection flow.

## Distribution and launcher

- Implement Discord Rich Presence on Linux using Discord IPC Unix-domain
  sockets. Test connection, reconnect and location/Simoleons updates with the
  Linux desktop client. Linux alpha.3 does not provide presence yet.

- Test a clean Windows installation without developer tools and additional
  Linux environments. Check narrow windows, DPI and monitor arrangements.
- Verify approved design inputs in each release. Source checkouts require
  these inputs locally; ROM-derived assets remain private.
- Implement and validate the Linux release workflow described in
  [LINUX_SETUP.md](LINUX_SETUP.md).
- Select a license for the project's own code when ready. Review third-party
  and toolchain obligations for each distributed bundle.
- Review RecompLauncher integration after gameplay qualification. Define and
  test achievement triggers from confirmed progression events.

## Deferred

- Investigate other location-transition delays when work on performance
  resumes. Biker Bar measurements cover only the tested route.
- Evaluate optional widescreen, frame pacing and handheld support after
  gameplay stabilizes.

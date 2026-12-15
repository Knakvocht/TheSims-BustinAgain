# Discord Rich Presence

## Platform status

Rich Presence is implemented for Windows. On Linux the current bridge has no
IPC transport, so Discord presence does not work in the alpha.3 release.
The planned work is to add Unix-domain socket support, reconnect handling
and tests for activity updates on Linux. Verify against the Discord desktop
client before marking Linux support complete.

The native Windows host has a non-blocking Rich Presence bridge. The supplied
Discord Application ID is compiled into the executable, so launching the game
directly still enables Rich Presence. The environment variable can override it
for development or testing.

## Local setup

1. Create an application in the [Discord Developer Portal](https://discord.com/developers/applications).
2. Copy its **Application ID**.
3. Start the game from PowerShell with:

```powershell
$env:SIMS_DISCORD_CLIENT_ID = 'YOUR_DISCORD_APPLICATION_ID'
$env:SIMS_DISCORD_DEBUG = '1'
powershell -ExecutionPolicy Bypass -File .\scripts\launch.ps1 `
  -Executable .\build-sims\TheSimsBustinAgain.exe `
  -BiosPath .\BIOS\gba_bios.bin
```

Alternatively, pass the ID directly to the launcher script. This is useful
when starting from a fresh PowerShell window:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\launch.ps1 `
  -Executable .\build-sims\TheSimsBustinAgain.exe `
  -BiosPath .\BIOS\gba_bios.bin `
  -DiscordClientId 'YOUR_DISCORD_APPLICATION_ID' -DiscordDebug
```

The presence starts with `Simoleons: --`. Once the emulated game begins, the
details line reports the current Simoleons value from GBA RAM address
`0x03003954`, and the state line reports the current scene using the 000–049
location table in `LOCATION_STATUS.md`. The Discord elapsed-time counter shows
the current native game session duration.
The bridge intentionally has no Discord DLL dependency in the repository.

With `SIMS_DISCORD_DEBUG=1`, PowerShell shows whether the Discord IPC pipe was
found and whether the handshake completed. Do not share the Application ID in
public logs if you prefer to keep it private.

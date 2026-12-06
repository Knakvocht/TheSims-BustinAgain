# Discord Rich Presence

The native Windows host has an optional, non-blocking Rich Presence bridge.
It does not require Discord to be installed for the game to run and does not
send any game data when the feature is not configured.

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

The presence starts with `In launcher`. Once the emulated game begins, the
current scene is reported as a location name where the ID is confirmed. Scene
6 is currently labelled `At the farm`; other IDs remain numeric as `At scene N`
until their locations are confirmed from live transitions.
The bridge intentionally has no Discord dependency in the repository and no
client ID is stored in Git.

With `SIMS_DISCORD_DEBUG=1`, PowerShell shows whether the Discord IPC pipe was
found and whether the handshake completed. Do not share the Application ID in
public logs if you prefer to keep it private.

[CmdletBinding()]
param(
    [string]$Executable = '',
    [string]$BiosPath = '',
    [string]$DiscordClientId = '',
    [switch]$DiscordDebug
)

$ErrorActionPreference = 'Stop'
if (-not $Executable) { throw 'Pass -Executable with the locally built native host.' }
if (-not (Test-Path -LiteralPath $Executable)) { throw "Executable not found: $Executable" }
if ($BiosPath -and -not (Test-Path -LiteralPath $BiosPath)) { throw "BIOS not found: $BiosPath" }
if ($DiscordClientId) { $env:SIMS_DISCORD_CLIENT_ID = $DiscordClientId }
if ($DiscordDebug) { $env:SIMS_DISCORD_DEBUG = '1' }
if ($BiosPath) { & $Executable --bios $BiosPath }
else { & $Executable }
if ($LASTEXITCODE -ne 0) { throw "Game exited with code $LASTEXITCODE" }

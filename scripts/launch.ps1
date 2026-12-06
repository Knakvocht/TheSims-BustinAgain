[CmdletBinding()]
param([string]$Executable = '', [string]$BiosPath = '')

$ErrorActionPreference = 'Stop'
if (-not $Executable) { throw 'Pass -Executable with the locally built native host.' }
if (-not (Test-Path -LiteralPath $Executable)) { throw "Executable not found: $Executable" }
if (-not $BiosPath) { throw 'Pass -BiosPath with a legally obtained local GBA BIOS. It is never copied into this repository.' }
if (-not (Test-Path -LiteralPath $BiosPath)) { throw "BIOS not found: $BiosPath" }
& $Executable --bios $BiosPath

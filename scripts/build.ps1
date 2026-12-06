[CmdletBinding()]
param([string]$GbaRecompRoot = $env:GBARECOMP_ROOT)

$ErrorActionPreference = 'Stop'
& (Join-Path $PSScriptRoot 'inspect-rom.ps1')
if (-not $GbaRecompRoot) { throw 'Set GBARECOMP_ROOT to a checked-out GBARecomp repository first.' }
$cli = Join-Path $GbaRecompRoot 'tools\cli.py'
if (-not (Test-Path -LiteralPath $cli)) { throw "GBARecomp CLI not found: $cli" }
$output = Join-Path (Split-Path $PSScriptRoot -Parent) 'out\recomp'
$rom = Join-Path (Split-Path $PSScriptRoot -Parent) 'ROM\Sims, The - Bustin'' Out (USA, Europe) (En,Fr,De,Es,It,Nl).gba'
python $cli build --rom $rom --output $output
Write-Output "Generated project: $output"
Write-Output 'A native executable still requires the game-specific host integration; this script does not claim a playable build.'

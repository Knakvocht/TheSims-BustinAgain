[CmdletBinding()]
param([switch]$CloneGbaRecomp, [string]$GbaRecompRoot = '')

$ErrorActionPreference = 'Stop'
& (Join-Path $PSScriptRoot 'check-environment.ps1')
if (-not $CloneGbaRecomp) {
    Write-Output 'No installation was attempted. Use Developer PowerShell for VS 2022 and rerun this check after installing the prerequisites.'
    exit 0
}
if (-not $GbaRecompRoot) { $GbaRecompRoot = Join-Path (Split-Path $PSScriptRoot -Parent) 'external\gbarecomp' }
if (Test-Path -LiteralPath $GbaRecompRoot) { throw "Refusing to overwrite existing path: $GbaRecompRoot" }
New-Item -ItemType Directory -Force -Path (Split-Path $GbaRecompRoot -Parent) | Out-Null
git clone --recurse-submodules https://github.com/mstan/gbarecomp.git $GbaRecompRoot
if ($LASTEXITCODE -ne 0) { throw "GBARecomp clone failed with exit code $LASTEXITCODE" }
Write-Output "GBARecomp cloned to: $GbaRecompRoot"

[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
& (Join-Path $PSScriptRoot 'inspect-rom.ps1')
git diff --check
Write-Output 'Repository-level checks passed.'

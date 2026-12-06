[CmdletBinding()]
param([string]$RomPath = '')

$ErrorActionPreference = 'Stop'
if (-not $RomPath) {
    $RomPath = Join-Path $PSScriptRoot '..\ROM\Sims, The - Bustin'' Out (USA, Europe) (En,Fr,De,Es,It,Nl).gba'
}
$resolved = Resolve-Path -LiteralPath $RomPath -ErrorAction Stop
$item = Get-Item -LiteralPath $resolved
$sha1 = (Get-FileHash -LiteralPath $resolved -Algorithm SHA1).Hash.ToUpperInvariant()
$sha256 = (Get-FileHash -LiteralPath $resolved -Algorithm SHA256).Hash.ToUpperInvariant()
$bytes = [IO.File]::ReadAllBytes($resolved)
$title = [Text.Encoding]::ASCII.GetString($bytes[160..171]).Trim([char]0)
$gameCode = [Text.Encoding]::ASCII.GetString($bytes[172..175])
$version = $bytes[188]
Write-Output "Path: $($item.FullName)"
Write-Output "Size: $($item.Length) bytes"
Write-Output "SHA1: $sha1"
Write-Output "SHA256: $sha256"
Write-Output "Header title: $title"
Write-Output "Game code: $gameCode"
Write-Output "Revision byte: $version"
if ($item.Length -ne 16777216) { throw 'Unexpected ROM size; refusing to continue.' }
if ($sha1 -ne 'FB5662172FADEBF4577F6F6F163741FC041C11E6') { throw 'Unexpected ROM SHA-1; refusing to continue.' }
Write-Output 'Identity: expected multilingual USA/Europe rev0'

[CmdletBinding()]
param(
    [string]$RomMap = '',
    [string]$Output = ''
)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
if (-not $RomMap) { $RomMap = Join-Path $projectRoot 'external\tsbodp\config\rev0\rom-map.json' }
if (-not $Output) { $Output = Join-Path $projectRoot 'out\symbols\sims_rev0_symbols.tsv' }

$map = Get-Content -Raw -LiteralPath $RomMap | ConvertFrom-Json
if ($map.reference_sha256.ToLowerInvariant() -ne '92ead9ff9467dbc23780e768278fe2e4bf7a0708447a0785770c129a5dbdb06e') {
    throw 'The tsbodp ROM map is not the expected rev0 map.'
}

$rows = @($map.rows | Where-Object {
    $_.status -eq 'mapped_code' -and $_.name -and $_.entry_rom_offset -ne $null -and $_.mode -in @('ARM', 'Thumb')
} | ForEach-Object {
    $address = 0x08000000 + [int64]$_.entry_rom_offset
    [PSCustomObject]@{
        Address = ('0x{0:X8}' -f $address)
        Mode = $_.mode.ToLowerInvariant()
        Name = $_.name
    }
} | Sort-Object Address,Mode,Name -Unique)

$parent = Split-Path $Output -Parent
New-Item -ItemType Directory -Force -Path $parent | Out-Null
$lines = @(
    '# Generated from tsbodp/config/rev0/rom-map.json; do not edit by hand.'
    '# addr<TAB>mode<TAB>name'
)
$lines += $rows | ForEach-Object { "$($_.Address)`t$($_.Mode)`t$($_.Name)" }
[IO.File]::WriteAllLines([IO.Path]::GetFullPath($Output), $lines)
Write-Output "Wrote $($rows.Count) symbol seeds to $Output"

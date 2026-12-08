[CmdletBinding()]
param(
    [string]$BuildDirectory = 'build-sims-bios-free',
    [string]$BiosPath = ''
)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$buildPath = Join-Path $projectRoot $BuildDirectory
$oldPath = $env:Path
try {
    $env:Path = "C:\msys64\mingw64\bin;$oldPath"
    & 'C:\msys64\mingw64\bin\cmake.exe' --build $buildPath `
        --target bios_irq_hle_tests bios_fast_set_tests bios_native_math_tests --parallel 3
    if ($LASTEXITCODE -ne 0) { throw 'BIOS service test build failed.' }
    & (Join-Path $buildPath 'gbarecomp_build\bios_irq_hle_tests.exe')
    if ($LASTEXITCODE -ne 0) { throw 'Native BIOS IRQ/wait tests failed.' }
    if ($BiosPath) {
        if (-not [IO.Path]::IsPathRooted($BiosPath)) { $BiosPath = Join-Path $projectRoot $BiosPath }
        $referenceBios = (Resolve-Path -LiteralPath $BiosPath).Path
        foreach ($test in @('bios_fast_set_tests', 'bios_native_math_tests')) {
            & (Join-Path $buildPath "gbarecomp_build\$test.exe") $referenceBios
            if ($LASTEXITCODE -ne 0) { throw "$test failed." }
        }
    } else {
        Write-Output 'Original-BIOS oracle comparisons skipped; use -BiosPath with your local dump to run them.'
    }
} finally { $env:Path = $oldPath }

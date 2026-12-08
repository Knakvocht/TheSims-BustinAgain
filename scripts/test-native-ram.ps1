[CmdletBinding()]
param([string]$BuildDirectory = 'build-sims-audio')

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$buildPath = Join-Path $projectRoot $BuildDirectory
$oldPath = $env:Path
try {
    $env:Path = "C:\msys64\mingw64\bin;$oldPath"
    & 'C:\msys64\mingw64\bin\cmake.exe' --build $buildPath `
        --target codegen_tests ram_templates_tests native_ram_code_view_tests --parallel 4
    if ($LASTEXITCODE -ne 0) { throw 'Native RAM test build failed.' }
    foreach ($test in @('codegen_tests', 'ram_templates_tests', 'native_ram_code_view_tests')) {
        & (Join-Path $buildPath "gbarecomp_build\$test.exe")
        if ($LASTEXITCODE -ne 0) { throw "$test failed." }
    }
} finally { $env:Path = $oldPath }

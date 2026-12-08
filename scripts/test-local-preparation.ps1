[CmdletBinding()]
param([string]$ToolchainRoot = 'C:\msys64\mingw64')
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$toolBin = Join-Path $ToolchainRoot 'bin'
$env:Path = "$toolBin;$env:Path"
Push-Location -LiteralPath $projectRoot
try {
    New-Item -ItemType Directory -Force out | Out-Null
    foreach ($test in @('test-local-preparation.py','test-launcher-staging.py','test-launcher-icon.py')) {
        & (Join-Path $toolBin 'python3.14.exe') (Join-Path $PSScriptRoot $test)
        if ($LASTEXITCODE -ne 0) { throw "Failed: $test" }
    }
    & (Join-Path $toolBin 'gcc.exe') -x c -Iexternal/recomp-ui/src/common -c `
        external/recomp-ui/src/common/launcher_ini.inc -o out/local-settings-ini.obj
    if ($LASTEXITCODE -ne 0) { throw 'INI test support compilation failed' }
    & (Join-Path $toolBin 'g++.exe') -std=c++20 -Isrc -Iexternal/recomp-ui/src `
        -Iexternal/recomp-ui/src/common tests/local_settings_test.cpp out/local-settings-ini.obj `
        -o out/local-settings-test.exe
    if ($LASTEXITCODE -ne 0) { throw 'Settings contract test compilation failed' }
    & ./out/local-settings-test.exe out/local-settings-test.ini
    if ($LASTEXITCODE -ne 0) { throw 'Settings contract test failed' }
} finally { Pop-Location }

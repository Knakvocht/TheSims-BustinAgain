[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$compiler = 'C:\msys64\mingw64\bin\g++.exe'
$testDirectory = Join-Path $projectRoot 'out\tests'
New-Item -ItemType Directory -Force -Path $testDirectory | Out-Null
$binary = Join-Path $testDirectory 'replay_clock_sync_test.exe'
$oldPath = $env:Path
$oldTargets = [Environment]::GetEnvironmentVariable('SIMS_REPLAY_CLOCK_TARGETS', 'Process')
$oldCapture = [Environment]::GetEnvironmentVariable('SIMS_REPLAY_CLOCK_CAPTURE', 'Process')
try {
    $env:Path = "C:\msys64\mingw64\bin;$oldPath"
    [Environment]::SetEnvironmentVariable('SIMS_REPLAY_CLOCK_TARGETS', $null, 'Process')
    [Environment]::SetEnvironmentVariable('SIMS_REPLAY_CLOCK_CAPTURE', $null, 'Process')
    & $compiler -std=c++20 -O2 "-I$(Join-Path $projectRoot 'src')" `
        (Join-Path $projectRoot 'tests\replay_clock_sync_test.cpp') -o $binary
    if ($LASTEXITCODE -ne 0) { throw 'Clock sync test compilation failed.' }
    & $binary
    if ($LASTEXITCODE -ne 0) { throw 'Default clock sync contract failed.' }
    $env:SIMS_REPLAY_CLOCK_TARGETS = Join-Path $projectRoot 'tests\fixtures\clock-valid.txt'
    & $binary schedule
    if ($LASTEXITCODE -ne 0) { throw 'Scheduled clock sync contract failed.' }
    $env:SIMS_REPLAY_CLOCK_TARGETS = Join-Path $projectRoot 'tests\fixtures\clock-truncated.txt'
    & $binary invalid
    if ($LASTEXITCODE -ne 0) { throw 'Malformed clock schedule was not rejected.' }
} finally {
    $env:Path = $oldPath
    [Environment]::SetEnvironmentVariable('SIMS_REPLAY_CLOCK_TARGETS', $oldTargets, 'Process')
    [Environment]::SetEnvironmentVariable('SIMS_REPLAY_CLOCK_CAPTURE', $oldCapture, 'Process')
}

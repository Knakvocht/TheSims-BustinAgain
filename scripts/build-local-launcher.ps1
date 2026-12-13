[CmdletBinding()]
param(
    [string]$ToolchainRoot = 'C:\msys64\mingw64',
    [string]$BuildDirectory = 'build-bootstrap',
    [string]$BundleDirectory = 'out\local-recomp-dev',
    [string]$LauncherArtwork = '',
    [string]$TitleWordmark = '',
    [switch]$StageBundle
)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$defaultWordmark = Join-Path $projectRoot 'assets\branding\title-wordmark.png'
if (-not $TitleWordmark -and (Test-Path -LiteralPath $defaultWordmark)) {
    $TitleWordmark = $defaultWordmark
}
$toolBin = Join-Path $ToolchainRoot 'bin'
$env:Path = "$toolBin;$env:Path"
& (Join-Path $PSScriptRoot 'apply-runtime-patches.ps1')
$buildPath = Join-Path $projectRoot $BuildDirectory
$artworkArguments = @()
if ($LauncherArtwork) {
    $artworkArguments += "-DSIMS_LAUNCHER_ARTWORK=$((Resolve-Path -LiteralPath $LauncherArtwork).Path)"
}
if ($TitleWordmark) {
    $artworkArguments += "-DSIMS_TITLE_WORDMARK=$((Resolve-Path -LiteralPath $TitleWordmark).Path)"
}
& (Join-Path $toolBin 'cmake.exe') -S $projectRoot -B $buildPath -G Ninja `
    -DSIMS_BOOTSTRAP_ONLY=ON -DCMAKE_BUILD_TYPE=Release `
    "-DCMAKE_C_COMPILER=$(Join-Path $toolBin 'gcc.exe')" `
    "-DCMAKE_CXX_COMPILER=$(Join-Path $toolBin 'g++.exe')" `
    "-DPython3_EXECUTABLE=$(Join-Path $toolBin 'python3.14.exe')" @artworkArguments
if ($LASTEXITCODE -ne 0) { throw 'ROM-free launcher configuration failed' }
& (Join-Path $toolBin 'cmake.exe') --build $buildPath --parallel 4
if ($LASTEXITCODE -ne 0) { throw 'ROM-free launcher build failed' }
if ($StageBundle) {
    $bundleArguments = @()
    if ($LauncherArtwork -or $TitleWordmark) { $bundleArguments += '--private-artwork' }
    & (Join-Path $toolBin 'python3.14.exe') (Join-Path $PSScriptRoot 'stage-local-bundle.py') `
        --output (Join-Path $projectRoot $BundleDirectory) --toolchain $ToolchainRoot `
        --launcher (Join-Path $buildPath 'TheSimsBustinAgainLauncher.exe') @bundleArguments
    if ($LASTEXITCODE -ne 0) { throw 'Local development bundle staging failed' }
}

[CmdletBinding()]
param(
    [ValidateSet('Debug', 'Release')]
    [string]$Configuration = 'Debug',
    [string]$BuildDirectory = 'build-sims',
    [ValidateSet('lle', 'hle', 'qa-stop')]
    [string]$ExecutionProfile = 'hle',
    [ValidateSet('quick', 'release')]
    [string]$BuildProfile = 'quick',
    [string]$RecompConfig = 'config/sims_rev0.toml',
    [switch]$EnableRuntimeRecompilation,
    [string[]]$ConfigOverlays = @(),
    [switch]$WithBios,
    [string]$LauncherArtwork = ''
)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$mingwRoot = 'C:\msys64\mingw64\bin'
$cmake = Join-Path $mingwRoot 'cmake.exe'
$ninja = Join-Path $mingwRoot 'ninja.exe'
$gcc = Join-Path $mingwRoot 'gcc.exe'
$gxx = Join-Path $mingwRoot 'g++.exe'
$recompiler = Join-Path $projectRoot 'external\gbarecomp\build-mingw\gba_recompile.exe'
$rom = Join-Path $projectRoot 'ROM\Sims, The - Bustin'' Out (USA, Europe) (En,Fr,De,Es,It,Nl).gba'
$bios = Join-Path $projectRoot 'BIOS\gba_bios.bin'
$biosFree = $ExecutionProfile -ne 'lle' -and -not $WithBios
if ($biosFree) { $bios = '' }
$symbols = Join-Path $projectRoot 'out\symbols\sims_rev0_symbols.tsv'
$buildPath = Join-Path $projectRoot $BuildDirectory
$configPath = if ([IO.Path]::IsPathRooted($RecompConfig)) { $RecompConfig } else { Join-Path $projectRoot $RecompConfig }
# A semicolon list also works through Windows PowerShell -File, whose native
# command-line interface cannot reliably bind array-valued parameters.
$ConfigOverlays = @($ConfigOverlays | ForEach-Object { $_ -split ';' } | Where-Object { $_ })
foreach ($overlay in $ConfigOverlays) {
    if ([IO.Path]::IsPathRooted($overlay)) { throw 'ConfigOverlays must use project-relative paths.' }
    if (-not (Test-Path -LiteralPath (Join-Path $projectRoot $overlay))) {
        throw "Config overlay not found: $overlay"
    }
}

foreach ($required in @($cmake, $ninja, $gcc, $gxx, $recompiler, $rom, $symbols, $configPath) + @($bios | Where-Object { $_ })) {
    if (-not (Test-Path -LiteralPath $required)) {
        throw "Required build input not found: $required"
    }
}

$env:Path = "$mingwRoot;$env:Path"
$launcherArgs = @()
if ($LauncherArtwork) {
    $launcherArgs += "-DSIMS_LAUNCHER_ARTWORK=$((Resolve-Path -LiteralPath $LauncherArtwork).Path)"
}
& (Join-Path $PSScriptRoot 'apply-runtime-patches.ps1')
# Keep the generator synchronized with reviewed compiler patches. A stale host
# tool would otherwise emit old guards despite a newly patched runtime.
& $cmake --build (Split-Path $recompiler -Parent) --target gba_recompile --parallel 4
if ($LASTEXITCODE -ne 0) { throw "Host recompiler build failed with exit code $LASTEXITCODE" }
& $cmake -S $projectRoot -B $buildPath -G Ninja `
    "-DCMAKE_BUILD_TYPE=$Configuration" `
    "-DCMAKE_C_COMPILER=$gcc" `
    "-DCMAKE_CXX_COMPILER=$gxx" `
    "-DCMAKE_MAKE_PROGRAM=$ninja" `
    "-DGBARECOMP_ROM=$rom" `
    "-DGBARECOMP_BIOS=$bios" `
    "-DSIMS_BIOS_FREE=$($biosFree.ToString().ToUpperInvariant())" `
    "-DGBARECOMP_RECOMPILER=$recompiler" `
    "-DGBARECOMP_EXECUTION_PROFILE=$ExecutionProfile" `
    "-DSIMS_RECOMP_CONFIG=$configPath" `
    "-DSIMS_RECOMP_OVERLAYS=$($ConfigOverlays -join ';')" `
    "-DSIMS_RUNTIME_RECOMPILATION=$($EnableRuntimeRecompilation.IsPresent.ToString().ToUpperInvariant())" `
    "-DGBARECOMP_BUILD_PROFILE=$BuildProfile" @launcherArgs
if ($LASTEXITCODE -ne 0) { throw "CMake configure failed with exit code $LASTEXITCODE" }

& $cmake --build $buildPath --parallel 4
if ($LASTEXITCODE -ne 0) { throw "Native build failed with exit code $LASTEXITCODE" }

$executable = Join-Path $buildPath 'TheSimsBustinAgain.exe'
if (-not (Test-Path -LiteralPath $executable)) { throw "Build completed without executable: $executable" }
Write-Output "Built: $executable"

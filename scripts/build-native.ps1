[CmdletBinding()]
param(
    [ValidateSet('Debug', 'Release')]
    [string]$Configuration = 'Debug',
    [string]$BuildDirectory = 'build-sims',
    [ValidateSet('lle', 'hle')]
    [string]$ExecutionProfile = 'lle',
    [ValidateSet('quick', 'release')]
    [string]$BuildProfile = 'quick',
    [string]$RecompConfig = 'config/sims_rev0.toml',
    [switch]$EnableRuntimeRecompilation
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
$symbols = Join-Path $projectRoot 'out\symbols\sims_rev0_symbols.tsv'
$buildPath = Join-Path $projectRoot $BuildDirectory
$configPath = if ([IO.Path]::IsPathRooted($RecompConfig)) { $RecompConfig } else { Join-Path $projectRoot $RecompConfig }

foreach ($required in @($cmake, $ninja, $gcc, $gxx, $recompiler, $rom, $bios, $symbols, $configPath)) {
    if (-not (Test-Path -LiteralPath $required)) {
        throw "Required build input not found: $required"
    }
}

$env:Path = "$mingwRoot;$env:Path"
& (Join-Path $PSScriptRoot 'apply-runtime-patches.ps1')
& $cmake -S $projectRoot -B $buildPath -G Ninja `
    "-DCMAKE_BUILD_TYPE=$Configuration" `
    "-DCMAKE_C_COMPILER=$gcc" `
    "-DCMAKE_CXX_COMPILER=$gxx" `
    "-DCMAKE_MAKE_PROGRAM=$ninja" `
    "-DGBARECOMP_ROM=$rom" `
    "-DGBARECOMP_BIOS=$bios" `
    "-DGBARECOMP_RECOMPILER=$recompiler" `
    "-DGBARECOMP_EXECUTION_PROFILE=$ExecutionProfile" `
    "-DSIMS_RECOMP_CONFIG=$configPath" `
    "-DSIMS_RUNTIME_RECOMPILATION=$($EnableRuntimeRecompilation.IsPresent.ToString().ToUpperInvariant())" `
    "-DGBARECOMP_BUILD_PROFILE=$BuildProfile"
if ($LASTEXITCODE -ne 0) { throw "CMake configure failed with exit code $LASTEXITCODE" }

& $cmake --build $buildPath --parallel 4
if ($LASTEXITCODE -ne 0) { throw "Native build failed with exit code $LASTEXITCODE" }

$executable = Join-Path $buildPath 'TheSimsBustinAgain.exe'
if (-not (Test-Path -LiteralPath $executable)) { throw "Build completed without executable: $executable" }
Write-Output "Built: $executable"

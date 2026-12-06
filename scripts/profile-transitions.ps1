[CmdletBinding()]
param(
    [string]$Executable = 'build-sims-hle\TheSimsBustinAgain.exe',
    [string]$BiosPath = 'BIOS\gba_bios.bin'
)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
if (-not [IO.Path]::IsPathRooted($Executable)) { $Executable = Join-Path $projectRoot $Executable }
if (-not [IO.Path]::IsPathRooted($BiosPath)) { $BiosPath = Join-Path $projectRoot $BiosPath }
$executablePath = (Resolve-Path -LiteralPath $Executable).Path
$resolvedBios = (Resolve-Path -LiteralPath $BiosPath).Path
$logDirectory = Join-Path $projectRoot 'out\profiles'
New-Item -ItemType Directory -Force -Path $logDirectory | Out-Null
$prefix = Join-Path $logDirectory (Get-Date -Format 'yyyyMMdd-HHmmss-fff')
$settings = @{
    GBARECOMP_SAMPLE = '1'
    GBARECOMP_SAMPLE_LIVE_SECONDS = '5'
    GBARECOMP_PHASE_PROF = '1'
    SIMS_DISCORD_DEBUG = '1'
}
$previous = @{}
try {
    foreach ($name in $settings.Keys) {
        $previous[$name] = [Environment]::GetEnvironmentVariable($name, 'Process')
        [Environment]::SetEnvironmentVariable($name, $settings[$name], 'Process')
    }
    Write-Output 'Load your save, cross a slow location boundary a few times, then close the game normally.'
    Write-Output "Profile output: $prefix.stderr.log"
    $gameProcess = Start-Process -FilePath $executablePath -WorkingDirectory $projectRoot `
        -ArgumentList @('--bios', ('"' + $resolvedBios + '"')) `
        -RedirectStandardOutput "$prefix.stdout.log" -RedirectStandardError "$prefix.stderr.log" `
        -PassThru -Wait
    Write-Output "Game exit code: $($gameProcess.ExitCode)"
    if ($gameProcess.ExitCode -ne 0) { throw "Game exited with code $($gameProcess.ExitCode); inspect $prefix.stderr.log" }
} finally {
    foreach ($name in $previous.Keys) {
        [Environment]::SetEnvironmentVariable($name, $previous[$name], 'Process')
    }
}

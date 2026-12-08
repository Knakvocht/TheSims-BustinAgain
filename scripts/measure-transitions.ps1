[CmdletBinding()]
param(
    [string]$Executable = 'build-sims-bios-free\TheSimsBustinAgain.exe',
    [string]$BiosPath = ''
)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
if (-not [IO.Path]::IsPathRooted($Executable)) { $Executable = Join-Path $projectRoot $Executable }
if ($BiosPath -and -not [IO.Path]::IsPathRooted($BiosPath)) { $BiosPath = Join-Path $projectRoot $BiosPath }
$executablePath = (Resolve-Path -LiteralPath $Executable).Path
$resolvedBios = if ($BiosPath) { (Resolve-Path -LiteralPath $BiosPath).Path } else { '' }
$directory = Join-Path $projectRoot 'out\frame-timings'
New-Item -ItemType Directory -Force -Path $directory | Out-Null
$prefix = Join-Path $directory (Get-Date -Format 'yyyyMMdd-HHmmss-fff')
$settings = @{
    SIMS_FRAME_TIMINGS = "$prefix.csv"
    GBARECOMP_SAMPLE = $null
    GBARECOMP_SAMPLE_LIVE_SECONDS = $null
    GBARECOMP_PHASE_PROF = $null
    GBARECOMP_DIAGNOSTICS_DUMP_FRAMES = $null
    SIMS_REPLAY_CLOCK_CAPTURE = $null
    SIMS_REPLAY_CLOCK_TARGETS = $null
}
$previous = @{}
try {
    foreach ($name in $settings.Keys) {
        $previous[$name] = [Environment]::GetEnvironmentVariable($name, 'Process')
        [Environment]::SetEnvironmentVariable($name, $settings[$name], 'Process')
    }
    Write-Output 'Cross the same location boundary three times, then close normally.'
    Write-Output "Frame timings: $prefix.csv"
    $gameProcess = Start-Process -FilePath $executablePath -WorkingDirectory $projectRoot `
        -ArgumentList @('--bios', ('"' + $resolvedBios + '"')) `
        -RedirectStandardOutput "$prefix.stdout.log" -RedirectStandardError "$prefix.stderr.log" `
        -PassThru -Wait
    if ($gameProcess.ExitCode -ne 0) { throw "Game exited with code $($gameProcess.ExitCode); inspect $prefix.stderr.log" }
    if (-not (Test-Path -LiteralPath "$prefix.csv")) {
        throw 'No frame CSV created. Build this executable with current sources and start the game from the launcher.'
    }
} finally {
    foreach ($name in $previous.Keys) {
        [Environment]::SetEnvironmentVariable($name, $previous[$name], 'Process')
    }
}

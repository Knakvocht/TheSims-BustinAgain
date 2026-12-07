[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$engineRoot = Join-Path $projectRoot 'external\gbarecomp'
$patchPath = Join-Path $projectRoot 'patches\gbarecomp-replay-clock-sync.patch'
try {
    # A failed reverse check is expected on a pristine checkout. Inspect the
    # status explicitly, including on Windows PowerShell 5.1.
    $ErrorActionPreference = 'Continue'
    & git -C $engineRoot apply --reverse --check $patchPath 2>$null
    $alreadyApplied = $LASTEXITCODE -eq 0
} finally { $ErrorActionPreference = 'Stop' }
if ($alreadyApplied) {
    Write-Output 'Runtime replay-clock patch already applied.'
    return
}
& git -C $engineRoot apply --check $patchPath
if ($LASTEXITCODE -ne 0) {
    throw 'Runtime patch does not apply cleanly. Preserve local engine changes and review the patch.'
}
& git -C $engineRoot apply $patchPath
if ($LASTEXITCODE -ne 0) { throw 'Could not apply runtime replay-clock patch.' }
Write-Output 'Applied runtime replay-clock diagnostic patch.'

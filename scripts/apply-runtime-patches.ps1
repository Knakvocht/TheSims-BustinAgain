[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$engineRoot = Join-Path $projectRoot 'external\gbarecomp'
function Apply-ReviewedPatch([string]$TargetRoot, [string]$PatchName) {
    $patchPath = Join-Path $projectRoot "patches\$PatchName"
    try {
        # A failed reverse check is expected on a pristine checkout.
        $ErrorActionPreference = 'Continue'
        & git -C $TargetRoot apply --reverse --check $patchPath 2>$null
        $alreadyApplied = $LASTEXITCODE -eq 0
    } finally { $ErrorActionPreference = 'Stop' }
    if ($alreadyApplied) {
        Write-Output "Already applied: $PatchName"
        return
    }
    & git -C $TargetRoot apply --check $patchPath
    if ($LASTEXITCODE -ne 0) {
        throw "Patch $PatchName conflicts. Preserve local engine changes and review the patch."
    }
    & git -C $TargetRoot apply $patchPath
    if ($LASTEXITCODE -ne 0) { throw "Could not apply $PatchName" }
    Write-Output "Applied: $PatchName"
}
Apply-ReviewedPatch $engineRoot 'gbarecomp-replay-clock-sync.patch'
Apply-ReviewedPatch $engineRoot 'gbarecomp-live-memory-shift.patch'
Apply-ReviewedPatch $engineRoot 'gbarecomp-bios-free-waits.patch'
Apply-ReviewedPatch $engineRoot 'gbarecomp-launcher-bios-visibility.patch'
Apply-ReviewedPatch $engineRoot 'gbarecomp-local-codegen-shards.patch'
Apply-ReviewedPatch $engineRoot 'gbarecomp-sims-borderless-window.patch'
Apply-ReviewedPatch $engineRoot 'gbarecomp-sims-exit-menu.patch'
Apply-ReviewedPatch $engineRoot 'gbarecomp-sims-title-overlay.patch'
Apply-ReviewedPatch (Join-Path $engineRoot 'external\arm-recomp-core') 'arm-core-live-memory-shift.patch'
Apply-ReviewedPatch (Join-Path $projectRoot 'external\recomp-ui') 'recomp-ui-title-shell.patch'

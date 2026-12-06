[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$tools = @('git', 'python', 'cmake', 'ninja', 'clang', 'clang++', 'cl', 'msbuild')
Write-Output 'The Sims: Bustin'' Again - Windows environment check'
foreach ($name in $tools) {
    $command = Get-Command $name -ErrorAction SilentlyContinue
    if ($command) { Write-Output ("{0}: FOUND ({1})" -f $name, $command.Source) }
    else { Write-Output ("{0}: MISSING" -f $name) }
}

if ($PSVersionTable.PSVersion.Major -lt 7) { Write-Warning 'PowerShell 7 is recommended.' }

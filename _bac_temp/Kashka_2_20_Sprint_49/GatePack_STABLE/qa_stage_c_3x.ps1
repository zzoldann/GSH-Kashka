cls
# GatePack_STABLE - unified runner wrapper (3x)
$ErrorActionPreference = 'Stop'

$repo = Split-Path -Parent $PSScriptRoot
$runner = Join-Path $repo 'tools\gatepack\qa_stage_c_runner.ps1'
if (-not (Test-Path $runner)) {
  Write-Host ('[FAIL] Runner not found: ' + $runner) -ForegroundColor Red
  exit 2
}

& powershell.exe -NoProfile -ExecutionPolicy Bypass -File $runner -Runs 3 -BaseDir $PSScriptRoot
exit $LASTEXITCODE

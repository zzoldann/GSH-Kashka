# GatePack_STABLE - wrapper to sprint qa_stage_c.ps1
# ASCII-only.
$ErrorActionPreference = 'Stop'

$repo = Split-Path -Parent $PSScriptRoot
$stage = Join-Path $repo 'qa_stage_c.ps1'
if (-not (Test-Path $stage)) {
  Write-Host ('[FAIL] Stage C not found: ' + $stage) -ForegroundColor Red
  exit 2
}

& powershell.exe -NoProfile -ExecutionPolicy Bypass -File $stage
exit $LASTEXITCODE

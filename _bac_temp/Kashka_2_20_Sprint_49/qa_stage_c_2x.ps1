cls

# 0) Ensure GatePack_STABLE is available (self-heal)
$bootstrap = Join-Path $PSScriptRoot 'bootstrap_gatepack_stable.ps1'
if (Test-Path $bootstrap) {
& $bootstrap `
  -ZipPath  (Join-Path $PSScriptRoot 'Kashka_StageC_GatePack_STABLE.zip') `
  -DestPath (Join-Path $PSScriptRoot 'GatePack_STABLE') | Out-Host
}

$ErrorActionPreference = 'Stop'

$runner = Join-Path $PSScriptRoot 'tools\gatepack\qa_stage_c_runner.ps1'
if (-not (Test-Path $runner)) {
  Write-Host ('[FAIL] Runner not found: ' + $runner) -ForegroundColor Red
  exit 2
}

& powershell.exe -NoProfile -ExecutionPolicy Bypass -File $runner -Runs 2 -BaseDir $PSScriptRoot
exit $LASTEXITCODE

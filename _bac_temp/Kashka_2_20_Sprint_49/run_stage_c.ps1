param(
  [switch]$GatePackStable
)

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$sharedRoot = Split-Path -Parent $repoRoot
$logsDir = Join-Path $sharedRoot "_logs"
if (!(Test-Path $logsDir)) { New-Item -ItemType Directory -Path $logsDir | Out-Null }

# Policy: no bytecode
$env:PYTHONDONTWRITEBYTECODE = "1"

Write-Host ("[INFO] Repo root: " + $repoRoot)
Write-Host ("[INFO] Shared root: " + $sharedRoot)
Write-Host ("[INFO] Logs dir: " + $logsDir)

Push-Location $repoRoot
try {
  # Default gate already self-heals GatePack_STABLE.
  if (Test-Path ".\run_stage_c_3x_and_log.ps1") {
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File ".\run_stage_c_3x_and_log.ps1" -Root $sharedRoot
  } else {
    # Fallback: run direct 3x gate
    if (Test-Path ".\qa_stage_c_3x.ps1") {
      powershell.exe -NoProfile -ExecutionPolicy Bypass -File ".\qa_stage_c_3x.ps1"
    } elseif (Test-Path ".\qa_stage_c_3x.cmd") {
      cmd.exe /c ".\qa_stage_c_3x.cmd"
      if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    } else {
      throw "Stage C gate not found (qa_stage_c_3x.ps1/cmd)."
    }
  }
  exit $LASTEXITCODE
} finally {
  Pop-Location
}

# bootstrap_gatepack_stable.ps1
# Ensures GatePack_STABLE exists (restore from Kashka_StageC_GatePack_STABLE.zip if needed).
param(
  [string]$ZipPath = "Kashka_StageC_GatePack_STABLE.zip",
  [string]$DestPath = "GatePack_STABLE"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

function ToAbs([string]$p) {
  if ([System.IO.Path]::IsPathRooted($p)) { return $p }
  return (Join-Path $ScriptDir $p)
}

$ZipPath  = [System.IO.Path]::GetFullPath((ToAbs $ZipPath))
$DestPath = [System.IO.Path]::GetFullPath((ToAbs $DestPath))

function HasGate() {
  return (Test-Path (Join-Path $DestPath "qa_stage_c_3x.ps1"))
}

if (HasGate) {
  Write-Host "[OK] GatePack_STABLE already present."
  exit 0
}

if (-not (Test-Path $ZipPath)) {
  Write-Host ("[MISS] GatePack zip not found: " + $ZipPath)
  exit 2
}

if (Test-Path $DestPath) { Remove-Item -Recurse -Force $DestPath }
New-Item -ItemType Directory -Path $DestPath | Out-Null

Expand-Archive -Path $ZipPath -DestinationPath $DestPath -Force

if (HasGate) {
  Write-Host "[OK] GatePack_STABLE restored from zip."
  exit 0
}

Write-Host "[FAIL] GatePack_STABLE restore did not produce qa_stage_c_3x.ps1."
exit 3

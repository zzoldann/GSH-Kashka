cls
# ASCII-only. Roll back a sprint folder (safe prompt). 
# Usage:
#   powershell -ExecutionPolicy Bypass -File .\rollback_sprint.ps1 -SprintPath "C:\PROJECTS\Kashka\Kashka_2_9_Sprint_23" -BackupZip "C:\PROJECTS\Kashka\SuperHronuS_Kashka_Sprint2.8.23_src.zip"
param(
  [Parameter(Mandatory=$false)]
  [string]$SprintPath = (Resolve-Path ".").Path,

  [Parameter(Mandatory=$false)]
  [string]$BackupZip = ""
)

function Fail([string]$msg) {
  Write-Host "[FAIL] $msg" -ForegroundColor Red
  exit 1
}

if (-not (Test-Path -LiteralPath $SprintPath)) {
  Fail "SprintPath not found: $SprintPath"
}

$SprintPath = (Resolve-Path -LiteralPath $SprintPath).Path
$ProjectRoot = Split-Path -Parent $SprintPath

Write-Host "[INFO] Rollback will REMOVE folder:" -ForegroundColor Yellow
Write-Host "       $SprintPath" -ForegroundColor Yellow
if ($BackupZip -ne "") {
  Write-Host "[INFO] After removal, will RESTORE from ZIP:" -ForegroundColor Yellow
  Write-Host "       $BackupZip" -ForegroundColor Yellow
}

$ans = Read-Host "Type YES to continue"
if ($ans -ne "YES") {
  Write-Host "[INFO] Canceled."
  exit 0
}

try {
  Remove-Item -LiteralPath $SprintPath -Recurse -Force -ErrorAction Stop
  Write-Host "[OK] Removed: $SprintPath"
} catch {
  Fail "Failed to remove sprint folder: $($_.Exception.Message)"
}

if ($BackupZip -ne "") {
  if (-not (Test-Path -LiteralPath $BackupZip)) {
    Fail "BackupZip not found: $BackupZip"
  }
  try {
    Expand-Archive -Path $BackupZip -DestinationPath $ProjectRoot -Force
    Write-Host "[OK] Restored from ZIP into: $ProjectRoot"
  } catch {
    Fail "Restore failed: $($_.Exception.Message)"
  }
}

Write-Host "[OK] Rollback complete."
exit 0

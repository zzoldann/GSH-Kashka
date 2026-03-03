# ops_install_to_root.ps1
# Copies stable Ops scripts from the current sprint folder into the Kashka project root.
# Run from inside: C:\PROJECTS\Kashka\Kashka_2_11_Sprint_14
# Usage:
#   powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\ops_install_to_root.ps1
param(
    [string]$ProjectRoot = "C:\PROJECTS\Kashka"
)

$ErrorActionPreference = "Stop"

function Stamp() { return (Get-Date).ToString("yyyyMMdd_HHmmss") }

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$sprintRoot = Resolve-Path (Join-Path $here "..") | Select-Object -ExpandProperty Path

if (-not (Test-Path $ProjectRoot)) { throw "ProjectRoot not found: $ProjectRoot" }

$backupDir = Join-Path $ProjectRoot ("_ops_backup_" + (Stamp))
New-Item -ItemType Directory -Path $backupDir | Out-Null

$files = @(
  "qa_stage_c.ps1",
  "qa_stage_c_3x.ps1",
  "qa_stage_c_3x.cmd",
  "run_gui.ps1",
  "setup_venv.ps1",
  "Kashka_StageC_GatePack_STABLE.zip"
)

foreach ($f in $files) {
    $src = Join-Path $sprintRoot $f
    if (-not (Test-Path $src)) { Write-Host ("[SKIP] " + $f + " (missing in sprint)") -ForegroundColor Yellow; continue }

    $dst = Join-Path $ProjectRoot $f
    if (Test-Path $dst) {
        Copy-Item -Force $dst (Join-Path $backupDir ($f + ".bak"))
    }
    Copy-Item -Force $src $dst
    Write-Host ("[OK] installed: " + $f) -ForegroundColor Green
}

# Ensure _inbox exists (single entry point for artifacts)
$inbox = Join-Path $ProjectRoot "_inbox"
if (-not (Test-Path $inbox)) {
    New-Item -ItemType Directory -Path $inbox | Out-Null
    Write-Host ("[OK] created: " + $inbox) -ForegroundColor Green
}

Write-Host ("[DONE] Ops scripts installed to: " + $ProjectRoot) -ForegroundColor Cyan
Write-Host ("Backup: " + $backupDir) -ForegroundColor Cyan

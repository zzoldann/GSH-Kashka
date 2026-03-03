cls
# run_ui.ps1 (ASCII-only)
# Purpose: start Kashka UI using the shared venv at C:\PROJECTS\Kashka\.venv
# Usage:
#   powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\run_ui.ps1

$ErrorActionPreference = "Stop"

$Root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Py = "C:\PROJECTS\Kashka\.venv\Scripts\python.exe"
$App = Join-Path $Root "radio_link_calc.py"

if (-not (Test-Path $Py)) {
  Write-Host "ERROR: shared venv python not found: $Py"
  Write-Host "Fix:"
  Write-Host "  cd C:\PROJECTS\Kashka"
  Write-Host "  python -m venv .venv"
  exit 2
}

if (-not (Test-Path $App)) {
  Write-Host "ERROR: app not found: $App"
  exit 2
}

& $Py $App

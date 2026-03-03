cls
# SuperHronuS Kashka - GUI smoke test (Windows PowerShell)
# Sprint_18
$ErrorActionPreference = "Stop"

$ROOT = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$VENV_DIR = (Join-Path $ROOT ".venv")
$PY = (Join-Path $VENV_DIR "Scripts\python.exe")
$SMOKE = (Join-Path $PSScriptRoot "tools\gui_smoke.py")

$env:PYTHONDONTWRITEBYTECODE = "1"
$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"

if (!(Test-Path $PY)) {
    Write-Host "[FAIL] Shared venv not found at: $VENV_DIR (expected $PY). Run .\setup_venv.ps1 in this sprint." -ForegroundColor Red
    exit 2
}

if (!(Test-Path $SMOKE)) {
    Write-Host "[FAIL] Smoke script not found: $SMOKE" -ForegroundColor Red
    exit 2
}

& $PY $SMOKE
exit $LASTEXITCODE

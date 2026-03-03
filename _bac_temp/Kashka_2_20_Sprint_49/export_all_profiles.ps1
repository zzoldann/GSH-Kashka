cls
# SuperHronuS Kashka - export ALL sample profiles (Windows PowerShell)
# Sprint2.9.1
$ErrorActionPreference = "Stop"

$ROOT = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$VENV_DIR = (Join-Path $ROOT ".venv")
$VENV_PY = (Join-Path $VENV_DIR "Scripts\python.exe")

try { chcp 65001 | Out-Null } catch {}
try {
    [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new()
    $OutputEncoding = [System.Text.UTF8Encoding]::new()
} catch {}

$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONDONTWRITEBYTECODE = "1"

if (!(Test-Path $VENV_PY)) {
    Write-Host ("[FAIL] Shared venv not found at: {0}. Run .\setup_venv.ps1 first." -f $VENV_DIR) -ForegroundColor Red
    exit 2
}

$py = (Resolve-Path $VENV_PY).Path
$entry = ".\radio_link_calc.py"
$profilesDir = ".\sample_profiles_P1812"

$outBase = Join-Path $env:TEMP "Kashka_batch_export"

# Clean previous output
if (Test-Path $outBase) { Remove-Item -Recurse -Force $outBase -ErrorAction SilentlyContinue }

Write-Host "[INFO] Export all profiles to: $outBase"
& $py $entry --batch-dir $profilesDir --export-dir $outBase
$code = $LASTEXITCODE
if ($code -ne 0) {
    Write-Host "[FAIL] batch export failed (exit=$code)" -ForegroundColor Red
    exit $code
}

Write-Host "[OK] Batch export finished." -ForegroundColor Green
Write-Host "Open folder: $outBase"
exit 0

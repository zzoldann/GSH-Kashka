cls
# SuperHronuS Kashka - run headless (Windows PowerShell)
# Sprint2.9.1
$ErrorActionPreference = "Stop"

$ROOT = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$VENV_DIR = (Join-Path $ROOT ".venv")
$VENV_PY = (Join-Path $VENV_DIR "Scripts\python.exe")

# Console codepage UTF-8 (best effort)
try { chcp 65001 | Out-Null } catch {}

# Console UTF-8
try {
    [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new()
    $OutputEncoding = [System.Text.UTF8Encoding]::new()
} catch {}

$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONDONTWRITEBYTECODE = "1"

$entry = ".\radio_link_calc.py"
$defaultProfile = ".\sample_profiles_P1812\Z_Losses_Detailed_AdaptiveFresnel_M15.json"
$defaultOut = (Join-Path $env:TEMP "Kashka_out_export")

# If user provided no args: do a useful headless run + export bundle.
if ($args.Count -eq 0) {
    $args = @("--calc-profile", $defaultProfile, "--export-dir", $defaultOut)
}

if (Test-Path $VENV_PY) {
    & (Resolve-Path $VENV_PY).Path $entry @args
    exit $LASTEXITCODE
}

Write-Host ("[FAIL] Shared venv not found at: {0}. Run .\setup_venv.ps1 first." -f $VENV_DIR) -ForegroundColor Red
exit 2

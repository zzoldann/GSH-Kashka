cls
# SuperHronuS Kashka - run (Windows PowerShell)
# Sprint2.18.26
$ErrorActionPreference = "Stop"

# Repo root resolver
$SCRIPT_DIR = (Resolve-Path $PSScriptRoot).Path

function Find-RepoRoot([string]$startDir) {
    $d = $startDir
    for ($i=0; $i -lt 12; $i++) {
        if (Test-Path (Join-Path $d "radio_link_calc.py")) { return $d }
        $p = Split-Path -Parent $d
        if ([string]::IsNullOrWhiteSpace($p) -or ($p -eq $d)) { break }
        $d = $p
    }
    return $null
}

function Fail($msg) {
    Write-Host "[FAIL] $msg" -ForegroundColor Red
    exit 2
}

$REPO_ROOT = $null
if ($env:KASHKA_REPO -and (Test-Path (Join-Path $env:KASHKA_REPO "radio_link_calc.py"))) {
    $REPO_ROOT = (Resolve-Path $env:KASHKA_REPO).Path
}
if (-not $REPO_ROOT) { $REPO_ROOT = Find-RepoRoot $SCRIPT_DIR }
if (-not $REPO_ROOT) { $REPO_ROOT = Find-RepoRoot ((Get-Location).Path) }
if (-not $REPO_ROOT) { Fail "Repo root not found (radio_link_calc.py)." }
Set-Location $REPO_ROOT

# Shared root resolver (RegOps)
# Priority: env:KASHKA_SHARED_ROOT -> env:KASHKA_ROOT -> parent of repo root -> fallback C:\PROJECTS\Kashka
$SHARED_ROOT = $env:KASHKA_SHARED_ROOT
if ([string]::IsNullOrWhiteSpace($SHARED_ROOT)) { $SHARED_ROOT = $env:KASHKA_ROOT }
if ([string]::IsNullOrWhiteSpace($SHARED_ROOT)) {
    try {
        $repoParent = Split-Path -Parent $REPO_ROOT
        if ($repoParent -and (Test-Path $repoParent)) { $SHARED_ROOT = $repoParent }
    } catch { }
}
if ([string]::IsNullOrWhiteSpace($SHARED_ROOT)) { $SHARED_ROOT = "C:\PROJECTS\Kashka" }

$VENV_DIR = (Join-Path $SHARED_ROOT ".venv")
$VENV_PY  = (Join-Path $VENV_DIR "Scripts\python.exe")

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

# Script-only flags (do not forward to Python):
#   --gui : force GUI path (Python runs GUI by default; this is for user clarity)
$forceGui = $false
if ($args -contains "--gui") {
    $forceGui = $true
    $args = @($args | Where-Object { $_ -ne "--gui" })
}

$entry = ".\radio_link_calc.py"
$defaultProfile = ".\sample_profiles_P1812\Z_Losses_Detailed_AdaptiveFresnel_M15.json"
$defaultOut = (Join-Path $env:TEMP "Kashka_out_export")

function Select-Python {
    if (Test-Path $VENV_PY) { return (Resolve-Path $VENV_PY).Path }
    return $null
}

$PY = Select-Python
if (!$PY) {
    Write-Host "[FAIL] Shared venv not found at: ${VENV_DIR}." -ForegroundColor Red
    Write-Host "[HINT] Run .\\setup_venv.ps1 from the sprint folder to create/update it." -ForegroundColor Yellow
    Write-Host "[HINT] You can override shared root via env KASHKA_SHARED_ROOT." -ForegroundColor Yellow
    exit 2
}

# UX: if GUI deps are missing and user runs run.ps1 without args,
# run a useful headless demo (calc-profile + export-dir) instead of failing silently.
if ($args.Count -eq 0) {
    & $PY -c "import PySide6, pyqtgraph" 2>$null

    if ($LASTEXITCODE -ne 0) {
        if ($forceGui) {
            Write-Host "[FAIL] GUI deps missing (PySide6/pyqtgraph). Install them via .\\setup_venv.ps1 and retry." -ForegroundColor Red
            exit 2
        }
        Write-Host "[WARN] GUI deps missing (PySide6/pyqtgraph). Running headless demo + export..." -ForegroundColor Yellow
        $env:KASHKA_HEADLESS = "1"
        Remove-Item Env:KASHKA_GUI -ErrorAction SilentlyContinue
        & $PY $entry --calc-profile $defaultProfile --export-dir $defaultOut
        exit $LASTEXITCODE
    }
}

# Normal path: run GUI (or pass-through args)
$headlessFlags = @("--regression","--calc-profile","--batch-dir","--export-dir","--headless","--no-gui")
$isHeadless = $false
foreach ($h in $headlessFlags) { if ($args -contains $h) { $isHeadless = $true; break } }

if ($isHeadless) {
    $env:KASHKA_HEADLESS = "1"
    Remove-Item Env:KASHKA_GUI -ErrorAction SilentlyContinue
} else {
    $env:KASHKA_GUI = "1"
    Remove-Item Env:KASHKA_HEADLESS -ErrorAction SilentlyContinue
}

& $PY $entry @args
exit $LASTEXITCODE

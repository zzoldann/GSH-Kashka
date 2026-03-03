# SuperHronuS Kashka - setup venv (Windows PowerShell)
# Sprint2.18.26
param(
    # Install only core deps (no GUI). Useful for headless runs/QA.
    [switch]$Headless
)

$ErrorActionPreference = "Stop"

# Repo root resolver (supports running from GatePack_STABLE)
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
    exit 1
}

$REPO_ROOT = $null
if ($env:KASHKA_REPO -and (Test-Path (Join-Path $env:KASHKA_REPO "radio_link_calc.py"))) {
    $REPO_ROOT = (Resolve-Path $env:KASHKA_REPO).Path
}
if (-not $REPO_ROOT) { $REPO_ROOT = Find-RepoRoot $SCRIPT_DIR }
if (-not $REPO_ROOT) { $REPO_ROOT = Find-RepoRoot ((Get-Location).Path) }

if (-not $REPO_ROOT) {
    Fail "Repo root not found (radio_link_calc.py). Unpack GatePack_STABLE inside sprint folder or set env KASHKA_REPO to sprint path."
}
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

try { New-Item -ItemType Directory -Force -Path $SHARED_ROOT | Out-Null } catch { }

$VENV_DIR = (Join-Path $SHARED_ROOT ".venv")
$VENV_PY  = (Join-Path $VENV_DIR "Scripts\python.exe")

Write-Host "[INFO] Repo root: $REPO_ROOT"
Write-Host "[INFO] Shared root: $SHARED_ROOT"
Write-Host "[INFO] venv dir: $VENV_DIR"

# Console codepage UTF-8 (best effort)
try { chcp 65001 | Out-Null } catch {}

# Console UTF-8
try {
    [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new()
    $OutputEncoding = [System.Text.UTF8Encoding]::new()
} catch {}

# Python hygiene
$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONDONTWRITEBYTECODE = "1"

function Get-PythonCmd {
    # Shared venv ONLY (sharedRoot\.venv). Per project rule, no local venv per-sprint.
    if (Test-Path $VENV_PY) { return (Resolve-Path $VENV_PY).Path }

    # Prefer py launcher (Store alias safe)
    $py = Get-Command py -ErrorAction SilentlyContinue
    if ($py) { return $py.Source }

    # Fallback to python if not WindowsApps alias
    $py2 = Get-Command python -ErrorAction SilentlyContinue
    if ($py2 -and ($py2.Source -notmatch "WindowsApps")) { return $py2.Source }

    return $null
}

Write-Host "=== Setup venv ==="
if (-not (Test-Path $VENV_PY)) {
    $pc = Get-PythonCmd
    if (!$pc) { Fail "Python not found. Use the py launcher (recommended) or install Python. Store alias python.exe is not supported." }

    if ($pc -match "py\.exe$") {
        Write-Host "[INFO] Python: $pc"
        Write-Host "[INFO] Creating shared venv $VENV_DIR using py ..."
        & $pc -3 -m venv $VENV_DIR
    } else {
        Write-Host "[INFO] Python: $pc"
        Write-Host "[INFO] Creating shared venv $VENV_DIR ..."
        & $pc -m venv $VENV_DIR
    }
}

$venvPy = (Resolve-Path $VENV_PY).Path
Write-Host "[INFO] venv Python: $venvPy"

Write-Host "=== Upgrade pip ==="
& $venvPy -m pip install --upgrade pip

if ($Headless) {
    Write-Host "=== Install core requirements (headless) ==="
    & $venvPy -m pip install -r .\requirements_core.txt
    Write-Host "[OK] venv ready (headless)."
    Write-Host "[INFO] To add GUI later:"
    Write-Host "  $venvPy -m pip install -r .\requirements_gui.txt"
    exit 0
}

Write-Host "=== Install full requirements (core + GUI) ==="
& $venvPy -m pip install -r .\requirements.txt

Write-Host "[OK] venv ready."

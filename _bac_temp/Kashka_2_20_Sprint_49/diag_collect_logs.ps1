# SuperHronuS Kashka - collect logs bundle (Windows PowerShell)
# Sprint2.18.32
param(
    [int]$Last = 80
)

$ErrorActionPreference = "Stop"

cls

function Fail($msg) {
    Write-Host "[FAIL] $msg" -ForegroundColor Red
    exit 1
}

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

function Resolve-SharedRoot([string]$repoRoot) {
    $sr = $env:KASHKA_SHARED_ROOT
    if ([string]::IsNullOrWhiteSpace($sr)) { $sr = $env:KASHKA_ROOT }
    if ([string]::IsNullOrWhiteSpace($sr)) {
        try {
            $p = Split-Path -Parent $repoRoot
            if ($p -and (Test-Path $p)) { $sr = $p }
        } catch { }
    }
    if ([string]::IsNullOrWhiteSpace($sr)) { $sr = "C:\PROJECTS\Kashka" }
    return $sr
}

$SCRIPT_DIR = (Resolve-Path $PSScriptRoot).Path
$REPO_ROOT = $null
if ($env:KASHKA_REPO -and (Test-Path (Join-Path $env:KASHKA_REPO "radio_link_calc.py"))) {
    $REPO_ROOT = (Resolve-Path $env:KASHKA_REPO).Path
}
if (-not $REPO_ROOT) { $REPO_ROOT = Find-RepoRoot $SCRIPT_DIR }
if (-not $REPO_ROOT) { $REPO_ROOT = Find-RepoRoot ((Get-Location).Path) }
if (-not $REPO_ROOT) {
    Fail "Repo root not found (radio_link_calc.py). Run this from a sprint folder or set env KASHKA_REPO."
}

$SHARED_ROOT = Resolve-SharedRoot $REPO_ROOT
$LOG_DIR = Join-Path $SHARED_ROOT "_logs"
if (!(Test-Path $LOG_DIR)) { Fail "Logs folder not found: $LOG_DIR" }

Write-Host "[INFO] Repo root: $REPO_ROOT"
Write-Host "[INFO] Shared root: $SHARED_ROOT"
Write-Host "[INFO] Logs dir: $LOG_DIR"

$ts = Get-Date -Format "yyyyMMdd_HHmmss"
$tmp = Join-Path $env:TEMP ("Kashka_diag_{0}" -f $ts)
$zip = Join-Path $LOG_DIR ("diag_logs_{0}.zip" -f $ts)

try {
    if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force }
    New-Item -ItemType Directory -Force -Path $tmp | Out-Null
} catch {
    Fail "Cannot create temp dir: $tmp"
}

# Collect last N log files
$files = Get-ChildItem -Path $LOG_DIR -File -ErrorAction SilentlyContinue |
    Sort-Object LastWriteTime -Descending |
    Select-Object -First $Last

if (!$files -or $files.Count -eq 0) {
    Fail "No log files found in $LOG_DIR"
}

foreach ($f in $files) {
    try { Copy-Item $f.FullName $tmp -Force } catch { }
}

# Environment snapshot
$snap = Join-Path $tmp "env_snapshot.txt"
try {
    $lines = @()
    $lines += "Timestamp: $(Get-Date -Format s)"
    $lines += "ComputerName: $env:COMPUTERNAME"
    $lines += "UserName: $env:USERNAME"
    $lines += "RepoRoot: $REPO_ROOT"
    $lines += "SharedRoot: $SHARED_ROOT"
    $lines += "LogsDir: $LOG_DIR"
    $lines += ""
    $lines += "KASHKA_* env vars:"
    Get-ChildItem Env: | Where-Object { $_.Name -like "KASHKA*" } | ForEach-Object { $lines += "$($_.Name)=$($_.Value)" }
    $lines | Out-File -FilePath $snap -Encoding UTF8
} catch { }

# Quick tail summary (best-effort)
$tail = Join-Path $tmp "tail_summary.txt"
try {
    $tailLines = @()
    foreach ($f in ($files | Select-Object -First 8)) {
        $tailLines += "===== $($f.Name) ====="
        try {
            $c = Get-Content $f.FullName -ErrorAction SilentlyContinue
            if ($c) {
                $tailLines += ($c | Select-Object -Last 60)
            }
        } catch { }
        $tailLines += ""
    }
    $tailLines | Out-File -FilePath $tail -Encoding UTF8
} catch { }

# Bundle
try {
    if (Test-Path $zip) { Remove-Item $zip -Force }
    Compress-Archive -Path (Join-Path $tmp "*") -DestinationPath $zip -Force
} catch {
    Fail "Compress-Archive failed: $($_.Exception.Message)"
}

try { Remove-Item $tmp -Recurse -Force } catch { }

Write-Host "[OK] Logs bundle created: $zip" -ForegroundColor Green

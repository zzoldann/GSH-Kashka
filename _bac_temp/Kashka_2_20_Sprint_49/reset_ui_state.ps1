cls
# SuperHronuS Kashka - reset UI state (Windows)
# ASCII-only script (no non-ASCII chars).
# Purpose: if operator says "UI not visible" but no errors, the usual cause is window state/layout saved in registry
# after monitor changes. This script wipes Kashka QSettings under HKCU and starts UI fresh.

$ErrorActionPreference = 'Stop'

$regPath = 'HKCU:\Software\SuperHronuS\Kashka'
if (Test-Path $regPath) {
    Write-Host "[INFO] Removing QSettings registry key: $regPath" -ForegroundColor Yellow
    Remove-Item -Path $regPath -Recurse -Force
    Write-Host "[OK] UI state reset." -ForegroundColor Green
} else {
    Write-Host "[OK] Nothing to reset (key not found): $regPath" -ForegroundColor Green
}

Write-Host "[INFO] Starting UI..." -ForegroundColor Cyan
& (Join-Path $PSScriptRoot 'run_ui.cmd')

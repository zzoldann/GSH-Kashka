cls
# SuperHronuS Kashka - run GUI (Windows PowerShell)
# Sprint_18
$ErrorActionPreference = "Stop"
# Force GUI mode regardless of installed deps; run.ps1 handles the rest.
$env:KASHKA_GUI = "1"
Remove-Item Env:KASHKA_HEADLESS -ErrorAction SilentlyContinue
& (Join-Path $PSScriptRoot "run.ps1") --gui
exit $LASTEXITCODE

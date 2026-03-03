cls
# SuperHronuS Kashka - run UI (alias)
# Sprint_17
$ErrorActionPreference = "Stop"

& (Join-Path $PSScriptRoot "run_gui.ps1")
exit $LASTEXITCODE

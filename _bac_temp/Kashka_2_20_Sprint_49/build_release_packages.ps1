# ASCII-only. Wrapper for packaging/build_release_packages.ps1
# Sprint2.9.1
param(
  [string]$SprintPath = ".",
  [string]$AppName = "SuperHronuS_Kashka",
  [switch]$OneFile,
  [switch]$SkipGate,
  [switch]$NoBackup
)
cls
$ErrorActionPreference = "Stop"
$script = Join-Path $PSScriptRoot "packaging\build_release_packages.ps1"
if (!(Test-Path $script)) { throw "Missing: $script" }
& powershell -NoProfile -ExecutionPolicy Bypass -File $script -SprintPath $SprintPath -AppName $AppName -OneFile:$OneFile -SkipGate:$SkipGate -NoBackup:$NoBackup
exit $LASTEXITCODE

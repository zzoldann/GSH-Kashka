Param(
  [string]$SprintPath = ".",
  [string]$AppName = "SuperHronuS_Kashka",
  [switch]$OneFile,
  [switch]$SkipGate,
  [switch]$NoBackup
)
cls
$ROOT = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path

$ErrorActionPreference = 'Stop'

function Ask-YesNo([string]$Prompt) {
  $ans = Read-Host "$Prompt (y/N)"
  return ($ans -match '^(y|yes)$')
}

function Get-EntryScript([string]$Root) {
  $p = Join-Path $Root "radio_link_calc.py"
  if (Test-Path $p) { return (Resolve-Path $p).Path }
  $candidates = Get-ChildItem -Path $Root -File -Filter "radio_link_calc_Sprint*.py" | Sort-Object Name -Descending
  if ($candidates.Count -gt 0) { return $candidates[0].FullName }
  return $null
}

if (!(Test-Path $SprintPath)) { throw "SprintPath not found: $SprintPath" }
$SprintPath = (Resolve-Path $SprintPath).Path

# Shared venv (root, next to sprints)
$PROJ = (Resolve-Path (Join-Path $SprintPath "..")).Path
$VENV_DIR = (Join-Path $PROJ ".venv")
$VENV_PY  = (Join-Path $VENV_DIR "Scripts\python.exe")

Write-Host "=== Build packages (Windows EXE) ==="
Write-Host "Sprint: $SprintPath"
Write-Host "Venv:   $VENV_DIR"

if (-not (Ask-YesNo "Build Windows EXE via PyInstaller?")) { Write-Host "[SKIP]"; exit 0 }

Push-Location $SprintPath
try {
  if (-not $NoBackup) {
    if (Ask-YesNo "Create backup zip of current Sprint folder before build? (recommended)") {
      $ts = Get-Date -Format "yyyyMMdd_HHmmss"
      $zipPath = Join-Path $PROJ ("{0}_SprintBackup_{1}.zip" -f $AppName, $ts)
      if (Test-Path $zipPath) { Remove-Item -Force $zipPath }
      Compress-Archive -Path (Join-Path $SprintPath '*') -DestinationPath $zipPath
      Write-Host "[OK] Backup created: $zipPath"
    }
  }

  # Ensure shared venv exists
  if (!(Test-Path $VENV_PY)) {
    if (Test-Path .\setup_venv.ps1) { .\setup_venv.ps1 } else { throw "setup_venv.ps1 missing in sprint root" }
  }
  if (!(Test-Path $VENV_PY)) { throw "Shared venv python not found: $VENV_PY" }

  $py = (Resolve-Path $VENV_PY).Path

  & $py -m pip install --upgrade pip
  if (Test-Path .\requirements.txt) { & $py -m pip install -r .\requirements.txt }
  & $py -m pip install "pyinstaller>=6.0,<7.0"

  $entry = Get-EntryScript $SprintPath
  if (-not $entry) { throw "Entry script not found: radio_link_calc.py" }
  Write-Host "[INFO] Entry: $entry"

  if (Test-Path .\dist) { Remove-Item -Recurse -Force .\dist }
  if (Test-Path .\build) { Remove-Item -Recurse -Force .\build }

  $args = @("--clean","--noconfirm","--name",$AppName)
  if ($OneFile) { $args += "--onefile" } else { $args += "--onedir" }
  $args += "--noconsole"

  $args += @(
    "--collect-all","PySide6",
    "--collect-all","shiboken6"
  )

  if (Test-Path .\icon.png) {
    $args += @("--icon", (Resolve-Path .\icon.png).Path)
  }

  $args += $entry

  & $py -m PyInstaller @args

  Write-Host "[OK] EXE built in dist/"

  if (-not $SkipGate) {
    if (Test-Path .\qa_stage_c_3x.cmd) {
      if (Ask-YesNo "Run stable exit-gate now? (recommended)") {
        .\qa_stage_c_3x.cmd
      }
    }
  }

} finally {
  Pop-Location
}

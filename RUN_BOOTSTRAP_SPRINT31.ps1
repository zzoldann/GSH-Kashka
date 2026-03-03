param(
  [string]$Root = "C:\PROJECTS\Kashka",
  [string]$BaseSprint = "28",
  [string]$TargetSprint = "31",
  [switch]$ForceRebuild,
  [switch]$RunStageC,
  [switch]$RunUI
)

# ASCII-only script.
# Purpose: create Kashka_2_20_Sprint_31 from base sprint (folder or src zip), then apply FixPack overlay.
# Expected files in Root:
# - Kashka_FixPack_v2_20_Sprint_31_dropin.zip
# - (either) Kashka_2_20_Sprint_28 folder
#   or      SuperHronuS_Kashka_v2_20_Sprint_28_src.zip

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Fail([string]$msg) {
  Write-Host "[FAIL] $msg"
  exit 1
}

function Info([string]$msg) { Write-Host "[INFO] $msg" }
function OK([string]$msg)   { Write-Host "[OK]   $msg" }

if (-not (Test-Path $Root)) { Fail "Root not found: $Root" }
Set-Location $Root
OK "Root: $(Get-Location)"

$fixZip = Join-Path $Root "Kashka_FixPack_v2_20_Sprint_31_dropin.zip"
if (-not (Test-Path $fixZip)) { Fail "FixPack zip not found in root: $fixZip" }
OK "FixPack: $fixZip"

$baseDirName = "Kashka_2_20_Sprint_$BaseSprint"
$baseDir = Join-Path $Root $baseDirName

# Locate base source
$baseZip = Join-Path $Root ("SuperHronuS_Kashka_v2_20_Sprint_" + $BaseSprint + "_src.zip")

if (Test-Path $baseDir) {
  OK "Base folder found: $baseDir"
} elseif (Test-Path $baseZip) {
  Info "Base folder not found. Unpacking base zip: $baseZip"
  $tmp = Join-Path $Root ("_base_unzip_" + $BaseSprint)
  if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force }
  New-Item -ItemType Directory -Force -Path $tmp | Out-Null

  Expand-Archive -Path $baseZip -DestinationPath $tmp -Force

  # Detect if zip contains a single top folder.
  # IMPORTANT: Get-ChildItem may return a single object (no .Count) -> normalize via @(...)
  $items = @(Get-ChildItem -LiteralPath $tmp)
  if ($items.Count -eq 1 -and $items[0].PSIsContainer) {
    $top = $items[0].FullName
    Info "Zip has single top folder: $($items[0].Name)"
    if (Test-Path $baseDir) { Remove-Item $baseDir -Recurse -Force }
    Move-Item -Force -LiteralPath $top -Destination $baseDir
  } else {
    # Zip contains files at root; move all into baseDir
    New-Item -ItemType Directory -Force -Path $baseDir | Out-Null
    Move-Item -Force -LiteralPath (Join-Path $tmp "*") -Destination $baseDir
  }

  Remove-Item $tmp -Recurse -Force
  OK "Base folder created: $baseDir"
} else {
  Fail "Base not found. Put either folder '$baseDirName' OR zip 'SuperHronuS_Kashka_v2_20_Sprint_${BaseSprint}_src.zip' into $Root."
}

# Prepare target
$targetDirName = "Kashka_2_20_Sprint_$TargetSprint"
$targetDir = Join-Path $Root $targetDirName

if (Test-Path $targetDir) {
  if ($ForceRebuild) {
    Info "Removing existing target (ForceRebuild): $targetDir"
    Remove-Item $targetDir -Recurse -Force
  } else {
    $stamp = Get-Date -Format "yyyyMMdd_HHmmss"
    $bak = $targetDir + "_bak_" + $stamp
    Info "Target exists. Renaming to backup: $bak"
    Rename-Item -LiteralPath $targetDir -NewName (Split-Path $bak -Leaf)
  }
}

# Copy base -> target (robocopy is best for big trees)
Info "Copying base -> target (robocopy)"
$null = New-Item -ItemType Directory -Force -Path $targetDir
$null = robocopy $baseDir $targetDir /E /COPY:DAT /R:0 /W:0
# robocopy exit codes: 0-7 are "OK-ish". >=8 indicates failure.
if ($LASTEXITCODE -ge 8) { Fail "robocopy base->target failed with code $LASTEXITCODE" }
OK "Target created: $targetDir"

# Expand FixPack to temp and overlay
$fixTmp = Join-Path $Root "_fixpack_31"
if (Test-Path $fixTmp) { Remove-Item $fixTmp -Recurse -Force }
New-Item -ItemType Directory -Force -Path $fixTmp | Out-Null
Expand-Archive -Path $fixZip -DestinationPath $fixTmp -Force
OK "FixPack expanded: $fixTmp"

Info "Overlay FixPack -> target (robocopy)"
$null = robocopy $fixTmp $targetDir /E /COPY:DAT /R:0 /W:0
if ($LASTEXITCODE -ge 8) { Fail "robocopy fix->target failed with code $LASTEXITCODE" }

Remove-Item $fixTmp -Recurse -Force
OK "Overlay applied."

# Sanity checks
$must = @(
  "tools\bootstrap_gatepack_stable.ps1",
  "tools\gen_file_registry.py",
  "docs\ERROR_REGISTRY.md",
  "docs\FILE_REGISTRY.md",
  "icon.png",
  ".desktop"
)
$missing = @()
foreach ($m in $must) {
  $p = Join-Path $targetDir $m
  if (-not (Test-Path $p)) { $missing += $m }
}
if ($missing.Count -gt 0) {
  Fail ("Post-check missing files: " + ($missing -join ", "))
}
OK "Post-check: required FixPack files are present."

Set-Location $targetDir

# Bootstrap GatePack_STABLE (skip-safe)
Info "Running GatePack_STABLE bootstrap"
& (Join-Path $targetDir "tools\bootstrap_gatepack_stable.ps1") -Root "."
OK "Bootstrap done."

# Choose python
$venvPy = Join-Path $Root ".venv\Scripts\python.exe"
$py = $null
if (Test-Path $venvPy) { $py = $venvPy } else { $py = "python" }

Info "Python: $py"

# Preflight (if exists in repo)
$preflight = Join-Path $targetDir "tools\preflight_repo.py"
if (Test-Path $preflight) {
  Info "Running preflight_repo.py"
  & $py $preflight
  OK "Preflight done."
} else {
  Info "No tools\preflight_repo.py in base. Skipping preflight."
}

# Generate file registry snapshot
$gen = Join-Path $targetDir "tools\gen_file_registry.py"
if (Test-Path $gen) {
  Info "Generating FILE_REGISTRY.md snapshot"
  & $py $gen --out (Join-Path $targetDir "docs\FILE_REGISTRY.md")
  OK "FILE_REGISTRY.md generated."
}

if ($RunStageC) {
  Info "Running Stage C (if script exists)"
  if (Test-Path ".\GatePack_STABLE\qa_stage_c_3x.ps1") { .\GatePack_STABLE\qa_stage_c_3x.ps1 }
  elseif (Test-Path ".\qa_stage_c_3x.ps1") { .\qa_stage_c_3x.ps1 }
  else { Info "No qa_stage_c_3x.ps1 found. Skip." }
}

if ($RunUI) {
  Info "Running UI (python -m kashka.app)"
  & $py -m kashka.app
}

OK "DONE. Target sprint ready: $targetDirName"

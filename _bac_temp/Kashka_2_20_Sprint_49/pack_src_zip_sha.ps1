# pack_src_zip_sha.ps1
# Create SRC zip + SHA256 into shared root (canonical: C:\PROJECTS\Kashka).
# PowerShell 5.1+. ASCII-only.
# NOTE: param(...) must be the first statement in the file (PowerShell parser rule).

[CmdletBinding()]
param(
  [Parameter(Mandatory=$false)]
  [string]$Sprint = "",

  [Parameter(Mandatory=$false)]
  [string]$Root = ""
)

$ErrorActionPreference = "Stop"

function Get-SharedRoot() {
  if ($Root -and $Root.Trim().Length -gt 0) { return $Root }
  try {
    # If script lives in <root>\Kashka_2_13_Sprint_NN, parent is the shared root.
    $here = (Resolve-Path $PSScriptRoot).Path
    $parent = Split-Path -Parent $here
    if ($parent -and (Test-Path $parent)) { return $parent }
  } catch { }
  return "C:\PROJECTS\Kashka"
}

$Root = Get-SharedRoot

function Guess-SprintFromCwd() {
  try {
    $p = (Get-Location).Path
    if ($p -match 'Kashka_2_13_Sprint_(\d{2})') { return $Matches[1] }
  } catch { }
  return ""
}

if (-not $Sprint -or $Sprint.Trim().Length -eq 0) {
  $Sprint = Guess-SprintFromCwd
}
if (-not $Sprint -or $Sprint.Trim().Length -eq 0) {
  throw "Provide -Sprint NN (e.g. 04) or run from inside Kashka_2_13_Sprint_NN folder."
}

# Log to shared root (requirement: artifacts + logs under C:\PROJECTS\Kashka)
$logDir = Join-Path $Root "_logs"
if (!(Test-Path $logDir)) { New-Item -ItemType Directory -Path $logDir | Out-Null }
$stamp = (Get-Date).ToString("yyyyMMdd_HHmmss")
$logPath = Join-Path $logDir ("pack_src_zip_sha_Sprint2.13.{0}_{1}.log" -f $Sprint, $stamp)
try { Start-Transcript -Path $logPath -Force | Out-Null } catch { }

try {
  $srcDir = Join-Path $Root ("Kashka_2_13_Sprint_{0}" -f $Sprint)
  $inbox  = Join-Path $Root "_inbox"

  $zipName = ("SuperHronuS_Kashka_v2_13_Sprint_{0}_src.zip" -f $Sprint)
  $shaName = ("SHA256_SuperHronuS_Kashka_v2_13_Sprint_{0}_src.txt" -f $Sprint)

  if (!(Test-Path $Root))  { New-Item -ItemType Directory -Path $Root | Out-Null }
  if (!(Test-Path $inbox)) { New-Item -ItemType Directory -Path $inbox | Out-Null }
  if (!(Test-Path $srcDir)) { throw ("Sprint folder not found: {0}" -f $srcDir) }

  $zipPath = Join-Path $Root  $zipName
  $shaPath = Join-Path $Root  $shaName

  # clean old
  if (Test-Path $zipPath) { Remove-Item $zipPath -Force }
  if (Test-Path $shaPath) { Remove-Item $shaPath -Force }

  Write-Host "== ZIP SRC ==" -ForegroundColor Cyan

  $mk = Join-Path $srcDir "make_release_src_zip.ps1"
  if (Test-Path $mk) {
    # Run maker from Root so output ZIP+SHA land in shared root (canonical)
    Push-Location $Root
    powershell -NoProfile -ExecutionPolicy Bypass -File $mk
    Pop-Location
  } else {
    # Fallback (legacy)
    Compress-Archive -Path (Join-Path $srcDir "*") -DestinationPath $zipPath -Force
    $hash = (Get-FileHash $zipPath -Algorithm SHA256).Hash.ToLower()
    ("{0}  {1}" -f $hash, $zipName) | Out-File -FilePath $shaPath -Encoding ascii -Force
  }

  # Ensure paths exist (maker already created them)
  if (!(Test-Path $zipPath) -or !(Test-Path $shaPath)) {
    throw ("SRC pack failed: missing {0} or {1}" -f $zipPath, $shaPath)
  }

  # Read hash from SHA file (first token)
  $hash = ""
  try { $hash = ((Get-Content $shaPath | Select-Object -First 1) -split "\s+")[0] } catch { }
  if (-not $hash -or $hash.Trim().Length -eq 0) {
    try { $hash = (Get-FileHash $zipPath -Algorithm SHA256).Hash.ToLower() } catch { }
  }

  # Mirrors (reupload1) - workaround for chat caching / dead links
  $zipNameM = ("SuperHronuS_Kashka_v2_13_Sprint_{0}_src_reupload1.zip" -f $Sprint)
  $shaNameM = ("SHA256_SuperHronuS_Kashka_v2_13_Sprint_{0}_src_reupload1.txt" -f $Sprint)
  $zipPathM = Join-Path $Root $zipNameM
  $shaPathM = Join-Path $Root $shaNameM
  if (Test-Path $zipPathM) { Remove-Item $zipPathM -Force }
  if (Test-Path $shaPathM) { Remove-Item $shaPathM -Force }
  try {
    Copy-Item $zipPath $zipPathM -Force
    ("{0}  {1}" -f $hash, $zipNameM) | Out-File -FilePath $shaPathM -Encoding ascii -Force
  } catch { }

  # Backward compat: mirror to _inbox (optional). Root is canonical.
  try {
    Copy-Item $zipPath $inbox -Force
    Copy-Item $shaPath $inbox -Force
    if (Test-Path $zipPathM) { Copy-Item $zipPathM $inbox -Force }
    if (Test-Path $shaPathM) { Copy-Item $shaPathM $inbox -Force }
  } catch { }

  Write-Host ("[OK] ZIP : {0}" -f $zipPath) -ForegroundColor Green
  Write-Host ("[OK] SHA : {0}" -f $shaPath) -ForegroundColor Green
  Write-Host ("[OK] HASH: {0}" -f $hash) -ForegroundColor Green

  # OPTIONAL: build install packages (must be interactive)
  if (Test-Path (Join-Path $srcDir "build_release_packages.ps1")) {
    $ans = Read-Host "Build install packages (.deb/.rpm/.exe) now? (y/N)"
    if ($ans -match '^(y|Y|yes|YES)$') {
      Write-Host "== BUILD RELEASE PACKAGES ==" -ForegroundColor Cyan
      powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $srcDir "build_release_packages.ps1")
    } else {
      Write-Host "[SKIP] build_release_packages.ps1" -ForegroundColor Yellow
    }
  } else {
    Write-Host "[INFO] build_release_packages.ps1 not found - skipped" -ForegroundColor Yellow
  }

} finally {
  try { Stop-Transcript | Out-Null } catch { }
  Write-Host ("[OK] LOG : {0}" -f $logPath) -ForegroundColor Green
}

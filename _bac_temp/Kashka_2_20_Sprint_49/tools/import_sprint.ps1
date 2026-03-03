param(
  [Parameter(Mandatory=$true)][string]$ZipName,
  [Parameter(Mandatory=$false)][string]$ShaName = "",
  [Parameter(Mandatory=$false)][string]$Root = "C:\PROJECTS\Kashka"
)

# ASCII-only script. Do NOT add Cyrillic here.
$ErrorActionPreference = "Stop"

function Find-FirstExistingPath([string[]]$paths) {
  foreach ($p in $paths) { if (Test-Path $p) { return $p } }
  return $null
}

function Get-DownloadsPath() {
  try {
    $sh = New-Object -ComObject Shell.Application
    $p = $sh.NameSpace("shell:Downloads").Self.Path
    if ($p -and (Test-Path $p)) { return $p }
  } catch { }
  # Fallback
  return (Join-Path $HOME "Downloads")
}

$downloads = Get-DownloadsPath
$inbox = Join-Path $Root "_inbox"
if (-not (Test-Path $inbox)) {
  New-Item -ItemType Directory -Path $inbox | Out-Null
}
$searchDirs = @(
  $Root
  $inbox
)

$zipCandidates = @()
foreach ($d in $searchDirs) { $zipCandidates += (Join-Path $d $ZipName) }
$zipPath = Find-FirstExistingPath $zipCandidates

if (-not $zipPath) {
  Write-Host "ZIP not found. Checked:" -ForegroundColor Yellow
  $zipCandidates | ForEach-Object { Write-Host "  $_" }
  exit 2
}

Write-Host ("ZIP found: " + $zipPath) -ForegroundColor Green
$hash = (Get-FileHash -Algorithm SHA256 $zipPath).Hash.ToLower()
Write-Host ("SHA256(zip): " + $hash)

if ($ShaName -and $ShaName.Trim().Length -gt 0) {
  $shaCandidates = @()
  foreach ($d in $searchDirs) { $shaCandidates += (Join-Path $d $ShaName) }
  $shaPathFound = Find-FirstExistingPath $shaCandidates

  if ($shaPathFound) {
    Write-Host ("SHA file found: " + $shaPathFound) -ForegroundColor Green
    $line = (Get-Content $shaPathFound | Select-Object -First 1).Trim()
    $expected = ($line -split "\s+")[0].ToLower()
    if ($expected -and ($expected.Length -ge 64) -and ($expected -ne $hash)) {
      throw ("SHA256 mismatch! expected=" + $expected + " actual=" + $hash)
    }
    Write-Host "SHA256 OK" -ForegroundColor Green
  } else {
    Write-Host "[WARN] SHA file not found; only computed hash is shown." -ForegroundColor Yellow
  }
}

if (-not (Test-Path $Root)) { New-Item -ItemType Directory -Path $Root | Out-Null }
Write-Host ("Extracting to: " + $Root) -ForegroundColor Cyan
Expand-Archive -Path $zipPath -DestinationPath $Root -Force
Write-Host "Done. cd to your sprint folder and run qa_stage_c_3x / run_gui." -ForegroundColor Green

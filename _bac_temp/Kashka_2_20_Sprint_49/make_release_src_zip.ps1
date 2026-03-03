# make_release_src_zip.ps1
# Creates SRC zip + SHA256 for current sprint folder.
# ASCII-only. PowerShell 5.1+.

$ErrorActionPreference = "Stop"

function Fail([string]$msg) {
  Write-Host "[FAIL] $msg" -ForegroundColor Red
  exit 1
}

$ROOT = (Resolve-Path $PSScriptRoot).Path
$OUT_DIR = (Resolve-Path ".").Path

# Sprint number from folder name: Kashka_2_13_Sprint_<N>
$sprintN = $null
if ($ROOT -match "Kashka_2_13_Sprint_(\d+)$") { $sprintN = $Matches[1] }
if (-not $sprintN) { Fail "Cannot detect sprint number from folder name: $ROOT" }

$ZIP_NAME = ("SuperHronuS_Kashka_v2_13_Sprint_{0}_src.zip" -f $sprintN)
$SHA_NAME = ("SHA256_SuperHronuS_Kashka_v2_13_Sprint_{0}_src.txt" -f $sprintN)

$ZIP_PATH = Join-Path $OUT_DIR $ZIP_NAME
$SHA_PATH = Join-Path $OUT_DIR $SHA_NAME

Write-Host "[INFO] Sprint: $sprintN"
Write-Host "[INFO] Root:   $ROOT"
Write-Host "[INFO] Out:    $OUT_DIR"
Write-Host "[INFO] ZIP:    $ZIP_NAME"
Write-Host "[INFO] SHA:    $SHA_NAME"

if (Test-Path $ZIP_PATH) { Remove-Item $ZIP_PATH -Force }
if (Test-Path $SHA_PATH) { Remove-Item $SHA_PATH -Force }

$EXCLUDE = @(
  ".venv",
  "__pycache__",
  "logs",
  ".pytest_cache",
  ".mypy_cache",
  ".ruff_cache",
  ".idea",
  ".vscode",
  "*.log",
  "*.tmp",
  "dist",
  "build",
  "output",
  "_out",
  ".git",
  ".gitignore"
)

# Build exclusion args for Compress-Archive (PowerShell doesn't support patterns well),
# so we pre-enumerate files.
$files = Get-ChildItem -Path $ROOT -Recurse -File -Force
$filtered = New-Object System.Collections.Generic.List[System.IO.FileInfo]

foreach ($f in $files) {
  $rel = $f.FullName.Substring($ROOT.Length).TrimStart("\","/")
  $skip = $false

  foreach ($ex in $EXCLUDE) {
    if ($ex -like "*.*" -or $ex -like "*\*") {
      # not used
    }
  }

  # Directory excludes
  foreach ($d in @(".venv","__pycache__",
  "logs",".pytest_cache",".mypy_cache",".ruff_cache",".idea",".vscode","dist","build","output","_out",".git")) {
    if ($rel -like "$d\*" -or $rel -like "$d/*") { $skip = $true; break }
  }
  if ($skip) { continue }

  # File pattern excludes
  if ($rel -like "*.log" -or $rel -like "*.tmp" -or $rel -like "*.pyc" -or $rel -like "*.pyo" -or $rel -eq ".gitignore") { continue }

  # Prevent recursive packs: never include release artifacts inside SRC
  if ($rel -like "SuperHronuS_Kashka*_src.zip" -or $rel -like "SHA256_SuperHronuS_Kashka*_src.txt") { continue }

  $filtered.Add($f) | Out-Null
}

if ($filtered.Count -eq 0) { Fail "No files found to pack." }

# Use a staging folder to keep zip root clean (folder name equals sprint folder)
$tmp = Join-Path ([System.IO.Path]::GetTempPath()) ("kashka_src_pack_" + [guid]::NewGuid().ToString("n"))
New-Item -ItemType Directory -Path $tmp | Out-Null
$staging = Join-Path $tmp (Split-Path $ROOT -Leaf)
New-Item -ItemType Directory -Path $staging | Out-Null

foreach ($f in $filtered) {
  $rel = $f.FullName.Substring($ROOT.Length).TrimStart("\","/")
  $dst = Join-Path $staging $rel
  $dstDir = Split-Path -Parent $dst
  if (-not (Test-Path $dstDir)) { New-Item -ItemType Directory -Path $dstDir -Force | Out-Null }
  Copy-Item -LiteralPath $f.FullName -Destination $dst -Force
}

Compress-Archive -Path $staging -DestinationPath $ZIP_PATH -Force

$hash = (Get-FileHash -Algorithm SHA256 $ZIP_PATH).Hash.ToLower()
Set-Content -Path $SHA_PATH -Value ("$hash  $ZIP_NAME") -Encoding ascii

Write-Host "[OK] Created: $ZIP_PATH" -ForegroundColor Green
Write-Host "[OK] SHA256:  $hash" -ForegroundColor Green

Remove-Item $tmp -Recurse -Force

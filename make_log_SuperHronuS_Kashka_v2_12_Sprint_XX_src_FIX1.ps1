cls
$ErrorActionPreference = "Stop"

# === CONFIG ===
$root   = "C:\PROJECTS\Kashka"
$sprint = "07"   # set Sprint number here (e.g. 07, 08, 09 ...)
$log    = Join-Path $root ("LOG_SuperHronuS_Kashka_v2_12_Sprint_{0}_src.txt" -f $sprint)

$inbox  = Join-Path $root "_inbox"
$dl     = Join-Path $env:USERPROFILE "Downloads"
$dst    = Join-Path $root ("Kashka_2_12_Sprint_{0}" -f $sprint)
$py     = Join-Path $root ".venv\Scripts\python.exe"

if (!(Test-Path $inbox)) { New-Item -ItemType Directory -Path $inbox | Out-Null }

function Find-Latest([string]$dir, [string]$like) {
  Get-ChildItem $dir -File -ErrorAction SilentlyContinue |
    Where-Object { $_.Name -like $like } |
    Sort-Object LastWriteTime -Descending |
    Select-Object -First 1
}

# === LOG START ===
if (Test-Path $log) { Remove-Item $log -Force }
Start-Transcript -Path $log -Force | Out-Null

try {
  Write-Host ("[INFO] root   : {0}" -f $root)
  Write-Host ("[INFO] inbox  : {0}" -f $inbox)
  Write-Host ("[INFO] dl     : {0}" -f $dl)
  Write-Host ("[INFO] sprint : {0}" -f $sprint)
  Write-Host ("[INFO] dst    : {0}" -f $dst)
  Write-Host ("[INFO] python : {0}" -f $py)
  Write-Host ""

  # 1) Try pick artifacts from Downloads; fallback to _inbox
  $zip = Find-Latest $dl    ("SuperHronuS_Kashka_v2_12_Sprint_{0}*_src*.zip" -f $sprint)
  $sha = Find-Latest $dl    ("SHA256_SuperHronuS_Kashka_v2_12_Sprint_{0}*_src*.txt" -f $sprint)

  if (-not $zip) { $zip = Find-Latest $inbox ("SuperHronuS_Kashka_v2_12_Sprint_{0}*_src*.zip" -f $sprint) }
  if (-not $sha) { $sha = Find-Latest $inbox ("SHA256_SuperHronuS_Kashka_v2_12_Sprint_{0}*_src*.txt" -f $sprint) }

  if ($zip -and $sha) {
    # 2) Copy to _inbox for determinism
    Copy-Item $zip.FullName $inbox -Force
    Copy-Item $sha.FullName $inbox -Force

    $zipPath = Join-Path $inbox $zip.Name
    $shaPath = Join-Path $inbox $sha.Name

    # 3) SHA check
    Write-Host "== SHA256 CHECK =="
    $h = (Get-FileHash $zipPath -Algorithm SHA256).Hash.ToLower()
    $line = (Get-Content $shaPath | Select-Object -First 1).Trim()

    if ($line -match '^[0-9a-fA-F]{64}') { $want = $Matches[0].ToLower() } else { throw ("Bad SHA file format: {0}" -f $line) }

    Write-Host ("ZIP : {0}" -f $zip.Name)
    Write-Host ("HASH: {0}" -f $h)
    Write-Host ("WANT: {0}" -f $want)

    if ($h -ne $want) { throw "SHA256 mismatch. Re-download artifacts." }

    # 4) Unzip
    Write-Host "== UNZIP =="
    if (Test-Path $dst) { Remove-Item $dst -Recurse -Force }
    Expand-Archive -Path $zipPath -DestinationPath $root -Force
  }
  else {
    Write-Host ("[WARN] Artifacts for Sprint2.12.{0} not found in Downloads/_inbox. Skipping SHA+UNZIP." -f $sprint)
  }

  # 5) Stage C + UI from sprint folder (must exist)
  if (!(Test-Path $dst)) {
    throw ("Sprint folder not found: {0}. Create it (clone/patch) or unzip artifacts first." -f $dst)
  }

  Write-Host "== STAGE C PASS 3/3 =="
  Set-Location $dst
  $env:PYTHONDONTWRITEBYTECODE=1

  if (!(Test-Path ".\GatePack_STABLE\qa_stage_c_3x.ps1")) {
    throw "GatePack_STABLE not found in sprint folder."
  }

  .\GatePack_STABLE\qa_stage_c_3x.ps1

  Write-Host "== RUN UI =="
  if (!(Test-Path $py)) { throw ("Shared venv not found: {0}" -f $py) }

  & $py -m kashka.app
}
finally {
  Stop-Transcript | Out-Null
  Write-Host ""
  Write-Host ("[OK] LOG saved: {0}" -f $log) -ForegroundColor Green
}

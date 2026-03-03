cls
$ErrorActionPreference = "Stop"

# === CONFIG ===
$root   = "C:\PROJECTS\Kashka"
$sprint = "07"  # поменяй при необходимости
$log    = Join-Path $root ("LOG_SuperHronuS_Kashka_v2_12_Sprint_{0}_src.txt" -f $sprint)

$inbox = Join-Path $root "_inbox"
$dl    = Join-Path $env:USERPROFILE "Downloads"
$dst   = Join-Path $root ("Kashka_2_12_Sprint_{0}" -f $sprint)
$py    = Join-Path $root ".venv\Scripts\python.exe"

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
  Write-Host "PS $($PWD)> $ErrorActionPreference = \"Stop\""
  Write-Host "PS $($PWD)>"
  Write-Host "PS $($PWD)> $root  = \"$root\""
  Write-Host "PS $($PWD)> $inbox = Join-Path $root \"_inbox\""
  Write-Host "PS $($PWD)> $dl    = Join-Path $env:USERPROFILE \"Downloads\""
  Write-Host "PS $($PWD)> $sprint = \"$sprint\""
  Write-Host ""

  # 1) try pick artifacts from Downloads; fallback to _inbox
  $zip = Find-Latest $dl    ("SuperHronuS_Kashka_v2_12_Sprint_{0}*_src*.zip" -f $sprint)
  $sha = Find-Latest $dl    ("SHA256_SuperHronuS_Kashka_v2_12_Sprint_{0}*_src*.txt" -f $sprint)

  if (-not $zip) { $zip = Find-Latest $inbox ("SuperHronuS_Kashka_v2_12_Sprint_{0}*_src*.zip" -f $sprint) }
  if (-not $sha) { $sha = Find-Latest $inbox ("SHA256_SuperHronuS_Kashka_v2_12_Sprint_{0}*_src*.txt" -f $sprint) }

  if (-not $zip -or -not $sha) {
    Write-Host ("ERROR: Не вижу Sprint2.12.{0} в Downloads/_inbox. Это нормально для sandbox-ссылок." -f $sprint) -ForegroundColor Red
    Write-Host "=> Лог всё равно сохранён. Дальше: если папка спринта уже есть — прогоняю Stage C + UI из неё." -ForegroundColor Yellow
  } else {
    # 2) copy to _inbox for determinism
    Copy-Item $zip.FullName $inbox -Force
    Copy-Item $sha.FullName $inbox -Force

    $zipPath = Join-Path $inbox $zip.Name
    $shaPath = Join-Path $inbox $sha.Name

    # 3) SHA check
    Write-Host "== SHA256 CHECK =="
    $h = (Get-FileHash $zipPath -Algorithm SHA256).Hash.ToLower()
    $line = (Get-Content $shaPath | Select-Object -First 1).Trim()
    if ($line -match '^[0-9a-fA-F]{64}') { $want = $Matches[0].ToLower() } else { throw "Bad SHA file format: $line" }

    Write-Host ("HASH: {0}" -f $h)
    Write-Host ("WANT: {0}" -f $want)
    if ($h -ne $want) { throw "SHA256 mismatch. Перекачай артефакты." }

    # 4) unzip
    Write-Host "== UNZIP =="
    if (Test-Path $dst) { Remove-Item $dst -Recurse -Force }
    Expand-Archive -Path $zipPath -DestinationPath $root -Force
  }

  # 5) Stage C + UI
  if (!(Test-Path $dst)) {
    throw ("Не найден каталог спринта: {0}. Либо распаковка не выполнялась, либо спринт не создан локально." -f $dst)
  }

  Write-Host "== STAGE C PASS 3/3 =="
  Set-Location $dst
  $env:PYTHONDONTWRITEBYTECODE=1

  if (!(Test-Path ".\GatePack_STABLE\qa_stage_c_3x.ps1")) {
    throw "GatePack_STABLE не найден в спринте. Проверь состав/структуру."
  }

  .\GatePack_STABLE\qa_stage_c_3x.ps1

  Write-Host "== RUN UI =="
  if (!(Test-Path $py)) { throw ("Не найден shared venv: {0}" -f $py) }
  & $py -m kashka.app
}
finally {
  Stop-Transcript | Out-Null
  Write-Host ""
  Write-Host ("[OK] LOG saved: {0}" -f $log) -ForegroundColor Green
}

param(
  [Parameter(Mandatory=$true)]
  [int]$Sprint,

  [Parameter(Mandatory=$false)]
  [string]$Root = "C:\PROJECTS\Kashka",

  [Parameter(Mandatory=$false)]
  [switch]$RunUI,

  [Parameter(Mandatory=$false)]
  [string]$ZipPath = "",

  [Parameter(Mandatory=$false)]
  [string]$ShaPath = ""
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function _info([string]$msg) { Write-Host "[INFO] $msg" }
function _ok([string]$msg)   { Write-Host "[OK]   $msg" }
function _warn([string]$msg) { Write-Warning $msg }
function _fail([string]$msg) { throw $msg }

# Resolve root
$rootResolved = (Resolve-Path -LiteralPath $Root).Path

# Logs dir
$logsDir = Join-Path $rootResolved "_logs"
if (!(Test-Path $logsDir)) { New-Item -ItemType Directory -Path $logsDir | Out-Null }

$stamp = Get-Date -Format "yyyyMMdd_HHmmss"
$logPath = Join-Path $logsDir ("LOG_SuperHronuS_Kashka_v2_13_Sprint_{0}_src_{1}.txt" -f $Sprint, $stamp)

Start-Transcript -Path $logPath -Force | Out-Null

try {
  _info ("root   : {0}" -f $rootResolved)
  _info ("sprint : {0}" -f $Sprint)
  _info ("log    : {0}" -f $logPath)

  # Resolve ZIP/SHA paths
  $zip = if ($ZipPath -ne "") { (Resolve-Path -LiteralPath $ZipPath).Path } else { Join-Path $rootResolved ("SuperHronuS_Kashka_v2_13_Sprint_{0}_src.zip" -f $Sprint) }
  $sha = if ($ShaPath -ne "") { (Resolve-Path -LiteralPath $ShaPath).Path } else { Join-Path $rootResolved ("SHA256_SuperHronuS_Kashka_v2_13_Sprint_{0}_src.txt" -f $Sprint) }

  if (!(Test-Path $zip)) { _fail ("ZIP not found: {0}" -f $zip) }
  if (!(Test-Path $sha)) { _fail ("SHA not found: {0}" -f $sha) }

  _info ("zip    : {0}" -f $zip)
  _info ("sha    : {0}" -f $sha)

  # SHA256 check (first token of first line)
  $expectedLine = (Get-Content -LiteralPath $sha -TotalCount 1)
  if (!$expectedLine) { _fail ("SHA file empty: {0}" -f $sha) }
  $expected = ($expectedLine.Trim().Split(" ")[0]).ToLower()
  $actual   = ((Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash).ToLower()

  if ($actual -ne $expected) {
    _fail ("SHA256 mismatch. expected={0} actual={1}" -f $expected, $actual)
  }
  _ok "SHA256"

  # Unzip
  $sprintDirExpected = Join-Path $rootResolved ("Kashka_2_13_Sprint_{0}" -f $Sprint)
  if (Test-Path $sprintDirExpected) { Remove-Item -LiteralPath $sprintDirExpected -Recurse -Force }

  _info "unzip  : Expand-Archive ..."
  Expand-Archive -LiteralPath $zip -DestinationPath $rootResolved -Force

  # Locate sprint dir (robust)
  $sprintDir = $sprintDirExpected
  if (!(Test-Path $sprintDir)) {
    $cands = Get-ChildItem -LiteralPath $rootResolved -Directory | Where-Object { $_.Name -like ("Kashka_2_13_Sprint_{0}*" -f $Sprint) } | Sort-Object LastWriteTime -Descending
    if ($cands.Count -gt 0) { $sprintDir = $cands[0].FullName }
  }
  if (!(Test-Path $sprintDir)) { _fail ("Sprint folder not found after unzip (expected {0})" -f $sprintDirExpected) }

  _ok ("sprintDir: {0}" -f $sprintDir)
  Set-Location -LiteralPath $sprintDir

  # GatePack bootstrap
  $bootstrap = Join-Path $sprintDir "bootstrap_gatepack_stable.ps1"
  if (Test-Path $bootstrap) {
    _info "gatepack: bootstrap_gatepack_stable.ps1"
    & $bootstrap
  } else {
    $gateZip = Join-Path $sprintDir "Kashka_StageC_GatePack_STABLE.zip"
    $gateDir = Join-Path $sprintDir "GatePack_STABLE"
    if (Test-Path $gateDir) { Remove-Item -LiteralPath $gateDir -Recurse -Force }
    if (Test-Path $gateZip) {
      _info "gatepack: Expand-Archive Kashka_StageC_GatePack_STABLE.zip"
      Expand-Archive -LiteralPath $gateZip -DestinationPath $gateDir -Force
    } else {
      _fail "GatePack zip not found; cannot run Stage C gate."
    }
  }

  # Stage C 3x
  $qa = Join-Path $sprintDir "GatePack_STABLE\qa_stage_c_3x.ps1"
  if (Test-Path $qa) {
    _info "stageC : qa_stage_c_3x.ps1"
    & $qa
    $code = $LASTEXITCODE
    if ($code -ne 0) {
      _fail ("Stage C gate FAILED (exit={0}). See logs in {1}." -f $code, $logsDir)
    }
    _ok "Stage C gate passed"
  } else {
    _fail "qa_stage_c_3x.ps1 not found; cannot continue without Stage C gate."
  }

  # Run UI
  if ($RunUI.IsPresent) {
    $py = Join-Path $rootResolved ".venv\Scripts\python.exe"
    if (!(Test-Path $py)) { _fail ("Shared venv python not found: {0}" -f $py) }
    _info "ui     : python -m kashka.app"
    & $py -m kashka.app
  } else {
    _info "ui     : skipped (RunUI not set)"
  }

  _ok "DONE"
}
finally {
  Stop-Transcript | Out-Null
  Write-Host ("[LOG] {0}" -f $logPath)
}

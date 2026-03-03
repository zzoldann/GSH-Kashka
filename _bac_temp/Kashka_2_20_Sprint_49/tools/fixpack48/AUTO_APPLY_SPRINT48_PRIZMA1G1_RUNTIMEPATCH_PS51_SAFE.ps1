param(
  [string]$Root = "C:\PROJECTS\Kashka",
  [string]$TargetSprint = "48",
  [string]$BaseSprint = "28",
  [string]$BasePath = "",
  [string]$BaseZip = "",
  [switch]$AutoMakeBaselineZip,
  [switch]$RunGate,
  [switch]$RunUI
)
# ASCII-only. PS5.1. Avoid Utility cmdlets.
Set-StrictMode -Version Latest
$ErrorActionPreference="Stop"
function I([string]$s){ [Console]::WriteLine($s) }
function E([string]$s){ [Console]::Error.WriteLine($s) }

$Root=(Resolve-Path $Root).Path
$stamp=[System.DateTime]::Now.ToString("yyyyMMdd_HHmmss")
$logDir=Join-Path $Root "_logs"
if(-not (Test-Path $logDir)){ $null=New-Item -ItemType Directory -Force -Path $logDir }
$log=Join-Path $logDir ("auto_apply_sprint" + $TargetSprint + "_" + $stamp + ".log")

$sw=New-Object System.IO.StreamWriter($log,$true,[System.Text.Encoding]::UTF8)
function L([string]$s){ I $s; $sw.WriteLine($s); $sw.Flush() }
function LE([string]$s){ E $s; $sw.WriteLine($s); $sw.Flush() }

function FindBestSprintWithSources([string]$root,[int]$exclude){
  $bestN=-1; $bestP=""
  foreach($d in Get-ChildItem -Path $root -Directory -ErrorAction SilentlyContinue){
    if($d.Name -match "^Kashka_2_20_Sprint_(\d+)$"){
      $n=[int]$matches[1]
      if($n -eq $exclude){ continue }
      if(Test-Path (Join-Path $d.FullName "kashka")){
        if($n -gt $bestN){ $bestN=$n; $bestP=$d.FullName }
      }
    }
  }
  return $bestP
}

function EnsureBaselineZip([string]$root,[string]$baseSprint,[string]$fromFolder){
  $outZip = Join-Path $root ("SuperHronuS_Kashka_v2_20_Sprint_" + $baseSprint + "_src.zip")
  $outSha = Join-Path $root ("SHA256_SuperHronuS_Kashka_v2_20_Sprint_" + $baseSprint + "_src.txt")
  if(Test-Path $outZip){ return $outZip }
  if(-not (Test-Path (Join-Path $fromFolder "kashka"))){ LE ("[FAIL] No kashka in: " + $fromFolder); exit 2 }
  L ("[INFO] Create baseline ZIP: " + $outZip)
  if(Test-Path $outZip){ Remove-Item -Force $outZip }
  Add-Type -AssemblyName System.IO.Compression.FileSystem
  [System.IO.Compression.ZipFile]::CreateFromDirectory($fromFolder, $outZip, [System.IO.Compression.CompressionLevel]::Optimal, $true)
  $fs=[System.IO.File]::OpenRead($outZip)
  $sha=[System.Security.Cryptography.SHA256]::Create()
  $hb=$sha.ComputeHash($fs); $fs.Close()
  $hex=-join ($hb | ForEach-Object { $_.ToString("x2") })
  [System.IO.File]::WriteAllText($outSha, ($hex + "  " + [System.IO.Path]::GetFileName($outZip) + "`r`n"), [System.Text.Encoding]::UTF8)
  L ("[OK] Baseline ZIP+SHA created")
  return $outZip
}

function UnzipBaseline([string]$zip,[string]$dst){
  if(Test-Path $dst){ Remove-Item -Recurse -Force $dst }
  $null=New-Item -ItemType Directory -Force -Path $dst
  L ("[INFO] Expand-Archive baseline ZIP -> " + $dst)
  try { Expand-Archive -Force $zip $dst; return } catch {
    L ("[WARN] Expand-Archive failed, fallback to .NET unzip")
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [System.IO.Compression.ZipFile]::ExtractToDirectory($zip,$dst)
  }
}

try{
  L ("[START] Root=" + $Root + " TargetSprint=" + $TargetSprint + " BaseSprint=" + $BaseSprint)
  $target=Join-Path $Root ("Kashka_2_20_Sprint_" + $TargetSprint)

  $base=""
  if($BasePath -ne ""){ $base=(Resolve-Path $BasePath).Path } else {
    $cand=Join-Path $Root ("Kashka_2_20_Sprint_" + $BaseSprint)
    if(Test-Path $cand){ $base=$cand }
  }
  if($base -ne "" -and (-not (Test-Path (Join-Path $base "kashka")))){ LE ("[WARN] baseline folder has no kashka: " + $base); $base="" }

  if($base -eq ""){
    if($BaseZip -eq ""){ $BaseZip = Join-Path $Root ("SuperHronuS_Kashka_v2_20_Sprint_" + $BaseSprint + "_src.zip") }
    if(Test-Path $BaseZip){
      $tmp=Join-Path $Root ("_tmp_baseline_" + $stamp)
      UnzipBaseline $BaseZip $tmp
      $found=""
      foreach($d2 in Get-ChildItem -Path $tmp -Directory -ErrorAction SilentlyContinue){
        if($d2.Name -match "^Kashka_2_20_Sprint_\d+$"){ $found=$d2.FullName; break }
      }
      if($found -eq ""){ LE ("[FAIL] baseline ZIP unpacked but sprint folder not found"); exit 1 }
      $base=$found
      L ("[OK] Baseline extracted: " + $base)
    }
  }

  if($base -eq ""){
    $best=FindBestSprintWithSources $Root ([int]$TargetSprint)
    if($best -ne ""){
      L ("[INFO] Auto-detected sources: " + $best)
      if($AutoMakeBaselineZip){
        $bz=EnsureBaselineZip $Root $BaseSprint $best
        $tmp2=Join-Path $Root ("_tmp_baseline_" + $stamp)
        UnzipBaseline $bz $tmp2
        $found2=""
        foreach($d3 in Get-ChildItem -Path $tmp2 -Directory -ErrorAction SilentlyContinue){
          if($d3.Name -match "^Kashka_2_20_Sprint_\d+$"){ $found2=$d3.FullName; break }
        }
        if($found2 -eq ""){ LE ("[FAIL] auto baseline ZIP unpacked but sprint folder not found"); exit 1 }
        $base=$found2
        L ("[OK] Baseline extracted (auto zip): " + $base)
      } else { $base=$best }
    }
  }

  if($base -eq ""){ LE ("[FAIL] No baseline sources found."); exit 2 }
  if(-not (Test-Path (Join-Path $base "kashka"))){ LE ("[FAIL] Baseline has no kashka: " + $base); exit 1 }

  if(-not (Test-Path $target)){ $null=New-Item -ItemType Directory -Force -Path $target }

  L ("[INFO] Copy baseline -> target (robocopy)")
  $null = robocopy $base $target /E /COPY:DAT /R:0 /W:0
  if($LASTEXITCODE -ge 8){ LE ("[FAIL] robocopy exit=" + $LASTEXITCODE); exit 1 }

  $scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
  $overlay = Join-Path $scriptDir "_overlay"
  if(-not (Test-Path $overlay)){ LE ("[FAIL] Overlay missing: " + $overlay); exit 1 }

  L ("[INFO] Apply overlay -> target")
  $null = robocopy $overlay $target /E /COPY:DAT /R:0 /W:0
  if($LASTEXITCODE -ge 8){ LE ("[FAIL] robocopy overlay exit=" + $LASTEXITCODE); exit 1 }

  # Copy PRIZMA docs (profiles+seeds) already in overlay/docs; nothing else needed.

  # Diagnostics report
  $diag = Join-Path $scriptDir "DIAG_UI_SOURCES_PS51_SAFE.ps1"
  if(Test-Path $diag){ L ("[INFO] DIAG UI sources"); & $diag -Root $Root -Sprint $TargetSprint }

  if($RunGate){
    Set-Location $target
    if(Test-Path ".\GatePack_STABLE\qa_stage_c_3x.ps1"){ L ("[INFO] GatePack_STABLE"); .\GatePack_STABLE\qa_stage_c_3x.ps1; if($LASTEXITCODE -ne 0){ LE ("[FAIL] stable exit=" + $LASTEXITCODE); exit $LASTEXITCODE } }
    if(Test-Path ".\qa_stage_c_3x.ps1"){ L ("[INFO] Root gate"); .\qa_stage_c_3x.ps1; if($LASTEXITCODE -ne 0){ LE ("[FAIL] root exit=" + $LASTEXITCODE); exit $LASTEXITCODE } }
  }

  if($RunUI){
    $run = Join-Path $scriptDir "RUN_UI_SPRINT_PS51_SAFE.ps1"
    if(Test-Path $run){ L ("[INFO] Run UI wrapper"); & $run -Root $Root -Sprint $TargetSprint }
  }

  L ("[DONE] OK. Target=" + $target)
  L ("[LOG] " + $log)
  exit 0
}
finally { try { $sw.Flush(); $sw.Close() } catch {} }
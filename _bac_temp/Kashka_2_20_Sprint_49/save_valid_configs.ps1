param(
  [string]$Root = "C:\PROJECTS\Kashka",
  [string]$ProfilePath = "",
  [string]$OutRoot = ""
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$SprintRoot = Split-Path -Parent $MyInvocation.MyCommand.Path

if ([string]::IsNullOrWhiteSpace($OutRoot)) {
  $OutRoot = Join-Path $Root "_configs"
}

if (!(Test-Path $OutRoot)) { New-Item -ItemType Directory -Path $OutRoot | Out-Null }

$ts = Get-Date -Format "yyyyMMdd_HHmmss"
$OutDir = Join-Path $OutRoot ("valid_" + $ts)
New-Item -ItemType Directory -Path $OutDir | Out-Null

$Logs = Join-Path $Root "_logs"
if (!(Test-Path $Logs)) { New-Item -ItemType Directory -Path $Logs | Out-Null }
$Log = Join-Path $Logs ("save_valid_configs_" + $ts + ".log")

function CopyIfExists([string]$src, [string]$dst) {
  if (Test-Path $src) {
    $parent = Split-Path -Parent $dst
    if (!(Test-Path $parent)) { New-Item -ItemType Directory -Path $parent | Out-Null }
    Copy-Item -Recurse -Force $src $dst
    return $true
  }
  return $false
}

Start-Transcript -Path $Log -Force | Out-Null
try {
  Write-Host ("[INFO] SprintRoot: " + $SprintRoot)
  Write-Host ("[INFO] OutDir: " + $OutDir)

  CopyIfExists (Join-Path $SprintRoot "docs") (Join-Path $OutDir "docs") | Out-Null
  CopyIfExists (Join-Path $SprintRoot "icon.png") (Join-Path $OutDir "icon.png") | Out-Null
  CopyIfExists (Join-Path $SprintRoot "SuperHronuS_Kashka.desktop") (Join-Path $OutDir "SuperHronuS_Kashka.desktop") | Out-Null

  CopyIfExists (Join-Path $SprintRoot "qa_stage_c_3x.ps1") (Join-Path $OutDir "qa_stage_c_3x.ps1") | Out-Null
  CopyIfExists (Join-Path $SprintRoot "qa_stage_c_3x.cmd") (Join-Path $OutDir "qa_stage_c_3x.cmd") | Out-Null
  CopyIfExists (Join-Path $SprintRoot "qa_stage_c_3x.sh") (Join-Path $OutDir "qa_stage_c_3x.sh") | Out-Null
  CopyIfExists (Join-Path $SprintRoot "bootstrap_gatepack_stable.ps1") (Join-Path $OutDir "bootstrap_gatepack_stable.ps1") | Out-Null
  CopyIfExists (Join-Path $SprintRoot "Kashka_StageC_GatePack_STABLE.zip") (Join-Path $OutDir "Kashka_StageC_GatePack_STABLE.zip") | Out-Null

  CopyIfExists (Join-Path $SprintRoot "sample_profiles_P1812") (Join-Path $OutDir "sample_profiles_P1812") | Out-Null

  if (-not [string]::IsNullOrWhiteSpace($ProfilePath)) {
    CopyIfExists $ProfilePath (Join-Path $OutDir "profile.json") | Out-Null
  }

  $manifest = Join-Path $OutDir "MANIFEST_SHA256.txt"
  Remove-Item -Force $manifest -ErrorAction SilentlyContinue
  Get-ChildItem -Recurse -File $OutDir | ForEach-Object {
    $h = (Get-FileHash $_.FullName -Algorithm SHA256).Hash
    $rel = $_.FullName.Substring($OutDir.Length + 1)
    Add-Content -Path $manifest -Value ($h + "  " + $rel)
  }

  Write-Host ("[OK] Saved valid configs: " + $OutDir)
  Write-Host ("[OK] Manifest: " + $manifest)
}
finally {
  try { Stop-Transcript | Out-Null } catch {}
}

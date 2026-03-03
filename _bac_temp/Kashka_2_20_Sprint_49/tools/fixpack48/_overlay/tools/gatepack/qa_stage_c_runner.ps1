param(
  [string]$RepoRoot = (Get-Location).Path,
  [string]$StageC = ".\qa_stage_c.ps1",
  [int]$Runs = 3
)
# ASCII-only. PS5.1 compatible. No Write-Host/Out-Null.
Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"
function I([string]$s){ [Console]::WriteLine($s) }
function E([string]$s){ [Console]::Error.WriteLine($s) }

$RepoRoot = (Resolve-Path $RepoRoot).Path
Set-Location $RepoRoot
if ($Runs -lt 1) { $Runs = 1 }

I ("[INFO] Repo root: " + $RepoRoot)
I ("[INFO] Stage C script: " + $StageC)
I ("[INFO] Runs: " + $Runs)

if (-not (Test-Path $StageC)) { E ("[FAIL] Stage C not found: " + $StageC); exit 2 }

for ($i=1; $i -le $Runs; $i++) {
  I ("[RUN] " + $i + "/" + $Runs)
  & $StageC
  $code = $LASTEXITCODE
  if ($code -ne 0) { E ("[FAIL] Stage C exit=" + $code); exit $code }
}
I ("[OK] Stage C passed " + $Runs + " runs")
exit 0

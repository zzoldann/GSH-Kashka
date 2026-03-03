param(
  [string]$Root = "C:\PROJECTS\Kashka",
  [string]$Sprint = "33",
  [switch]$RunUI
)

# ASCII-only. PS5.1 compatible. No cls inside.
# Stable launch rule:
# - Prefer repo-local gate script: qa_stage_c_3x.ps1
# - If missing, fallback to GatePack_STABLE\qa_stage_c_3x.ps1
# - Avoid any runner indirection that can fail on missing tools\gatepack\qa_stage_c_runner.ps1

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Fail([string]$msg) { Write-Host "[FAIL] $msg"; exit 1 }
function Info([string]$msg) { Write-Host "[INFO] $msg" }
function OK([string]$msg)   { Write-Host "[OK]   $msg" }

if (-not (Test-Path $Root)) { Fail "Root not found: $Root" }
$Root = (Resolve-Path $Root).Path

$repo = Join-Path $Root ("Kashka_2_20_Sprint_" + $Sprint)
if (-not (Test-Path $repo)) { Fail "Sprint folder not found: $repo" }

Set-Location $repo
OK "Repo: $(Get-Location)"

# Gate (stable behavior): use local script first
$gateLocal = Join-Path $repo "qa_stage_c_3x.ps1"
$gateStable = Join-Path $repo "GatePack_STABLE\qa_stage_c_3x.ps1"
$gateLegacy = Join-Path $repo "qa_stage_c.ps1"

if (Test-Path $gateLocal) {
  Info "Stage C: local qa_stage_c_3x.ps1"
  & $gateLocal
  if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
  OK "Stage C local PASS"
} elseif (Test-Path $gateStable) {
  Info "Stage C: GatePack_STABLE qa_stage_c_3x.ps1"
  & $gateStable
  if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
  OK "Stage C stable PASS"
} elseif (Test-Path $gateLegacy) {
  Info "Stage C: legacy qa_stage_c.ps1"
  & $gateLegacy
  if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
  OK "Stage C legacy PASS"
} else {
  Info "No gate scripts found. SKIP Stage C."
}

if ($RunUI) {
  $venvPy = Join-Path $Root ".venv\Scripts\python.exe"
  $py = $null
  if (Test-Path $venvPy) { $py = $venvPy } else { $py = "python" }
  Info "UI: python -m kashka.app"
  & $py -m kashka.app
}

OK "DONE"

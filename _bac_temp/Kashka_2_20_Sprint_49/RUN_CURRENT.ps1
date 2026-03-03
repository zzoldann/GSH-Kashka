cls
param(
  [Parameter(Position=0)]
  [string]$Action = 'ui'
)

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$actionNorm = ($Action ?? 'ui').ToLowerInvariant()

switch ($actionNorm) {
  'ui'          { & (Join-Path $here 'run_ui.ps1'); exit $LASTEXITCODE }
  'stagec'      { & (Join-Path $here 'qa_stage_c_3x.ps1'); exit $LASTEXITCODE }
  'stagec_diag' { & (Join-Path $here 'run_stage_c_diag.ps1'); exit $LASTEXITCODE }
  'diag'        { & (Join-Path $here 'diag_collect_logs.ps1'); exit $LASTEXITCODE }
  'resetui'     { & (Join-Path $here 'reset_ui_state.ps1'); exit $LASTEXITCODE }
  default {
    Write-Host "[FAIL] Unknown action: $Action" -ForegroundColor Red
    Write-Host "RUN_CURRENT.ps1 [ui|stagec|stagec_diag|diag|resetui]" -ForegroundColor Yellow
    exit 2
  }
}

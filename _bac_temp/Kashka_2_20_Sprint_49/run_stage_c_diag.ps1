cls

# SuperHronuS Kashka - Stage C + auto DIAG bundle on FAIL
# Sprint2.18.32

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

# Prevent double-diag: qa_stage_c_3x.ps1 can also collect logs on FAIL
$env:KASHKA_DIAG_SKIP = "1"

& (Join-Path $ScriptDir 'qa_stage_c_3x.ps1')
$ec = $LASTEXITCODE

if ($ec -ne 0) {
  Write-Host ""
  Write-Host "[FAIL] Stage C failed (exit=$ec). Collecting diag logs bundle..."
  $diag = Join-Path $ScriptDir 'diag_collect_logs.ps1'
  if (Test-Path $diag) {
    & $diag | Out-Host
  } else {
    $diag2 = Join-Path $ScriptDir 'diag_collect_logs.cmd'
    if (Test-Path $diag2) { cmd /c $diag2 | Out-Host }
    else { Write-Host "[WARN] diag_collect_logs not found." }
  }
}

exit $ec

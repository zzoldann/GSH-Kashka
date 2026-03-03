param(
  [string]$Root = "C:\PROJECTS\Kashka"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$logs = Join-Path $Root "_logs"
if (!(Test-Path $logs)) { New-Item -ItemType Directory -Path $logs | Out-Null }

$ts  = Get-Date -Format "yyyyMMdd_HHmmss"
$log = Join-Path $logs ("stage_c_3x_wrapper_" + $ts + ".log")

Push-Location $here
try {
  Start-Transcript -Path $log -Force | Out-Null

  # Prefer PS gate, fallback to CMD if policy/environment blocks direct PS execution
  if (Test-Path (Join-Path $here "qa_stage_c_3x.ps1")) {
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $here "qa_stage_c_3x.ps1")
  } elseif (Test-Path (Join-Path $here "qa_stage_c_3x.cmd")) {
    cmd.exe /c (Join-Path $here "qa_stage_c_3x.cmd")
    if ($LASTEXITCODE -ne 0) { throw ("Gate exited with code " + $LASTEXITCODE) }
  } else {
    throw "Stage C gate not found (qa_stage_c_3x.ps1/cmd)."
  }
}
finally {
  try { Stop-Transcript | Out-Null } catch {}
  Pop-Location
}

Write-Host ("[OK] Wrapper transcript: " + $log)

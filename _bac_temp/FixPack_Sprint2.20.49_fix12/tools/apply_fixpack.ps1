param(
  [string]$Root = "C:\PROJECTS\Kashka",
  [string]$SprintDir = "C:\PROJECTS\Kashka\Kashka_2_20_Sprint_49"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"
function Out([string]$s){ [Console]::WriteLine($s) }

$logsDir = Join-Path $Root "_logs"
if (!(Test-Path $logsDir)) { New-Item -ItemType Directory -Force -Path $logsDir | Out-Null }
$log = Join-Path $logsDir ("fixpack_apply_" + (Get-Date -Format "yyyyMMdd_HHmmss") + ".log")
$python = Join-Path $Root ".venv\Scripts\python.exe"

Out "[APPLY] FixPack Sprint2.20.49_fix12"
Out ("[APPLY] root      : " + $Root)
Out ("[APPLY] sprintDir : " + $SprintDir)
Out ("[APPLY] python    : " + $python)
Out ("[APPLY] log       : " + $log)

if (!(Test-Path $python)) { throw "python not found: $python" }
if (!(Test-Path $SprintDir)) { throw "sprint not found: $SprintDir" }

$env:KASHKA_SPRINT_DIR = $SprintDir
$env:KASHKA_FIXPACK_LOGS_DIR = (Join-Path $Root "_logs")

& $python (Join-Path $PSScriptRoot "patch_fix12.py") --root $Root --sprint-dir $SprintDir --logs-dir $logsDir --log $log
$ec = $LASTEXITCODE
Out ("[APPLY] patcher exit code: " + $ec)
exit $ec

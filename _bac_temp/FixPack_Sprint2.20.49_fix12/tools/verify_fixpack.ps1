param(
  [string]$Root = "C:\PROJECTS\Kashka",
  [string]$SprintDir = "C:\PROJECTS\Kashka\Kashka_2_20_Sprint_49"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"
function Out([string]$s){ [Console]::WriteLine($s) }

$python = Join-Path $Root ".venv\Scripts\python.exe"
Out "[VERIFY] FixPack Sprint2.20.49_fix12"
Out ("[VERIFY] sprintDir: " + $SprintDir)

$env:KASHKA_SPRINT_DIR = $SprintDir
$env:KASHKA_FIXPACK_LOGS_DIR = (Join-Path $Root "_logs")

& $python (Join-Path $PSScriptRoot "verify_fix12.py") --root $Root --sprint-dir $SprintDir
$ec = $LASTEXITCODE
if ($ec -ne 0) { Out "[VERIFY] RESULT: False"; exit $ec }
Out "[VERIFY] RESULT: True"
exit 0

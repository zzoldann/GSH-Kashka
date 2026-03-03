param(
  [string]$Root = "C:\PROJECTS\Kashka",
  [string]$SprintDir = "C:\PROJECTS\Kashka\Kashka_2_20_Sprint_49"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"
function Out([string]$s){ [Console]::WriteLine($s) }

$python = Join-Path $Root ".venv\Scripts\python.exe"
if (!(Test-Path $python)) { throw "python not found: $python" }
if (!(Test-Path $SprintDir)) { throw "sprint not found: $SprintDir" }

$env:PYTHONPATH = $SprintDir
$env:KASHKA_SPRINT_DIR = $SprintDir
$env:KASHKA_FIXPACK_LOGS_DIR = (Join-Path $Root "_logs")

Out ("[RUN] PYTHONPATH=" + $env:PYTHONPATH)
Out ("[RUN] KASHKA_SPRINT_DIR=" + $env:KASHKA_SPRINT_DIR)

$code = @"
import sys, importlib.util, os
import kashka
print('[IMPORT] ' + kashka.__file__)
spec = importlib.util.find_spec('kashka')
print('[SPEC] origin=' + str(getattr(spec,'origin',None)))
print('[PATH0] ' + str(sys.path[0]))
print('[PATH] first10=' + str(sys.path[:10]))
"@
& $python -c $code

& $python -m kashka.app
exit $LASTEXITCODE

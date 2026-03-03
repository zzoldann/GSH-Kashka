param(
  [string]$Root = "C:\PROJECTS\Kashka",
  [string]$Sprint = "48"
)
# ASCII-only. PS5.1 safe.
Set-StrictMode -Version Latest
$ErrorActionPreference="Stop"
function I([string]$s){ [Console]::WriteLine($s) }
function E([string]$s){ [Console]::Error.WriteLine($s) }

$Root = (Resolve-Path $Root).Path
$target = Join-Path $Root ("Kashka_2_20_Sprint_" + $Sprint)
if(-not (Test-Path $target)){ E ("[FAIL] Sprint folder not found: " + $target); exit 1 }
if(-not (Test-Path (Join-Path $target "kashka"))){ E ("[FAIL] No kashka\\ in sprint folder: " + $target); exit 2 }

$venvPy = Join-Path $Root ".venv\Scripts\python.exe"
if(-not (Test-Path $venvPy)){ E ("[FAIL] venv python not found: " + $venvPy); exit 3 }

$env:PYTHONDONTWRITEBYTECODE="1"
$env:PYTHONPATH=$target

I ("[INFO] CWD -> " + $target)
Set-Location $target

I ("[INFO] Run: python -m kashka.app")
& $venvPy -m kashka.app
exit $LASTEXITCODE

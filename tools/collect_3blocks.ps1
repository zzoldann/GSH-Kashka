param(
  [string]$Root = "C:\PROJECTS\Kashka"
)

$ErrorActionPreference = "Stop"

$Py = Join-Path $Root ".venv\Scripts\python.exe"
$SP = Join-Path $Root ".venv\Lib\site-packages"
$Logs = Join-Path $Root "_logs"
New-Item -ItemType Directory -Force -Path $Logs | Out-Null

$ts = Get-Date -Format "yyyyMMdd_HHmmss"

# 1) BLOCK1
$step1 = Join-Path $Logs "BLOCK1_step1_${ts}.txt"
& $Py -c "import os,sys,glob; print('CWD=',os.getcwd()); print('S48=',[p for p in sys.path if 'Sprint_48' in p]); print('sitecustomize=',getattr(sys.modules.get('sitecustomize'),'__file__',None)); sp=r'$($SP -replace '\\','\\')'; print('PTH=',glob.glob(sp+'\\\\*.pth')); print('EGG=',glob.glob(sp+'\\\\*.egg-link'))" |
  Out-File -Encoding UTF8 $step1

# 2) BLOCK2
$pthdump = Join-Path $Logs "BLOCK2_pth_dump_${ts}.txt"
"=== PTH DUMP @ $SP ===" | Out-File -Encoding UTF8 $pthdump
Get-ChildItem -Force $SP -Filter *.pth | Sort-Object Name | ForEach-Object {
  "`r`n=== $($_.FullName) ===" | Out-File -Append -Encoding UTF8 $pthdump
  Get-Content -Raw $_.FullName | Out-File -Append -Encoding UTF8 $pthdump
}

# 3) BLOCK3
$boot = Join-Path $Logs "BLOCK3_bootstrap_head_${ts}.txt"
$bootpy = Join-Path $SP "kashka_fixpack_bootstrap.py"
"=== HEAD(120) $bootpy ===" | Out-File -Encoding UTF8 $boot
Get-Content $bootpy -TotalCount 120 | Out-File -Append -Encoding UTF8 $boot

"`n[OK] Saved:`n$step1`n$pthdump`n$boot" | Write-Host

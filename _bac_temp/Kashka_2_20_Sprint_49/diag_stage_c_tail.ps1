cls
# diag_stage_c_tail.ps1 - print tail of latest Stage C logs from TEMP
# ASCII-only. PowerShell 5.1+.
param(
    [int]$Tail = 240
)

$LogRoot = Join-Path ([System.IO.Path]::GetTempPath()) "Kashka_StageC_logs"

Write-Host ("[INFO] Log root: " + $LogRoot)

if (-not (Test-Path $LogRoot)) {
    Write-Host ("[WARN] Not found: " + $LogRoot)
    exit 1
}

function Tail-File([string]$path, [int]$tail) {
    Write-Host ("=== Tail(" + $tail + "): " + $path + " ===")
    if (-not (Test-Path $path)) {
        Write-Host ("[WARN] Not found: " + $path)
        return
    }
    Get-Content $path -Tail $tail -ErrorAction SilentlyContinue
}

$stage = Get-ChildItem $LogRoot -Filter "stage_c_*.log" -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
$stage3 = Get-ChildItem $LogRoot -Filter "stage_c_3x_*.log" -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
$errs = Get-ChildItem $LogRoot -Filter "*.err.log" -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 3

if ($stage) { Tail-File $stage.FullName $Tail } else { Write-Host "[WARN] No stage_c_*.log found." }
if ($stage3) { Tail-File $stage3.FullName $Tail } else { Write-Host "[WARN] No stage_c_3x_*.log found." }

foreach ($e in $errs) {
    Tail-File $e.FullName 120
}

exit 0

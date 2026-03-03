# 0) Ensure GatePack_STABLE is available (self-heal)
$bootstrap = Join-Path $PSScriptRoot "bootstrap_gatepack_stable.ps1"
if (Test-Path $bootstrap) {
& $bootstrap `
  -ZipPath  (Join-Path $PSScriptRoot "Kashka_StageC_GatePack_STABLE.zip") `
  -DestPath (Join-Path $PSScriptRoot "GatePack_STABLE") | Out-Host
}

# qa_stage_c_3x.ps1 - 3x runner for Stage C exit-gate
# ASCII-only. PowerShell 5.1+.

$ErrorActionPreference = "Stop"

function Write-Log([string]$msg) {
    $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    Write-Host "[$ts] $msg"
}

function Try-Get-StageCLogPathFromOutput([string[]]$lines) {
    foreach ($l in $lines) {
        if ($l -match "^\[INFO\] Stage C log:\s+(?<p>.+)$") {
            return $Matches['p']
        }
    }
    return $null
}

function Tail-ToHostAndFile([string]$title, [string]$path, [int]$tail, [string]$logFile) {
    Write-Log $title
    if (-not (Test-Path $path)) {
        Write-Log "[WARN] Not found: $path"
        return
    }
    $lines = Get-Content $path -Tail $tail -ErrorAction SilentlyContinue
    if ($null -eq $lines) { $lines = @() }
    Write-Log "[INFO] Tail($tail): $path"
    foreach ($l in $lines) {
        Write-Host $l
    }
    Add-Content -Path $logFile -Value ("\n===== " + $title + " =====\n")
    Add-Content -Path $logFile -Value ("[INFO] Tail(" + $tail + "): " + $path)
    Add-Content -Path $logFile -Value ($lines -join "\n")
}

$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
$StageCScript = Join-Path $Here "qa_stage_c.ps1"

$SharedRoot = "C:\PROJECTS\Kashka"
$LogRoot = Join-Path $SharedRoot "_logs"
New-Item -ItemType Directory -Force -Path $LogRoot | Out-Null

$Ts = Get-Date -Format "yyyyMMdd_HHmmss"
$LogFile = Join-Path $LogRoot ("stage_c_3x_{0}.log" -f $Ts)

Write-Log "=== Stage C exit-gate: 3x runs (start) ==="
Write-Log "Working dir: $Here"
Write-Log "Stage C script: $StageCScript"
Write-Log "Log file: $LogFile"

if (-not (Test-Path $StageCScript)) {
    Write-Log "[FAIL] Stage C script not found: $StageCScript"
    exit 2
}

$allOk = $true
for ($i=1; $i -le 3; $i++) {
    Write-Log ("Step {0}/3" -f $i)
    Write-Log "=== Stage C run $i/3 ==="

    $psArgs = @(
        "-NoProfile",
        "-ExecutionPolicy", "Bypass",
        "-File", $StageCScript
    )

    # Run Stage C in a fresh powershell.exe process so that 'exit' inside gate
    # does not kill this runner, and so that $LASTEXITCODE is deterministic.
    $stageLines = @()
    try {
        & powershell.exe @psArgs 2>&1 | Tee-Object -Variable stageLines | Tee-Object -FilePath $LogFile -Append | Out-Default
    } finally {
        $code = $LASTEXITCODE
        if ($null -eq $code) { $code = 999 }
    }

    if ($code -ne 0) {
        $allOk = $false
        Write-Log "[FAIL] Stage C run $i/3 failed with exit code $code"

        # Diagnostics: try to show the real Stage C transcript and related stderr logs.
        $stageLog = Try-Get-StageCLogPathFromOutput $stageLines
        if (-not $stageLog) {
            $cand = Get-ChildItem $LogRoot -Filter "stage_c_*.log" -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
            if ($cand) { $stageLog = $cand.FullName }
        }
        if ($stageLog) {
            Tail-ToHostAndFile "=== FAIL DIAG: Stage C transcript tail ===" $stageLog 240 $LogFile
        } else {
            Write-Log "[WARN] Could not locate Stage C transcript log in $LogRoot"
        }

        $stderrCand = Get-ChildItem $LogRoot -Filter "*.err.log" -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 3
        foreach ($f in $stderrCand) {
            Tail-ToHostAndFile ("=== FAIL DIAG: stderr tail: " + $f.Name + " ===") $f.FullName 120 $LogFile
        }

        break
    }
}

if ($allOk) {
    Write-Log "=== Stage C exit-gate: 3x runs PASS (3/3) ==="
    exit 0
} else {
    Write-Log "[FAIL] Stage C failed. See log: $LogFile"
    exit 2
}

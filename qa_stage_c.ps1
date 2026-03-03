# SuperHronuS Kashka - Stage C gate (Headless + DOCX export/check)
# Sprint2.8.32
$ErrorActionPreference = "Stop"

$ROOT = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$VENV_DIR = (Join-Path $ROOT ".venv")
$VENV_PY = (Join-Path $VENV_DIR "Scripts\python.exe")

try { chcp 65001 | Out-Null } catch {}
try {
    [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new()
    $OutputEncoding = [System.Text.UTF8Encoding]::new()
} catch {}

$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONUNBUFFERED = "1"
$env:PYTHONDONTWRITEBYTECODE = "1"

# Force headless mode for all Stage C runs (prevents UI-only sitecustomize patches).
$env:KASHKA_HEADLESS = "1"
Remove-Item Env:KASHKA_GUI -ErrorAction SilentlyContinue

# One log per run (kept OUTSIDE repo tree to not break clean-tree checks)
$logDir = Join-Path ([System.IO.Path]::GetTempPath()) "Kashka_StageC_logs"
try { New-Item -ItemType Directory -Force -Path $logDir | Out-Null } catch {}
$logPath = Join-Path $logDir ("stage_c_{0}.log" -f (Get-Date -Format "yyyyMMdd_HHmmss"))
try {
    Start-Transcript -Path $logPath -Force | Out-Null
    Write-Host "[INFO] Stage C log: $logPath"
} catch {
    Write-Host "[WARN] Start-Transcript failed; continuing without transcript. Log path would be: $logPath" -ForegroundColor Yellow
}

function Fail($msg) {
    Write-Host "[FAIL] $msg" -ForegroundColor Red
    exit 1
}

function Info($msg) {
    Write-Host "[INFO] $msg"
}

function Ok($msg) {
    Write-Host "[OK] $msg" -ForegroundColor Green
}

# Select Python: shared venv ONLY (per project rule)
$py = $null
if (Test-Path $VENV_PY) {
    $py = (Resolve-Path $VENV_PY).Path
} else {
    Fail "Shared venv not found. Ensure shared venv exists (creates $VENV_DIR)."
}
Info "Python selected: $py"
$env:KASHKA_PYTHON = $py

function Invoke-Python([string[]]$PyArgs, [int]$TimeoutSec = 180, [string]$StepName = "python") {
    $py = $env:KASHKA_PYTHON
    if ([string]::IsNullOrWhiteSpace($py)) { $py = "python" }

    # Sanitize args (avoid empty elements)
    $argList = New-Object System.Collections.Generic.List[string]
    foreach ($a in @($PyArgs)) {
        if ($null -eq $a) { continue }
        $s = [string]$a
        if ([string]::IsNullOrWhiteSpace($s)) { continue }
        $argList.Add($s)
    }

    if ($argList.Count -eq 0) {
        Write-Host ("[FAIL] {0}: empty args" -f $StepName) -ForegroundColor Red
        return 2
    }

    $outLog = Join-Path $logDir ("{0}.out.log" -f $StepName)
    $errLog = Join-Path $logDir ("{0}.err.log" -f $StepName)
    try { Remove-Item -Force $outLog,$errLog -ErrorAction SilentlyContinue } catch {}

    function Quote-Arg([string]$x) {
        if ($null -eq $x) { return '""' }
        $s = [string]$x
        # conservative quoting: wrap if spaces or quotes
        $s2 = $s.Replace('"', '\"')
        if ($s2 -match '[\s"]') { return '"' + $s2 + '"' }
        return $s2
    }

    $argsStr = ($argList | ForEach-Object { Quote-Arg $_ }) -join ' '

    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $py
    $psi.WorkingDirectory = $PSScriptRoot
    $psi.UseShellExecute = $false
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.CreateNoWindow = $true
    $psi.Arguments = $argsStr

    $p = New-Object System.Diagnostics.Process
    $p.StartInfo = $psi

    try {
        $null = $p.Start()
    } catch {
        Write-Host ("[FAIL] {0}: cannot start process: {1}" -f $StepName, $_.Exception.Message) -ForegroundColor Red
        Write-Host ("[HINT] Python: {0}" -f $py)
        Write-Host ("[HINT] ScriptRoot: {0}" -f $PSScriptRoot)
        return 127
    }

    # Deterministic capture: ReadToEndAsync (avoid lost lines on fast exits)
    $stdoutTask = $p.StandardOutput.ReadToEndAsync()
    $stderrTask = $p.StandardError.ReadToEndAsync()

    $ms = [int]($TimeoutSec * 1000)
    if (-not $p.WaitForExit($ms)) {
        try { $p.Kill() } catch {}
        Write-Host ("[FAIL] {0}: timeout after {1}s" -f $StepName, $TimeoutSec) -ForegroundColor Red
        return 124
    }

    try { $p.WaitForExit() } catch {}
    $code = [int]$p.ExitCode

    $stdout = ''
    $stderr = ''
    try { $stdout = $stdoutTask.GetAwaiter().GetResult() } catch {}
    try { $stderr = $stderrTask.GetAwaiter().GetResult() } catch {}

    $utf8 = New-Object System.Text.UTF8Encoding($false)
    try { [System.IO.File]::WriteAllText($outLog, $stdout, $utf8) } catch {}
    try { [System.IO.File]::WriteAllText($errLog, $stderr, $utf8) } catch {}

    if ($code -ne 0) {
        Write-Host ("[FAIL] {0}: exit={1}" -f $StepName, $code) -ForegroundColor Red
        Write-Host ("[INFO] {0}: stdout log: {1}" -f $StepName, $outLog)
        Write-Host ("[INFO] {0}: stderr log: {1}" -f $StepName, $errLog)

        if ($stdout) {
            $lines = $stdout -split "`r?`n"
            $tail = ($lines | Select-Object -Last 120) -join "`n"
            if ($tail.Trim()) { Write-Host $tail }
        }
        if ($stderr) {
            $lines = $stderr -split "`r?`n"
            $tail = ($lines | Select-Object -Last 120) -join "`n"
            if ($tail.Trim()) { Write-Host ("--- STDERR ---`n{0}" -f $tail) }
        }
    } else {
        Write-Host ("[OK] {0}: OK" -f $StepName) -ForegroundColor Green
    }

    return $code
}


$entry = ".\radio_link_calc.py"
if (!(Test-Path $entry)) { Fail "Entrypoint missing: $entry" }

# Preflight (source-level): ensure GUI LOS updater exists (avoid regression like missing _update_los)
$mw = Join-Path $PSScriptRoot "kashka\ui\main_window.py"
if (!(Test-Path $mw)) { Fail "MainWindow source missing: $mw" }
$hit = Select-String -Path $mw -Pattern "def _update_los" -SimpleMatch -Quiet
if (-not $hit) { Fail "Preflight: missing def _update_los in $mw" }
Ok "Preflight: MainWindow._update_los present."

# Repo preflight (no Qt import)
Write-Host "=== Stage C: Repo preflight ==="
# Repo precheck (PowerShell): if you run the gate from a wrong folder, Python exits with code 2 and details may be hidden.
$required = @(
    'radio_link_calc.py',
    'requirements.txt',
    'requirements_core.txt',
    'requirements_gui.txt',
    'icon.png',
    'SuperHronuS_Kashka.desktop',
    'kashka\constants.py',
    'kashka\app.py',
    'kashka\core\calc_link.py',
    'tools\preflight_repo.py',
    'tools\check_ascii_ps.py',
    'tools\syntax_check.py',
    'tools\docx_check.py',
    'qa_stage_c.ps1',
    'qa_stage_c_3x.ps1'
)
$missing = New-Object System.Collections.Generic.List[string]
foreach ($r in $required) {
    if (!(Test-Path (Join-Path $PSScriptRoot $r))) { $missing.Add($r) | Out-Null }
}
# sample profiles are mandatory for regression/batch
$profilesDir = Join-Path $PSScriptRoot 'sample_profiles_P1812'
if (!(Test-Path $profilesDir)) {
    $missing.Add('sample_profiles_P1812/') | Out-Null
} else {
    $anyJson = Get-ChildItem -Path $profilesDir -Filter '*.json' -File -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($null -eq $anyJson) { $missing.Add('sample_profiles_P1812/*.json') | Out-Null }
}
if ($missing.Count -gt 0) {
    Write-Host '[FAIL] Repo precheck: missing required files:' -ForegroundColor Red
    $missing | Sort-Object | ForEach-Object { Write-Host ("  - {0}" -f $_) }
    Write-Host ("[HINT] ScriptRoot: {0}" -f $PSScriptRoot)
    exit 2
}

$code = Invoke-Python -PyArgs @(".\tools\preflight_repo.py") -TimeoutSec 120 -StepName "preflight_repo"
if ($code -ne 0) { Fail "Repo preflight failed (exit=$code)." }
Ok "Repo preflight: OK"

# PS/Batch scripts must remain ASCII-only (field stability)
Write-Host "=== Stage C: ASCII-only scripts ==="
$code = Invoke-Python -PyArgs @(".\\tools\\check_ascii_ps.py") -TimeoutSec 120 -StepName "ascii_only"
if ($code -ne 0) { Fail "ASCII-only check failed (exit=$code)." }
Ok "ASCII-only scripts: OK"

# Syntax-only check (no bytecode)
Write-Host "=== Stage C: Syntax check ==="
$__prevWarn = $env:PYTHONWARNINGS
$env:PYTHONWARNINGS = "ignore::SyntaxWarning"
$code = Invoke-Python -PyArgs @(".\\tools\\syntax_check.py") -TimeoutSec 180 -StepName "syntax_check"
$env:PYTHONWARNINGS = $__prevWarn
if ($code -ne 0) { Fail "Syntax check failed (exit=$code)." }
Ok "Syntax check: OK"

# 1) Regression
Write-Host "=== Stage C: Regression ==="
$code = Invoke-Python -PyArgs @($entry,"--regression","--profiles",".\\sample_profiles_P1812") -TimeoutSec 300 -StepName "regression"
if ($code -ne 0) { Fail "Regression failed (exit=$code)." }
Ok "Regression passed."

# 2) export-dir: must produce CSV/JSON + DOCX (strict)
Write-Host ""
Write-Host "=== Stage C: export-dir + DOCX check ==="
$tmpOut = Join-Path ([System.IO.Path]::GetTempPath()) ("Kashka_qa_export_{0}" -f (Get-Date -Format "yyyyMMdd_HHmmss"))
try {
    if (Test-Path $tmpOut) { Remove-Item -Recurse -Force $tmpOut -ErrorAction SilentlyContinue }
    $code = Invoke-Python -PyArgs @($entry,"--calc-profile",".\\sample_profiles_P1812\\Z_Losses_Detailed_AdaptiveFresnel_M15.json","--export-dir",$tmpOut) -TimeoutSec 360 -StepName "export_dir"
    if ($code -ne 0) { Fail "export-dir failed (exit=$code)." }

    if (!(Test-Path (Join-Path $tmpOut "results.csv"))) { Fail "export-dir: results.csv missing" }
    if (!(Test-Path (Join-Path $tmpOut "results.json"))) { Fail "export-dir: results.json missing" }

    $docx = Join-Path $tmpOut "report.docx"
    if (!(Test-Path $docx)) { Fail "export-dir: report.docx missing (DOCX is required)" }

    $code = Invoke-Python -PyArgs @(".\\tools\\docx_check.py",$docx) -TimeoutSec 120 -StepName "docx_check"
    if ($code -ne 0) { Fail "docx_check failed (exit=$code)." }
    Ok "DOCX export + docx_check: OK"
} finally {
    if (Test-Path $tmpOut) { Remove-Item -Recurse -Force $tmpOut -ErrorAction SilentlyContinue }
}

# 3) batch-dir (smoke)
Write-Host ""
Write-Host "=== Stage C: batch-dir (strict) ==="
$tmpBatch = Join-Path ([System.IO.Path]::GetTempPath()) ("Kashka_qa_batch_{0}" -f (Get-Date -Format "yyyyMMdd_HHmmss"))
$profilesDir = ".\\sample_profiles_P1812"
try {
    if (Test-Path $tmpBatch) { Remove-Item -Recurse -Force $tmpBatch -ErrorAction SilentlyContinue }
    $code = Invoke-Python -PyArgs @($entry,"--batch-dir",$profilesDir,"--export-dir",$tmpBatch) -TimeoutSec 900 -StepName "batch_dir"
    if ($code -ne 0) { Fail "batch-dir failed (exit=$code)." }
    if (!(Test-Path $tmpBatch)) { Fail "batch-dir: export dir not created" }

    $any = Get-ChildItem -Recurse -File $tmpBatch -ErrorAction SilentlyContinue | Select-Object -First 1
    if (!$any) { Fail "batch-dir: export tree is empty" }

    $profiles = Get-ChildItem -Path $profilesDir -Filter "*.json" -File -ErrorAction SilentlyContinue
    if (!$profiles -or $profiles.Count -eq 0) { Fail "batch-dir: no .json profiles in $profilesDir" }

    $errs = New-Object System.Collections.Generic.List[string]
    foreach ($pf in $profiles) {
        $stem = [System.IO.Path]::GetFileNameWithoutExtension($pf.Name)
        $out = Join-Path $tmpBatch $stem
        $csv = Join-Path $out "results.csv"
        $json = Join-Path $out "results.json"
        $docx = Join-Path $out "report.docx"
        if (!(Test-Path $out)) { $errs.Add("${stem}: missing out dir") ; continue }
        if (!(Test-Path $csv)) { $errs.Add("${stem}: results.csv missing") ; continue }
        if (!(Test-Path $json)) { $errs.Add("${stem}: results.json missing") ; continue }
        if (!(Test-Path $docx)) { $errs.Add("${stem}: report.docx missing") ; continue }

        $code = Invoke-Python -PyArgs @(".\\tools\\docx_check.py",$docx) -TimeoutSec 120 -StepName "docx_check"
        if ($code -ne 0) { $errs.Add("${stem}: docx_check FAIL (exit=$code)") ; continue }
    }

    if ($errs.Count -gt 0) {
        $preview = ($errs | Select-Object -First 8) -join "; "
        Fail "batch-dir strict check failed: $preview"
    }

    Ok "batch-dir strict: OK ($($profiles.Count) profiles)"
} finally {
    if (Test-Path $tmpBatch) { Remove-Item -Recurse -Force $tmpBatch -ErrorAction SilentlyContinue }
}

# Cleanup: remove bytecode caches created during this run (keep repo tree clean)
Get-ChildItem -Path $PSScriptRoot -Recurse -Force -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -eq '__pycache__' } | ForEach-Object {
    try { Remove-Item -Recurse -Force $_.FullName -ErrorAction SilentlyContinue } catch {}
}
Get-ChildItem -Path $PSScriptRoot -Recurse -Force -File -ErrorAction SilentlyContinue | Where-Object { $_.Extension -in @('.pyc','.pyo') } | ForEach-Object {
    try { Remove-Item -Force $_.FullName -ErrorAction SilentlyContinue } catch {}
}

Ok "Stage C gate passed."

try { Stop-Transcript | Out-Null } catch {}
exit 0

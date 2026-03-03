# SuperHronuS Kashka - Stage C gate (Headless + DOCX export/check)
# Sprint2.18.26
$ErrorActionPreference = "Stop"

# Repo root resolver (supports running from GatePack_STABLE)
$SCRIPT_DIR = (Resolve-Path $PSScriptRoot).Path


function Find-SprintRoot([string]$baseDir) {
    try {
        $cands = Get-ChildItem -Path $baseDir -Directory -Filter "Kashka_*Sprint_*" -ErrorAction SilentlyContinue |
            Sort-Object LastWriteTime -Descending
        foreach ($d in $cands) {
            $ep = Join-Path $d.FullName "radio_link_calc.py"
            if (Test-Path $ep) { return $d.FullName }
        }
    } catch { }
    return $null
}

function Find-RepoRoot([string]$startDir) {
    $d = $startDir
    for ($i=0; $i -lt 12; $i++) {
        if (Test-Path (Join-Path $d "radio_link_calc.py")) { return $d }
        $p = Split-Path -Parent $d
        if ([string]::IsNullOrWhiteSpace($p) -or ($p -eq $d)) { break }
        $d = $p
    }
    return $null
}

$REPO_ROOT = $null
if ($env:KASHKA_REPO -and (Test-Path (Join-Path $env:KASHKA_REPO "radio_link_calc.py"))) {
    $REPO_ROOT = (Resolve-Path $env:KASHKA_REPO).Path
}
if (-not $REPO_ROOT) { $REPO_ROOT = Find-RepoRoot $SCRIPT_DIR }
if (-not $REPO_ROOT) { $REPO_ROOT = Find-RepoRoot ((Get-Location).Path) }
if (-not $REPO_ROOT) { $REPO_ROOT = Find-SprintRoot $SCRIPT_DIR }
if (-not $REPO_ROOT) { $REPO_ROOT = Find-SprintRoot ((Get-Location).Path) }

function Fail($msg) {
    Write-Host "[FAIL] $msg" -ForegroundColor Red
    exit 1
}

if (-not $REPO_ROOT) {
    Fail "Repo root not found (radio_link_calc.py). Unpack GatePack_STABLE inside sprint folder or set env KASHKA_REPO to sprint path."
}
Set-Location $REPO_ROOT

# Shared root resolver (RegOps):
# Priority: env:KASHKA_SHARED_ROOT -> env:KASHKA_ROOT -> parent of repo root -> fallback C:\PROJECTS\Kashka
$SHARED_ROOT = $env:KASHKA_SHARED_ROOT
if ([string]::IsNullOrWhiteSpace($SHARED_ROOT)) { $SHARED_ROOT = $env:KASHKA_ROOT }
if ([string]::IsNullOrWhiteSpace($SHARED_ROOT)) {
    try {
        $repoParent = Split-Path -Parent $REPO_ROOT
        if ($repoParent -and (Test-Path $repoParent)) { $SHARED_ROOT = $repoParent }
    } catch { }
}
if ([string]::IsNullOrWhiteSpace($SHARED_ROOT)) { $SHARED_ROOT = "C:\PROJECTS\Kashka" }

# Safety: do NOT allow shared root inside repo tree (would break clean-tree preflight).
try {
    $repoAbs = (Resolve-Path $REPO_ROOT).Path
    $shrAbs  = (Resolve-Path $SHARED_ROOT).Path
    if ($shrAbs -eq $repoAbs) {
        $SHARED_ROOT = (Split-Path -Parent $repoAbs)
    } elseif ($shrAbs.StartsWith($repoAbs, [System.StringComparison]::OrdinalIgnoreCase)) {
        $SHARED_ROOT = (Split-Path -Parent $repoAbs)
    }
} catch { }
$VENV_DIR = (Join-Path $SHARED_ROOT ".venv")
$VENV_PY = (Join-Path $VENV_DIR "Scripts\python.exe")

Write-Host "[INFO] Repo root: $REPO_ROOT"
Write-Host "[INFO] Shared root: $SHARED_ROOT"


# Final hardening: shared root MUST be outside repo root even if Resolve-Path fails.
# Reason: if SHARED_ROOT points to repo (or inside it), Stage C creates _logs in sprint tree and clean-tree preflight fails.
try {
    $repoAbs = (Resolve-Path $REPO_ROOT).Path
    $shrAbs = $null
    try { $shrAbs = (Resolve-Path $SHARED_ROOT).Path } catch { }
    if (-not $shrAbs) {
        try { $shrAbs = [System.IO.Path]::GetFullPath($SHARED_ROOT) } catch { $shrAbs = $null }
    }
    if ($shrAbs -and ($shrAbs -eq $repoAbs -or $shrAbs.StartsWith($repoAbs, [System.StringComparison]::OrdinalIgnoreCase))) {
        $SHARED_ROOT = (Split-Path -Parent $repoAbs)
    }
} catch {
    try { $SHARED_ROOT = (Split-Path -Parent $REPO_ROOT) } catch { }
}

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
$logDir = Join-Path $SHARED_ROOT "_logs"
try { New-Item -ItemType Directory -Force -Path $logDir | Out-Null } catch {}
$logPath = Join-Path $logDir ("stage_c_{0}.log" -f (Get-Date -Format "yyyyMMdd_HHmmss"))
try {
    Start-Transcript -Path $logPath -Force | Out-Null
    Write-Host "[INFO] Stage C log: $logPath"
} catch {
    Write-Host "[WARN] Start-Transcript failed; continuing without transcript. Log path would be: $logPath" -ForegroundColor Yellow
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
    Fail "Shared venv not found. Run .\setup_venv.ps1 first (creates $VENV_DIR)."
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
    # IMPORTANT: run Python tools from repo root so ./tools points to the sprint tree,
    # not to GatePack_STABLE (otherwise preflight_repo sees missing files).
    $psi.WorkingDirectory = $REPO_ROOT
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
        Write-Host ("[HINT] RepoRoot: {0}" -f $REPO_ROOT)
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
$mw = Join-Path $REPO_ROOT "kashka\ui\main_window.py"
if (!(Test-Path $mw)) { Fail "MainWindow source missing: $mw" }
$hit = Select-String -Path $mw -Pattern "def _update_los" -SimpleMatch -Quiet
if (-not $hit) { Fail "Preflight: missing def _update_los in $mw" }
Ok "Preflight: MainWindow._update_los present."
# Preflight (source-level): enforce export contract (DTO-only). Avoid regression to "two sources of truth".
$hit2 = Select-String -Path $mw -Pattern "rows = self._rows" -SimpleMatch -Quiet
if ($hit2) { Fail "Preflight: export fallback found (rows = self._rows). Exports must use DTO rows only." }
Ok "Preflight: exports are DTO-only (no rows = self._rows fallback)."


# Repo preflight (no Qt import)

Write-Host "=== Stage C: Clean-tree scrub (caches/junk) ==="
try {
  $junkDirs = @("__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", "logs", "build", "dist", ".eggs")

  Get-ChildItem -Path $REPO_ROOT -Directory -Recurse -Force -ErrorAction SilentlyContinue |
    Where-Object { ($junkDirs -contains $_.Name) -or ($_.Name -like "*.egg-info") } |
    ForEach-Object { Remove-Item $_.FullName -Recurse -Force -ErrorAction SilentlyContinue }

  Get-ChildItem -Path $REPO_ROOT -File -Recurse -Force -ErrorAction SilentlyContinue |
    Where-Object {
      $_.Name -like "*.pyc" -or $_.Name -like "*.pyo" -or
      $_.Name -like "*.tmp" -or $_.Name -like "*.bak" -or $_.Name -like "*.log" -or
      $_.Name -eq "Thumbs.db" -or $_.Name -eq ".DS_Store"
    } |
    ForEach-Object { Remove-Item $_.FullName -Force -ErrorAction SilentlyContinue }

  Ok "clean_tree_scrub: OK"
} catch {
  Write-Host "[WARN] clean_tree_scrub failed; continuing." -ForegroundColor Yellow
}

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
    'tools\mat_influence_check.py',
    'tools\docx_check.py',
    'qa_stage_c.ps1',
    'qa_stage_c_3x.ps1'
)
$missing = New-Object System.Collections.Generic.List[string]
foreach ($r in $required) {
    if (!(Test-Path (Join-Path $REPO_ROOT $r))) { $missing.Add($r) | Out-Null }
}
# sample profiles are mandatory for regression/batch
$profilesDir = Join-Path $REPO_ROOT 'sample_profiles_P1812'
if (!(Test-Path $profilesDir)) {
    $missing.Add('sample_profiles_P1812/') | Out-Null
} else {
    $anyJson = Get-ChildItem -Path $profilesDir -Filter '*.json' -File -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($null -eq $anyJson) { $missing.Add('sample_profiles_P1812/*.json') | Out-Null }
}
if ($missing.Count -gt 0) {
    Write-Host '[FAIL] Repo precheck: missing required files:' -ForegroundColor Red
    $missing | Sort-Object | ForEach-Object { Write-Host ("  - {0}" -f $_) }
    Write-Host ("[HINT] RepoRoot: {0}" -f $REPO_ROOT)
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

# PowerShell parser check: catch syntax regressions early (packaging scripts broke before).
Write-Host "=== Stage C: PowerShell parse check ==="
$psFiles = @(
  ".\pack_src_zip_sha.ps1",
  ".\build_release_packages.ps1",
  ".\make_log_SuperHronuS_Kashka_v2_13_Sprint_XX_src.ps1"
)
foreach ($f in $psFiles) {
  if (Test-Path $f) {
    $tokens = $null
    $errs = $null
    [System.Management.Automation.Language.Parser]::ParseFile((Resolve-Path $f), [ref]$tokens, [ref]$errs) | Out-Null
    if ($errs -and $errs.Count -gt 0) {
      $e0 = $errs[0].ToString()
      Fail ("PowerShell parse FAIL: " + $f + " :: " + $e0)
    } else {
      Ok ("PowerShell parse: OK (" + $f + ")")
    }
  }
}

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


# 1b) Math influence matrix check (fail-fast on "dead" fields)
Write-Host "=== Stage C: MAT influence check ==="
$code = Invoke-Python -PyArgs @(".\tools\mat_influence_check.py") -TimeoutSec 120 -StepName "mat_influence"
if ($code -ne 0) { Fail "MAT influence check failed (exit=$code)." }
Ok "MAT influence check: OK"

# 1c) Golden math check (formula/units guard)
Write-Host "=== Stage C: Golden math check ==="
$code = Invoke-Python -PyArgs @(".\tools\golden_math_check.py") -TimeoutSec 120 -StepName "golden_math"
if ($code -ne 0) { Fail "Golden math check failed (exit=$code)." }
Ok "Golden math check: OK"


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


# 2b) export-zip (ONE-SHOT) + bundle_check (contract)
Write-Host ""
Write-Host "=== Stage C: export-zip + bundle_check ==="
$tmpZip = Join-Path ([System.IO.Path]::GetTempPath()) ("Kashka_qa_bundle_{0}.zip" -f (Get-Date -Format "yyyyMMdd_HHmmss"))
try {
    if (Test-Path $tmpZip) { Remove-Item -Force $tmpZip -ErrorAction SilentlyContinue }
    $code = Invoke-Python -PyArgs @($entry,"--calc-profile",".\sample_profiles_P1812\Z_Losses_Detailed_AdaptiveFresnel_M15.json","--export-zip",$tmpZip) -TimeoutSec 360 -StepName "export_zip"
    if ($code -ne 0) { Fail "export-zip failed (exit=$code)." }

    if (!(Test-Path $tmpZip)) { Fail "export-zip: zip missing" }

    $code = Invoke-Python -PyArgs @(".\tools\bundle_check.py",$tmpZip) -TimeoutSec 180 -StepName "bundle_check"
    if ($code -ne 0) { Fail "bundle_check failed (exit=$code)." }

    Ok "Bundle ZIP export + bundle_check: OK"
} finally {
    if (Test-Path $tmpZip) { Remove-Item -Force $tmpZip -ErrorAction SilentlyContinue }
}


# 2c) compare-docx (headless) + compare_docx_check (contract)
Write-Host ""
Write-Host "=== Stage C: compare-docx + compare_docx_check ==="
$tmpCmp = Join-Path ([System.IO.Path]::GetTempPath()) ("Kashka_qa_compare_{0}.docx" -f (Get-Date -Format "yyyyMMdd_HHmmss"))
try {
    if (Test-Path $tmpCmp) { Remove-Item -Force $tmpCmp -ErrorAction SilentlyContinue }

    # Use stable preset IDs: A triggers WARN (draft passport), B should be OK.
    $code = Invoke-Python -PyArgs @(".\tools\export_compare_headless.py","ten4_a2g_915_baseline","taisync_a2g_lc10w_1437_36km_m15",$tmpCmp) -TimeoutSec 360 -StepName "compare_export"
    if ($code -ne 0) { Fail "compare export failed (exit=$code)." }

    if (!(Test-Path $tmpCmp)) { Fail "compare export: compare.docx missing" }

    $code = Invoke-Python -PyArgs @(".\tools\compare_docx_check.py",$tmpCmp) -TimeoutSec 180 -StepName "compare_docx_check"
    if ($code -ne 0) { Fail "compare_docx_check failed (exit=$code)." }

    Ok "Compare DOCX export + compare_docx_check: OK"
} finally {
    if (Test-Path $tmpCmp) { Remove-Item -Force $tmpCmp -ErrorAction SilentlyContinue }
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

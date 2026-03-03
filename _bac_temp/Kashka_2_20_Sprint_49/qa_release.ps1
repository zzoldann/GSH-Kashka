cls
# SuperHronuS Kashka - QA release gate
# Sprint2.9.1
$ErrorActionPreference = "Stop"

$ROOT = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$VENV_DIR = (Join-Path $ROOT ".venv")
$VENV_PY = (Join-Path $VENV_DIR "Scripts\python.exe")

# Console codepage UTF-8 (best effort)
try { chcp 65001 | Out-Null } catch {}

# Console UTF-8
try {
    [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new()
    $OutputEncoding = [System.Text.UTF8Encoding]::new()
} catch {}

# Python hygiene
$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONDONTWRITEBYTECODE = "1"

# QA is always headless: keep GUI-only sitecustomize patches disabled.
$env:KASHKA_HEADLESS = "1"
Remove-Item Env:KASHKA_GUI -ErrorAction SilentlyContinue

function Fail($msg) {
    Write-Host "[FAIL] $msg" -ForegroundColor Red
    exit 1
}

function Select-Python {
    if (Test-Path $VENV_PY) { return (Resolve-Path $VENV_PY).Path }
    return $null
}

function Invoke-Python([string]$PyPath, [string[]]$Args) {
    # Robust runner: avoids PowerShell treating stderr output (e.g., SyntaxWarning) as a terminating error.
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $PyPath
    $psi.WorkingDirectory = $PSScriptRoot
    $psi.UseShellExecute = $false
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.CreateNoWindow = $true

    $quoted = @()
    foreach ($a in $Args) {
        if ($null -eq $a) { continue }
        $s = [string]$a
        $s = $s.Replace('"', '\\"')
        $quoted += ('"' + $s + '"')
    }
    $psi.Arguments = ($quoted -join ' ')

    $p = New-Object System.Diagnostics.Process
    $p.StartInfo = $psi

    $out = New-Object System.Text.StringBuilder
    $err = New-Object System.Text.StringBuilder

    $p.add_OutputDataReceived({ param($sender,$e) if ($e.Data) { $null = $out.AppendLine($e.Data) } })
    $p.add_ErrorDataReceived({ param($sender,$e) if ($e.Data) { $null = $err.AppendLine($e.Data) } })

    $null = $p.Start()
    $p.BeginOutputReadLine()
    $p.BeginErrorReadLine()
    $p.WaitForExit()

    if ($out.Length -gt 0) { Write-Host $out.ToString() }
    if ($err.Length -gt 0) { Write-Host $err.ToString() }

    return $p.ExitCode
}

function Verify-SHA256SUMS {
    Write-Host "=== Verify SHA256 ==="
    if (!(Test-Path ".\SHA256SUMS.txt")) { Fail "SHA256SUMS.txt missing" }

    $lines = Get-Content .\SHA256SUMS.txt | Where-Object { $_ -and ($_ -notmatch '^\s*#') }
    foreach ($line in $lines) {
        $expected = $null
        $file = $null

        # Preferred format (GNU coreutils): "<sha256> *./path"
        if ($line -match '^(?<sha>[0-9a-fA-F]{64})\s+\*(?<path>.+)$') {
            $expected = $Matches['sha'].Trim().ToLower()
            $file = $Matches['path'].Trim()
        }
        # Compat format: "<sha256>  ./path" (two spaces, no asterisk)
        elseif ($line -match '^(?<sha>[0-9a-fA-F]{64})\s+(?<path>\./.+)$') {
            $expected = $Matches['sha'].Trim().ToLower()
            $file = $Matches['path'].Trim()
        } else {
            continue
        }

        # SHA256SUMS.txt cannot include a stable hash of itself.
        # If a self-reference exists, skip it to keep verification deterministic.
        if ($file -match '(^|[\\/])SHA256SUMS\.txt$') {
            continue
        }
        if (!(Test-Path $file)) { Fail "Missing file referenced in SHA256SUMS.txt: $file" }
        $actual = (Get-FileHash -Algorithm SHA256 $file).Hash.ToLower()
        if ($actual -ne $expected) { Fail "SHA mismatch: $file`n expected=$expected`n actual  =$actual" }
    }
    # NOTE: keep ASCII here to avoid mojibake on cp866/cp1251 consoles
    Write-Host "[INFO] OK: SHA256SUMS.txt matches."
}

function Clean-Tree {
    Write-Host ""
    Write-Host "=== Clean tree ==="

    $found = @()

    # __pycache__ directories
    $cacheDirs = Get-ChildItem -Path . -Recurse -Force -Directory -Filter "__pycache__" -ErrorAction SilentlyContinue |
        Where-Object { $_.FullName -notmatch "\\\.venv\\" }
    foreach ($d in $cacheDirs) { $found += $d.FullName }

    # .pyc/.pyo files
    $pyc = Get-ChildItem -Path . -Recurse -Force -File -Include "*.pyc","*.pyo" -ErrorAction SilentlyContinue |
        Where-Object { $_.FullName -notmatch "\\\.venv\\" }
    foreach ($f in $pyc) { $found += $f.FullName }

    # OS junk
    $osjunk = Get-ChildItem -Path . -Recurse -Force -File -Include ".DS_Store","Thumbs.db" -ErrorAction SilentlyContinue
    foreach ($f in $osjunk) { $found += $f.FullName }

    if ($found.Count -gt 0) {
        Write-Host "[FAIL] Junk files found:" -ForegroundColor Red
        $found | Sort-Object | ForEach-Object { Write-Host " - $_" }
        exit 2
    }

    Write-Host "[OK] Clean-tree: OK (no junk found)"
}

function Run-QA($py) {
    Write-Host ""
    Write-Host "[INFO] Python selected: $py"

    Write-Host "=== Repo preflight ==="
    $code = Invoke-Python $py @(".\\tools\\preflight_repo.py")
    if ($code -ne 0) { Fail "Repo preflight failed (exit=$code)." }

    Write-Host "=== ASCII-only scripts ==="
    $code = Invoke-Python $py @(".\\tools\\check_ascii_ps.py")
    if ($code -ne 0) { Fail "ASCII-only scripts check failed (exit=$code)." }

    Write-Host "=== PS parse-check (packaging) ==="
    $code = Invoke-Python $py @(".\tools\ps_parse_check.py")
    if ($code -ne 0) { Fail "PS parse-check failed (exit=$code)." }

    Write-Host "=== Syntax check (no bytecode) ==="
    $__prevWarn = $env:PYTHONWARNINGS
    $env:PYTHONWARNINGS = "ignore::SyntaxWarning"
    $code = Invoke-Python $py @(".\\tools\\syntax_check.py")
    $env:PYTHONWARNINGS = $__prevWarn
    if ($code -ne 0) { Fail "Syntax check failed (exit=$code)." }

    Write-Host "=== Preflight ==="
    $code = Invoke-Python $py @(".\\radio_link_calc.py", "--preflight")
    if ($code -ne 0) { Fail "Preflight failed (exit=$code)." }

    Write-Host "=== GUI deps (optional) ==="
    $null = Invoke-Python $py @(".\\radio_link_calc.py", "--check-gui")
    # NOTE: GUI deps are optional for headless QA/regression

    Write-Host ""
    Write-Host "=== Regression (3 profiles) ==="
    $code = Invoke-Python $py @(".\\radio_link_calc.py", "--regression", "--profiles", ".\\sample_profiles_P1812")
    if ($code -ne 0) { Fail "Regression failed (exit=$code)." }

    Write-Host ""
    Write-Host "=== Headless calc-profile (smoke) ==="
    $code = Invoke-Python $py @(".\\radio_link_calc.py", "--calc-profile", ".\\sample_profiles_P1812\\Z_Losses_Detailed_AdaptiveFresnel_M15.json")
    if ($code -ne 0) { Fail "calc-profile smoke failed (exit=$code)." }

    Write-Host ""
    Write-Host "=== Headless export-dir (smoke) ==="
    $tmpOut = Join-Path $env:TEMP ("Kashka_qa_export_{0}" -f (Get-Date -Format "yyyyMMdd_HHmmss"))
    try {
        if (Test-Path $tmpOut) { Remove-Item -Recurse -Force $tmpOut -ErrorAction SilentlyContinue }
        $code = Invoke-Python $py @(".\\radio_link_calc.py", "--calc-profile", ".\\sample_profiles_P1812\\Z_Losses_Detailed_AdaptiveFresnel_M15.json", "--export-dir", $tmpOut)
        if ($code -ne 0) { Fail "export-dir smoke failed (exit=$code)." }
        if (!(Test-Path (Join-Path $tmpOut "results.csv"))) { Fail "export-dir smoke: results.csv missing" }
        if (!(Test-Path (Join-Path $tmpOut "results.json"))) { Fail "export-dir smoke: results.json missing" }
        $docx = Join-Path $tmpOut "report.docx"
        if (!(Test-Path $docx)) { Fail "export-dir smoke: report.docx missing (DOCX is required)" }
        $code = Invoke-Python $py @(".\\tools\\docx_check.py", $docx)
        if ($code -ne 0) { Fail "export-dir smoke: docx_check failed (exit=$code)." }
    } finally {
        if (Test-Path $tmpOut) { Remove-Item -Recurse -Force $tmpOut -ErrorAction SilentlyContinue }
    }

    Write-Host ""
    Write-Host "=== Headless batch-dir (smoke) ==="
    $tmpBatch = Join-Path $env:TEMP ("Kashka_qa_batch_{0}" -f (Get-Date -Format "yyyyMMdd_HHmmss"))
    try {
        if (Test-Path $tmpBatch) { Remove-Item -Recurse -Force $tmpBatch -ErrorAction SilentlyContinue }
        $code = Invoke-Python $py @(".\\radio_link_calc.py", "--batch-dir", ".\\sample_profiles_P1812", "--export-dir", $tmpBatch)
        if ($code -ne 0) { Fail "batch-dir smoke failed (exit=$code)." }
        $checkFile = Join-Path (Join-Path $tmpBatch "FSPL_915MHz_5km") "results.csv"
        $checkJson = Join-Path (Join-Path $tmpBatch "FSPL_915MHz_5km") "results.json"
        if (!(Test-Path $checkFile)) { Fail "batch-dir smoke: expected results.csv missing" }
        if (!(Test-Path $checkJson)) { Fail "batch-dir smoke: expected results.json missing" }
        $checkDocx = Join-Path (Join-Path $tmpBatch "FSPL_915MHz_5km") "report.docx"
        if (!(Test-Path $checkDocx)) { Fail "batch-dir smoke: expected report.docx missing (DOCX is required)" }
        $code = Invoke-Python $py @(".\\tools\\docx_check.py", $checkDocx)
        if ($code -ne 0) { Fail "batch-dir smoke: docx_check failed (exit=$code)." }
    } finally {
        if (Test-Path $tmpBatch) { Remove-Item -Recurse -Force $tmpBatch -ErrorAction SilentlyContinue }
    }

    Write-Host ""
    Write-Host "=== Clean tree (post-QA) ==="
    Clean-Tree

    Write-Host ""
    Write-Host "[OK] QA gate passed."
}

Verify-SHA256SUMS
Clean-Tree

$PY = Select-Python
if (!$PY) { Fail "Shared venv not found. Run .\\setup_venv.ps1 first (creates/updates C:\\PROJECTS\\Kashka\\.venv)." }

Run-QA $PY

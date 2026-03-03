@echo off
cls
setlocal

REM Stage C exit-gate: 3/3 PASS + clean-tree
REM Runs PowerShell with per-process ExecutionPolicy Bypass (does NOT change system policy)
REM Auto DIAG on FAIL (if KASHKA_DIAG_SKIP is not set to 1)

set "SCRIPT_DIR=%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT_DIR%qa_stage_c_3x.ps1"
set "EC=%ERRORLEVEL%"

if not "%EC%"=="0" (
  if not "%KASHKA_DIAG_SKIP%"=="1" (
    echo.
    echo [FAIL] Stage C failed (exit=%EC%). Collecting diag logs bundle...
    if exist "%SCRIPT_DIR%diag_collect_logs.cmd" (
      call "%SCRIPT_DIR%diag_collect_logs.cmd"
    ) else (
      echo [WARN] diag_collect_logs.cmd not found.
    )
  )
)

exit /b %EC%

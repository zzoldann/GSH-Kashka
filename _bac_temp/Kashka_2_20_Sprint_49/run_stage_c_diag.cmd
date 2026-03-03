@echo off
cls
setlocal

REM SuperHronuS Kashka - Stage C + auto DIAG bundle on FAIL
REM Sprint2.18.32

set "SCRIPT_DIR=%~dp0"

REM Prevent double-diag: qa_stage_c_3x.cmd can also collect logs on FAIL
set "KASHKA_DIAG_SKIP=1"

call "%SCRIPT_DIR%qa_stage_c_3x.cmd"
set "EC=%ERRORLEVEL%"

if not "%EC%"=="0" (
  echo.
  echo [FAIL] Stage C failed (exit=%EC%). Collecting diag logs bundle...
  if exist "%SCRIPT_DIR%diag_collect_logs.cmd" (
    call "%SCRIPT_DIR%diag_collect_logs.cmd"
  ) else (
    echo [WARN] diag_collect_logs.cmd not found.
  )
)

exit /b %EC%

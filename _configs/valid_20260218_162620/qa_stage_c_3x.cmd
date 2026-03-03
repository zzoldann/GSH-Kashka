@echo off
setlocal

REM Stage C exit-gate: 3/3 PASS + clean-tree
REM Runs PowerShell with per-process ExecutionPolicy Bypass (does NOT change system policy)

set "SCRIPT_DIR=%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT_DIR%qa_stage_c_3x.ps1"
exit /b %ERRORLEVEL%

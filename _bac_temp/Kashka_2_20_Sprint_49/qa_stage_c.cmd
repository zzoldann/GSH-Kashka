@echo off
setlocal

REM Stage C single run
REM Runs PowerShell with per-process ExecutionPolicy Bypass (does NOT change system policy)

set "SCRIPT_DIR=%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT_DIR%qa_stage_c.ps1"
exit /b %ERRORLEVEL%

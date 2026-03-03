@echo off
cls
setlocal

REM SuperHronuS Kashka - collect logs bundle
REM Sprint2.18.32

set "SCRIPT_DIR=%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT_DIR%diag_collect_logs.ps1" %*
exit /b %ERRORLEVEL%

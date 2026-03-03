@echo off
cls
REM SuperHronuS Kashka - Run UI (detached)
REM Sprint_17
REM Starts UI in a separate PowerShell process so the console can be closed without killing the UI.

set "SCRIPT_DIR=%~dp0"
start "Kashka UI" powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT_DIR%run_gui.ps1" %*
exit /b 0

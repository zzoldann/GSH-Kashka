@echo off
cls
REM SuperHronuS Kashka - Run UI (cmd wrapper)
REM Sprint_18
REM NOTE: calls run_gui.ps1 using ExecutionPolicy Bypass (ExecutionPolicy-safe)

powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_gui.ps1" %*
exit /b %errorlevel%

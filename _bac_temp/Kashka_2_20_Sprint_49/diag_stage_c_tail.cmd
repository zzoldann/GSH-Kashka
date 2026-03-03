@echo off
setlocal
set TAIL=%1
if "%TAIL%"=="" set TAIL=240
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0diag_stage_c_tail.ps1" -Tail %TAIL%
exit /b %ERRORLEVEL%

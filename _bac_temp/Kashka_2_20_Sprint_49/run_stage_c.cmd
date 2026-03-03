@echo off
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_stage_c.ps1" %*
exit /b %ERRORLEVEL%

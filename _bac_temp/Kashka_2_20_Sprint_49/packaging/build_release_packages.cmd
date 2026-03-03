@echo off
setlocal
REM Wrapper to bypass ExecutionPolicy per-process (does not change system policy)
set SCRIPT_DIR=%~dp0
powershell -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT_DIR%build_release_packages.ps1" %*
endlocal

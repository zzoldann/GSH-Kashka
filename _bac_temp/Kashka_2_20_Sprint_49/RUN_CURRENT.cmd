@echo off
cls
setlocal

set ACTION=%~1
if "%ACTION%"=="" set ACTION=ui

if /I "%ACTION%"=="ui" goto UI
if /I "%ACTION%"=="stagec" goto STAGEC
if /I "%ACTION%"=="stagec_diag" goto STAGEC_DIAG
if /I "%ACTION%"=="diag" goto DIAG
if /I "%ACTION%"=="resetui" goto RESETUI
if /I "%ACTION%"=="help" goto HELP
if /I "%ACTION%"=="-h" goto HELP
if /I "%ACTION%"=="--help" goto HELP

echo [FAIL] Unknown action: %ACTION%
goto HELP

:UI
call "%~dp0run_ui.cmd"
exit /b %ERRORLEVEL%

:STAGEC
call "%~dp0qa_stage_c_3x.cmd"
exit /b %ERRORLEVEL%

:STAGEC_DIAG
call "%~dp0run_stage_c_diag.cmd"
exit /b %ERRORLEVEL%

:DIAG
call "%~dp0diag_collect_logs.cmd"
exit /b %ERRORLEVEL%

:RESETUI
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0reset_ui_state.ps1"
exit /b %ERRORLEVEL%

:HELP
echo.
echo RUN_CURRENT.cmd [ui^|stagec^|stagec_diag^|diag^|resetui]
echo.
echo   ui          - start GUI
echo   stagec      - Stage C (3x)
echo   stagec_diag - Stage C (3x) + auto diag pack on FAIL
echo   diag        - collect logs to diag_logs_*.zip
echo   resetui     - wipe UI state (QSettings)
echo.
exit /b 2
EOF

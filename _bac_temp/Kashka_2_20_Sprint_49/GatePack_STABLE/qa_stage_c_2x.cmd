@echo off
REM Stage C stable exit-gate: 2x PASS runner
REM ASCII-only

setlocal
set "HERE=%~dp0"

if exist "%HERE%qa_stage_c_2x.ps1" (
  powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%HERE%qa_stage_c_2x.ps1"
  exit /b %ERRORLEVEL%
)

echo [FAIL] qa_stage_c_2x.ps1 not found in %HERE%
exit /b 2

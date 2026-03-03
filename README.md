# Kashka Stable LaunchKit (PS5.1)

Problem:
- GatePack_STABLE may fail on missing tools\gatepack\qa_stage_c_runner.ps1.
Stable launch avoids that by preferring repo-local gate script qa_stage_c_3x.ps1.

Files:
- RUN_STABLE.ps1  (no cls inside; PS5.1 safe)

Usage (operator, one cls only):
```powershell
cls
cd C:\PROJECTS\Kashka
powershell -ExecutionPolicy Bypass -File .\RUN_STABLE.ps1 -Root C:\PROJECTS\Kashka -Sprint 33
powershell -ExecutionPolicy Bypass -File .\RUN_STABLE.ps1 -Root C:\PROJECTS\Kashka -Sprint 33 -RunUI
```

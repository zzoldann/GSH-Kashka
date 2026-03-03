# INSTALL_SPRINT_48.md

## Windows PS 5.1 (one pass)
```powershell
cls
cd C:\PROJECTS\Kashka

if (Test-Path .\Kashka_2_20_Sprint_48) { Remove-Item -Recurse -Force .\Kashka_2_20_Sprint_48 }
Expand-Archive -Force .\SuperHronuS_Kashka_v2_20_Sprint_48_src.zip .

powershell -NoProfile -ExecutionPolicy Bypass -File .\Kashka_2_20_Sprint_48\tools\fixpack48\AUTO_APPLY_SPRINT48_PRIZMA1G1_RUNTIMEPATCH_PS51_SAFE.ps1 `
  -Root C:\PROJECTS\Kashka -BaseSprint 28 -TargetSprint 48 -AutoMakeBaselineZip -RunGate -RunUI

powershell -NoProfile -ExecutionPolicy Bypass -File .\Kashka_2_20_Sprint_48\tools\fixpack48\PACK_SPRINT48_SRC_ZIP_SHA_PS51_SAFE.ps1 -Root C:\PROJECTS\Kashka -Sprint 48
```

## Debug runtime patch (optional)
Set env var and run UI:
- $env:KASHKA_PATCH_DEBUG="1"

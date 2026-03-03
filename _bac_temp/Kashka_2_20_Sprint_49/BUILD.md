# BUILD — SuperHronuS Kashka v2.20 / Sprint2.20.28
Версия: 2.20 (fixed)
Build: Sprint2.20.28
Дата/время: 2026-02-25 14:30:00 Europe/Berlin

## SETUP / PREPARE
- Python: 3.12.x
- Shared venv (единый для всех спринтов): `C:\PROJECTS\Kashka\.venv`
- Shared root override (опционально): `KASHKA_SHARED_ROOT` (Windows env) / `KASHKA_SHARED_ROOT` (Linux env)
- Зависимости: `requirements.txt` / `requirements_core.txt` / `requirements_gui.txt`

## INSTALL

Windows PowerShell (канон):
1) Положи ZIP+SHA в: `C:\PROJECTS\Kashka`
2) SHA256 контроль:
```powershell
cd C:\PROJECTS\Kashka
Get-FileHash .\SuperHronuS_Kashka_v2_20_Sprint_28_src.zip -Algorithm SHA256
Get-Content  .\SHA256_SuperHronuS_Kashka_v2_20_Sprint_28_src.txt | Select-Object -First 1
```
3) Распаковка:
```powershell
cd C:\PROJECTS\Kashka
Get-FileHash .\SuperHronuS_Kashka_v2_20_Sprint_28_src.zip -Algorithm SHA256
Get-Content  .\SHA256_SuperHronuS_Kashka_v2_20_Sprint_28_src.txt | Select-Object -First 1

if (Test-Path .\Kashka_2_20_Sprint_28) { Remove-Item .\Kashka_2_20_Sprint_28 -Recurse -Force }
Expand-Archive -Path .\SuperHronuS_Kashka_v2_20_Sprint_28_src.zip -DestinationPath .\ -Force
```

Linux bash:
1) Скачай ZIP+SHA в: `~/PROJECTS/Kashka` (или аналогичный root)
2) SHA256 контроль:
```bash
cd ~/PROJECTS/Kashka
sha256sum ./SuperHronuS_Kashka_v2_20_Sprint_28_src.zip
head -n 1 ./SHA256_SuperHronuS_Kashka_v2_20_Sprint_28_src.txt
```
3) Распаковка:
```bash
cd ~/PROJECTS/Kashka
sha256sum ./SuperHronuS_Kashka_v2_20_Sprint_28_src.zip
head -n 1 ./SHA256_SuperHronuS_Kashka_v2_20_Sprint_28_src.txt

rm -rf ./Kashka_2_20_Sprint_28
unzip -o ./SuperHronuS_Kashka_v2_20_Sprint_28_src.zip -d ./ >/dev/null
```

## Быстрый запуск

Windows PowerShell:
- UI: `RUN_CURRENT.cmd`
- Stage C (3×): `RUN_CURRENT.cmd stagec`
- Stage C + auto-DIAG: `RUN_CURRENT.cmd stagec_diag`
- DIAG logs pack: `RUN_CURRENT.cmd diag`

Linux bash:
- UI: `bash ./RUN_CURRENT.sh ui`
- Stage C (3×): `bash ./RUN_CURRENT.sh stagec`
- Stage C + auto-DIAG: `bash ./RUN_CURRENT.sh stagec_diag`
- DIAG logs pack: `bash ./RUN_CURRENT.sh diag`
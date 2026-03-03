# Kashka PackagingKit v1

Назначение: сборка установочных пакетов для Kashka (Windows `.exe`, Linux `.AppImage`) из исходников текущего спринта.

Правило проекта: сборка пакетов выполняется **только** итоговым скриптом и **только** после подтверждения (Да/Нет).

## Как увидеть UI (коротко, без лирики; подробно — в INSTALL doc)

Windows (PowerShell):
```
cd C:\PROJECTS\Kashka\Kashka_2_9_Sprint_4
.\setup_venv.ps1
.\run_gui.ps1
```

Linux (bash):
```
cd ~/PROJECTS/Kashka/Kashka_2_9_Sprint_4
./setup_venv.sh
./run.sh
```

## Вставка в проект

Windows (PowerShell):
```
cd C:\PROJECTS\Kashka\Kashka_2_9_Sprint_4
Expand-Archive -Path .\Kashka_PackagingKit_v1_dropin.zip -DestinationPath .\ -Force

# запуск стабильного exit-gate (обходит ExecutionPolicy, не меняя систему)
.\qa_stage_c_3x.cmd
```

Linux (bash):
```
cd ~/PROJECTS/Kashka/Kashka_2_9_Sprint_4
unzip -o ./Kashka_PackagingKit_v1_dropin.zip
./qa_stage_c_3x.sh
```

## Сборка пакетов

Windows:
```
cd C:\PROJECTS\Kashka\Kashka_2_9_Sprint_4
.\packaging\build_release_packages.cmd -OneFile
```

Linux:
```
cd ~/PROJECTS/Kashka/Kashka_2_9_Sprint_4
chmod +x packaging/build_release_packages.sh
./packaging/build_release_packages.sh --onefile
```

Сборка `.AppImage` требует `appimagetool` (см. `docs/INSTALL_PACKAGING.md`).

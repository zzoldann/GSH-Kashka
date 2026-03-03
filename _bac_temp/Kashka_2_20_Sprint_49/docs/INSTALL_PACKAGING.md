# INSTALL_PACKAGING

## Windows 11 (PowerShell)

Важно: команды ниже копируйте из code-блоков. `PS C:\...>` — это приглашение оболочки, а не часть команды.

Предпосылки:
- Python установлен и доступен как `python`.
- В спринте присутствуют `setup_venv.ps1` и `requirements.txt` (желательно).
- ВНИМАНИЕ: venv единый для всех спринтов и лежит в `C:\PROJECTS\Kashka\.venv` (создаётся/обновляется через `setup_venv.ps1`).

Запуск:
```
cd C:\PROJECTS\Kashka\Kashka_2_9_Sprint_33
.\packaging\build_release_packages.cmd -OneFile
```

Результат:
- `dist/SuperHronuS_Kashka.exe` (если onefile)
- либо `dist/SuperHronuS_Kashka/` (если onedir)

## Linux (bash)

Предпосылки:
- `python3` доступен.
- ВНИМАНИЕ: venv единый для всех спринтов и лежит в `~/PROJECTS/Kashka/.venv` (создаётся/обновляется через `setup_venv.sh`).
- `fuse2` может потребоваться для запуска `appimagetool`/AppImage на некоторых дистрибутивах.

Положить `appimagetool`:
- скачать `appimagetool-x86_64.AppImage`
- положить в: `packaging/tools/appimagetool-x86_64.AppImage`
- сделать исполняемым: `chmod +x packaging/tools/appimagetool-x86_64.AppImage`

Запуск:
```
cd ~/PROJECTS/Kashka/Kashka_2_9_Sprint_33
chmod +x packaging/build_release_packages.sh
./packaging/build_release_packages.sh --onefile
```

Результат:
- `dist/SuperHronuS_Kashka-x86_64.AppImage`

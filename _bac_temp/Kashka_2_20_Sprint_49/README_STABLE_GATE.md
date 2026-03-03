# Kashka Stable Stage C GatePack (v1)

Назначение: стабильный gate Stage C: **3/3 PASS + clean-tree**.

Важно: в текущем GatePack_STABLE **нет** подпапки `exit-gate/*`. Запуск выполняется через `qa_stage_c_*`.

Содержимое:
- `qa_stage_c.ps1` / `qa_stage_c.cmd` — одиночный запуск Stage C.
- `qa_stage_c_2x.ps1` / `qa_stage_c_2x.cmd` — 2 запуска подряд (Windows).
- `qa_stage_c_2x.sh` — 2 запуска подряд (Linux).
- `qa_stage_c_3x.ps1` / `qa_stage_c_3x.cmd` — 3 запуска подряд (Windows).
- `qa_stage_c_3x.sh` — 3 запуска подряд (Linux).
- `tools/*` — preflight / syntax / ascii / docx_check / bundle_check / compare-docx (export + check).

## Установка и запуск (Windows / PowerShell)
```powershell
cd C:\PROJECTS\Kashka\Kashka_2_9_Sprint_63
Expand-Archive -Path .\Kashka_StageC_GatePack_STABLE.zip -DestinationPath .\GatePack_STABLE -Force
.\GatePack_STABLE\qa_stage_c_2x.ps1
```

## Установка и запуск (Linux / bash)
```bash
cd /mnt/c/PROJECTS/Kashka/Kashka_2_9_Sprint_63
unzip -o Kashka_StageC_GatePack_STABLE.zip -d GatePack_STABLE
bash ./GatePack_STABLE/qa_stage_c_2x.sh
```


---

# Kashka Stable Stage C GatePack (v1)

Назначение: стабильный «exit-gate» Stage C: **3/3 PASS + clean-tree**.

Содержимое (минимальный безопасный набор — gate + tools для проверки):
- qa_stage_c.cmd — одиночный запуск Stage C (обход ExecutionPolicy, per-process).
- qa_stage_c_2x.* — рекомендуемый 2x-гейт (быстрее для CI/итераций).
- qa_stage_c_3x.* — 3x-гейт (строже, для финальной проверки).

Важно: логи гейта пишутся в shared-root `_logs` (обычно `C:\PROJECTS\Kashka\_logs`), чтобы sprint-tree оставался чистым.

## Установка (Windows / PowerShell)
Важно: копируйте команды из code-блоков. `PS C:\...>` — это приглашение оболочки, а не часть команды.

Распаковать архив ПРЯМО в папку спринта (рядом с qa_stage_c.ps1), с перезаписью файлов:

```powershell
cd C:\PROJECTS\Kashka\Kashka_2_9_Sprint_33
Expand-Archive -Path .\Kashka_StageC_GatePack_STABLE.zip -DestinationPath .\ -Force
```

Запуск:
```powershell
cd C:\PROJECTS\Kashka\Kashka_2_9_Sprint_33
.\qa_stage_c_3x.cmd
```

## Установка (Linux / bash)
```bash
cd ~/PROJECTS/Kashka/Kashka_2_9_Sprint_33
unzip -o ./Kashka_StageC_GatePack_STABLE.zip
chmod +x ./qa_stage_c_3x.sh
./qa_stage_c_3x.sh
```

## Политика изменений
Этот гейт считается **стабильным**. Не править без причины.
Причина = конкретный баг-репорт (профиль + ошибка + лог).

## GatePack_STABLE self-heal (Sprint2.13.03)
- `GatePack_STABLE/` is shipped **unpacked**.
- `Kashka_StageC_GatePack_STABLE.zip` is shipped as a **drop-in backup**.
- If you deleted `GatePack_STABLE/` by habit, restore it:
  - Windows: `powershell -ExecutionPolicy Bypass -File .\bootstrap_gatepack_stable.ps1`
  - Linux: `bash ./bootstrap_gatepack_stable.sh`

# Iteration Plan — Sprint2.8.44

Дата/время: 2026-01-31 19:37:00 CET (UTC+01:00)

## Фокус Sprint2.8.44
- UI: добавить поля NF/SNRreq/VSWR/k-factor в группе Threshold & margin + "?"-подсказки (единый glossary) + RU/EN.

## Сделано (Sprint2.8.44)
1) UI: "?"-tooltips для Loss mode, Cable type/len, Modulation.
2) Glossary: добавлены термины losses_mode/cable/modulation.
3) Docs: обновлён docs/GLOSSARY.md.
- `ui/main_window.py`: добавлены спин-боксы NF/SNRreq/VSWR/k-factor, встроены в левую панель, добавлены "?"-подсказки.
- `ui/input_state.py`: добавлены поля в UIState + persistence в QSettings + мягкие проверки диапазонов.
- `core/i18n.py`: RU/EN подписи и тексты валидации.
- Docs: обновлены README/BUILD/versions/CHANGELOG/docs/UI_LEFT_PANEL.md/docs/GLOSSARY.md.

## Самопроверка
- `python -m py_compile` — PASS.
- `qa_stage_c_3x` — PASS (3/3).
- UI: поля видны в левой панели; подсказки открываются; некорректные значения подсвечиваются без модалок.

---

# Iteration Plan — Sprint2.8.39

Дата/время: 2026-01-31 16:39:16 CET (UTC+01:00)

## Фокус Sprint2.8.39
- UI/метрики: добавить выпуклость Земли и маржу очистки по 1-й зоне Френеля (mid) + предупреждение при отрицательной марже.

## Сделано (Sprint2.8.39)
- `core/calc_link.py`: добавлены bulge_mid/clear_avail/clear_margin (mid) в выходные метрики.
- `ui/main_window.py`: добавлены строки метрик в таблицу результатов.
- `ui/input_state.py`: добавлено предупреждение `val_clearance_negative` при отрицательной марже очистки.
- `core/i18n.py`: RU/EN строки для новых метрик и предупреждения.
- Docs: обновлены README/BUILD/versions/CHANGELOG/FILE_REGISTRY/SHA256SUMS под Sprint2.8.39.

## Самопроверка
- `python -m py_compile` — PASS.
- `qa_stage_c_3x` — PASS (3/3).
- UI: новые строки метрик видны; при отрицательной марже — поле X подсвечивается как WARNING без блокировки расчёта.

---

# Iteration Plan — Sprint2.8.36

Дата/время: 2026-01-30 10:46:42 CET (UTC+01:00)

## Фокус Sprint2.8.36
- Gate/Stage C: диагностические скрипты diag_stage_c_tail.(ps1/cmd/sh) для быстрого анализа логов из TEMP.

## Сделано (Sprint2.8.36)
- Добавлены: diag_stage_c_tail.ps1, diag_stage_c_tail.cmd, diag_stage_c_tail.sh.
- Обновлены: README/BUILD/CHANGELOG/versions/FILE_REGISTRY/SHA256SUMS под Sprint2.8.36.

---

# Iteration Plan — Sprint2.8.35

Дата/время: 2026-01-29 23:48:57 CET (UTC+01:00)

## Фокус Sprint2.8.35
- Graph: X=distance / Y=height (подписи осей) + hover без дублей.
- RU/EN: переключатель языка обновляет график (axis/hover) без перезапуска UI.

## Сделано (Sprint2.8.35)
- `kashka/graph/pg_controller.py`: добавлены `set_i18n()` и `_apply_axis_labels()`; `build()` сделан идемпотентным.
- `kashka/ui/main_window.py`: `_set_lang()` дополнен вызовом `self._graph.set_i18n(self._i18n)`.
- Docs: обновлены `versions.md`, `CHANGELOG.md`, `docs/ITERATION_PLAN.md`, `docs/FILE_REGISTRY.md`, `docs/ERROR_REGISTRY.md`.

## Самопроверка
- `python tools/syntax_check.py` — ожидается PASS.
- UI: при переключении RU↔EN hover на графике меняет язык; подписи осей корректные.

## Дальше (следующий Sprint)
- План по очереди: Fresnel + сценарии M=10/15/20 dB dropdown + влияние на расчёт/экспорт.

---

# Iteration Plan — Sprint2.8.33

Дата/время: 2026-01-29 21:04:14 CET (UTC+01:00)

## Фокус Sprint2.8.33
- Stage C: сделать FAIL на Repo preflight/прочих шагах самодиагностируемым (без охоты за TEMP логами).
- GatePack(STABLE): пересобрать как минимальный безопасный пакет (gate+tools), чтобы Expand-Archive не перетирал код/доки спринта.

## Сделано (Sprint2.8.33)
- `qa_stage_c_3x.ps1`: на FAIL печатает хвост `stage_c_*.log` + свежий `*.err.log` (в консоль и в stage_c_3x.log).
- `Kashka_StageC_GatePack_STABLE.zip`: теперь минимальный (gate+tools) — безопасно разворачивать поверх проекта.
- Docs: обновлены `versions.md`, `CHANGELOG.md`, `docs/ERROR_REGISTRY.md`, `docs/FILE_REGISTRY.md`.

## Самопроверка
- `python tools/check_ascii_ps.py` — PASS (скрипты ASCII-only).
- Stage C (ожидаемое поведение): при FAIL теперь видна причина в хвосте `stage_c_*.log` прямо в консоли.

## Дальше (следующий Sprint)
- Возврат к плану: фидеры/потери simplified↔detailed + синхрон Σ потерь UI/таблица/экспорт.

---

# Iteration Plan — Sprint2.8.32

Дата/время: 2026-01-28 21:56:00 CET (UTC+01:00)

## Фокус Sprint2.8.32
- Экспорт отражает текущий вид таблицы результатов: режим **«Строки↔Столбцы»** (transpose) учитывается для CSV/DOCX/Bundle.
- Заголовки Metric/Value/Unit синхронизированы с активным языком (RU/EN) при экспорте.

## Сделано (Sprint2.8.32)
- `kashka/io/exporters.py`: `export_rows_to_csv` и `export_rows_to_docx` поддерживают `transpose=True` (таблица 3×N).
- `kashka/ui/main_window.py`: экспорт CSV/DOCX/Bundle передаёт `transpose` и локализованные заголовки.
- Docs: план/реестр ошибок обновлены.

## Самопроверка
- `python tools/preflight_repo.py` — PASS.
- `python tools/check_ascii_ps.py` — PASS.
- `python tools/syntax_check.py` — PASS.

## Дальше (следующий Sprint)
- Таблица: Dock справа/снизу + действие **«Строки↔Столбцы»** рядом с Dock в меню «Таблица» + экспорт уже отражает вид (фундамент готов).

---

# Iteration Plan — Sprint2.8.31

Дата/время: 2026-01-28 21:19:36 CET (UTC+01:00)

## Фокус Sprint2.8.31
- Gate/Stage C: убрать вечный `exit code 2` на Repo preflight (stale required list: `kashka\core\calc_engine.py`).
- Gate/Stage C: сделать диагностику missing наглядной (requirements/icon/desktop/sample_profiles — до запуска python).

## Сделано (Sprint2.8.31)
- `qa_stage_c.ps1`: repo precheck приведён к реальному дереву (`calc_link.py`), список required расширен и сортируется при выводе missing.
- Docs: `docs/ERROR_REGISTRY.md` пополнен кейсом + ремедиации, включая ConEmu (cmd vs PowerShell).
- Meta: Build синхронизирован до `Sprint2.8.31` (константы/README/BUILD).

## Самопроверка
- `python tools/preflight_repo.py` — PASS (в чистом дереве).
- `python tools/check_ascii_ps.py` — PASS.
- `python tools/syntax_check.py` — PASS.

## Дальше (следующий Sprint)
- Возврат к плану: фидеры/потери simplified↔detailed + синхрон Σ потерь UI/таблица/экспорт.

---

# Iteration Plan — Sprint2.8.30

Дата/время: 2026-01-28 12:44:35 CET (UTC+01:00)

## Фокус Sprint2.8.30
- Gate/Stage C: устранить «Repo preflight exit=2 без деталей в консоли».
- Gate/Stage C: сделать причину FAIL самоочевидной (missing list / пути логов).

## Сделано (Sprint2.8.30)
- `qa_stage_c.ps1`: добавлен PowerShell precheck обязательных файлов перед запуском `preflight_repo.py` (печатает список missing + ScriptRoot, затем `exit 2`).
- `qa_stage_c.ps1`: `Invoke-Python` переведён на детерминированный захват stdout/stderr через `ReadToEndAsync()` (не теряется вывод на быстрых фейлах).
- `qa_stage_c.ps1`: на FAIL печатаются пути к `*.out.log/*.err.log` (TEMP) + хвост stderr.
- `qa_stage_c.ps1`: принудительно включён `PYTHONUNBUFFERED=1`.
- Docs: `docs/ERROR_REGISTRY.md` пополнен кейсом + ремедиации.

## Самопроверка
- Linux gate (sanity): `qa_stage_c.sh` — PASS в CI-окружении.
- Windows gate (поле): ожидается, что при `exit=2` теперь будет показан список missing/пути логов (раньше было «пусто»).
- clean-tree (release): PASS (нет __pycache__/pyc/venv в дереве релиза).

## Дальше (следующий Sprint)
- Возврат к плану: фидеры/потери simplified↔detailed + синхрон Σ потерь UI/таблица/экспорт.

---

# Iteration Plan — Sprint2.8.28

Дата/время: 2026-01-28 02:10:00 UTC+01:00 (UTC+01:00)

## Контекст
На поле Stage C пойман фолс-провал: `preflight_repo.py` в логе печатает `[OK] preflight_repo: OK`, но `Start-Process` в PowerShell 5.1 иногда отдаёт ExitCode=1. В результате gate валится, хотя проверка реально прошла.

Цель: подавить этот класс ложных падений, не ослабляя реальные проверки.

## Сделано (Sprint2.8.28)
- Fix(Stage C): если `preflight_repo` вернул non-zero, но в stdout присутствует маркер `[OK] preflight_repo: OK` и stderr пуст, считать это успехом (PS 5.1 ExitCode glitch).
- GatePack(STABLE): пересобран.

## Быстрая проверка
- GUI: `run_gui.ps1` / `./run.sh` (sanity).
- Exit-gate: `qa_stage_c_3x.cmd` / `qa_stage_c_3x.sh` (3/3 PASS).

## Дальше (Sprint2.8.28)
- Возврат к плану: фидеры/потери simplified↔detailed + синхрон Σ потерь UI/таблица/экспорт (Sprint2.8.28).

---

# Archive — Sprint2.8.25

Дата/время: 2026-01-27 20:19:00 UTC+01:00

## Контекст
Спринт — про доведение Stage C до предсказуемого, «неубиваемого» состояния на Windows PowerShell 5.1.
Факт по полю: `qa_stage_c_3x.cmd` либо выглядел как «висим» на `Repo preflight`, либо падал сообщением вида `Repo preflight failed (exit=)` из-за `$null` в exit-code после `Start-Process`.

Цель: детерминированный gate — понятный прогресс (heartbeat уже есть), корректный exit-code (без `$null`), и отсутствие ошибок `ArgumentList is null/empty`.

## Сделано (Sprint2.8.25)
- Fix(Stage C): устранён фолс-провал preflight_repo (empty ArgumentList)
- GatePack(STABLE): пересобран
- Fix(Gate/Stage C): `Invoke-Python` в `qa_stage_c.ps1` теперь принудительно делает `WaitForExit()`+`Refresh()` и читает exit-code как int (без `$null`), что лечит `Repo preflight failed (exit=)`.
- Fix(Gate/Stage C): добавлен санитайз `ArgumentList` перед `Start-Process` (фильтр `$null`/пустых элементов).
- GatePack(STABLE): пересобран с этими правками.

## Быстрая проверка
- GUI: `run_gui.ps1` / `./run.sh` (UI проверка не цель спринта; просто sanity).
- Exit-gate: `qa_stage_c_3x.cmd` / `qa_stage_c_3x.sh`

## Дальше (Sprint2.8.25)
- Фидеры/потери: simplified↔detailed + синхрон Σ потерь между UI/таблицей/экспортом.
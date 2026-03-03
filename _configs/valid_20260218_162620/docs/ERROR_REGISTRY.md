# Error Registry (Kashka) — living document
## 2026-02-15 — Stage C preflight: export fallback found (rows = self._rows) (mitigated)

**Симптомы**
- Stage C падает на Preflight с сообщением:
  - `Preflight: export fallback found (rows = self._rows). Exports must use DTO rows only.`

**Причина**
- В `kashka/ui/main_window.py` вернули fallback экспорта на таблицу UI (`self._rows`), что снова делает две «истины» (ядро vs UI).

**Решение**
- Экспорт CSV/DOCX/BUNDLE в UI должен использовать только DTO-строки (`build_basic_rows()` из `LinkResult`), без чтения UI-таблицы.
- Preflight в `qa_stage_c.(ps1/sh)` теперь валит сборку при появлении строки `rows = self._rows`.

**Проверка**
- `qa_stage_c_3x`: PASS 3/3.
- Экспорт из UI без расчёта показывает понятное сообщение («нажмите Расчёт») и не создаёт неконсистентные файлы.




## 2026-02-08 — Stage C: SyntaxError expected 'except' or 'finally' block (закрыто)

**Симптомы**
- `qa_stage_c_3x` падает на шаге `syntax_check`:
  - `SyntaxError: expected 'except' or 'finally' block` в `kashka/ui/main_window.py` (район `closeEvent`).

**Причина**
- При переносе блока “Френель → Трасса” фрагмент кода (Fresnel/scenario wiring) оказался с неверным отступом.
- В результате образовался `try:` с “плавающей” структурой и несогласованным `except`, и парсер Python доходил до конца файла, оставаясь внутри `try`.

**Решение**
- Вернули блок переноса Fresnel/Scenario в корректный уровень (внутри метода, с единым отступом).
- Убрали лишний вложенный `try` вокруг `_update_fresnel_mode_ui()` — теперь он исполняется внутри внешнего защищённого участка.

**Проверка**
- `qa_stage_c_3x`: `syntax_check` PASS.
- `radio_link_calc.py`: импорт UI без `SyntaxError`.

## 2026-02-08 — Stage C: SyntaxError unexpected indent in kashka/ui/main_window.py (закрыто)

**Симптомы**
- `qa_stage_c_3x` падает на шаге `syntax_check` с `IndentationError: unexpected indent`.

**Причина**
- В `kashka/ui/main_window.py` случайно попал `except Exception: pass` на уровне модуля (без соответствующего `try`), что ломало парсер и давало ошибку в следующей строке с отступом.

**Решение**
- Удалён ошибочный блок (`except Exception: ...`) и оставшиеся строки выровнены по отступам.

**Проверка**
- `qa_stage_c_3x`: `syntax_check` PASS, UI стартует без `IndentationError`.


## 2026-01-31 — Chat/release: пустые или недоступные артефакты (mitigated)

**Симптомы**
- В ответе фигурируют имена ZIP/SHA, но скачать нечего (файл не создан / ссылка указывает в пустоту).

**Причина**
- Нарушение guard-правила: ссылка публикуется до фактического создания артефакта.

**Решение**
- Усилены guards в `make_release_src_zip.ps1` и `make_release_src_zip.sh`: после сборки проверяется, что ZIP существует и размер >10KB; SHA-файл существует и не пустой.

**Проверка**
- Перед публикацией ссылок: убедиться, что `SuperHronuS_Kashka_*.zip` и `SHA256_*.txt` реально присутствуют в `C:\PROJECTS\Kashka`.


## 2026-01-30 — Stage C: exit code 2 without actionable context (mitigated)

**Симптомы**
- `qa_stage_c_3x` сообщает `exit code 2`, но в консоли/3x-логе нет хвоста `stage_c_*.log`.

**Причина**
- Окружение/запуск (ConEmu task, смешение cmd/PowerShell) и/или ранний выход до печати диагностик.

**Решение**
- Добавлены скрипты `diag_stage_c_tail.(ps1/cmd/sh)` для быстрого вывода хвоста последних логов из TEMP.

**Проверка**
- Запустить `diag_stage_c_tail.cmd` сразу после FAIL и убедиться, что виден хвост `stage_c_*.log`.

## 2026-01-29 — Graph: RU/EN переключатель не обновлял hover/подписи осей (закрыто)

**Симптомы**
- В UI язык переключается, но hover на графике и/или подписи осей остаются на предыдущем языке до перезапуска.

**Корень**
- `GraphController` хранит ссылку на объект `I18N`, а `MainWindow._set_lang()` создаёт новый `I18N`. В результате график продолжает использовать старую ссылку.

**Ремедиация (Sprint2.8.35)**
- `kashka/graph/pg_controller.py`: добавлен `set_i18n()` + обновление подписей осей.
- `kashka/ui/main_window.py`: `_set_lang()` теперь вызывает `self._graph.set_i18n(self._i18n)`.

---

## 2026-01-29 — Stage C: FAIL exit=2, но причина не видна из stage_c_3x логов (закрыто)

**Симптомы**
- `qa_stage_c_3x.ps1` падает с `exit code 2` сразу после `=== Stage C: Repo preflight ===`.
- В `stage_c_3x_*.log` часто видны только строки-баннеры, но не видно деталей (что missing / что вернул preflight).

**Корень**
- Stage C пишет подробности в отдельный `stage_c_*.log` в TEMP, но 3x wrapper не дублировал хвост этого лога на FAIL.

**Ремедиация (Sprint2.8.33)**
- `qa_stage_c_3x.ps1`: на FAIL автоматически печатает хвост `stage_c_*.log` и свежий `*.err.log` прямо в консоль и в stage_c_3x.log.
- GatePack(STABLE): пересобран как минимальный безопасный набор (gate+tools), чтобы Expand-Archive не перетирал код спринта.

---

## 2026-01-28 — Export: «Строки↔Столбцы» (transpose) не отражался в CSV/DOCX/Bundle (закрыто)

**Симптомы**
- В UI таблица отображается транспонированно, но экспорт продолжает писать классический вид «Metric/Value/Unit» (как будто transpose выключен).

**Корень**
- Экспорт использовал внутренний `self._rows` без учёта состояния `ResultsDockController.transpose`.

**Ремедиация (Sprint2.8.32)**
- `kashka/io/exporters.py`: добавлен параметр `transpose` в `export_rows_to_csv`/`export_rows_to_docx`/`export_bundle`.
- `kashka/ui/main_window.py`: экспорт передаёт текущее состояние transpose + локализованные заголовки.

---

## 2026-01-28 — Stage C: ложный `exit=2` на Repo preflight из-за stale required-list (calc_engine.py)

**Симптомы**
- `qa_stage_c_3x.ps1`/`qa_stage_c_3x.cmd` валится сразу после строки `=== Stage C: Repo preflight ===` с `exit code 2`.
- В логах/консоли отсутствует внятная причина или всплывает `kashka\core\calc_engine.py` как missing.

**Корень**
- В Sprint2.8.30 в `qa_stage_c.ps1` был добавлен PowerShell repo precheck со списком required.
- В списке осталось устаревшее имя модуля `kashka\core\calc_engine.py` (после рефакторинга используется `kashka\core\calc_link.py`).

**Ремедиация (Sprint2.8.31)**
- `qa_stage_c.ps1`: `calc_engine.py` заменён на `calc_link.py`.
- Список required расширен (requirements/icon/desktop/sample_profiles) и при выводе missing сортируется.

---

## 2026-01-28 — ConEmu: cmd-shell не понимает PowerShell команды и bash-скрипты

**Симптомы**
- `Expand-Archive ...` → `is not recognized`.
- `./qa_stage_c_3x.sh` → `'.' is not recognized`.

**Корень**
- Запуск идёт в **cmd.exe** (или другом не-PowerShell шелле), а команды относятся к PowerShell / bash.

**Ремедиация**
- В ConEmu запускай **PowerShell task** (или `powershell -NoProfile -ExecutionPolicy Bypass -File ...`).
- `.sh` запускай в WSL/Git-Bash, а не в cmd.

---

Симптомы на поле:
- `=== Stage C: Repo preflight ===`
- сразу `failed with exit code 2`, без списка missing/без stderr

Диагноз: на PowerShell 5.1 иногда теряется stdout/stderr очень быстрых Python-процессов (BeginOutputReadLine race). Плюс частая «человеческая» причина — запуск gate не из корня спринта/неполная распаковка, и `preflight_repo.py` честно возвращает `exit=2`.

Ремедиация (Sprint2.8.30):
- `qa_stage_c.ps1`: добавлен PowerShell precheck обязательных файлов (печатает список missing и `ScriptRoot`, сразу `exit 2`).
- `qa_stage_c.ps1`: `Invoke-Python` переведен на `ReadToEndAsync()` (детерминированный захват stdout/stderr), на FAIL печатает пути к `*.out.log/*.err.log`.
- `qa_stage_c.ps1`: включен `PYTHONUNBUFFERED=1`.

Как быстро проверить на поле:
1) Запусти `qa_stage_c_3x.ps1` — при `exit=2` он теперь обязан показать конкретно, чего не хватает.
2) Если все файлы на месте, но всё равно FAIL — открой пути из `[INFO] preflight_repo: stderr log: ...` и смотри реальную причину.

Новый инцидент всегда сверху. Стиль — по регламенту: факт → причина → фиксация → статус.
Updated: 2026-01-28 12:44:35 CET (UTC+01:00)
## 2026-01-28 — Артефакты: пустые/просроченные ссылки (закрываем регламентом)
- Симптом: в ответах/релизах появляются ссылки на файлы, которые недоступны или «просрочены».
- Причина: артефакт не был реально создан в файловой системе перед выдачей ссылки; либо ссылка указывала на временный путь.
- Фиксация (регламент): сначала формируем ZIP/sha в папке проекта, затем выдаём *sandbox:* ссылку на существующий файл; без ссылок «на честном слове».
- Статус: ACTIVE GUARD (контроль на каждом Sprint).

## 2026-01-28 — Stage C PowerShell: stderr→NativeCommandError (закрыто)
- Симптом: `qa_stage_c_3x.cmd/ps1` падал в PowerShell при `ErrorActionPreference=Stop`, потому что любой stderr от python становился `NativeCommandError`.
- Причина: `SyntaxWarning`/прочие warnings попадали в stderr, хотя exit code был 0.
- Фиксация: Stage C запускается через стабильный gate-pack; warnings подавляются/обрабатываются так, чтобы не валить gate при 0 exit code.
- Статус: CLOSED (не трогаем без доказанного регресса).
## 2026-01-28 — UI tooltips: заменён "(?)" на кнопку "?" (выполнено)
- Симптом: маркер "(?)" в label создавал шум и путал пользователей (похоже на текст, а не на help control).
- Фиксация: добавлена компактная кнопка "?" в кружке рядом с ключевыми параметрами; tooltip берётся из `glossary` и синхронизируется с RU/EN.
- Статус: DONE.

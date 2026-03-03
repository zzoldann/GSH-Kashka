## Sprint_28 (v2.20) — REPORT: DOCX матрица MAX RANGE (g2g/a2g/a2a) + радиопараметры

Фокус:
- Добавить headless инструмент генерации DOCX отчёта с матрицей максимальной практической дальности (g2g/a2g/a2a) и таблицей радиопорогов (Rx sensitivity / BW / MCS / SNR / NF / Pr_req).
- Зафиксировать, что расчётные значения берутся из tools/max_range_table.py (одна математика, один источник правды).

Сделано:
- tools/export_max_range_matrix_docx.py: генерация DOCX (ГОСТ‑поля/Times/1.5) + матрицы Xmax по высотам 20/50/80/100/150/300.
- docs/MAX_RANGE_MATRIX_REPORT.md: описание инструмента и параметров CLI.

Приёмка:
- Stage C: PASS (stable 2x + 3x).
- tools/export_max_range_matrix_docx.py создаёт DOCX без Qt и без крашей.

---

## Sprint_25 (v2.20) — DATA: TAISYNC NF=6 + фиксация полей таблицы MAX RANGE

Фокус:
- TAISYNC: принять NF=6 dB baseline для оценки Pr_req по MCS (BW=10MHz), пересчитать таблицу MCS и паспорт rx_sens_dbm.
- tools/max_range_table.py: заполнить колонки prreq_mode/bw_mhz/nf_db/snrreq_db/pr_req_src (раньше CSV был пустой по этим полям).
- MAX RANGE: актуализировать TAISYNC (a2a) под новый Pr_req и сохранить таблицу в docs/_release.

Сделано:
- kashka/data/product_mcs_profiles.json: NF=6 dB, Pr_req_est: -92/-89/-82 dBm (BPSK/QPSK/16QAM, 1/2).
- kashka/data/product_passports.json: taisync rx_sens_dbm=-92 dBm (BPSK 1/2).
- tools/max_range_table.py: строки таблицы содержат prreq_mode/bw/nf/snr/src; default nf=6; сохранены docs/_release/Sprint2.20.27_max_range_table.*.
- kashka/core/mission_presets.py: TAISYNC MAX (a2a h>=50м) X≈16.6 км (FSPL, Fade15, Fresnel>=60%).
- docs/PASSPORT_RADIO_PARAMS.md + docs/MAX_RANGE_PRESETS.md: актуализированы значения NF/Pr_req.

Приёмка:
- Stage C: PASS (stable 2x + 3x).
- tools/max_range_table.py: CSV без пустых колонок prreq/bw/nf/snr/src.

---

## Sprint_20 (v2.20) — PASSPORT: Тень-4 (исправление данных) + пересчёт MAX RANGE

Фокус:
- По документу «Изделие Тень-4» от 21.01.2026 исправить паспортные поля/единицы для `ten4_gen4`.
- Пересчитать матрицу "MAX дальность" для `ten4_gen4` (freq/pt/pr_req изменились → изменился Fresnel gate).

Сделано:
- `kashka/data/product_passports.json`: ten4_gen4 → диапазон 280–490 МГц, max_pt=36 dBm (4W), rx_sens=-115 dBm; исправлены единицы (dBi/dB/dBm), removed incomplete.
- `kashka/templates/passport_ten4_gen4_example.json`: синхронизирован с паспортом.
- `kashka/core/mission_presets.py`: обновлены ten4 baseline + пересчитана MAX-range матрица ten4_gen4.
- `tools/max_range_table.py` + `docs/_release/Sprint2.20.20_max_range_table.*`: таблица пересчитана и сохранена.
- `docs/PASSPORT_RADIO_PARAMS.md`: добавлен блок про исправления единиц и фиксированные значения.

Приёмка:
- Compare: ten4_gen4 не даёт FAIL на штатных пресетах (частота/мощность/Pr_req).
- MAX RANGE: таблица и пресеты согласованы.
- Stage C: PASS (stable 2x + 3x).

---

## Sprint_19 (v2.20) — PASSPORT: реальные BW/MCS/SNRreq → Pr_req (TAISYNC)

Фокус:
- Завести **реальные** паспортные параметры радиоканала для Taisync (BW/MCS/throughput/SNRreq) на основе приложенных документов.
- Связать таблицу MCS с `Pr_req` в пресетах и headless-таблице "MAX дальность" (без ломания математики Core).

Сделано:
- Добавлен единый источник истины: `kashka/data/product_mcs_profiles.json` (+ Core helper `kashka/core/product_radio_profiles.py`).
- TAISYNC MCS таблица: BPSK/QPSK/16QAM (LDPC 1/2) с типовыми порогами SNRreq и оценкой `Pr_req` при BW=10MHz, NF=3dB.
- Обновлён MAX-range пак: TAISYNC теперь явно помечен `mcs_id=bpsk_1_2`, `Pr_req` берётся из профиля.
- `tools/max_range_table.py`: добавлен параметр `--taisync-mcs` и подстановка `Pr_req` из профиля.

Приёмка:
- UI: MAX пресеты TAISYNC отображаются/применяются как раньше (без автозапуска).
- Headless: `python tools/max_range_table.py --taisync-mcs bpsk_1_2 ...` работает.
- Stage C: PASS (stable 2x + 3x).

---

## Sprint_18 (v2.20) — PRESETS: MAX RANGE (сравнительная матрица)

Фокус:
- Добавить пак пресетов **"MAX дальность"** для изделий: `ten4_gen4`, `taisync`, `xk_f35x`.
- Матрица сценариев:
  - **g2g** (земля↔земля) — h10↔h10;
  - **a2g** (земля↔БВС) — h=20/50/80/100/150/300 м (земля h10);
  - **a2a** (БВС↔БВС) — h=20/50/80/100/150/300 м.
- Числа X в пресетах должны соответствовать gate: `margin_eff>=0` + `Fresnel>=60%` при **M15** (FSPL).
- Добавить воспроизводимый headless инструмент `tools/max_range_table.py` (JSON/CSV) + docs `docs/MAX_RANGE_PRESETS.md`.

Приёмка:
- UI: для каждого изделия видна группа пресетов с префиксом "MAX дальность".
- UI: пресеты применяются без автозапуска расчёта.
- Headless: `python tools/max_range_table.py --out-json ... --out-csv ...` работает без Qt.
- Stage C: PASS (stable 2x + 3x).

Дальше (коротко):
- Sprint_19 (P1): довести паспортные цифры по реальным документам/измерениям (BW/MCS/SNRreq) и связать их с `Pr_req`/пресетами.

---

## Sprint_17 (v2.20) — PASSPORT/PRESET: Xingkaitech XK-F35x + паспортная сводка в UI

Фокус:
- Добавить изделие **Xingkaitech XK-F35x** как продукт: паспорт (`kashka/data/product_passports.json`) + миссионные пресеты (g2g/a2g/a2a) + детерминированный дефолт.
- UI (левая панель → Presets): сводка «Паспорт» берётся из `product_passports.json` (source of truth), а пресеты показываются вторым уровнем (сколько есть + какой дефолт).
- Шаблоны паспортов (для заполнения/актуализации): `kashka/templates/passport_taisync_example.json`, `kashka/templates/passport_xk_f35x_example.json`.

Приёмка:
- UI: в списке изделий есть `Xingkaitech XK-F35x`.
- UI: кнопка **Применить изделие** выбирает дефолтный пресет для выбранного изделия/сценария, без автозапуска расчёта.
- UI: строка «Паспорт» показывает диапазон частот и базовые ограничения (Ptx/RxSens) из `product_passports.json`.
- Compare: для `xk_f35x` (пока `incomplete=true`) паспорт даёт **WARN**, а не «ложный OK».
- Stage C: PASS (stable 2x + 3x).

Дальше (коротко):
- Sprint_18 (P1): довести «паспорт → корректные пресеты» под реальные документы/измерения (BW/MCS/SNRreq) + заготовить матрицу сценариев максимальной дальности (g2g/a2g/a2a по высотам).

---

## Sprint_16 (v2.20) — MAT-10/MAT-20: проверка математики + golden tests

Фокус:
- Добавить golden набор проверок математики (FSPL, inv_FSPL, calc_link контракт).
- Включить `tools/golden_math_check.py` в Stage C (fail-fast на дрейф формул/единиц).
- Актуализировать `docs/FORMULAS_VERIFIED.md` под реальную константу/реализацию; добавить `docs/MAT_MATH_AUDIT.md`.

Приёмка:
- `tools/golden_math_check.py` = OK (exit 0) внутри Stage C.
- `tools/mat_influence_check.py` = OK (exit 0) внутри Stage C.
- Stage C stable exit-gate: `GatePack_STABLE\qa_stage_c_2x.*` = 2/2 PASS.
- Stage C: `qa_stage_c_3x` = 3/3 PASS.

Дальше (коротко):
- Sprint_17 (P1): PASSPORT/PRESET — шаблон паспорта + реестр пресетов + Apply в UI (по актуализированному плану).

---

## Sprint_15 (v2.20) — MAT-00: матрица влияния параметров + gate-check

Фокус:
- Зафиксировать матрицу влияния параметров UI→core→outputs (что обязано менять KPI, что trace-only).
- Добавить Stage C шаг `tools/mat_influence_check.py` (fail-fast на «мертвых» полях).

Приёмка:
- `tools/mat_influence_check.py` = OK (exit 0) внутри Stage C.
- Переключение propagation model реально меняет Lpath/Pr/Margin на тестовом кейсе.
- Изменение Pr_req и RxLNA меняет FSPLmax/Margin (Pr при этом не меняется).
- `scenario`/`product_id` не влияют на математику (trace-only).
- Stage C stable exit-gate: `GatePack_STABLE\qa_stage_c_2x.*` = 2/2 PASS.
- Stage C: `qa_stage_c_3x` = 3/3 PASS.

Дальше (коротко):
- Sprint_17 (P1): PASSPORT/PRESET — шаблон паспорта + реестр пресетов + Apply в UI.

---

## Sprint_14 (v2.20) — HelpCenter: быстрый поиск по вкладке Tooltips

Фокус:
- Быстрый поиск работает не только в Glossary, но и во вкладке Tooltips: Ctrl+F, F3 (next), Shift+F3 (prev), кнопки Next/Prev/Clear.

Приёмка:
- HelpCenter → вкладка Tooltips: поисковая строка доступна, поиск находит совпадения и прыгает по ним.
- HelpCenter → вкладка Glossary: поведение не деградировало.
- Горячие клавиши: Ctrl+F фокусирует поиск (если вкладка не searchable — прыгает в Glossary); F3/Shift+F3 листают по активной вкладке.
- Stage C stable exit-gate: `GatePack_STABLE\qa_stage_c_2x.*` = 2/2 PASS.
- Stage C: `qa_stage_c_3x` = 3/3 PASS.

Дальше (коротко):
- Sprint_15 (P0): MAT-00 — матрица влияния параметров + gate-check (tools/mat_influence_check.py).

---

## Sprint_13 (v2.20) — HelpCenter: быстрый поиск по глоссарию + мини-легенда единиц

Фокус:
- Быстрый поиск по glossary внутри HelpCenter: Ctrl+F, F3 (next), Shift+F3 (prev), кнопки Next/Prev/Clear.
- Мини-легенда единиц dB/dBm/dBi в HelpCenter (RU/EN), без дрейфа локализации.

Приёмка:
- HelpCenter → вкладка Glossary: поисковая строка доступна, поиск находит термин и прыгает по совпадениям.
- Горячие клавиши: Ctrl+F фокусирует поиск; F3/Shift+F3 листают.
- Легенда единиц отображается внизу HelpCenter (RU/EN).
- Stage C stable exit-gate: `GatePack_STABLE\qa_stage_c_2x.*` = 2/2 PASS.
- Stage C: `qa_stage_c_3x` = 3/3 PASS.

Дальше (коротко):
- Sprint_14 (P2): быстрый поиск также по вкладке Tooltips.

---

## Sprint_12 (v2.20) — Help/GLOSSARY: единый словарь + "?" для ключевых параметров

Фокус:
- Единый glossary (single source of truth) для терминов/аббревиатур (RU/EN).
- Иконки "?" и терм-подсказки для Ptx/NF/SNRreq/Fade/k-factor/VSWR.
- Help→Tooltips: список подсказок включает эти поля и детальные Losses (VSWR).

Приёмка:
- UI: на указанных полях есть кнопка "?"; tooltip соответствует glossary (RU/EN).
- HelpCenter: вкладка Glossary отображает те же определения; вкладка Tooltips содержит NF/SNRreq/VSWR/k-factor + Loss VSWR.
- Stage C stable exit-gate: `GatePack_STABLE\qa_stage_c_2x.*` = 2/2 PASS.
- Stage C: `qa_stage_c_3x` = 3/3 PASS.

Дальше (коротко):
- Sprint_13 (P2): мини-легенда/справочник единиц (dB/dBm/dBi) в HelpCenter + быстрый поиск по glossary.

---

## Sprint_11 (v2.20) — Graph hover: края/zoom без клиппинга и без дублей

Фокус:
- Стабилизировать hover tooltip и crosshair на графике на краях и при сильном zoom.
- Исключить дубли hover/crosshair после реинициализации UI (SignalProxy cleanup).

Приёмка:
- UI: hover tooltip остаётся внутри видимой области на краях/при сильном zoom.
- UI: после reset UI/пересоздания окна нет дублей hover/crosshair.
- Stage C stable exit-gate: `GatePack_STABLE\qa_stage_c_2x.*` = 2/2 PASS.
- Stage C: `qa_stage_c_3x` = 3/3 PASS.

Дальше (коротко):
- Sprint_12 (P1): единый словарь аббревиатур (GLOSSARY) — иконки «?» для ключевых параметров (ptx/NF/SNRreq/Fade/k-factor/VSWR) + tooltips в таблице минимум FSPL/Pr/Margin/Losses (поддержка RU/EN).

---

## Sprint_10 (v2.20) — Status palette: единый источник правды + опциональная легенда в DOCX

Фокус:
- Унифицировать палитру статусов OK/WARN/FAIL в одном месте (UI Compare/Results, snapshot для DOCX, headless compare).
- Добавить опциональную легенду статусов в DOCX экспорты без влияния на QA по умолчанию.

Приёмка:
- UI: Compare/Results/Export используют одинаковые RGB для OK/WARN/FAIL.
- Headless compare: FAIL цвет совпадает с UI (нет дрейфа 210↔215).
- DOCX: легенда появляется только при `KASHKA_DOCX_STATUS_LEGEND=1`.
- Stage C stable exit-gate: `GatePack_STABLE\qa_stage_c_2x.*` = 2/2 PASS.
- Stage C: `qa_stage_c_3x` = 3/3 PASS.

Дальше (коротко):
- Sprint_11 (P1): Graph hover стабилизация (края/zoom без клиппинга и без дублей).

---

## Sprint_09 (v2.20) — WYSIWYG заливки статусов (OK/WARNING/FAIL) в report.docx (UI Export DOCX)

Фокус:
- UI Export DOCX (`report.docx`): встроенная WYSIWYG-таблица результатов должна сохранять фон статусов (OK/WARN/FAIL).
- Источник истины: snapshot `cell_bg` (как в bundle/report_table.docx), без ломки канонической таблицы (docx_check).

Приёмка:
- UI: Export DOCX содержит секцию «Таблица (как на экране)» и в ней ячейки Status/Статус имеют фон OK/WARN/FAIL.
- Stage C stable exit-gate: `GatePack_STABLE\qa_stage_c_2x.*` = 2/2 PASS.
- Stage C: `qa_stage_c_3x` = 3/3 PASS.

Дальше (коротко):
- Sprint_10 (P1): унифицировать палитру статусов (1 источник правды) + опциональная легенда OK/WARN/FAIL в DOCX без усложнения структуры.

---

## Sprint_08 (v2.20) — WYSIWYG заливки статусов (OK/WARNING/FAIL) в report_table.docx

Фокус:
- `report_table.docx`: экспортировать через `export_table_matrix_to_docx_wysiwyg()` с `cell_bg` для ячеек Status (палитра как в Compare).
- UI: Status-ячейки в Results Dock подсветить тем же фоном (оператор = экспорт).
- QA: не провоцировать регресс docx_check/compare_docx_check (заливка только в report_table.docx).

Приёмка:
- UI: после расчёта Status имеет фон OK/WARN/FAIL.
- Bundle ZIP: содержит `report_table.docx` с тем же фоном в ячейках Status.
- Stage C stable exit-gate: `GatePack_STABLE\qa_stage_c_2x.*` = 2/2 PASS.
- Stage C: `qa_stage_c_3x` = 3/3 PASS.

Дальше (коротко):
- Sprint_09 (P0): WYSIWYG заливки статусов в UI Export DOCX (встроенная таблица в `report.docx`) без дрейфа docx_check; затем — unify palette and legend.

---

## Sprint_07 (v2.20) — Унификация WYSIWYG экспортов (RU/EN + стиль)

Фокус:
- Унифицировать WYSIWYG-экспорты: RU/EN заголовки и оформление таблиц.
- `bundle/report_table.docx`: привести к тем же правилам, что и UI Export DOCX (язык не по title, а по snapshot матрицы).
- QA: не допустить дрейфа `docx_check`/`compare_docx_check` (Stage C без регресса).

Приёмка:
- UI/Services: `report_table.docx` синхронизирован по RU/EN заголовкам с UI и оформлен как паспортный отчёт (Device specs/Results).
- Stage C stable exit-gate: `GatePack_STABLE\qa_stage_c_2x.*` = 2/2 PASS.
- Stage C: `qa_stage_c_3x` = 3/3 PASS.

Дальше (коротко):
- Sprint_08 (P0): WYSIWYG-экспорт с заливками статусов (как в Compare) для `report_table.docx` + опциональное включение `results_table.csv`/`report_table.docx` в bundle ZIP (без ломки Stage C контракта).

---

## Sprint_06 (v2.20) — Таблица/Dock + экспорт DOCX = текущий вид (Rows↔Columns)

Фокус:
- Экспорт DOCX: включить WYSIWYG-таблицу результатов (как в Dock, включая Status) и отражать текущий вид Rows↔Columns.
- Трассируемость: зафиксировать View и Dock в meta-таблице DOCX.
- QA: сохранить каноническую таблицу Metric/Value/Unit (docx_check PASS), не ломать compare_docx_check.

Приёмка:
- UI: Export DOCX в режимах Rows/Columns содержит WYSIWYG-таблицу (с Status) + каноническую таблицу; файл открывается без ошибок.
- Stage C stable exit-gate: `GatePack_STABLE\qa_stage_c_2x.*` = 2/2 PASS.
- Stage C: `qa_stage_c_3x` = 3/3 PASS.

Дальше (коротко):
- Sprint_07 (P0): унификация WYSIWYG экспортов (RU/EN заголовки + единый стиль) + bundle/report_table.docx приводим к тем же правилам.

---

## Sprint_05 (v2.20) — Фидеры/потери: simple↔detailed, пресеты, traceability

Фокус:
- Привязать режим потерь (simple/detailed) и детальные параметры (кабель/длина/разъёмы/VSWR/extra) к core.LinkInputs, чтобы экспорт/CLI имели полную трассируемость.
- Профиль (JSON): сохранять/восстанавливать `losses.vswr` (иначе mismatch loss теряется при load).
- Расширить пресеты кабелей (engineering estimate @1 GHz).

Приёмка:
- UI: переключение Loss mode сохраняет ручную ΣL в simple и пересчитывает ΣL в detailed (на изменении частоты/длины/разъёмов/VSWR/extra).
- Save profile: в JSON есть `losses.vswr`; Load profile восстанавливает это значение.
- Export (DOCX/CSV/bundle): при detailed режиме присутствуют `Losses mode` + компоненты потерь (Cable/Connectors/VSWR/Mismatch/Extra).
- Stage C stable exit-gate: `GatePack_STABLE\qa_stage_c_2x.*` = 2/2 PASS.
- Stage C: `qa_stage_c_3x` = 3/3 PASS.

Дальше (коротко):
- Sprint_07 (P0): унификация WYSIWYG экспортов (RU/EN заголовки + единый стиль) + bundle/report_table.docx приводим к тем же правилам.

---

## Sprint_02 (v2.20) — UI/Parameters unit contract + validation hygiene

Фокус:
- Довести единицы/диапазоны ключевых полей левой панели.
- TxAmp/Ptx_PA: режимозависимые единицы (dB vs dBm) и подсказки; RU/EN синхронизация.

Приёмка:
- В UI при переключении PA mode суффикс TxAmp/Ptx_PA меняется dB↔dBm, tooltip соответствует режиму.
- Stage C stable exit-gate: `GatePack_STABLE\qa_stage_c_2x.ps1` = 2/2 PASS.
- Stage C: `qa_stage_c_3x` = 3/3 PASS.

Дальше (коротко):
- Sprint_03 (P0): «Параметры» — расширить валидацию по моделям (Hata ranges) как WARN (не блокировать), + подсказки в таблице минимум FSPL/Pr/Margin/Losses.

---

## Sprint_40 (v2.18) — UI tooltips for Plot range (Hmax/Hstep/Xmax)

Фокус:
- Довести «(?)» подсказки до блока графика: Plot Hmax / Plot Hstep / Plot Xmax.
- RU/EN синхронизация через единый glossary (без трогания математики).

Приёмка:
- В UI рядом с Hmax/Hstep/Xmax видны «?» кнопки; tooltip не пустой; клик открывает HelpCenter на нужном термине.
- Stage C stable exit-gate: `GatePack_STABLE\qa_stage_c_2x.ps1` = 2/2 PASS (на чистой распаковке).

Дальше (коротко):
- Sprint_41 (P1): расширить «(?)» на пресеты/сценарий (только UX, без математики).
- Sprint_42 (P1): расширить regression-check на Hata/COST231 (опорные значения + fail-fast).
- Sprint_43 (P2): график/таблица — устранить редкие дубли hover (safe-fix, без рефакторинга).

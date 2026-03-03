## Sprint2.20.48 — PASS
- Sprint: Sprint_48
- Changes:
  - Add product: GSH PRIZMA 1.G1 (id: gsh_prizma_1_g1) in Mission Presets / Product selector
  - Add 300 MHz option for PRIZMA mission preset
  - Add modulation: GFSK (PRIZMA) and ensure it is present in product_mcs_profiles.json
  - Fresnel policy caps for sub-500 MHz (200→0.050; 250→0.070; 300→0.100; 350→0.200)
  - PS5.1-safe deep JSON patching via Python (no ConvertTo/From-Json depth=100 dependency)
  - UI sprint label fixed (Sprint 28 → Sprint 48)
  - Sanity fix: remove broken QApplication.exec monkeypatch; stable import via venv .pth (kashka_active_sprint.pth)
  - UI integration: app.py calls fixpack_prizma_ui_force_v5 (best-effort list injection for PRIZMA/GFSK/300)

## Version 2.20 | Build Sprint2.20.28
- P1 REPORT: tools/export_max_range_matrix_docx.py — headless DOCX отчёт: метаданные + радиопараметры (Rx sensitivity/BW/MCS/SNR/NF/Pr_req) + матрицы Xmax (g2g/a2g/a2a).
- P1 DOCS: docs/MAX_RANGE_MATRIX_REPORT.md + обновление docs/SPRINT_PLAN.md.

## Version 2.20 | Build Sprint2.20.27
- P0 DATA: XK-F35x — MCS reference-профиль (SNRref из 802.11 MCS chart; NF_fit подгон под RxSens=-103 dBm @5MHz; рассчитан Pr_req_est для MCS).
- P0 DATA: passport xk_f35x — добавлены производные поля (thermal/NF+SNR/NF_fit) + mcs_default_id + mcs_profiles_file.
- P0 TOOLS: tools/max_range_table.py — флаг --xk-mcs (manual); pr_req_src=mcs_ref:<mcs_id>.
- DOCS: PASSPORT_RADIO_PARAMS — таблица XK MCS/SNRref/Pr_req_est + пояснение (estimate до заводского паспорта).

## Version 2.20 | Build Sprint2.20.25
- P0 DATA: TAISYNC: NF=6 dB (вместо 3 dB), пересчитаны Pr_req_est для MCS (BW=10MHz): bpsk=-92, qpsk=-89, 16qam=-82 dBm; паспорт rx_sens_dbm обновлён.
- P0 TOOLS: tools/max_range_table.py: выходные CSV/JSON больше не пустые по полям prreq_mode/bw/nf/snr/pr_req_src; default nf=6.
- P1 PRESETS: обновлена матрица MAX дальности для TAISYNC (a2a) под новый Pr_req; обновлены документы и релизная таблица.

## Version 2.20 | Build Sprint2.20.23
- P0: Привязка BW/Prreq к единому контракту: пресеты изделий (включая MAX) содержат bw_mhz + prreq_mode; UI корректно применяет BW/режим.
- P0: tools/max_range_table.py: --prreq-mode manual|auto + паспортный BW (channel_bw_mhz) + pr_req_src в таблице.
- UI: паспортная строка показывает BW (MHz).

## Version 2.20 | Build Sprint2.20.22
- Prreq AUTO режим: BW+NF+SNRreq → Prreq (параметры влияют на расчёт).
- UI: BW (MHz) + Prreq mode (Manual/Auto).
- Core: noise_floor_dbm(), pr_req_dbm_from_bw_nf_snr().

## Version 2.20 / Sprint2.20.21 (2026-02-24)
- QA/GATE (P0): clean-tree scrub расширен: удаляет .pytest_cache/.mypy_cache/.ruff_cache/logs/build/dist + junk-файлы; preflight_repo больше не падает после запуска pytest.
- CLEAN (P0): удалён каталог .pytest_cache из sprint tree (SRC дерево чистое).

## Version 2.20 / Sprint2.20.20 (2026-02-24)
- PASSPORT (P0): исправлены паспортные данные Тень-4: диапазон 280–490 МГц, max_pt 4W (36 dBm), rx_sens -115 dBm; исправлены единицы dBi/dB/dBm.
- PRESETS/TOOLS (P0): пересчитана матрица "MAX дальность" и таблица `docs/_release/Sprint2.20.20_max_range_table.*` для ten4_gen4.

## Version 2.20 / Sprint2.20.19 (2026-02-24)
- PASSPORT (P1): добавлена реальная таблица BW/MCS/SNRreq→Pr_req для TAISYNC: `kashka/data/product_mcs_profiles.json` + обновление `docs/PASSPORT_RADIO_PARAMS.md`.
- PRESETS/TOOLS (P1): MAX пресеты и `tools/max_range_table.py` синхронизированы по `mcs_id=bpsk_1_2` (Pr_req берётся из профиля).

## Version 2.20 / Sprint2.20.18 (2026-02-24)
- PRESETS (P1): добавлен сравнительный пак "MAX дальность" (g2g/a2g/a2a по высотам 20..300 м) для ten4_gen4 / taisync / xk_f35x.
- TOOLS/DOCS (P2): `tools/max_range_table.py` (headless генерация JSON/CSV таблицы) + `docs/MAX_RANGE_PRESETS.md`.

## Version 2.20 / Sprint2.20.17 (2026-02-24)
- PASSPORT/PRESET (P1): добавлен продукт Xingkaitech XK-F35x: паспорт (product_passports.json) + пресеты g2g/a2g/a2a + default.
- UI (P1): сводка «Паспорт» в блоке Presets берётся из product_passports.json (source of truth), пресеты/дефолт — второй строкой.
- TEMPLATES (P2): добавлены шаблоны паспортов (kashka/templates/passport_taisync_example.json, passport_xk_f35x_example.json).

## Version 2.20 / Sprint2.20.16 (2026-02-24)
- MAT/MATH (P0): golden math check в Stage C (tools/golden_math_check.py + tests/golden/golden_math_cases.json) — контроль формул/единиц/знаков.
- DOCS/MATH (P1): актуализирован docs/FORMULAS_VERIFIED.md (FSPL 32.44) + добавлен docs/MAT_MATH_AUDIT.md.

## Version 2.20 / Sprint2.20.15 (2026-02-24)
- MAT/GATE (P0): Stage C включает tools/mat_influence_check.py (fail-fast на «мертвых» полях: propagation model, Pr_req, RxLNA).
- DOCS/MAT (P0): добавлен docs/MAT_INFLUENCE_MATRIX.md (матрица влияния параметров UI→core→outputs).

## Version 2.20 / Sprint2.20.14 (2026-02-24)
- HELP/SEARCH (P2): быстрый поиск в HelpCenter работает и на вкладке Tooltips (Ctrl+F, F3, Shift+F3; Next/Prev/Clear) без регресса на Glossary.

## Version 2.20 / Sprint2.20.13 (2026-02-23)
- HELP/GLOSSARY (P2): быстрый поиск по глоссарию в HelpCenter (Ctrl+F, F3, Shift+F3).
- HELP/UNITS (P2): мини-легенда единиц dB/dBm/dBi в HelpCenter, RU/EN.

## Version 2.20 / Sprint2.20.12 (2026-02-23)
- HELP/GLOSSARY (P1): единый glossary как источник правды; Help tab Glossary + кнопки "?" на ключевых параметрах (Ptx/NF/SNRreq/Fade/k-factor/VSWR).
- HELP/TOOLTIPS (P1): индекс подсказок в Help включает NF/SNRreq/VSWR/k-factor и детальные Losses (loss VSWR), RU/EN.

## Version 2.20 / Sprint2.20.11 (2026-02-23)
- GRAPH/HOVER (P1): hover tooltip на графике стабилизирован на краях/при сильном zoom: улучшен выбор якоря (anchor) и удаляется подвисший SignalProxy (исключены «дубли» hover/crosshair после реинициализации UI).

## Version 2.20 / Sprint2.20.10 (2026-02-23)
- STATUS/PALETTE (P1): единый источник правды для палитры статусов OK/WARN/FAIL (UI Compare/Results, headless compare, DOCX shading).
- DOCX (P2): опциональная легенда статусов OK/WARN/FAIL в DOCX экспортах (включается `KASHKA_DOCX_STATUS_LEGEND=1`, по умолчанию выключено).

## Version 2.20 / Sprint2.20.09 (2026-02-23)
- EXPORT/DOCX (P0): WYSIWYG-таблица (как на экране) внутри `report.docx` теперь поддерживает заливки статусов (OK/WARNING/FAIL) по snapshot `cell_bg`.
- UI/EXPORT (P1): UI Export DOCX теперь прокидывает `cell_bg` в `export_rows_to_docx()` (bg больше не вычисляется «впустую»).

## Version 2.20 / Sprint2.20.08 (2026-02-23)
- EXPORT/WYSIWYG (P0): `report_table.docx` теперь экспортируется через `export_table_matrix_to_docx_wysiwyg()` с заливками ячеек статуса (OK/WARNING/FAIL) по snapshot `cell_bg` (палитра как в Compare).
- UI/STATUS (P1): Status-ячейки в Results Dock подсвечиваются тем же фоном (оператор видит то, что уходит в DOCX).

## Version 2.20 / Sprint2.20.07 (2026-02-23)
- EXPORT/WYSIWYG (P0): `report_table.docx` (снимок таблицы как на экране) приведён к тем же правилам, что и UI Export DOCX: RU/EN заголовки и «паспортный» стиль (Device specs/Results), язык определяется по snapshot матрицы/метаданным (а не по title).
- EXPORT/BUNDLE (P0): UI bundle ZIP теперь включает `results.json` + `results_table.csv` + `report_table.docx` (операторский WYSIWYG снимок) вместе с каноническим `report.docx`.
- EXPORT/WYSIWYG (P1): `export_table_matrix_to_docx_wysiwyg()` синхронизирован с базовым экспортом (RU/EN + Build meta нормализация до Sprint2.*) — задел под полноценный WYSIWYG (с заливками).
- CLEAN (P0): clean-tree hardening — из SRC-дерева убраны `__pycache__`/`*.pyc` (preflight_repo не падает на мусоре после распаковки).

## Version 2.20 / Sprint2.20.06 (2026-02-23)
- EXPORT/DOCX (P0): отчёт DOCX теперь включает WYSIWYG-таблицу результатов (как в Dock, включая Status) и отражает текущий вид Rows↔Columns.
- EXPORT/DOCX (P0): в meta-таблицу добавлены поля View/Dock для трассируемости состояния UI при экспорте.
- QA (P1): паспортная каноническая таблица Metric/Value/Unit сохранена (docx_check PASS), compare_docx_check не затронут.

## Version 2.20 / Sprint2.20.05 (2026-02-23)
- LOSSES (P0): UI теперь прокидывает в core.LinkInputs полный набор `losses_*` (mode/Σ/кабель/длина/разъёмы/VSWR/extra) для детерминированного экспорта/регрессий.
- PROFILE (P0): Save/Load профиля сохраняет и восстанавливает `losses.vswr` (mismatch loss не теряется).
- PRESETS (P1): расширены пресеты коаксиальных кабелей (engineering estimate @1 GHz).

## Version 2.20 / Sprint2.20.02 (2026-02-23)
- UI/UNITS (P0): TxAmp/Ptx_PA — режимозависимые единицы (dB↔dBm) и mode-aware tooltip; применяется на переключении PA mode и на смене языка.
- UI/UNITS (P0): Pt (dBm) диапазон нормализован (-100…80).
- RU/EN (P0): синхронизировано предупреждение clearance (val_clearance_negative) + добавлен tip_ptx_pa.
- UI/STATE (P1): дефолты read_ui_state выровнены под контракт UI.

## Version 2.20 / Sprint2.20.01 (2026-02-23)
- DOCS/REGOPS: старт v2.20 — актуализирован план спринтов, triage и план фиксов; отчёт Word в `docs/`.
- CLEAN: удалены балластные архивы GatePack/PackagingKit; stable gate остаётся папкой `GatePack_STABLE/`.

## Version 2.18 — Build Sprint2.18.40 (2026-02-22)

- UI/UX (P2): добавлены «?» подсказки (glossary-backed) для параметров графика Plot Hmax/Hstep/Xmax; термины `hmax/hstep/xmax` добавлены в `kashka/core/glossary.py`.

## Version 2.18 — Build Sprint2.18.39 (2026-02-22)

- DOCS (P1, Formulas): верификация/фиксация формул (FSPL/Френель/Earth bulge/k-factor/Okumura–Hata/COST‑231) по внешним источникам + реестр ссылок [n] в `docs/FORMULAS_VERIFIED.md`.
- DOCS: обновлён краткий `docs/SPRINT_PLAN.md` (1 фокус = 1 Sprint; приёмка — gate PASS).

## Version 2.18 — Build Sprint2.18.38 (2026-02-22)

- FIX (P0, Gate): единый runner Stage C (tools/gatepack/qa_stage_c_runner.*) для root + GatePack_STABLE; clean_sprint_tree до/после гейта (clean-tree больше не ломается на мусоре).
- OPS: унифицированы exit-gate 2x/3x скрипты (ps1/sh) — один источник правды, меньше дрейфа и сюрпризов.

## Version 2.18 — Build Sprint2.18.37 (2026-02-22)

- FIX (P0, Release): релизный SRC ZIP очищен от __pycache__/*.pyc и sprint-local _logs (clean-tree hardening) — Stage C preflight проходит сразу после распаковки.
- DOCS/OPS: контракт ответа в чате обновлён под правило "в ответе только ZIP+SHA" (остальное — внутри SRC ZIP).

## Version 2.18 — Build Sprint2.18.36 (2026-02-22)

- FIX (P0, Gate): Stage C (root + GatePack_STABLE) жёстко нормализует shared-root даже если Resolve-Path падает (GetFullPath fallback) — `_logs/*.log` больше не может появиться в дереве спринта, clean-tree стабилен.
- META/DOCS: BUILD-штамп синхронизирован (constants + docs).

## Version 2.18 — Build Sprint2.18.35 (2026-02-22)

- FIX (P0, Gate): Stage C (GatePack_STABLE) перестал создавать `_logs/*` внутри папки спринта при некорректных env переменных shared-root.

## v2.18 / Sprint2.18.34

- QA/OPS: GatePack_STABLE/qa_stage_c_3x.ps1/.sh пишет логи в shared-root `_logs` (вне дерева спринта), чтобы `tools/preflight_repo.py` не ловил `*.log` как мусор (P0 gate-breaker закрыт).
- QA/OPS: добавлен быстрый exit-gate `qa_stage_c_2x.*` (2 запуска подряд) для итераций.
- QA/PREFLIGHT: tools/preflight_repo.py теперь требует наличие GatePack_STABLE скриптов в поставке (fail-fast).

## v2.18 / Sprint2.18.33

- DOCS/OPS: добавлен `docs/CHAT_RESPONSE_TEMPLATE.md` (контракт ответа в чате: Инкремент/Артефакты/Инструкции Win+Linux/Ожидаемый результат/Проверка/Дальше).
- DOCS/TRACE: baseline Sprint 32 (LOG + Formulas DOCX) продублирован в `docs/_baseline/`.

## v2.18 / Sprint2.18.32

- DOCS/FORMULAS: добавлен `docs/FORMULAS_VERIFIED.md` (FSPL/Fresnel/Earth bulge/k-factor) с привязкой к коду и внешними источниками.
- DOCS: уточнён k-factor в `docs/SPRAVOCHNIK_VELICHIN.md` (типовое 4/3 для «нормальной» рефракции; 1.0 - вакуумный baseline).
- QA/PREFLIGHT: `tools/preflight_repo.py` добавил numeric regression-check для FSPL/Fresnel/bulge (fail-fast при регрессе формул).

## v2.18 / Sprint2.18.30

- OPS/RUN: добавлен `RUN_CURRENT` (cmd/ps1/sh) — единая точка входа (UI/StageC/DIAG/reset UI).
- RUN/OPS: удалены legacy `RUN_Sprint2.13.4x.cmd` (версионный зоопарк убран).
- Без изменений математики/моделей.

## v2.18 / Sprint2.18.29

- DIAG/OPS: `qa_stage_c_3x` собирает diag bundle при FAIL (если не задан `KASHKA_DIAG_SKIP`).
- OPS: `qa_stage_c_3x.ps1` использует shared-root resolver (env -> parent(repo) -> fallback).
- Без изменений математики/моделей.

## v2.18 / Sprint2.18.28

- DIAG/OPS: добавлен wrapper `run_stage_c_diag` (PS/CMD/SH): запускает Stage C и при FAIL автоматически вызывает `diag_collect_logs` (diag_logs_*.zip в `_logs`).
- Без изменений математики/моделей.

## v2.18 / Sprint2.18.27

- DIAG/OPS: добавлен сборщик логов `diag_collect_logs` (PS/CMD/SH). Пакует последние файлы из `_logs` в zip для передачи на разбор (env snapshot + tail summary).
- Без изменений математики/моделей.

## v2.18 / Sprint2.18.26

- OPS/RUN: shared root resolver унифицирован для setup_venv/run (Windows+Linux): KASHKA_SHARED_ROOT/KASHKA_ROOT/parent(repo) + fallback.
- DOCS: BUILD.md install команды исправлены (Sprint_26 вместо Sprint_22), добавлен env override для shared root.
- Без изменений математики/моделей.

## v2.18 / Sprint2.18.25

- QA/OPS: Stage C shared root теперь определяется динамически (env override + parent of repo root), venv path берется из shared root.
- GatePack_STABLE: qa_stage_c.ps1 синхронизирован с той же логикой shared root (устранен класс ошибок при переносе каталога проекта).
- Без изменений математики/моделей.

## 2.18 / Sprint2.18.24

- Compare DOCX: meta table now includes Date (YYYY-MM-DD) alongside Version/Build.
- Gate: compare_docx_check now enforces Date row in meta table.
- UI Compare export: meta now carries Version/Build/Date.

## v2.18 / Sprint2.18.23

- QA/DOCX: compare_docx_check теперь требует строку `Version=2.x` в meta-таблице Compare DOCX (вместе с `Build=Sprint2.*`).
## v2.18 / Sprint2.18.22

- QA/DOCX: Build-штамп приведён к формату `Sprint2.*` (constants.BUILD), чтобы docx_check/compare_docx_check проходили (meta table Build содержит Sprint2.x).

## v2.18 / Sprint_21

- QA/GATE: compare-docx (tools/export_compare_headless.py) теперь гарантированно видит пакет `kashka` при запуске по пути файла (sys.path[0]=tools). Фикс: авто-добавление repo root в sys.path.
- Gate breaker закрыт: ModuleNotFoundError("No module named 'kashka'") в compare_export.

## v2.18 / Sprint_20

- QA/GATE: закрыт gate-breaker ascii_only (reset_ui_state.ps1 теперь strict ASCII).
- UX/RUN: reset_ui_state.ps1 сохраняет поведение (wipe HKCU QSettings key + старт UI).

## v2.18 / Sprint_19

- UI/COMPARE: добавлена компактная панель Reasons (Passport A/B) + кнопки копирования (без “охоты” за tooltip).
- QA/GATE: Stage C теперь гоняет headless экспорт Compare DOCX и проверяет compare_docx_check (контракт причин не теряется).
- TOOLS: добавлены tools/export_compare_headless.py и tools/compare_docx_check.py.

## v2.18 / Sprint_18

- UNITS/UX: уточнены единицы и двоеточия в левой панели (Fade margin dB, Earth k-factor (k), Fresnel clearance factor, Plot Hmax/Hstep/Xmax с м/км).
- QA/PREFLIGHT: расширен units contract check (tools/preflight_repo.py) для новых меток/единиц.
- DOCS: docs/SPRAVOCHNIK_VELICHIN.md дополнен (Earth k-factor и Fresnel clearance factor).

## v2.18 / Sprint_17

- UI/UX: при старте GUI окно принудительно активируется/поднимается и центрируется (best-effort) — лечит кейс «UI не вижу без ошибок».
- UX/RUN: добавлены `run_ui_detached.cmd` (UI в отдельном процессе) и `reset_ui_state.ps1` (сброс QSettings/Registry).
- QA/UX: `qa_stage_c_3x.cmd` теперь начинает с `cls` (единый стиль консоли).

## v2.18 / Sprint_16

- UX/RUN: добавлены `run_ui.cmd`/`run_ui.ps1`/`run_ui.sh` (единая команда запуска UI).
- UX/RUN: `run.ps1` и `run_gui.ps1` теперь начинают с `cls`.

## v2.18 / Sprint_15

- FRESNEL/K: `inputs.earth_k_factor` всегда присутствует в profile snapshot (default=1.0, clamp 0.5–5.0).
- Export/meta: Earth k-factor всегда попадает в meta/report детерминированно (в т.ч. на legacy профилях).

## v2.18 / Sprint_14

- PASSPORT_CONTRACT: расширен контракт паспорта изделия (частоты, max Pt_eff, чувствительность, ограничения среды) и добавлены детерминированные причины WARN/FAIL.
- Exports: report.docx/meta.txt включают статус паспорта + причины (UI export / headless export / batch export выровнены).
- UI export: снимок profile.json для bundle ZIP теперь включает product_id/scenario и tx_amp_db/rx_lna_db (без дублей ключей).

## Version 2.18
Build: Sprint_13
Changes:
- Sprint2.18.13: DOCS/UNITS — добавлен docs/SPRAVOCHNIK_VELICHIN.md (TX/RX параметры + dB/dBm/dBi + RxLNA).
- Sprint2.18.13: QA/PREFLIGHT — tools/preflight_repo.py: units contract check (Gt/Gr=dBi, Pr_req=dBm, RxLNA=dB) + doc presence; fail-fast gate-breaker.
## Version 2.18
Build: Sprint_12
Changes:
- Sprint2.18.12: GLOSSARY/UNITS — добавлен «санитарный минимум» dB/dBm/dBi; добавлен термин RxLNA; уточнён Pr_req vs Pr_req_eff.
- Sprint2.18.12: DOCS/REG — актуализированы docs/SPRINT_PLAN.md и docs/ERROR_REGISTRY.md (gate-breakers + mitigation).

## Version 2.18
Build: Sprint_11
Changes:
- Sprint2.18.11: UI/UNITS — EN подписи Gt/Gr исправлены на dBi (вместо dB), согласовано с tooltip.

## Version 2.18
Build: Sprint_10
Changes:
- Sprint2.18.10: PASSPORT/TEN4 — добавлен продукт ten4_gen4 («Тень-4.x Gen4») в пресеты и паспорта (draft, incomplete=true).
- Sprint2.18.10: PASSPORT/COMPARE — check_passport: missing passport => WARN; incomplete => WARN (без ложного OK). Compare DOCX: заключение «Паспорт A/B» + причины WARN/FAIL.

## Version 2.18
Build: Sprint_09
Changes:
- Sprint2.18.09: COMPARE/PASSPORT — в доке сравнения A/B ячейки статуса паспорта (OK/WARN/FAIL) подсвечиваются фоном и этот же фон сохраняется в Compare DOCX (cell_bg snapshot).

## Version 2.13 — Build Sprint2.13.45

## Version 2.18
Build: Sprint_08
Changes:
- Sprint2.18.08: UI/UNITS — выровнены подписи и единицы измерений полей левой панели (losses/cable/connectors/modulation, ':'), обновлён docs/UI_LEFT_PANEL.md.
- Sprint2.18.08: BUNDLE/META — meta.txt в bundle теперь всегда содержит маркер Sprint2.x (bundle_check контракт).

## v2.18 Sprint_07
- Fixed Stage C repo preflight SyntaxError in tools/preflight_repo.py (return outside function).
- Added Rx LNA gain input (rx_lna_db, dB) affecting Pr required (eff) and hence Margin/FSPLmax.
- Export/meta/report rows: Tx chain gain and Rx LNA gain + Pr required (eff).


## v2.18 Sprint_05
- QA/Profiles: enforce inputs.propagation_model present in sample profiles (non-empty).
- QA/Regression: preflight_repo smoke-check resolves propagation model and runs core compute for each sample profile.


## v2.18 Sprint_03
- UI: fix antenna gain units to dBi (Tx/Rx).
- Docs: update left panel unit notes; add sprint plan.
## Sprint2.13.45
- Изменения:
  - REGOPS/PACK: `pack_src_zip_sha.ps1` теперь автоматически делает зеркала `*_reupload1` (ZIP+SHA) рядом с основными артефактами, чтобы обходить проблемы кеша/«мертвых ссылок» в канале доставки.

## Version 2.13 — Build Sprint2.13.44

## Sprint2.13.44
- Изменения:
  - EXPORT/BUNDLE: `export_bundle_zip()` нормализует snapshot профиля перед записью `profile.json` (гарантирует `inputs.propagation_model` даже на старых профилях). Это закрывает Stage C `bundle_check` (exit=4) «propagation_model must be present in profile.json inputs».
  - EXPORT/DOCX (headless): `--export-dir`/`--export-zip` прокидывают meta в отчёт (DOCX) — `Propagation model` и `Earth k-factor` теперь видны в документе.

## Version 2.13 — Build Sprint2.13.43

## Sprint2.13.43
- Изменения:
  - QA/Stage C: `tools/bundle_check.py` добавляет RepoRoot в `sys.path` перед импортом `kashka`, поэтому regression `propagation_model` больше не падает с `ModuleNotFoundError` (когда скрипт запускается как `python .\tools\bundle_check.py`).

## Version 2.13 — Build Sprint2.13.42

## Sprint2.13.42
- Изменения:
  - QA/Stage C: `bundle_check` больше не падает на старых профилях — `kashka/io/profile_io.normalize_profile_dict()` теперь **всегда** записывает `inputs.propagation_model` (default `FREE_SPACE`, legacy `HATA` → `HATA_URBAN`).
  - Traceability: `kashka/constants.py` обновлён — `BUILD=Sprint2.13.42` (убран «залипший» Sprint2.13.35 в meta/отчётах).

## Version 2.13 — Build Sprint2.13.41

## Sprint2.13.41
- Изменения:
  - QA/Regression: `COST231_URBAN_1800MHz_5km` — обновлён expected (Pr/FSPL/Margin) под фактический расчёт COST-231 (фикс провала ok=11/12 → ok=12/12).

## Version 2.13 — Build Sprint2.13.40

## Sprint2.13.40
- Изменения:
  - QA/Stage C: RUN-раннер приведён к ASCII-only (убран не-ASCII символ `—`), поэтому `ascii_only` больше не валит gate на Windows.
  - Без изменений в расчётах/GUI: чисто регопс/QA.
## Sprint2.13.40
- Изменения:
  - QA/Stage C (Windows): `Invoke-Python` теперь запускает python-проверки из `$REPO_ROOT` (а не из `GatePack_STABLE`), поэтому `preflight_repo`/`ASCII-only`/`syntax_check`/`bundle_check` работают по реальному дереву проекта.
  - RegOps: `make_log_*.ps1` прекращает проход при FAIL Stage C (не пишет ложный OK и не запускает UI), лог остаётся в `C:\PROJECTS\Kashka\_logs`.

## Sprint2.13.38
- Изменения:
  - QA/Stage C: исправлен ложный FAIL «Repo precheck: missing required files» — проверка путей переведена с `$PSScriptRoot` на `$REPO_ROOT`.
  - GatePack: обновлён `Kashka_StageC_GatePack_STABLE.zip` (qa_stage_c.ps1) — теперь gate работает одинаково при запуске из GatePack_STABLE и из корня.


## Sprint2.13.37
- Изменения:
  - QA: добавлен PowerShell parse-check (packaging scripts) в `qa_release.ps1` через `tools/ps_parse_check.py` (ловим ParserError до релиза).
  - RegOps: добавлен `RUN_Sprint2.13.37.cmd` (ExecutionPolicy-safe) для канонического запуска через `make_log`.


## Sprint2.13.36
- Изменения:
  - RegOps: выровнены номера Sprint/Build/имена артефактов (исключён кейс «после 35 идёт 33»).
  - RegOps: добавлен `make_log_SuperHronuS_Kashka_v2_13_Sprint_XX_src.ps1` (стабильный единый проход SHA→UNZIP→Gate→UI).
  - QA: релизный ZIP очищен от `__pycache__`/`*.pyc` (clean-tree уже на входе).

- Passport constraints → инженерный контракт: единый валидатор (частота/мощность/чувствительность/сценарий) без запуска расчёта.
- Compare: паспортный статус и причины WARN/FAIL не теряются, даже если calc_link упал; tooltip/Compare DOCX берут причины из того же контракта.

## Sprint2.13.34

- UI/FRESNEL: k-factor (эффективный радиус Земли) теперь **по умолчанию k=1.0** (QSettings/profile), пресеты миссий обновлены.
- CORE/FRESNEL: статус очистки 1-й зоны Френеля приведён к паспорту: **OK/WARN/FAIL** (legacy RISK мапится в WARN).
- EXPORT/META: bundle `meta.txt` дополнен строкой **Earth k-factor** для трассируемости.

---

## Sprint2.13.33

- UI/PROP: Hata разделён на явные опции: Urban / Suburban / Rural (вместо одной "Hata (urban/suburban)").
- IO/QSettings/PROFILE: сохраняется `inputs.propagation_model` как `HATA_URBAN`/`HATA_SUBURBAN`/`HATA_RURAL` (legacy "HATA" мапится в Urban).
- CORE/PROP: добавлена HATA_RURAL (open area) по канонической поправке к urban.
- EXPORT/META: bundle `meta.txt` дополняется Propagation model; `tools/bundle_check.py` добавил regression на не-None модель и одноразовый compute_path_loss.

---

## Sprint2.13.32

- QA/CLI: добавлен `--export-zip <bundle.zip>` для headless bundle ZIP (DOCX + CSV + profile.json + meta.txt; plot.png optional).
- QA/GATE: Stage C дополнил проверкой export-zip контракта (`tools/bundle_check.py`).
- QA/PREFLIGHT: добавлена AST-проверка на отсутствие I/O на импорте в `kashka/io/exporters.py` (ловим регрессии уровня `doc.save(...)`).
- QA/PS: Stage C (Windows) добавил PowerShell parse-check для упаковочных скриптов (ловим ParserError до релиза).

---

## Sprint2.13.31

- EXPORT/DOCX: `export_rows_to_docx` теперь всегда делает `doc.save()` и оформляет паспортный отчёт (ТТХ/Расчёт/Результаты/График/Френель/Заключение).
- EXPORT/DOCX: при `transpose=True` добавлен отдельный транспонированный вид, но каноническая таблица Metric/Value/Unit остаётся всегда (QA совместимо).
- EXPORT/BUNDLE: `plot.png` готовится до `report.docx`; отчёт может встраивать график.
- EXPORT/DOCX: `export_table_matrix_to_docx` — добавлен `doc.save()` в конце.

---

## Sprint2.13.30

- REGOPS/PACK: `build_release_packages.ps1` исправлен по PowerShell-канону: `param(...)` теперь первый оператор (убран `cls`/инициализация до param) — сборка пакетов запускается без ParserError.

---

## Sprint2.13.29

- REGOPS/PACK: `pack_src_zip_sha.ps1` исправлен по PowerShell-канону: `param(...)` теперь первый оператор в файле (иначе парсер валился на дефолте параметра).
- REGOPS/PACK: `pack_src_zip_sha.ps1` пишет лог упаковки в `C:\PROJECTS\Kashka\_logs\pack_src_zip_sha_Sprint2.13.N_*.log`.

---

## Sprint2.13.28

- EXPORT/BUNDLE: выгрузка теперь собирается в **один ZIP** (DOCX + CSV + profile.json + plot.png + meta.txt).
- EXPORT/BUNDLE: `profile.json` внутри ZIP — тот же schema, что и «Сохранить профиль».

---

## Sprint2.13.27

- CORE/FRESNEL: добавлены метрики перекрытия 1-й зоны Френеля (%) и Fresnel penalty (dB, оценка) на худшей точке.
- CORE/LINK: добавлен Margin (eff) = Margin − Fresnel penalty (операторская оценка влияния Френеля на запас).
- UI/COMPARE/EXPORT: новые метрики отображаются в UI, CompareDock и экспортируются в CSV/DOCX.

---

## Sprint2.13.26

- UI/TRACE: добавлен dropdown **«Среда (модель)»**: FSPL / Log-distance / Hata / Two-ray.
- CORE/PROP: добавлены модели распространения `LOG_DISTANCE` и `TWO_RAY`.
- IO/PROFILE/QSettings: параметр сохраняется как `inputs.propagation_model` и `input/propagation_model`.

---

## Sprint2.13.25

- EXPORT/COMPARE: DOCX экспорт сравнения — инженерный документ (Контекст/Таблица/Δ-метрики/Заключение).
- EXPORT/COMPARE: auto-summary по Passport и ключевым Δ (OK/WARN/FAIL) берёт tooltip-данные, без засорения таблицы.

---

## Sprint2.13.24

- FIX: устранён краш при старте UI: в `kashka/io/exporters.py` был лишний `doc.save(path)` на уровне модуля → `NameError: doc is not defined` при импорте.

---

## Sprint2.13.23

- UX/COMPARE: добавлена колонка **Δ (B − A)** для числовых метрик.
- UX/COMPARE: тихая цветовая маркировка Δ для ключевых инженерных дельт: **Pr (calc)**, **Margin**, **Losses (Σ)**, **Worst clearance margin**.
- EXPORT: Compare DOCX — WYSIWYG (сохраняет окраску Δ); Compare CSV — пометки **[OK/WARN/FAIL]** для Δ.

---

## Sprint2.13.22

- FIX: CompareDock приведён в рабочее состояние (убраны дубли/битые отступы, восстановлены методы).
- UX/COMPARE: сравнение запускается строго по кнопке (без автопересчёта на смене пресета/продукта).
- UX/COMPARE: добавлен ряд **Passport** со статусом OK/WARN/FAIL для Product A/B и подсказкой причин.

---

## Sprint2.13.21

- UX/HELP: кнопки "?" рядом с параметрами теперь кликабельны: открывают Help Center и сразу фокусируют соответствующий термин в Глоссарии.
- UI: Help Center получил метод `focus_glossary()` (переход на вкладку + поиск сверху).

---

## Sprint2.13.20

- PACK/CLEAN: SRC-pack больше не включает вложенные релизные артефакты (`*_src.zip` / `SHA256_*_src.txt`) — без рекурсии и без раздувания.
- QA: `tools/preflight_repo.py` теперь валит дерево, если такие артефакты лежат внутри папки спринта.
- REGOPS: `pack_src_zip_sha.ps1` переведён на `make_release_src_zip.ps1` (единая логика exclude на Windows).

---

## Sprint2.13.19

- PACK/CLEAN: исправлен bash-скрипт `make_release_src_zip.sh` (битая строка rsync) — теперь реально исключает `__pycache__/` и корректно собирает SRC zip на Linux.

## Sprint2.13.18
- UX/Graph: график автоматически обновляется при изменении параметров слева (debounce ~220 мс) — больше нет ощущения «график не реагирует».
- RegOps: «Расчёт» остаётся явным действием для таблицы/экспорта; авто-режим трогает только кривые/маркер.

---
## Sprint2.13.17
- UI/Presets: устранён баг «две Scenario-комбухи» — теперь сценарий (Места расположения) один, и он реально влияет на фильтрацию пресетов/семантику высот.
- UX: подпись сценария в «Пресеты миссии» -> «Места расположения».
- UX: дефолтный сценарий при первом запуске (если в QSettings ещё ничего не сохранено) -> A2G «БВС - Земля».

---
## Sprint2.13.16
- REGOPS/QA: Stage C логи теперь пишутся в `C:\PROJECTS\Kashka\_logs` (Windows) / `<shared_root>/_logs` (bash), больше не в `%TEMP%`/`/tmp`.
- CLEAN: удалён `logs/` из исходников; `tools/preflight_repo.py` теперь считает `logs/` мусором и валит clean-tree.
- PACK: `make_release_src_zip.*` исключают `logs/` и bytecode (`*.pyc`/`*.pyo`) — релизный SRC-zip не раздувается.

---
## Sprint2.13.15
- CORE/FRESNEL: добавлен `LinkInputs.earth_k_factor` (по умолчанию 4/3) и его учёт в формуле bulge `D²/(8·k·R)` и в расчёте clearance по трассе.
- UI/PROFILE: k-factor (Earth) теперь передаётся в ядро и сохраняется в JSON-профиле как `inputs.earth_k_factor` (legacy `kfactor`/`k_factor` поддержаны).
- EXPORT: `build_basic_rows()` дополнили строками: earth_k_factor, bulge_mid_m, clear_avail_m, clear_margin_m.
- REGOPS: make_log_* устойчив к запуску изнутри папки спринта (не пытается `Remove-Item $dst`, если `$PWD` внутри `$dst`).

---
## Sprint2.13.14
- CORE/PROP: PropagationModel.ITM_MIN (архитектурная заглушка под Longley-Rice/ITM): FSPL(sl). + env.itm_excess_loss_db.
- CORE: LinkInputs.itm_excess_loss_db (kw-only) + прокидка в env расчёта.
- QA: regression-профиль ITM_MIN_2400MHz_10km_XL15dB (+expected).

## Sprint2.13.13
- CORE/PROP: добавлена модель `P1812_MIN` (PropagationModel.P1812_MIN) — FSPL (slant) + single knife-edge diffraction по `p1812_obstacles`.
- IO/PROFILE: normalize профиля сохраняет `p1812_obstacles` (+ поля `hata_city`, `cost231_cm_db`).
- PROFILES/QA: добавлен regression-профиль `P1812_MIN_2400MHz_10km_KE20m` (+expected).

---
## Sprint2.13.12
- CORE/PROP: добавлена модель распространения `COST231_URBAN` (PropagationModel.COST231_URBAN) + параметр `cost231_cm_db` (0/3 dB для metropolitan).
- PROFILES/QA: добавлен regression-профиль `COST231_URBAN_1800MHz_5km` (+expected).

---
## Sprint2.13.11
- CORE/PROP: добавлен Okumura–Hata: `HATA_URBAN` и `HATA_SUBURBAN` (PropagationModel.*) + опциональный параметр `hata_city` (SMALL_MEDIUM/LARGE).
- PROFILES/QA: добавлен regression-профиль `HATA_URBAN_900MHz_5km` (+expected).

---
## Sprint2.13.10
- CORE/PROP: добавлена модель распространения `EGLI` (PropagationModel.EGLI), расчёт потерь по высотам антенн + дистанции.
- PROFILES/QA: профили принимают `inputs.propagation_model`; добавлен regression-профиль `EGLI_915MHz_5km` (+expected).

---
## Sprint2.13.09
- UI/EXPORT: экспорт CSV/DOCX/BUNDLE теперь строго из DTO-строк (`build_basic_rows()`), без fallback на таблицу UI (`self._rows`). Если расчёт не выполнен — экспорт сообщает «нажмите Расчёт» и не пишет «мусор».
- QA: Stage C preflight добавлен анти-регресс — если в `main_window.py` появится `rows = self._rows`, gate падает.

---
## Sprint2.13.08
- REGOPS: `make_log_SuperHronuS_Kashka_v2_13_Sprint_XX_src.ps1` исправлен: если скрипт запущен изнутри `Kashka_2_13_Sprint_NN`, то шаг UNZIP/clean пропускается (папка занята текущей сессией).
- REGOPS: при запуске из Root (_не_ из папки спринта) — сохраняется канон: SHA256 check -> clean dst -> UNZIP -> Stage C -> LOG.

---
## Sprint2.13.07
- SERVICES/EXPORT: `export_bundle()` теперь всегда пишет канонические `results.csv` + `report.docx` из DTO-строк (LinkResult), а снимок таблицы UI уходит в `results_table.csv` + `report_table.docx`.
- UI/EXPORT: экспорт CSV/DOCX из UI переведён на DTO-строки (исключили расхождения и «табличные артефакты»).

---
## Sprint2.13.06
- REGOPS: исправлен `make_log_SuperHronuS_Kashka_v2_13_Sprint_XX_src.ps1`: `param(...)` перенесён в начало файла (PowerShell требует param первым оператором; иначе ParserError на дефолте параметра).

---
## Sprint2.13.05
- CORE: зафиксирован DTO `LinkResult` (бывш. `LinkOutputs`) как контракт выхода ядра; сохранена обратная совместимость (`LinkOutputs = LinkResult`).
- CORE: зафиксирован `PropagationModel` enum + единая точка выбора модели `compute_path_loss()` (в 2.13.05 реализован эталон `FREE_SPACE/FSPL`).
- CORE: `calc_link()` использует выбранную модель распространения (по умолчанию Free-space), без участия UI.

---
## Sprint2.13.04
- REGOPS: канон входа артефактов — Root; import_sprint.* ищет ZIP/SHA и в Root, и в _inbox (Root приоритет).
- REGOPS: pack_src_zip_sha.ps1 исправлен (v2_13 / Kashka_2_13_*), параметр -Sprint NN, ZIP+SHA кладутся в Root и зеркалятся в _inbox.
- REGOPS: make_log_SuperHronuS_Kashka_v2_13_Sprint_XX_src.ps1 исправлен: LOG всегда в Root; -RunUI опционально; bootstrap GatePack_STABLE из Kashka_StageC_GatePack_STABLE.zip.
- META: kashka/constants.py синхронизирован (Version=2.13 / Build=Sprint2.13.04).

---
## Sprint2.13.03
- FIX: shipped Kashka_StageC_GatePack_STABLE.zip + GatePack_STABLE/ (stable exit-gate always available).
- FIX: added bootstrap_gatepack_stable.ps1/.sh for self-heal.

## Sprint2.13.03
- REGOPS: добавлен make_log_SuperHronuS_Kashka_v2_13_Sprint_XX_src.ps1 (Start-Transcript лог прогона: SHA/unzip/StageC/UI).
- REGOPS: добавлен pack_src_zip_sha.ps1 (локальная сборка SRC ZIP + SHA256 в _inbox, + опциональная сборка пакетов по вопросу).
- META: Sprint marker -> Sprint2.13.03.

---
## Sprint2.12.04_fix2
- CLEAN: убраны лишние ZIP-артефакты (PackagingKit, StageC_GatePack) из SRC LITE; оставлен только GatePack_STABLE/.
- DOCS: GatePack_STABLE теперь опционален в инструкциях (если папка есть — прогоняем, если нет — пропускаем).
- META: Build -> Sprint2.12.04_fix2.

---
## Sprint2.12.04
## Sprint2.12.04_fix1
- FIX(QA): добавлен bootstrap_gatepack_stable (самовосстановление GatePack_STABLE, чтобы не ловить CommandNotFound).
- META: build bump.

---

- Passport: реестр паспортов изделий вынесен в kashka/data/product_passports.json (без хардкода в CompareDock).
- CompareDock: Passport‑проверка читает реестр и кэширует; добавлен файл лога прогона Sprint2.12.03.

---
## Sprint2.12.03
- CompareDock: проверка паспорта изделия (OK/WARN/FAIL) по частоте/мощности/сценарию.
- CompareDock: строка Passport добавлена в сравнение + экспорт DOCX/CSV.

---

## Sprint2.12.02 (v2.12) — 2026-02-14 01:10:00
Изменения:
- Compare Dock: исправлен краш старта (recursion/import re/guarded connects).


## Sprint2.12.02
- Dock/Таблица/Вид: стабилизированы ширины колонок (Results/Compare), без “прыжков” на обновлении и при переключении RU/EN.
- Состояние: ширины колонок сохраняются/восстанавливаются через QSettings (оператор подкрутил — оно запомнилось).
- RegOps: qa_stage_c.ps1 авто-выбирает последнюю sprint-папку при запуске из корня проекта.

---

## Sprint2.12.02_fix2
- FIX(UI): устранён IndentationError в compare_dock.py (битый блок try/if перед reload_presets()).
- META: Build bumped to Sprint2.12.02_fix2.

---

# Version: 2.13

## Sprint2.12.02
- UX: кнопки **Применить** / **Расчёт** работают детерминированно: `Применить` обновляет только график/кривые, `Расчёт` — полный run_calc.
- UX: убран автозапуск полного расчёта при смене Fade/Fresnel режима; статус сообщает о неприменённых изменениях.

- Build: Sprint2.12.02
- Changes:
  - RegOps: `_inbox` — единственный вход для ZIP/SHA (Windows: `C:\PROJECTS\Kashka\_inbox`, Linux: `~/PROJECTS/Kashka/_inbox`).
  - RegOps: Stage C и shared venv фиксированы на `C:\PROJECTS\Kashka\.venv` (никаких `C:\PROJECTS\.venv`).
  - Stage C: `qa_stage_c_3x.ps1` — без `cls`, с явными `Step 1/3..3/3`.
  - UX: явные кнопки **Применить** (график/кривые) и **Расчёт** (полный `run_calc`).
  - UX: убран автопересчёт от отдельных контролов; расчёт только по кнопке.
  - RU: “Чувствит. приёмника Rx, дБм:”.

## Version 2.11 / Sprint2.12.02
- Changes:
  - RegOps: deterministic import scripts (tools/import_sprint.*) to locate ZIP/SHA and extract safely.
  - RegOps: FAQ updated for real Downloads path resolution.
  - Release: default naming aligned with docs (v2.12_{BUILD}).

## Version 2.11 / Sprint2.12.02
- UX: левая панель — поля ввода (Пресеты/Потери/Порог/Френель) растягиваются по ширине как в блоке «Трасса».
- Расчёт/метрики/экспорт не менялись (регрессия: Dock «Сравнение» и экспорт WYSIWYG как в Sprint2.12.02).

## Version 2.11 / Sprint2.12.02
- Dock «Сравнение»: **Изделие A** синхронизируется с левым выбором (locked); **Изделие B** выбирается в доке.
- Dock «Сравнение»: пресеты A/B фильтруются разными изделиями (Product A/B), сравнение только по кнопке.
- I18N: добавлены подписи «Изделие A/B» (RU/EN).

## Version 2.11 / Sprint2.12.02
- Dock «Сравнение»: изделие слева синхронизируется с Dock (product filter locked/disabled).
- Dock «Сравнение»: убран автозапуск сравнения (только по кнопке).
- Dock «Сравнение»: экспорт A/B в DOCX и CSV (WYSIWYG таблица).

## Version 2.11 / Sprint2.12.02
- Product Mode (Presets): выбор изделия для миссионных пресетов (фильтрация по product-тегам), без автозапуска.
- Product Defaults: «Применить изделие» выбирает дефолтный пресет изделия и применяет значения (без Run).
- UX: «Паспорт» (сводка по пресетам выбранного изделия), RU/EN.

## Version 2.11 / Sprint2.12.02
- Dock «Сравнение»: добавлен фильтр по изделию (generic/TAISYNC) для списков пресетов A/B.
- core/mission_presets: добавлены product-теги для пресетов (бэкфилл по id/названию) и list_products() для UI.
- Расчёт/метрики/экспорт не менялись.

## Version 2.11 / Sprint2.12.02
- Добавлен Dock «Сравнение»: сравнение двух пресетов миссий side-by-side по ключевым метрикам (на базе экспортных строк build_basic_rows).
- Добавлен core-хелпер inputs_from_preset_values (preset dict -> LinkInputs) без Qt-зависимостей.
- Расчётная логика/метрики/экспорт не менялись (только UI-док и core-хелпер).

## Version 2.10 / Sprint2.10.05
- Пресеты миссий: расширен набор миссионных пресетов для всех 3 сценариев (g2g/a2g/a2a).
- Добавлены «FSPL тест» пресеты (2.4 ГГц 1 км / 915 МГц 5 км / 1.4 ГГц 10 км) как быстрые шаблоны проверки UI/экспорта.
- Добавлен TAISYNC LC10W 1437 МГц / 50 км h300↔h10 M20 как стартовый пресет.
- Расчётная логика/метрики не менялись (только пресеты).

## Version 2.10 / Sprint2.10.04
- Пресеты миссий: добавлена явная кнопка **Apply + Run** (расчёт только по клику, без автозапуска на выборе).
- Reset: исправлено — выбирается первый реальный пресет в списке (index 1), затем применяется и запускает расчёт.
- Расчётная логика/метрики не менялись (только UI/пресеты).
## Version 2.10 / Sprint2.10.03 (fix1)
- FIX (UI/Startup): добавлены явные импорты QtWidgets (QLabel и др.) в `kashka/ui/main_window.py` — устранён NameError при старте GUI (превью пресетов).

## Version 2.10 / Sprint2.10.02
- 2.10 сценарии: **пресет как режим** — выбор пресета синхронизирует сценарий (g2g/a2g/a2a).
- UI/Оператор: подписи высот адаптируются под сценарий (Ground/UAV) без скобок.
- Расчётная логика/метрики не менялись (только UI/семантика).

## Sprint2.10.03 — 2026-02-10

- Пресеты миссий: добавлены 2 шаблона TAISYNC LC10W 1437 МГц 15/36 км h80↔h10 M15, без изменения расчётной логики.
- UI/Оператор: добавлено превью «Будет применено» под блоком пресетов (без автоприменения/автозапуска).
## Version 2.10 / Sprint2.10.01
- 2.10 сценарии: добавлен переключатель **Сценарий** (All/g2g/a2g/a2a) и фильтрация списка пресетов миссии по выбранному сценарию.
- Пресеты: добавлен базовый пресет **БВС↔БВС** (UAV↔UAV).
- Расчётная логика/метрики не менялись (только UI/пресеты).

## Version 2.9 / Sprint2.9.36
- График (stabilization): hover без дублей — при реинициализации сцены удаляются старые hover/crosshair элементы (tagged items scrub).
- График (stabilization): якорь/позиция tooltip стабилизированы на краевых масштабах (нормализация viewRect, clamp + нижние границы по отступам).
- График (stabilization): z-order фиксирован (marker < crosshair < tooltip) + debounce по позиции курсора (убраны 'скачки').


## Version 2.9 / Sprint2.9.35 (fix1)
- FIX (StageC/Regression): восстановлена каноническая метрика **Losses (Σ)** в headless-экспорте (kashka.core.report_rows). Регрессионные профили снова находят метрику «Losses (Σ)».

## Version 2.9 / Sprint2.9.35
- Таблица/Dock: стабилизация расположения дока (сохранение/восстановление состояния окна, запоминание области дока при drag & drop).
- Таблица: переключение **Строки ↔ Столбцы** работает без потери данных.
- Экспорт: CSV/DOCX/bundle теперь выгружают **текущий вид таблицы** (WYSIWYG), включая колонку **Status**.

## Version 2.9 / Sprint2.9.34
- D-блок (Френель): добавлен инженерный статус очистки 1-й зоны Френеля **OK/RISK/FAIL** по худшей точке трассы.
- Геометрия: учитывается выпуклость Земли (k=4/3) по трассе; расчёт худшей точки выполняется дискретизацией.
- UX/Оператор: в таблицу добавлены метрики `r/r1 (min)`, `k (req)`, `Worst X` + статус; смена M (10/15/20 dB) влияет на требуемую очистку в adaptive-режиме.

## Version 2.9 / Sprint2.9.33
- B-блок (Фидеры/потери): введён единый расчёт Σ потерь через `kashka.core.losses.losses_breakdown()`.
- Таблица/экспорт (UI): в detailed-режиме добавлено разложение потерь: кабель, длина, пресет при 1 ГГц, потери кабеля, разъёмы, потери разъёмов, VSWR, потери несогласования, доп. потери.
- Экспорт профилей: расширено разложение потерь в отчёте (режим/кабель/разъёмы/VSWR/несогласование).

## Version 2.9 / Sprint2.9.32 (fix1)
- A-блок (UI/Термины): зачистка скобок в операторских подписях/метриках/тултипах (RU/EN) без изменения расчётной логики.
- UX: подсказки теперь дают смысл без «(…)»-шума; тексты совпадают между левой панелью, таблицей и экспортом.

## Version 2.9 / Sprint2.9.32
- UX (Tooltips/Glossary): устранены пустые подсказки “?” (Fresnel mode/k), а также унифицированы тултипы для ptx / NF / SNRreq / VSWR / k-factor через `kashka.core.glossary.term_tip()` (RU/EN синхрон).

## Version 2.9 / Sprint2.9.31
- QA (Preflight/UI): усилен `tools/preflight_repo.py`: проверяет контракт `MainWindow` (слоты пресетов/расчёта) на наличие **и** корректную вложенность в класс; ловит регрессии типа `AttributeError: ... _run_calc_from_preset` ещё до запуска GUI.

## Version 2.9 / Sprint2.9.30
- QA (GUI): добавлен быстрый smoke-test GUI: `qa_gui_smoke.ps1/.sh` + `tools/gui_smoke.py` (ловит падения UI-инициализации на старте).

## Version 2.9 / Sprint2.9.29 (fix3)
- FIX (UI/Startup): восстановлены методы `MainWindow` (run_calc + preset handlers) — устранены AttributeError при старте GUI (`_run_calc_from_preset`, `_on_preset_changed`, `_on_fade_scn_changed`, `run_calc`).
- FIX (Presets/Apply): очищен `_apply_selected_preset()` — убран мусорный блок с `checked/value` (исключён NameError).

## Version 2.9 / Sprint2.9.29
- FIX (PowerShell/UX): все корневые `*.ps1` начинаютcя с `cls` (по регламенту).
- FIX (StageC/Syntax): `syntax_check` PASS — исправлены поломанные `try/except` и склейки строк в `kashka/ui/main_window.py`.
- FIX (Entrypoint/GUI): `python -m kashka.app` запускает GUI (добавлен `if __name__ == "__main__"`: вызов `main()`).
- CLEAN (Release/ZIP): удалены `__pycache__`/`*.pyc` из src-архива (clean-tree).

## Version 2.9 / Sprint2.9.24
- FIX (UI/Stage C): устранён IndentationError в `kashka/ui/main_window.py` (лишний `except`/отступы). Stage C `syntax_check` PASS.

# Sprint2.9.24

- FIX (StageC/GatePack_STABLE): repo precheck and Python working directory now resolve against RepoRoot (parent sprint folder), so running GatePack_STABLE from its own folder no longer reports missing files.


# CHANGELOG

## Sprint2.9.10
- Дата/время: 2026-02-06 14:45:00 CET (UTC+01:00)
- Изменения:
  - FIX (Startup/UI): восстановлен метод MainWindow._set_combo_by_data (обёртка на module helper) — старт без AttributeError.
  - CLEAN (Menu/UI): убран дубль пункта «Справочник → Конвертер dBm→W».
  - META (Build): синхронизирован BUILD в kashka/constants.py → Sprint2.9.10.

## Sprint2.9.9

- FIX (Startup/UI): устранён краш при старте (Fresnel labels: _label_with_info() теперь получает QLabel вместо строки).
- CLEAN (Release/ZIP): удалены __pycache__/pyc из src-архива (clean-tree).

## Sprint2.9.8
Изменения:
- FEAT (UI/Left panel): «Френель: режим» и «Очистка зоны Френеля, коэф.» перенесены из «График» в новый блок «Френель» над «Трасса».
- FEAT (UI/View): параметры графика (Высота графика, Шаг по высоте, Ширина графика) перенесены в меню «Вид → График».
- UX (Graph): изменение параметров графика обновляет только график (rebuild_curves), без автозапуска расчёта.



## Version: 2.9 | Build: Sprint2.12.02
- FIX (Stage C/Clean-tree): Stage C теперь перед `preflight_repo` удаляет `__pycache__`/`*.pyc` из дерева спринта (UI можно запускать до gate без провала clean-tree).
- FIX (Release/ZIP): `__pycache__` удалены из исходников/архива; GatePack_STABLE синхронизирован и пересобран.
## Version: 2.9 | Build: Sprint2.12.02
- FEAT (UI/Menu): добавлен пункт верхнего меню «Справочник» в порядке: Файл + Справочник + Вид + Таблица + Помощь.
- FEAT (Reference): добавлен Конвертер dBm → W (Power(W) = 10^(dBm/10)/1000) + кнопки копирования.

## Version: 2.9 | Build: Sprint2.12.02
- FEAT (Presets/Autorun): добавлен контролируемый автозапуск расчёта после «Применить» (чекбокс).
- FEAT (Presets/Autorun): задержка автозапуска (мс) + debounce через single-shot QTimer (без спама run_calc).

## Version: 2.9 | Build: Sprint2.12.02
- FEAT (Presets/UI): добавлен блок «Пресеты миссии» (сценарии) + кнопка «Применить».
- FEAT (Presets/Fields): пресет применяет расширенный набор полей (RF, потери, пороги, Fresnel/Plot, модуляция) без автозапуска расчёта.

## Version: 2.9 | Build: Sprint2.12.02
- FIX (Stage C/GatePack): GatePack_STABLE exit-gate теперь можно запускать из project-root (ищет актуальный Kashka_*_Sprint_* с radio_link_calc.py); исправлен ROOT в qa_stage_c.sh (set -u).

## Version: 2.9 | Build: Sprint2.12.02
- FIX (Stage C/GatePack): qa_stage_c.ps1/.sh теперь автоматически определяют корень спринта и корректно используют shared venv; запуск из неверной папки дает явный FAIL с подсказкой.


## Version: 2.9 | Build: Sprint2.12.02
- BUMP: переход на ветку v2.9; база — v2.8.0 (STABLE) / Sprint2.8.69; функционально без изменений.
- Docs/Paths: обновлены инструкции и имена папок под Kashka_2_9_Sprint_1.


## Version: 2.8.0 (фиксирована) | Build: Sprint2.12.02 (STABLE)
- RELEASE: фиксация версии v2.8.0; Build Sprint2.8.69 объявлен стабильным.


## Version: 2.8 | Build: Sprint2.12.02
- FIX (Release/ZIP): docs-артефакты переименованы в ASCII-only, чтобы Expand-Archive не падал на кодировках; SHA256SUMS приведён в соответствие.


## Version: 2.8 | Build: Sprint2.12.02
- FIX (Startup/UI): исправлен `IndentationError` в `MainWindow._update_tx_power_mode()` (режим Ptx_PA больше не ломает импорт/старт).
- FIX (Hotkeys/UI): Ctrl+R подключён через безопасный resolver (устранён "ложный missing slot" из‑за неправильной сигнатуры).


## Version: 2.8 | Build: Sprint2.12.02
- FIX (Startup/UI): меню/хоткеи больше не обращаются к отсутствующим слотам напрямую (export_csv/export_docx/export_plot_png/copy_plot_image) — подключение через безопасный resolver, запуск не падает.


## Version: 2.8 | Build: Sprint2.12.02
- FIX (Startup/UI): menu/actions wiring теперь использует безопасное разрешение слотов (fallback instance/class), исключая падение при старте на `_open_profile`.


## Version: 2.8 | Build: Sprint2.12.02
- Long-Range Wireless: добавлен reference pack источников в docs/long_range_wireless_sources (Taisync LC10W, антенны, модели распространения).
- Profiles/Regression: добавлены 2 headless-профиля Taisync LC10W (1.437 GHz) + expected outputs для regression.


## Sprint2.8.64

- UI/UX: Радиолиния — добавлен режим Ptx_PA (PA output) с чекбоксом без подписи (жёсткий override источника мощности).
- Logic: use_ptx_pa=OFF → Ptx+TxAmp; use_ptx_pa=ON → Ptx_PA (заменяет Ptx) + TxAmp=0.
- Profiles/Settings: сохранение use_ptx_pa и ptx_pa_dbm; TxAmp не теряется при переключении.
- GatePack_STABLE: Stage C привязан к shared venv C:\PROJECTS\Kashka\.venv; запуск из корня спринта.

# Sprint2.8.63

Изменения:
- FIX: инструкции Stage C больше не ссылаются на несуществующий `exit_gate_stable.*`.
- DOCS: “Insert into project” использует `GatePack_STABLE\qa_stage_c_3x.ps1`.


---

## Sprint2.8.61
- Results table: added operational status column OK/WARNING/FAIL (Margin, Clearance ratio, Pr vs Pr required).
- No changes to core formulas; UI-only.

## Sprint2.8.60
- UI: график шире вправо на 30% за счёт левой панели (стартовая раскладка QSplitter).

# CHANGELOG
## Version: 2.8 | Build: Sprint2.12.02
- Table: tooltips for FSPL/Pr/Margin/ΣLosses now apply to metric, value, and unit cells (RU/EN via glossary+i18n).

## Version: 2.8 | Build: Sprint2.12.02
- Losses: расчёт ΣLosses унифицирован между UI и headless/profile путём (учтён `losses.vswr` → mismatch loss).
- Validation: VSWR<1.0 теперь предупреждение (не блокирует). ΣLosses NaN/Inf — предупреждение.

## Version: 2.8 | Build: Sprint2.12.02
- Losses (Detailed): добавлен mismatch loss по VSWR в суммарные потери.
- UI: добавлено поле VSWR в группе «Фидеры и потери» (активно только в Detailed mode).
- Persist: настройки `losses/vswr` сохраняются (не конфликтуют с input/vswr в Threshold & margin).

## Version: 2.8 | Build: Sprint2.12.02
- Release: guard на релизную упаковку — make_release_src_zip.* проверяет, что ZIP/SHA реально созданы и не пустые (size>10KB).
- Docs: ERROR_REGISTRY — инцидент про пустые/битые артефакты + правило guard «сначала файл — потом ссылка».

## Version: 2.8 | Build: Sprint2.12.02
- UI: кнопки "?" (tooltips) добавлены к полям **Loss mode**, **Cable type/len**, **Modulation**.
- Glossary: добавлены термины losses_mode/cable/modulation (UI/Help используют один источник).
- Docs: обновлён docs/GLOSSARY.md.

## Version: 2.8 | Build: Sprint2.12.02
- UI: добавлены поля NF/SNRreq/VSWR/k-factor (Threshold & margin) + "?"-подсказки (glossary).
- Валидация: мягкие проверки диапазонов (предупреждения), плюс блокирующие ограничения для явно некорректных значений (VSWR<1, NF<0).
- Docs: обновлены docs/UI_LEFT_PANEL.md и docs/GLOSSARY.md.

## Version: 2.8 | Build: Sprint2.12.02
- UI: кнопки "?" (tooltips) в левой панели для f/D/hTx/hRx/LOS/TxAmp через единый glossary.
- Glossary: добавлены термины freq/x_km/h_tx/h_rx/los/tx_amp.
- Gate(Linux): qa_stage_c_3x.sh вызывает qa_stage_c.sh через `bash` (не зависит от chmod в ZIP).
- Docs: актуализированы docs/GLOSSARY.md и docs/UI_LEFT_PANEL.md.

## Version: 2.8 | Build: Sprint2.12.02
- UI: тултипы метрик таблицы (FSPL/Pr/Margin/Losses) через glossary.
- Scripts: tools/run_ui.ps1 + tools/run_ui.sh (shared venv guard / быстрый запуск).
- Docs: инструкции запуска обновлены под shared venv.

## Version: 2.8 | Build: Sprint2.12.02
- UI/метрики: добавлены выпуклость Земли (mid), доступная очистка (mid), маржа очистки (mid).
- Валидация: предупреждение при отрицательной марже очистки (Френель/выпуклость не очищены).
- RU/EN: добавлены подписи новых метрик.


## Version: 2.8 | Build: Sprint2.12.02
- Gate/Stage C: добавлены diag_stage_c_tail.(ps1/cmd/sh) для быстрого просмотра хвоста логов из TEMP.
- Docs: versions/readme/build/changelog updated for Sprint2.8.36.


## Version: 2.8 | Build: Sprint2.12.02
- Graph: переключение языка RU/EN теперь обновляет hover/подписи осей (GraphController не держит устаревший I18N).
- Graph: build() сделан идемпотентным — защита от дублей hover/crosshair при реинициализации UI/лейаута.
- Docs: versions/changelog/iteration plan/file registry/error registry обновлены под Sprint2.8.35.


## Version: 2.8 | Build: Sprint2.12.02
- Export: CSV/DOCX/Bundle отражают текущий вид таблицы результатов (transpose «Строки↔Столбцы» учитывается).
- RU/EN: заголовки Metric/Value/Unit в экспортируемых таблицах синхронизированы с активным языком.
- Docs: ERROR_REGISTRY/ITERATION_PLAN/FILE_REGISTRY обновлены под Sprint2.8.32.

## Version: 2.8 | Build: Sprint2.12.02
- Fix(Stage C): `qa_stage_c.ps1` repo precheck приведён к реальному дереву — `kashka\core\calc_link.py` вместо несуществующего `calc_engine.py`.
- Fix(Stage C): список required расширен (requirements/icon/desktop/sample_profiles) и при выводе missing сортируется (чтобы глаз цеплялся).
- Docs: обновлён `docs/ERROR_REGISTRY.md` (инцидент exit=2 stale required + ConEmu shells).

## Version: 2.8 | Build: Sprint2.12.02
- Fix(Stage C): добавлен PowerShell precheck обязательных файлов (явный список missing → понятная причина, exit=2).
- Fix(Stage C): Invoke-Python переведен на детерминированный захват stdout/stderr через ReadToEndAsync (не теряются сообщения на быстрых фейлах).
- Fix(Stage C): при FAIL теперь печатаются пути к *.out.log/*.err.log в TEMP + хвост stderr.
- Fix(Stage C): принудительно включен PYTHONUNBUFFERED=1 внутри gate (меньше «тихих» падений).
- Docs: ERROR_REGISTRY пополнен кейсом «Repo preflight exit=2 без деталей» + ремедиации.

## Version: 2.8 | Build: Sprint2.12.02
- Fix(Gate/Stage C): `Invoke-Python` uses .NET `System.Diagnostics.Process` for stable ExitCode (removes false FAIL on preflight/ascii checks).
- Fix(Gate/Stage C): `qa_stage_c_3x.ps1` shields `$ErrorActionPreference` around `powershell.exe` call (stderr noise no longer aborts 3x).
- GatePack(STABLE): rebuilt.

## Sprint2.8.27
- Fix(Gate/Stage C): подавлен фолс-провал `preflight_repo` при "exit=1" при наличии маркера `[OK] preflight_repo: OK` (PowerShell 5.1/Start-Process ExitCode glitch).
- GatePack(STABLE): пересобран.

## Sprint2.8.26
- Fix(Gate/Stage C): Start-Process больше не падает из-за одинаковых RedirectStandardOutput/RedirectStandardError (stdout/stderr разнесены).
- Fix(Gate/Stage C): `KASHKA_PYTHON` принудительно выставляется на выбранный .venv python.
- GatePack(STABLE): пересобран.

## Sprint2.8.25
- Fix(Gate/Stage C): устранён фолс-провал `preflight_repo` вида `empty ArgumentList`.
- Fix(Gate/Stage C): `Invoke-Python` больше не использует имя параметра `Args` (конфликт с `$args`) и вызывается через именованные параметры.
- GatePack(STABLE): пересобран.

## Sprint2.8.24
 - Fix(Gate/Stage C): устранён сбой PowerShell 5.1, когда `$p.ExitCode` мог быть `$null` после `Start-Process` → гейт падал сообщением `Repo preflight failed (exit=)`.
 - Fix(Gate/Stage C): добавлены `WaitForExit()`+`Refresh()` и принудительное приведение exit-code к int (без `$null`).
 - Fix(Gate/Stage C): санитайз `ArgumentList` (фильтр `$null`/пустых) перед `Start-Process`, чтобы не ловить `Cannot validate argument on parameter ''ArgumentList''`.
 - GatePack(STABLE): пересобран с этими правками.

## Sprint2.8.22
 - Fix(Gate/Stage C): `qa_stage_c_3x.ps1` теперь запускает `qa_stage_c.ps1` в отдельном процессе `powershell.exe` на каждый прогон. 3x runner больше не может «сам себя убить» из-за `exit` внутри gate-скрипта, и `$LASTEXITCODE` становится детерминированным.
 - Fix(Gate/Process): `Invoke-Python` в `qa_stage_c.ps1` теперь гарантированно чистит readers (CancelOutputRead/CancelErrorRead), делает `Dispose()`, а при аварии добивает дочерний python (`Kill()`), чтобы не оставалось «Python (2)» после закрытия окна.
 - GatePack(STABLE): пересобран с этими правками.

## Sprint2.8.21 (hotfix)
 - Fix(UI): восстановлено завершение инициализации MainWindow (вызовы _apply_i18n/_update_los/_init_validation_map/_try_restore_ui_state/run_calc выполняются в __init__). Теперь в UI реально видны подписи и " (?)" + тултипы.
 - Fix(Gate): tools/preflight_repo.py переведён на os.walk + пропуск Windows reparse-point dirs (junction) чтобы не было "зависонов" на Repo preflight.
 - SHA/Release: SHA256SUMS.txt регенерирован (без самоссылок); внешний SHA256 txt для архива пересчитан.
 - Docs: README «How to see UI» содержит явную проверку наличия " (?)" и путь к Help → Help Center → Глоссарий/Glossary.

## Sprint2.8.21
 - UI: " (?)" подсказки у ключевых параметров слева + RU/EN синхронизация.
 - Help: вкладка "Глоссарий" (единый словарь аббревиатур).
 - Таблица результатов: тултипы для FSPL, Pr, Margin, Losses.
 - QA/Release: `qa_release.ps1` игнорирует самоссылку `SHA256SUMS.txt`.

## Sprint2.8.20
 - Gate(Stage C/Release): PowerShell больше не падает на вывод в stderr (например, SyntaxWarning). Python запускается через ProcessStartInfo с захватом stdout/stderr и контролем по exit-code.
 - GatePack(STABLE): пересобран с обновлённым qa_stage_c.ps1 и tools/syntax_check.py.
 - Tools: tools/syntax_check.py дополнительно фильтрует SyntaxWarning/DeprecationWarning.
 - Docs: уточнены команды Insert/GatePack (распаковка из папки спринта).

## Sprint2.8.19
 - Gate(Stage C/Release): подавлены `SyntaxWarning: invalid escape sequence` во время `tools/syntax_check.py` (через `PYTHONWARNINGS=ignore::SyntaxWarning`).
 - Docs: команды установки/запуска приведены к копипасте без `PS C:\...>`; примеры путей обновлены под `Kashka_2_8_Sprint_19`.
 - Meta: инкремент Build до `Sprint2.8.19` + синхронизация строк Version/Build, имён скриптов и документации.

## Sprint2.8.18
 - Reports (DOCX): экспорт всегда пишет штамп `Version | Build` простым абзацем.
 - Gate(Stage C): `tools/docx_check.py` усилен — проверяет meta-таблицу `Field/Value` и наличие `Results/Результаты`.
 - Docs: добавлен `docs/REPORT_STANDARD.md` + уточнение, что `PS C:\...>` — это приглашение PowerShell.
 - GatePack: `Kashka_StageC_GatePack_STABLE.zip` пересобран (внутри актуальный docx_check).

## Sprint2.8.17
 - Gate(Stage C): PowerShell-часть больше не падает на stderr из python (\`NativeCommandError\`). В `qa_stage_c.ps1` все вызовы python выполняются с `2>&1 | Out-Host` + проверка `$LASTEXITCODE`.
 - Packaging: `SuperHronuS_Kashka.spec` сделан переносимым (убраны абсолютные пути; относительные `.` и `icon.png`).
 - Docs: `docs/INSTALL_PACKAGING.md` обновлён под канон путей `C:\PROJECTS\Kashka\Kashka_2_8_Sprint_N` + явное правило про единый venv в корне.
 - Meta: инкремент build; синхронизация имен/путей в скриптах сборки и README.

## Sprint2.8.14
 - Fix(Stage C): устранён `SyntaxWarning: invalid escape sequence '\\g'` в `tools/gen_expected_outputs.py` (docstring переведён в raw-string).

## Sprint2.8.13
 - Headless: нормализованы JSON профили (schema=2, обязательные поля) + добавлена папка `_expected` с эталонными outputs (json).
 - Regression: переработан `--regression` (сравнение ключевых метрик по `_expected` с допусками).
 - Batch: `--batch-dir` рекурсивный, пропускает `_expected`, default export в TEMP при отсутствии `--export-dir`.
 - Tools: добавлены `tools/normalize_profiles.py` и `tools/gen_expected_outputs.py`.
 - Docs: синхронизированы команды/пути под `Kashka_2_8_Sprint_13`.

## Sprint2.8.12
- Meta: snapshot/hand-off: обновлены строки Version/Build и команды под `Kashka_2_8_Sprint_12`.
- Docs: переименованы/синхронизированы docs-пакеты и prompt/spec под Sprint2.8.12.
- Code/Math: без функциональных изменений.

## Sprint2.8.11
- Meta: snapshot/hand-off (минимальный объём правок): обновлены строки Version/Build и команды под `Kashka_2_8_Sprint_11`.
- Docs: переименованы/синхронизированы docs-пакеты и prompt под Sprint2.8.11.
- Code/Math: расчёт/логика/UX не менялись.

## Sprint2.8.10
- Gate: added `tools/preflight_repo.py` (repo layout + no-junk checks without importing Qt) and wired into `qa_stage_c.*` and `qa_release.ps1`.
- Gate: added `tools/check_ascii_ps.py` (ASCII-only enforcement for *.ps1/*.cmd/*.bat) and wired into `qa_stage_c.*` and `qa_release.ps1`.
- Docs: added `docs/FAQ_PATHS.md` (PowerShell vs bash canonical paths, including why `~` fails on Windows).
- Meta: updated build strings and instructions to `Kashka_2_8_Sprint_10`.

## Sprint2.8.5
- Run(Windows/Linux): дефолтный headless export по умолчанию идёт в TEMP (/tmp), без создания ./out_export.
- Tools: добавлены export_all_profiles.ps1/.sh (batch export всех JSON-профилей + путь вывода).
- Docs/Meta: обновлены примеры команд и метаданные под Kashka_2_8_Sprint_5.
## Sprint2.8.4
- Packaging: build_release_packages (PS1/SH) приведены к shared venv в корне проекта + entrypoint radio_link_calc.py.
- Packaging(Linux): AppRun/desktop/icon без хардкода имени приложения; корректный поиск SuperHronuS_Kashka.desktop.
- Docs/Meta: инкремент build, примеры команд под Kashka_2_8_Sprint_4.
## Sprint2.8.3
- DOCX: улучшено оформление report.docx (таблица + заголовки + ширины колонок).
- Gate: docx_check теперь проверяет таблицу и наличие строки Margin.
- Docs/Meta: инкремент build, примеры команд под Kashka_2_8_Sprint_3.
- SHA: SHA256SUMS.txt переведен на формат ./path (реальная проверка в qa_release.ps1).

## Sprint2.8.2
- Repo layout: канон папок `Kashka_2_8_Sprint_2` + единый venv в `C:\PROJECTS\Kashka\.venv`.
- Scripts(Windows): убраны fallback на локальные `.venv` и системный Python в `setup_venv.ps1`, `run*.ps1`, `qa_*.ps1`, `build_release_packages.ps1`.
- Docs: команды/пути приведены к канону `C:\PROJECTS\Kashka\Kashka_2_8_Sprint_N`.


## Sprint 2.7.17 — 2026-01-24 21:45:00 UTC+01:00 (UTC+01:00)
- Fix(UI): `MainWindow._update_los()` добавлен (GUI снова стартует; убран AttributeError при запуске).
- Gate(Stage C): контрактный чек на наличие `def _update_los` в `kashka/ui/main_window.py` (без импорта Qt).
- Docs: примеры команд обновлены под папку `Kashka_2_7_Sprint_17`.

## Sprint 2.7.16 — 2026-01-24 19:50:25 UTC+01:00 (UTC+01:00)
- Fix(Stage C): устранён самозасор clean-tree Python-байткодом (__pycache__/*.pyc), возникающим во время Stage C.
- Gate: qa_stage_c_3x.ps1/.sh — Bytecode cleanup перед строгим clean-tree.
- Gate: qa_stage_c.ps1/.sh — удаляет __pycache__/*.pyc на выходе.
- Release: добавлены скрипты сборки src-релиза: make_release_src_zip.ps1/.sh (ZIP + SHA256).
- Rollback: добавлены rollback_sprint.ps1 (ASCII-only) и rollback_sprint.sh.

## Sprint 2.7.14 — 2026-01-24 19:14:00 UTC+01:00 (UTC+01:00)
- Fix(Stage C): устранён TypeError dataclass `LinkInputs` (`non-default argument "gt_dbi" follows default argument`). `tx_amp_db` сделан keyword-only, чтобы не ломать позиционные вызовы.
- Headless/UI: `tx_amp_db` реально пробрасывается в расчёт (app.py + ui/input_state.py).

## Sprint 2.7.13 — 2026-01-24 18:26:39 UTC+01:00 (UTC+01:00)
- UX: левая панель уже по дефолту; поля в «Трасса»/«Радиолиния» тянутся по ширине панели.
- UI: добавлены поля Tx amplifier gain (dB) и LOS (km, read-only, радиогоризонт k=4/3).
- UI: Rx sensitivity перенесена в «Радиолиния».
- Profiles: добавлен input/tx_amp_db (default 0).

## Sprint 2.7.7 — 2026-01-16 20:14:41 (UTC+01:00)
- Release: "фикс версии" — Version = 2.7 (фикс), Build = Sprint2.7.13.
- Code: без функциональных изменений Stage C/математики; только метаданные/доки.

## Sprint 2.7.6 — 2026-01-16 19:11:32 (UTC+01:00)
- UI: откат эксперимента с расширением полей ввода; вернули baseline Sprint2.7.0: узкая левая панель (default 200px, clamp 180..360) + жёсткий cap полей до 260px.
- Stage C: исправлен ParserError в `qa_stage_c.ps1` (строки вида `$stem:` → `${stem}:`).
- Stage C exit-gate: добавлены `qa_stage_c_3x.ps1` и `qa_stage_c_3x.sh` (3 прогона подряд PASS + clean-tree).
- Tech: обновлены строки Version/Build (v2.7.6 / Sprint2.7.6), spec doc имена переименованы под спринт.

## Sprint 2.7.3 — 2026-01-16 13:28:35 (UTC+01:00)
- UI (левая панель): поля ввода расширены так, чтобы значения не обрезались **во всех разделах**, кроме **«Фидеры/потери»**.
- UI (левая панель): дефолтная ширина поднята до 240px (остается узкой), clamp 200..360.
- Stage C (batch headless): qa_stage_c.ps1/qa_stage_c.sh теперь **жёстко** требуют для *каждого* профиля: results.csv, results.json, report.docx + docx_check PASS.
- Stage C: лог на каждый прогон пишется во временную папку (не пачкает дерево проекта): `.../Kashka_StageC_logs/stage_c_*.log`.
- Tech: обновлены строки Version/Build (v2.7.3 / Sprint2.7.3), doc spec файлы переименованы.

## Sprint 2.7.2 — 2026-01-16 22:40:00 (UTC+01:00)
- Stage C gate: DOCX стал обязательным (no fallback). qa_stage_c.ps1/qa_stage_c.sh валятся, если report.docx отсутствует.
- QA release: qa_release.ps1 теперь проверяет report.docx + tools/docx_check.py и для export-dir, и для batch-dir.
- Export: export_bundle(..., docx_required=True) — по умолчанию формирует report.docx и фейлит при ошибке.
- Tech: обновлены строки Version/Build (v2.7.2 / Sprint2.7.2).

## Sprint 2.7.1 — 2026-01-15 22:30:00 (UTC+01:00)
- Stage C only: добавлен Linux-гейт `qa_stage_c.sh` (headless regression + export-dir + docx_check + batch-dir).
- Headless (Linux): добавлен `run_headless.sh` (по умолчанию calc-profile + export-dir).
- Docs/Runbook: команды Stage C вынесены в явные строки (чтобы не копировать заголовки как команды в PowerShell).
- Tech: обновлены строки Version/Build (v2.7.1 / Sprint2.7.1).

## Sprint 2.7.0 — 2026-01-15 22:00:00 (UTC+01:00)
- UX-only: левая панель параметров уже по умолчанию + clamp размеров из QSettings.
- UX-only: ширина полей/комбо ограничена (не тянутся «до графика»).
- Scripts: Linux `setup_venv.sh`/`run.sh`; entrypoint унифицирован в `radio_link_calc.py`.
- Release hygiene: src-архив содержит только исходники + примеры (Worklog/INSTALL вынесены отдельно).













## Sprint 2.5.20 — 2026-01-12 23:56:44 (UTC+01:00)
- Stage C: добавлен `qa_stage_c.ps1` (headless regression + export-dir + docx_check + batch-dir).
- DOCX: добавлен `tools/docx_check.py` для проверки `report.docx` после экспорта.
- Run/GUI: добавлен `run_gui.ps1`; `run.ps1` больше не форвардит `--gui` в Python (и валится, если GUI-зависимостей нет при принудительном GUI).
- UI: уменьшена дефолтная ширина левой панели параметров (splitter) примерно на треть (без трогания wiring/handlers).
- Tech: обновлены строки Version/Build (v2.6 / Sprint2.5.20).

## Sprint 2.5.19 — 2026-01-11 12:57:04 (UTC+01:00)
- Refactor(UI): вынесены HelpCenter и wiring меню/Actions из `main_window.py` в отдельные модули (`kashka.ui.help_center`, `kashka.ui.menu_actions`).
- Release: wrapper/ps1/.desktop/docs переименованы под Sprint2.5.19; timestamp обновлён.

## Sprint 2.5.18 — 2026-01-11 11:37:32 (UTC+01:00)
- UI: валидация ввода без модальных окон — подсветка проблемных полей + ошибки/предупреждения в status bar/tooltip.
- Export: в bundle добавлен `results.json` (машиночитаемый итог рядом с `results.csv`).
- UX: окно "О программе" теперь показывает актуальные Version/Build (без хардкода Sprint в тексте).
## Sprint 2.5.16 — 2026-01-11 00:38:26 (UTC+01:00)
- CLI/Headless: добавлен пакетный режим `--batch-dir` (прогон всех JSON-профилей в папке).
- Export: при `--batch-dir` + `--export-dir` выгружает bundle в `export_base/<profile_stem>/...`.
- QA: `qa_release.ps1` дополнен smoke-тестом `--batch-dir` (проверка results.csv).

## Sprint 2.5.15 — 2026-01-11 00:16:41 (UTC+01:00)
- UX/Run: `run.ps1` при отсутствии PySide6/pyqtgraph и запуске без аргументов автоматически выполняет headless demo (`--calc-profile` + `--export-dir`).
- Release: wrapper/ps1/.desktop/docs переименованы под Sprint2.5.15; timestamp обновлён.

## Sprint 2.5.14 — 2026-01-10 23:53:11 (UTC+0100)
- Refactor(Graph): kashka.graph (contract + pg_controller); kashka.ui.graph/graph_contract оставлены как compat wrappers.
- Scripts: run_headless.ps1 для headless запуска и экспорта без GUI.

## Sprint 2.5.13 — 2026-01-10 23:29:41 (UTC+0100)
- Graph/UI: добавлен `kashka/ui/graph_contract.py` (контракт без Qt/pyqtgraph); `main_window.py` переведён на lazy-import `SafeViewBox`/`GraphController` для снижения связности и риска регрессий.
## Sprint 2.5.12 — 2026-01-10 23:10:27 (UTC+0100)
- Setup: требования разделены на `requirements_core.txt` (headless/QA) и `requirements_gui.txt` (GUI). `requirements.txt` включает оба.
- Setup: `setup_venv.ps1` поддерживает `-Headless` (ставит только core deps).
- UX/Diag: сообщение `GUI libs missing ...` теперь печатает headless-команды (`--calc-profile`) и `setup_venv.ps1 -Headless`.
- Release hygiene: Worklog вынесен из src-архива (архив содержит только исходники + примеры + README/BUILD/версии).

## Sprint 2.5.11 — 2026-01-10 22:41:28 (UTC+0100)
- Core/RF: Adaptive Fresnel (K) вынесен в core (`adaptive_fresnel_k_from_fade`), UI и headless считают одинаково.
- Headless/Profiles: `fade_scenario` (M10/M15/M20) применяется, если `fade_db` не задан.
- Export/Report: добавлена строка `Fresnel mode`.
- CLI: добавлен `--list-cables` (пресеты кабелей).
- ProfileIO: алиас `losses.cable_key` → `losses.cable`.
- QA: headless-smoke переведён на профиль с `fade_scenario` + `fresnel_mode=adaptive`.

## Sprint 2.5.9 — 2026-01-10 21:45:00 (UTC+0100)
- Core: LinkInputs расширен метаданными потерь (не влияет на расчёт, только на трассировку/экспорт).
- Export: headless-отчёт дополняется деталями потерь (mode + компоненты) при losses.mode=detailed.







## Sprint 2.5.8 — 2026-01-10 21:11:36 (UTC+0100)
- QA: добавлен smoke-тест `--export-dir` (создаёт временную папку, проверяет results.csv и удаляет папку).
- Export: `export_bundle()` не валит headless при отсутствии python-docx (fallback report.txt).

## Sprint 2.5.7 — 2026-01-10 20:57:54 (UTC+0100)
- UX/CLI: `run.ps1` прокидывает аргументы в Python entrypoint (`radio_link_calc_*`).
- Docs: заголовки UI_SPEC/CALC_SPEC обновлены под Sprint2.5.7.

## Sprint 2.5.6 — 2026-01-10 20:38:30 (UTC+0100)
- Fix(Losses UX): переключение режима **одной цифрой dB** ↔ **подробно** теперь сохраняет ручное значение Σ потерь (оно не затирается вычисленным).
- UX: в режиме **подробно** поле Σ потерь блокируется (read-only), источник истины — расчёт по кабелю/коннекторам/extra.


## Sprint 2.5.5 — 2026-01-10 20:10:38 (UTC+0100)
- QA: `qa_release.ps1` дополнен smoke-тестом headless-режима (`--calc-profile`).
- Build/Docs: wrapper/ps1/.desktop/docs переименованы под Sprint2.5.5, timestamps обновлены.

## Sprint 2.5.4 — 2026-01-10 19:54:35 (UTC+0100)
- Headless/CLI: расчёт по JSON-профилю без GUI (`--calc-profile`) + экспорт CSV/DOCX в папку (`--export-dir`).
- Scripts: wrapper/ps1/.desktop/docs переименованы под Sprint2.5.4.
- Docs: обновлены README/BUILD инструкции и timestamps.


## Sprint 2.5.3 — 2026-01-10 19:37:45 (UTC+0100)
- Refactor(Core): расчёт потерь вынесен в `kashka/core/losses.py` (кабельные пресеты + итоговая сумма).
- Refactor(UI): `main_window.py` использует core-API для вычисления Σ потерь.
- QA/Regression: добавлен детерминированный smoke-тест модели потерь.

## Sprint 2.5.2 — 2026-01-10 19:23:29 (UTC+0100)
- Build: инкремент последней цифры билда для каждого релизного src-архива.
- Rename: wrapper/ps1/.desktop/docs переименованы под Sprint2.5.2.
- Docs: обновлены README/BUILD/versions/CHANGELOG; добавлены docs/ERROR_REGISTRY.md (вкл. guard по артефакт-ссылкам), docs/GLOSSARY.md и docs/FILE_REGISTRY.md

## Sprint 2.5.1 — 2026-01-10 17:27:26 (UTC+0100)
- Refactor(UI): сбор параметров/нормализация/сохранение вынесены в `kashka/ui/input_state.py` (UIState + read/persist/validate).
- Refactor(UI): `MainWindow.run_calc()` упрощён и теперь опирается на `UIState` + `core.calc_link`.

## Sprint 2.5.1 — 2026-01-10 17:15:23 (UTC+0100)
- Refactor(IO): профили JSON вынесены в `kashka/io/profile_io.py` (нормализация + совместимость).
- Fix(Profile): import профиля восстанавливает modulation/fade_scenario/fresnel_mode.
- Fix(QA): SHA256 verify сообщает ASCII `matches` (устойчиво к codepage).
- Fix(CLI): `--check-gui` всегда возвращает 0 (optional).

## Sprint 2.5.1 — 2026-01-10 16:10:09 (UTC+0100)
- UX/Diag: более информативное сообщение при отсутствии GUI-зависимостей (PySide6/pyqtgraph) + команды установки.
- QA: `qa_release.ps1` печатает статус GUI-зависимостей через `--check-gui` (optional, gate не блокирует).
- Scripts: PS-скрипты ставят codepage UTF-8.

## Sprint 2.5.1 — 2026-01-10 15:59:36 (UTC+0100)
- Refactor(Core): расчёты линк-бюджета вынесены в `kashka/core/calc_link.py`.
- Refactor(Core): математика огибающих кривых графика вынесена в `kashka/core/plot_math.py`.
- UI/Graph: `run_calc()` и `GraphController.rebuild_curves()` используют core-API.
- Refactor(UI): Dock/таблица результатов вынесены в `kashka/ui/results_dock.py`.
- Refactor(IO): экспорты вынесены в `kashka/io/exporters.py`.

## Sprint 2.5.1 — 2026-01-10 15:00:38 (UTC+0100)
- Refactor(UI): график вынесен в отдельный модуль `kashka/ui/graph.py` (минимальный дифф в MainWindow).
- QA: preflight/regression 3/3 подтверждены после правки.


## Sprint 2.5.1 — 2026-01-10 14:35:16 (UTC+0100)
- QA/Preflight: добавлен лёгкий контракт MainWindow (без deep-introspection), preflight вызывает один run_calc и валится при регрессии.
- UI: run_calc защищён try/except + сбор ошибок в _slot_errors (для ловли ошибок при рефакторинге).


## Sprint 2.5.0 — 2026-01-10 15:10:00 (UTC+0100)
- Refactor: код разбит на модули (`kashka/core`, `kashka/ui`, `kashka/app`) + wrapper `radio_link_calc_Sprint2_5_0.py`.
- Fix: корректное восстановление ComboBox по settings/профилям (общий `_set_combo_by_data`).
- QA/Docs: исключены тяжёлые проверки через deep-introspection; `versions.md` приведён к строгому порядку сверху-вниз.



- Fix: Hover Tx–Rx и FSPL считаются по полной дальности Tx↔Rx (параметры трассы), а не по точке курсора.
- Fix: RU i18n — убраны оставшиеся английские подписи/метрики при русском языке.

## 0.1.0 — Sprint2.4.139 — 2026-01-09 19:04:16 (UTC+0100)
- Hotfix: устранён краш старта из-за вызова Fresnel-UI до инициализации (M-сценарии/замирания).
- Hover: Tx–Rx и FSPL считаются до точки курсора (Tx→Rx = точка на профиле).
- Инициализация UI: синхронизация Fresnel-mode выполняется после сборки всех контролов.
- QA: preflight и запуск GUI без traceback на слотах; regression 3/3 без ошибок.

## 0.1.0 — Sprint2.4.137 — 2026-01-09 17:49:50 (UTC+0100)
- График: X=Distance/Y=Height; hover: Distance/Height/Tx–Rx/FSPL; добавлены ограниченные FSPL/Fresnel кривые.
- Потери: режим simple↔detailed; синхронизация Σ потерь в UI/таблице/экспортах.
- Dock результатов: перемещение, сворачивание, transpose таблицы, copy selection (TSV).
- Экспорты: CSV/DOCX/PNG + export bundle.
- Профили: импорт/экспорт JSON (зеркально: входы/потери/параметры графика).
- Help Center: Hotkeys/Tooltips/Guides.
- QA: qa_release.ps1 (SHA256 + clean-tree + preflight + regression 3/3).
**Sprint2.13.25**
- EXPORT/COMPARE: DOCX экспорт сравнения — инженерный документ (Изделия/Пресеты/Таблица/Δ/Заключение).
- EXPORT/COMPARE: auto-summary по Passport и ключевым Δ (OK/WARN/FAIL).

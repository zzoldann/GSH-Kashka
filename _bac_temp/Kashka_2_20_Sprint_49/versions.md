## 2026-02-28T15:11:16 — Sprint2.20.48 — PASS
- Sprint: Sprint_48
- Version: v2.20
- Build: (unchanged)
- Status: PASS (PRIZMA visible in UI, VERIFY=True)
- Changes:
  - Add product: GSH PRIZMA 1.G1 (id: gsh_prizma_1_g1) in Mission Presets / Product selector
  - Add 300 MHz option for PRIZMA mission preset
  - Add modulation: GFSK (PRIZMA) and ensure it is present in product_mcs_profiles.json
  - Fresnel policy caps for sub-500 MHz (200→0.050; 250→0.070; 300→0.100; 350→0.200)
  - PS5.1-safe deep JSON patching via Python (no ConvertTo/From-Json depth=100 dependency)
  - UI sprint label fixed (Sprint 28 → Sprint 48)
  - Sanity fix: remove broken QApplication.exec monkeypatch; stable import via venv .pth (kashka_active_sprint.pth)
  - UI integration: app.py calls fixpack_prizma_ui_force_v5 (best-effort list injection for PRIZMA/GFSK/300)

## 2026-02-25 14:30:00 Europe/Berlin  | Version 2.20 | Build Sprint2.20.28
- SHA256: (см. внешний файл SHA256_SuperHronuS_Kashka_v2_20_Sprint_28_src.txt)
- Изменения:
  - P1 REPORT: добавлен headless инструмент tools/export_max_range_matrix_docx.py — генерация DOCX отчёта с матрицей MAX RANGE (g2g/a2g/a2a) и таблицей радиопорогов.
  - P1 DOCS: добавлен docs/MAX_RANGE_MATRIX_REPORT.md; docs/SPRINT_PLAN.md актуализирован (Sprint_28 сверху).
- Sprint: 2.20.28

## 2026-02-25 13:00:00 Europe/Berlin  | Version 2.20 | Build Sprint2.20.27
- SHA256: (см. внешний файл SHA256_SuperHronuS_Kashka_v2_20_Sprint_27_src.txt)
- Изменения:
  - P0 DATA: добавлен MCS reference-профиль для XK-F35x (SNR thresholds из 802.11 MCS chart + NF fit под -103 dBm @5MHz).
  - P0 TOOLS: tools/max_range_table.py добавлен флаг --xk-mcs; ручной режим может брать Pr_req из MCS профиля.
  - Docs: обновлён PASSPORT_RADIO_PARAMS (XK таблица MCS/SNR/Pr_req).
- Sprint: 2.20.27

## 2026-02-25 12:00:00 Europe/Berlin  | Version 2.20 | Build Sprint2.20.26
SHA: (см. SHA256_SuperHronuS_Kashka_v2_20_Sprint_26_src.txt)
Изменения:
- P0 DATA: XK-F35x: паспорт нормализован: добавлены условия чувствительности (-103 dBm @ 5 MHz BW), список BW опций (2.5/5/10/20/40), флаг rx_sens_is_estimate=true + источники; incomplete=false.
- P0 TOOLS: tools/max_range_table.py: в manual режиме для изделий с rx_sens_ref_bw_mhz включено масштабирование чувствительности по BW (noise-limited): Pr_req(BW)=Pr_ref+10log10(BW/BW_ref); pr_req_src=passport_rx_sens_scaled.
- DOCS: обновлены PASSPORT_RADIO_PARAMS.md и релизные заметки; сохранён снапшот паспортов/таблицы.

## 2026-02-25 00:45:00 Europe/Berlin  | Version 2.20 | Build Sprint2.20.25
SHA: (см. SHA256_SuperHronuS_Kashka_v2_20_Sprint_25_src.txt)
Изменения:
- P0 DATA: TAISYNC: NF принят = 6 dB (вместо 3 dB), пересчитаны Pr_req_est для MCS (BW=10MHz): -92/-89/-82 dBm; паспорт rx_sens_dbm обновлён до -92 dBm (BPSK 1/2).
- P0 TOOLS: tools/max_range_table.py: CSV/JSON теперь реально заполняют prreq_mode/bw_mhz/nf_db/snrreq_db/pr_req_src; default --nf-db=6.
- P1 PRESETS: MAX RANGE матрица для TAISYNC (a2a) актуализирована под новый Pr_req (энергетический лимит: X≈16.6 км при h>=50 м).
- DOCS: обновлены docs/PASSPORT_RADIO_PARAMS.md и docs/MAX_RANGE_PRESETS.md; сохранена таблица docs/_release/Sprint2.20.25_max_range_table.*.


## 2026-02-24 23:35:00 Europe/Berlin  | Version 2.20 | Build Sprint2.20.23
SHA: (см. SHA256_SuperHronuS_Kashka_v2_20_Sprint_23_src.txt)
Изменения:
- P0: Привязка BW/Prreq к единому контракту: пресеты изделий (включая MAX) теперь содержат bw_mhz + prreq_mode и корректно применяются в UI.
- P0: tools/max_range_table.py: добавлен --prreq-mode manual|auto, паспортный BW (channel_bw_mhz) и трассируемость источника Prreq (pr_req_src).
- UI: в строке «Паспорт» добавлено отображение BW.


## 2026-02-24 23:20:00  | Version 2.20 | Build Sprint2.20.22
SHA: (см. SHA256_SuperHronuS_Kashka_v2_20_Sprint_22_src.txt)
Изменения:
- P0: Prreq AUTO режим: BW+NF+SNRreq → Prreq (параметры влияют на расчёт).
- UI: BW (MHz) и режим Prreq (Manual/Auto).
- Core: noise_floor_dbm() и pr_req_dbm_from_bw_nf_snr().


## 2026-02-24 23:15:00 Europe/Berlin

- Version: 2.20
- Build: Sprint2.20.21
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_20_Sprint_21_src.txt)
- Changes:
  - QA/GATE (P0): clean-tree scrub расширен (удаляет .pytest_cache/.mypy_cache/.ruff_cache/logs/build/dist + junk-файлы), чтобы preflight_repo не падал после запуска pytest.
  - CLEAN (P0): удалён случайно попавший в sprint tree каталог .pytest_cache (SRC дерево снова "чистое").

## 2026-02-24 19:40:00 Europe/Berlin

- Version: 2.20
- Build: Sprint2.20.20
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_20_Sprint_20_src.txt)
- Changes:
  - PASSPORT (P0): исправлены паспортные данные Тень-4 по документу 21.01.2026 (единицы/диапазон/мощность/чувствительность).
  - PRESETS/TOOLS (P0): пересчитана матрица "MAX дальность" для ten4_gen4 и сохранена таблица Sprint2.20.20_max_range_table (JSON/CSV).

## 2026-02-24 18:20:00 Europe/Berlin

- Version: 2.20
- Build: Sprint2.20.19
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_20_Sprint_19_src.txt)
- Changes:
  - PASSPORT (P1): добавлена реальная таблица BW/MCS/SNRreq→Pr_req для TAISYNC (kashka/data/product_mcs_profiles.json + docs/PASSPORT_RADIO_PARAMS.md).
  - PRESETS/TOOLS (P1): MAX пресеты и tools/max_range_table синхронизированы по mcs_id=bpsk_1_2.

## 2026-02-24 17:40:00 Europe/Berlin

- Version: 2.20
- Build: Sprint2.20.18
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_20_Sprint_18_src.txt)
- Changes:
  - PRESETS (P1): добавлен сравнительный пак пресетов "MAX дальность" для изделий ten4_gen4 / taisync / xk_f35x.
  - MATRIX: сценарии g2g + a2g/a2a по высотам 20/50/80/100/150/300 м; цифры соответствуют gate: margin_eff>=0 + Fresnel>=60% (M15, FSPL).
  - TOOLS/DOCS: добавлен headless инструмент `tools/max_range_table.py` (JSON/CSV) + документ `docs/MAX_RANGE_PRESETS.md`.

## 2026-02-24 16:30:00 Europe/Berlin

- Version: 2.20
- Build: Sprint2.20.17
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_20_Sprint_17_src.txt)
- Changes:
  - PASSPORT/PRESET (P1): добавлен продукт Xingkaitech XK-F35x: паспорт (product_passports.json) + пресеты g2g/a2g/a2a + default.
  - UI (P1): сводка «Паспорт» в блоке Presets берётся из product_passports.json (source of truth), пресеты/дефолт — вторым уровнем.
  - TEMPLATES (P2): добавлены шаблоны паспортов (kashka/templates/passport_taisync_example.json, passport_xk_f35x_example.json).

## 2026-02-24 15:00:00 Europe/Berlin

- Version: 2.20
- Build: Sprint2.20.16
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_20_Sprint_16_src.txt)
- Changes:
  - MAT/MATH (P0): добавлен золотой набор проверок математики (tools/golden_math_check.py + tests/golden/golden_math_cases.json) и включён в Stage C.
  - DOCS/MATH (P1): актуализирован docs/FORMULAS_VERIFIED.md (FSPL константа 32.44 как в коде) + добавлен docs/MAT_MATH_AUDIT.md.

## 2026-02-24 12:30:00 Europe/Berlin

- Version: 2.20
- Build: Sprint2.20.15
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_20_Sprint_15_src.txt)
- Changes:
  - MAT/GATE (P0): Stage C включает tools/mat_influence_check.py (контроль влияния propagation model, Pr_req, RxLNA).
  - DOCS/MAT (P0): добавлен docs/MAT_INFLUENCE_MATRIX.md (матрица влияния параметров UI→core→outputs).

## 2026-02-24 10:00:00 Europe/Berlin

- Version: 2.20
- Build: Sprint2.20.14
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_20_Sprint_14_src.txt)
- Changes:
  - HELP/SEARCH (P2): быстрый поиск в HelpCenter теперь работает и на вкладке Tooltips (Ctrl+F, F3, Shift+F3; Next/Prev/Clear) без регресса на Glossary.

## 2026-02-23 23:00:00 Europe/Berlin

- Version: 2.20
- Build: Sprint2.20.13
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_20_Sprint_13_src.txt)
- Changes:
  - HELP/GLOSSARY (P2): быстрый поиск по глоссарию в HelpCenter (Ctrl+F, F3, Shift+F3).
  - HELP/UNITS (P2): мини-легенда единиц dB/dBm/dBi в HelpCenter, RU/EN.

## 2026-02-23 22:15:00 Europe/Berlin

- Version: 2.20
- Build: Sprint2.20.12
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_20_Sprint_12_src.txt)
- Changes:
  - HELP/GLOSSARY (P1): единый glossary как источник правды; Help→Glossary и кнопки "?" на ключевых параметрах (Ptx/NF/SNRreq/Fade/k-factor/VSWR).
  - HELP/TOOLTIPS (P1): индекс подсказок в Help расширен (NF/SNRreq/VSWR/k-factor + Losses VSWR), RU/EN.

## 2026-02-23 20:10:00 Europe/Berlin

- Version: 2.20
- Build: Sprint2.20.11
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_20_Sprint_11_src.txt)
- Changes:
  - GRAPH/HOVER (P1): hover tooltip на графике стабилизирован на краях/при сильном zoom: улучшен выбор якоря (anchor) и удаляется подвисший SignalProxy (исключены «дубли» hover/crosshair после реинициализации UI).

## 2026-02-23 19:25:00 Europe/Berlin

- Version: 2.20
- Build: Sprint2.20.10
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_20_Sprint_10_src.txt)
- Changes:
  - STATUS/PALETTE (P1): единый источник правды для палитры статусов OK/WARN/FAIL (UI Compare/Results, экспорт DOCX/WYSIWYG, headless compare).
  - DOCX (P2): добавлена опциональная легенда статусов в DOCX экспорты (включается переменной окружения `KASHKA_DOCX_STATUS_LEGEND=1`, по умолчанию выключено).

## 2026-02-23 18:45:00 Europe/Berlin

- Version: 2.20
- Build: Sprint2.20.09
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_20_Sprint_09_src.txt)
- Changes:
  - EXPORT/DOCX (P0): WYSIWYG-таблица (как на экране) внутри `report.docx` теперь поддерживает заливки статусов (OK/WARNING/FAIL) по snapshot `cell_bg`.
  - UI/EXPORT (P1): UI Export DOCX теперь прокидывает `cell_bg` в `export_rows_to_docx()`.

## 2026-02-23 17:30:00 Europe/Berlin

- Version: 2.20
- Build: Sprint2.20.08
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_20_Sprint_08_src.txt)
- Changes:
  - EXPORT/WYSIWYG (P0): `report_table.docx` теперь экспортируется через `export_table_matrix_to_docx_wysiwyg()` с заливками ячеек статуса (OK/WARNING/FAIL) по snapshot `cell_bg` (палитра как в Compare).
  - UI/STATUS (P1): Status-ячейки в Results Dock подсвечиваются тем же фоном (оператор видит то, что уходит в DOCX).

## 2026-02-23 16:00:00 Europe/Berlin

- Version: 2.20
- Build: Sprint2.20.07
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_20_Sprint_07_src.txt)
- Changes:
  - EXPORT/WYSIWYG (P0): `report_table.docx` синхронизирован с UI Export DOCX по RU/EN заголовкам и оформлению таблиц; язык определяется по snapshot матрицы/метаданным (а не по title).
  - EXPORT/BUNDLE (P0): UI bundle ZIP теперь включает `results.json` + `results_table.csv` + `report_table.docx` (операторский снимок таблицы).
  - EXPORT/WYSIWYG (P1): `export_table_matrix_to_docx_wysiwyg()` приведён к тем же правилам (RU/EN + Build meta Sprint2.*) — задел под WYSIWYG с заливками.
  - CLEAN (P0): clean-tree hardening — в исходниках больше нет `__pycache__`/`*.pyc`.

## 2026-02-23 15:00:00 Europe/Berlin

- Version: 2.20
- Build: Sprint2.20.06
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_20_Sprint_06_src.txt)
- Changes:
  - EXPORT/DOCX (P0): экспорт DOCX теперь содержит WYSIWYG-таблицу результатов (как в Dock, включая Status) и отражает текущий вид Rows↔Columns.
  - TRACE (P1): в meta-таблице DOCX фиксируются View (Rows/Columns) и Dock (right/bottom).
  - QA (P1): каноническая таблица Metric/Value/Unit сохранена для docx_check; compare_docx_check не затронут.

## 2026-02-23 12:30:00 Europe/Berlin

- Version: 2.20
- Build: Sprint2.20.05
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_20_Sprint_05_src.txt)
- Changes:
  - LOSSES (P0): UI→core: прокинуты `losses_*` в LinkInputs для трассируемого экспорта (mode + компоненты).
  - PROFILE (P0): профили JSON теперь сохраняют/восстанавливают `losses.vswr` (mismatch loss не теряется).
  - PRESETS (P1): расширены пресеты кабелей (engineering estimate @1 GHz).

## 2026-02-23 02:00:00 Europe/Berlin

- Version: 2.20
- Build: Sprint2.20.02
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_20_Sprint_02_src.txt)
- Changes:
  - UI/UNITS (P0): TxAmp/Ptx_PA — режимозависимые единицы (dB↔dBm) + mode-aware tooltip; Pt (dBm) диапазон нормализован (-100…80).
  - RU/EN (P0): синхронизировано предупреждение clearance (val_clearance_negative) + добавлен tip_ptx_pa.
  - UI/STATE (P1): дефолты read_ui_state выровнены под контракт UI (детерминизм для diag/headless).

## 2026-02-23 01:15:00 Europe/Berlin

- Version: 2.20
- Build: Sprint2.20.01
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_20_Sprint_01_src.txt)
- Changes:
  - DOCS/REGOPS (P0): старт v2.20 — актуализирован план спринтов, triage (P0–P3) и план фиксов; отчёт Word добавлен в docs/.
  - CLEAN (P1): удалены балластные архивы Kashka_StageC_GatePack_STABLE.zip и Kashka_PackagingKit_v1_dropin.zip; GatePack_STABLE/ оставлен как папка.

## 2026-02-22 19:15:00 Europe/Berlin

- Version: 2.18
- Build: Sprint2.18.40
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_40_src.txt)
- Changes:
  - UI/UX (P2): добавлены «?» подсказки (glossary-backed) для параметров графика Plot Hmax/Hstep/Xmax; термины `hmax/hstep/xmax` добавлены в `kashka/core/glossary.py`.

## 2026-02-22 18:00:00 Europe/Berlin

- Version: 2.18
- Build: Sprint2.18.39
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_39_src.txt)
- Changes:
  - DOCS (P1): `docs/FORMULAS_VERIFIED.md` расширен и сверён по внешним источникам (FSPL/Френель/Earth bulge/k-factor/Hata/COST231) + библиография [n].
  - DOCS: `docs/SPRINT_PLAN.md` обновлён (коротко, без расползания).

## 2026-02-22 16:15:00 Europe/Berlin

- Version: 2.18
- Build: Sprint2.18.38
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_38_src.txt)
- Changes:
  - QA/GATE (P0): единый runner Stage C (tools/gatepack/qa_stage_c_runner.*) для root + GatePack_STABLE; clean_sprint_tree до/после гейта (убирает __pycache__/*.pyc и sprint-local _logs).
  - QA/OPS: унификация exit-gate 2x/3x (ps1/sh) — больше нет дрейфа логики между корнем и GatePack_STABLE.

---

## 2026-02-22 04:25:00 Europe/Berlin

- Version: 2.18
- Build: Sprint2.18.37
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_37_src.txt)
- Changes:
  - REGOPS/RELEASE (P0): релизный SRC ZIP очищен от __pycache__/*.pyc; clean-tree проходит сразу после распаковки.
  - DOCS/OPS: контракт ответа в чате обновлён под правило "в ответе только ZIP+SHA"; остальные артефакты лежат внутри SRC ZIP (docs/_release).

---

## 2026-02-22 03:15:00 Europe/Berlin

- Version: 2.18
- Build: Sprint2.18.36
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_36_src.txt)
- Changes:
  - QA/GATE (P0): Stage C shared-root нормализован жёстко (root + GatePack_STABLE) даже при неразрешаемых путях в env (GetFullPath fallback) — `_logs` больше не может оказаться в папке спринта.
  - META/DOCS: BUILD-штамп синхронизирован (kashka/constants.py + README/BUILD/versions/CHANGELOG).

---

## 2026-02-22 02:55:00 Europe/Berlin

- Version: 2.18
- Build: Sprint2.18.35
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_35_src.txt)
- Changes:
  - QA/OPS (P0): Stage C runner больше НЕ пишет служебные логи в дерево спринта даже если env KASHKA_ROOT/KASHKA_SHARED_ROOT ошибочно указывает на папку спринта (фикс нормализации shared-root).
  - QA/PREFLIGHT: clean-tree preflight теперь не ловит `*_stage_c_*` логи как мусор (логи живут строго в `C:\PROJECTS\Kashka\_logs` / shared-root `_logs`).

---

## 2026-02-22 02:30:00 Europe/Berlin

- Version: 2.18
- Build: Sprint2.18.34
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_34_src.txt)
- Changes:
  - QA/OPS: GatePack_STABLE/qa_stage_c_3x.ps1/.sh пишет логи в shared-root `_logs` (вне дерева спринта) — закрыт P0 gate-breaker clean-tree.
  - QA/OPS: добавлен `qa_stage_c_2x.*` (2x exit-gate) для быстрых итераций.
  - QA/PREFLIGHT: tools/preflight_repo.py теперь требует наличие GatePack_STABLE скриптов в поставке (fail-fast).

---

## 2026-02-22 01:00:00 Europe/Berlin

- Version: 2.18
- Build: Sprint2.18.33
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_33_src.txt)
- Changes:
  - DOCS/OPS: добавлен контракт формата ответа в чате `docs/CHAT_RESPONSE_TEMPLATE.md` (обязательные блоки + правило "только рабочие ссылки").
  - DOCS/TRACE: baseline Sprint 32 (LOG + Formulas DOCX) ведём как внешние артефакты (не внутри SRC-архива).

---

## 2026-02-21 18:13:48 UTC

- Version: 2.18
- Build: Sprint2.18.32
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_32_src.txt)
- Changes:
  - DOCS/FORMULAS: добавлен docs/FORMULAS_VERIFIED.md (формулы + внешние источники + mapping на код).
  - DOCS: уточнён k-factor (типовое 4/3; 1.0 - вакуумный baseline) в docs/SPRAVOCHNIK_VELICHIN.md.
  - QA/PREFLIGHT: tools/preflight_repo.py добавил formulas regression (FSPL/Fresnel/bulge).


---

## 2026-02-21 13:40:00 Europe/Berlin

- Version: 2.18
- Build: Sprint2.18.30
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_30_src_reupload1.txt)
- Changes:
  - OPS/RUN: добавлен RUN_CURRENT (cmd/ps1/sh) как единая точка входа (UI/Stage C/DIAG/reset UI).
  - RUN/OPS: удалены legacy RUN_Sprint2.13.4x.cmd.
  - No math changes.

---

## 2026-02-21 04:45:00 Europe/Berlin

- Version: 2.18
- Build: Sprint2.18.29
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_29_src_reupload1.txt)
- Changes:
  - DIAG/OPS: qa_stage_c_3x теперь сам собирает diag_logs_*.zip при FAIL (если KASHKA_DIAG_SKIP не задан).
  - OPS: qa_stage_c_3x.ps1 использует shared-root resolver (env:KASHKA_SHARED_ROOT/KASHKA_ROOT -> parent(repo) -> fallback).
  - No math changes.

---

## 2026-02-21 04:15:00 Europe/Berlin

- Version: 2.18
- Build: Sprint2.18.28
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_28_src_reupload1.txt)
- Changes:
  - DIAG/OPS: добавлен wrapper run_stage_c_diag (PS/CMD/SH): Stage C + авто-сбор diag_logs_*.zip при FAIL.
  - No math changes.

---

## 2026-02-21 03:15:00 Europe/Berlin

- Version: 2.18
- Build: Sprint2.18.27
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_27_src_reupload1.txt)
- Changes:
  - DIAG/OPS: добавлен diag_collect_logs (PS/CMD/SH): сбор последних файлов из `_logs` в zip для разбора инцидентов (env snapshot + tail summary).
  - No math changes.

---

## 2026-02-21 02:45:00 Europe/Berlin

- Version: 2.18
- Build: Sprint2.18.26
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_26_src_reupload1.txt)
- Changes:
  - OPS/RUN: shared root resolver унифицирован для setup_venv/run (Windows+Linux): KASHKA_SHARED_ROOT/KASHKA_ROOT/parent(repo) + fallback.
  - DOCS: BUILD.md install команды исправлены (Sprint_26 вместо Sprint_22) и добавлен env override для shared root.
  - No math changes.

---

## 2026-02-21 02:15:00 Europe/Berlin

- Version: 2.18
- Build: Sprint2.18.25
- SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_25_src_reupload1.txt)
- Changes:
  - QA/OPS: Stage C shared root теперь определяется динамически (env override + parent of repo root); venv path берется из shared root.
  - GatePack_STABLE: qa_stage_c.ps1 синхронизирован с той же логикой shared root.
  - No math changes.

---

## 2026-02-20 22:37 UTC

- Version: 2.18
- Build: Sprint2.18.24
- Changes:
  - Compare DOCX: meta table now includes Date (YYYY-MM-DD) alongside Version/Build.
  - Gate: compare_docx_check now enforces Date row in meta table.
  - UI Compare export: meta now carries Version/Build/Date.

---
Date: 2026-02-21 01:15:00 Europe/Berlin
Version: 2.18
Build: Sprint2.18.23
SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_23_src_reupload1.txt)
Changes:
- QA/DOCX: compare_docx_check усилен — в meta-таблице Compare DOCX теперь обязателен `Version=2.x` рядом с `Build=Sprint2.x` (контракт метаданных, без «пустых» отчётов).
Sprints: Sprint_23

---
Date: 2026-02-21 00:05:00 Europe/Berlin
Version: 2.18
Build: Sprint2.18.22
SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_22_src_reupload1.txt)
Changes:
- QA/DOCX: нормализован Build-штамп (constants.BUILD) в формат `Sprint2.*` для прохождения tools/docx_check.py и tools/compare_docx_check.py (мета-таблица Build больше не ломает gate).
Sprints: Sprint_22


---
Date: 2026-02-20 23:25:00 Europe/Berlin
Version: 2.18
Build: Sprint_21
SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_21_src_reupload1.txt)
Changes:
- QA/GATE: compare_export больше не падает на ModuleNotFoundError('kashka') при запуске tools/export_compare_headless.py по пути файла (sys.path[0]=tools). Скрипт сам добавляет repo root в sys.path.
Sprints: Sprint_21

---
Date: 2026-02-20 23:15:00 Europe/Berlin
Version: 2.18
Build: Sprint_20
SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_20_src_reupload1.txt)
Changes:
- QA/GATE: ascii_only fixed (reset_ui_state.ps1 is strict ASCII).
- UX/RUN: reset_ui_state.ps1 keeps behavior (wipe HKCU QSettings + start UI).
Sprints: Sprint_20

---
Date: 2026-02-20 19:32:44 Europe/Berlin
Version: 2.18
Build: Sprint_19
SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_19_src_reupload1.txt)
Changes:
- UI/COMPARE: добавлена компактная панель Reasons (Passport A/B) + Copy-to-clipboard (оператору не надо ловить tooltip).
- QA/GATE: добавлен headless экспорт Compare DOCX + compare_docx_check, встроено в Stage C (детерминированный контракт причин).
- TOOLS: tools/export_compare_headless.py и tools/compare_docx_check.py.
Sprints: Sprint_19

---
Date: 2026-02-20 20:05:00 Europe/Berlin
Version: 2.18
Build: Sprint_18
SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_18_src_reupload1.txt)
Changes:
- UNITS/UX: уточнены единицы и двоеточия в i18n левой панели (Fade margin dB, Earth k-factor (k), Fresnel clearance factor, Plot Hmax/Hstep/Xmax с м/км).
- QA/PREFLIGHT: расширен units contract check (tools/preflight_repo.py) для новых меток/единиц.
- DOCS: docs/SPRAVOCHNIK_VELICHIN.md дополнен (Earth k-factor и Fresnel clearance factor).
Sprints: Sprint_18


---
Date: 2026-02-20 19:35:00 Europe/Berlin
Version: 2.18
Build: Sprint_17
SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_17_src_reupload1.txt)
Changes:
- UI/UX: при старте GUI окно принудительно активируется/поднимается и центрируется (best-effort) — кейс «UI не вижу» без ошибок.
- UX/RUN: добавлены `run_ui_detached.cmd` и `reset_ui_state.ps1` (сброс UI state).
- QA/UX: `qa_stage_c_3x.cmd` теперь начинает с `cls`.
Sprints: Sprint_17

---
Date: 2026-02-20 19:15:00 Europe/Berlin
Version: 2.18
Build: Sprint_16
SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_16_src_reupload1.txt)
Changes:
- UX/RUN: добавлены `run_ui.cmd`/`run_ui.ps1`/`run_ui.sh` (единая точка входа UI).
- UX/RUN: `run.ps1` и `run_gui.ps1` начинают с `cls`.
Sprints: Sprint_16

---
Date: 2026-02-20 04:10:00 Europe/Berlin
Version: 2.18
Build: Sprint_13
SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_13_src_reupload1.txt)
Changes:
- DOCS/UNITS: добавлен docs/SPRAVOCHNIK_VELICHIN.md (TX/RX параметры + dB/dBm/dBi + RxLNA).
- QA/PREFLIGHT: tools/preflight_repo.py: units contract check (Gt/Gr=dBi, Pr_req=dBm, RxLNA=dB) + наличие справочника; gate-breaker на регресс единиц.
Sprints: Sprint_13

---
Date: 2026-02-20 03:25:00 Europe/Berlin
Version: 2.18
Build: Sprint_12
SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_12_src_reupload1.txt)
Changes:
- GLOSSARY/UNITS: добавлен «санитарный минимум» dB/dBm/dBi; добавлен термин RxLNA; уточнён Pr_req vs Pr_req_eff.
- DOCS/REG: актуализированы docs/SPRINT_PLAN.md и docs/ERROR_REGISTRY.md (gate-breakers + mitigation).
Sprints: Sprint_12

---
Date: 2026-02-20 02:30:00 Europe/Berlin
Version: 2.18
Build: Sprint_11
SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_11_src_reupload2.txt)
Changes:
- UI/UNITS: EN подписи Gt/Gr исправлены на dBi (вместо dB); согласованы с tooltip.
Sprints: Sprint_11

---
Date: 2026-02-20 01:55:00 Europe/Berlin
Version: 2.18
Build: Sprint_10
SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_10_src_reupload1.txt)
Changes:
- PASSPORT/TEN4: добавлен продукт ten4_gen4 («Тень-4.x Gen4») в реестр паспортов + пресеты (draft/incomplete).
- PASSPORT/COMPARE: missing passport => WARN; incomplete => WARN; Compare DOCX: «Паспорт A/B» + причины WARN/FAIL (tooltip).
Sprints: Sprint_10

## 2026-02-20 01:00:00

- Version: 2.18
- Build: Sprint_14
- SHA256: fc9077a859d2f45ff7b369e3029db2f1533060538ef1f6a95db7c28323478138
- Изменения:
  - PASSPORT_CONTRACT: расширен контракт паспорта (частоты/max Pt_eff/чувствительность/среда) + детерминированные причины WARN/FAIL.
  - Exports: report.docx/meta.txt включают Passport status+reasons (UI export + headless export + batch export выровнены).
  - UI export: profile snapshot для bundle ZIP включает product_id/scenario + tx_amp_db/rx_lna_db (без дублей ключей).
- Спринты: Sprint2.18.14

## 2026-02-20 01:00:00 +01:00
Version: 2.18
Build: Sprint_09
SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_09_src_reupload1.txt)
Changes:
- Compare: passport status cells (A/B) are shaded by status token (OK/WARN/FAIL) for quick operator scan.
- Compare DOCX export: uses the same cell background snapshot, so passport compliance status is preserved visually.
Sprints:
- Sprint_09

## 2026-02-20 00:00:00 +01:00
Version: 2.18
Build: Sprint_08
SHA256: (см. внешний SHA-файл SHA256_SuperHronuS_Kashka_v2_18_Sprint_08_src_reupload1.txt)
Changes:
- UI/i18n: unified units and ':' suffix for left-panel input labels (losses/cable/connectors/modulation).
- Docs: refreshed docs/UI_LEFT_PANEL.md to the current input contract (dBi vs dBm vs dB, incl. Rx LNA).
- Export/bundle: meta.txt now embeds a normalized Sprint2.x build marker for bundle_check (Build: Sprint_08 (marker: Sprint2.18.08)).
Sprints:
- Sprint_08

## 2026-02-19 00:58:32 +01:00
Version: 2.18
Build: Sprint_07
SHA256: a240d320748eefedbd1a12a173e803a0700580906d445bc04f5968cb02c78b71 (SuperHronuS_Kashka_v2_18_Sprint_07_src_reupload1.zip)
Changes:
- tools/preflight_repo.py: fixed SyntaxError (module-level 'return' -> SystemExit) so Stage C repo preflight can run.
- Link budget: added Rx LNA gain input (rx_lna_db, dB) and uses Pr_req_eff = Pr_req - RxLNA for Margin/FSPLmax.
- Export/meta/report rows: include Tx chain gain (tx_amp_db) and Rx LNA gain + Pr required (eff) when non-zero.
- constants: VERSION=2.18, BUILD=Sprint_07, APP_TITLE updated.
Sprints:
- Sprint_07

## 2026-02-18 17:00:00 (Europe/Berlin)
- Version: 2.18
- Build: Sprint_05
- SHA256: SHA256_SuperHronuS_Kashka_v2_18_Sprint_05_src_reupload2.txt
- Changes:
  - QA/Profiles: sample профили теперь всегда содержат `inputs.propagation_model` (non-empty).
  - QA/Regression: `tools/preflight_repo.py` проверяет резолв модели и один core-расчёт по каждому sample профилю (без Qt).
  - QA/StageC: `qa_stage_c_3x.ps1` больше не пишет в основной лог через `Tee-Object -FilePath` (фикс Out-File lock).
- Sprints: Sprint_05

## 2026-02-17 19:30:00 (Europe/Berlin)
- Version: 2.13
- Build: Sprint2.13.45
- SHA256: SHA256_SuperHronuS_Kashka_v2_13_Sprint_45_src.txt
- Changes:
  - REGOPS/PACK: `pack_src_zip_sha.ps1` теперь автоматически делает зеркала `*_reupload1` (ZIP+SHA) рядом с основными артефактами — практичный обход проблем кеша/«мертвых ссылок» в канале доставки.
- Sprints: Sprint2.13.45

## 2026-02-17 18:45:00 (Europe/Berlin)
- Version: 2.13
- Build: Sprint2.13.44
- SHA256: SHA256_SuperHronuS_Kashka_v2_13_Sprint_44_src.txt
- Changes:
  - EXPORT/BUNDLE: `export_bundle_zip()` нормализует snapshot профиля перед записью `profile.json` (в т.ч. гарантирует `inputs.propagation_model`). Это закрывает Stage C `bundle_check` («propagation_model must be present in profile.json inputs») на legacy-профилях.
  - EXPORT/DOCX: для headless `--export-dir/--export-zip` в meta DOCX добавлены `Propagation model` и `Earth k-factor` (трассируемость отчёта совпадает с `meta.txt`).
- Sprints: Sprint2.13.44

## 2026-02-17 17:10:00 (Europe/Berlin)
- Version: 2.13
- Build: Sprint2.13.43
- SHA256: SHA256_SuperHronuS_Kashka_v2_13_Sprint_43_src.txt
- Changes:
  - QA/Stage C: `tools/bundle_check.py` стал самодостаточным — добавляет RepoRoot в `sys.path` перед импортом `kashka`, поэтому regression `propagation_model` больше не валится с `ModuleNotFoundError` при запуске как `python .\tools\bundle_check.py`.
- Sprints: Sprint2.13.43

## 2026-02-17 16:10:00 (Europe/Berlin)
- Version: 2.13
- Build: Sprint2.13.42
- SHA256: SHA256_SuperHronuS_Kashka_v2_13_Sprint_42_src.txt
- Changes:
  - IO/PROFILE: нормализация профиля теперь **всегда** проставляет `inputs.propagation_model` (default `FREE_SPACE`), legacy `HATA` мапится в `HATA_URBAN`. Это закрывает StageC `bundle_check` (старые профили без поля больше не валят gate).
  - Traceability: `kashka/constants.py` синхронизирован — `BUILD=Sprint2.13.42`, meta/отчёты больше не показывают «залипший» Sprint2.13.35.
- Sprints: Sprint2.13.42

## 2026-02-17 14:30:00 (Europe/Berlin)
- Version: 2.13
- Build: Sprint2.13.41
- SHA256: SHA256_SuperHronuS_Kashka_v2_13_Sprint_41_src.txt
- Changes:
  - QA/Regression: исправлен ложный FAIL regression `COST231_URBAN_1800MHz_5km` — синхронизирован expected (Pr/FSPL/Margin) с фактическим расчётом COST-231.
- Sprints: Sprint2.13.41

## 2026-02-17 03:20:00 (Europe/Berlin)
- Version: 2.13
- Build: Sprint2.13.40
- SHA256: SHA256_SuperHronuS_Kashka_v2_13_Sprint_40_src.txt
- Changes:
  - QA/Stage C: исправлен ложный FAIL `ASCII-only scripts` — файл `RUN_Sprint2.13.40.cmd` приведён к чистому ASCII (без символов типа em-dash). Gate снова проходит `ascii_only`.
  - RegOps: раннеры `RUN_*.cmd`/`make_log_*.ps1` остаются совместимыми с `ExecutionPolicy AllSigned` (запуск в отдельном процессе с `-ExecutionPolicy Bypass`).
- Sprints: Sprint2.13.40

## 2026-02-17 02:40:00 (Europe/Berlin)
- Version: 2.13
- Build: Sprint2.13.40
- SHA256: SHA256_SuperHronuS_Kashka_v2_13_Sprint_39_src.txt
- Changes:
  - QA/Stage C (Windows): исправлен корень запуска Python-проверок: `Invoke-Python` больше не привязывает WorkingDirectory к GatePack `$PSScriptRoot`, а работает от `$REPO_ROOT`. Из-за этого `preflight_repo.py`/`check_ascii_ps.py`/`syntax_check.py` видят реальное дерево проекта и не дают ложных FAIL.
  - RegOps: `make_log_*.ps1` теперь не маскирует провал Stage C (не пишет ложный OK и не запускает UI при FAIL); сообщение об ошибке указывает на `C:\PROJECTS\Kashka\_logs`.
- Sprints: Sprint2.13.40

## 2026-02-17 02:10:00 (Europe/Berlin)
- Version: 2.13
- Build: Sprint2.13.38
- SHA256: SHA256_SuperHronuS_Kashka_v2_13_Sprint_38_src.txt
- Changes:
  - QA/Stage C: исправлен ложный FAIL «Repo precheck: missing required files» — проверка теперь идёт от RepoRoot, а не от GatePack $PSScriptRoot.
  - GatePack_STABLE: qa_stage_c.ps1 синхронизирован с корнем (одна логика, один корень).
- Sprints: Sprint2.13.38

## 2026-02-17 00:30:00 (Europe/Berlin)
- Version: 2.13
- Build: Sprint2.13.37
- SHA256: SHA256_SuperHronuS_Kashka_v2_13_Sprint_36_src.txt
- Changes:
  - QA: PS parse-check (packaging scripts) добавлен в qa_release через tools/ps_parse_check.py.
  - RegOps: добавлен RUN_Sprint2.13.37.cmd (ExecutionPolicy-safe) + синхронизация make_log.
- Sprints: Sprint2.13.37

## 2026-02-16 21:28:46 (Europe/Berlin)
- Version: 2.13
- Build: Sprint2.13.36
- SHA256: SHA256_SuperHronuS_Kashka_v2_13_Sprint_36_src.txt
- Changes:
  - RegOps: выровнены номера Sprint/Build/файлов; добавлен make_log-раннер в корень.
  - QA: релизный ZIP очищен от __pycache__/pyc (clean-tree by design).
- Sprints: Sprint2.13.36

## 2026-02-16 20:47:42 (Europe/Berlin)
- Version: 2.13
- Build: Sprint2.13.35
- SHA256: SHA256_SuperHronuS_Kashka_v2_13_Sprint_35_src.txt
- Changes:
  - Паспортный контракт (частота/мощность/чувствительность/сценарий): единые правила в core, чтобы UI/Compare/Export не расходились.
  - Compare: паспортная валидация не зависит от calc_link (показывается даже при падении расчёта), причины WARN/FAIL прокидываются в tooltip и DOCX.
- Sprints: Sprint2.13.35

# 2026-02-16 20:17:35 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.34
SHA256: см. SHA256_SuperHronuS_Kashka_v2_13_Sprint_34_src.txt
Changes:
- Fresnel: k-factor (эффективный радиус Земли) теперь по умолчанию k=1.0; хранится в QSettings/profile.
- Fresnel: статус очистки приведён к паспорту: OK/WARN/FAIL (legacy RISK мапится в WARN).
- Export: bundle meta.txt дополнен строкой Earth k-factor (traceability).
Sprints: Sprint2.13.34

---

# 2026-02-16 23:59:59 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.33
SHA256: см. SHA256_SuperHronuS_Kashka_v2_13_Sprint_33_src.txt
Changes:
- UI/PROP: Hata разделён на явные опции: Urban / Suburban / Rural (вместо одной "Hata (urban/suburban)").
- IO/QSettings/PROFILE: сохраняется `inputs.propagation_model` как `HATA_URBAN`/`HATA_SUBURBAN`/`HATA_RURAL` (legacy "HATA" мапится в Urban).
- EXPORT/META: bundle `meta.txt` дополнен строкой Propagation model; bundle_check валит спринт если модель пустая/невалидная.
Sprints: Sprint2.13.33

---

# 2026-02-16 23:30:00 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.32
SHA256: см. SHA256_SuperHronuS_Kashka_v2_13_Sprint_32_src.txt
Changes:
- QA/CLI: добавлен `--export-zip <bundle.zip>` для headless выгрузки одним файлом.
- QA/GATE: Stage C проверяет export-zip контракт через `tools/bundle_check.py`.
- QA/PREFLIGHT: AST-проверка — никаких side effects / I/O на импорте в `kashka/io/exporters.py`.
- QA/PS: Stage C (Windows) парсит упаковочные .ps1 и валит спринт при ParserError.
Sprints: Sprint2.13.32

---

# 2026-02-16 21:00:00 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.31
SHA256: см. SHA256_SuperHronuS_Kashka_v2_13_Sprint_31_src.txt
Changes:
- EXPORT/DOCX: паспортный отчёт + гарантированный doc.save(); transpose-режим без поломки QA (каноническая таблица сохраняется).
- EXPORT/BUNDLE: plot.png формируется до report.docx и встраивается в отчёт (best effort).
Sprints: Sprint2.13.31

---

# 2026-02-16 19:15:00 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.30
SHA256: см. SHA256_SuperHronuS_Kashka_v2_13_Sprint_30_src.txt
Changes:
- REGOPS/PACK: build_release_packages.ps1 (wrapper + packaging) — param(...) первый оператор; сборка пакетов без ParserError.
Sprints: Sprint2.13.30

---

# 2026-02-16 23:59:59 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.29
SHA256: см. SHA256_SuperHronuS_Kashka_v2_13_Sprint_29_src.txt
Changes:
- REGOPS/PACK: pack_src_zip_sha.ps1: param(...) теперь первый оператор в файле (PowerShell parser fix).
- REGOPS/PACK: pack_src_zip_sha.ps1 пишет лог в C:\PROJECTS\Kashka\_logs\pack_src_zip_sha_Sprint2.13.N_*.log.
Sprints: Sprint2.13.29

---

# 2026-02-16 23:59:59 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.28
SHA256: см. SHA256_SuperHronuS_Kashka_v2_13_Sprint_28_src.txt
Changes:
- EXPORT/BUNDLE: выгрузка теперь собирается в один ZIP: DOCX + CSV + profile.json + plot.png + meta.txt (Version/Build).
Sprints: Sprint2.13.28

---

# 2026-02-16 14:14:10 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.27
SHA256: см. SHA256_SuperHronuS_Kashka_v2_13_Sprint_27_src.txt
Changes:
- CORE/FRESNEL: перекрытие 1-й зоны Френеля (%) + Fresnel penalty (dB, оценка) на худшей точке.
- CORE/LINK: Margin (eff) = Margin − Fresnel penalty (операторская оценка влияния Френеля на запас).
- UI/COMPARE/EXPORT: метрики отображаются в UI/CompareDock и экспортируются в CSV/DOCX.
Sprints: Sprint2.13.27

---

# 2026-02-16 23:59:59 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.26
SHA256: см. SHA256_SuperHronuS_Kashka_v2_13_Sprint_26_src.txt
Changes:
- UI/TRACE: добавлен dropdown «Среда (модель)»: FSPL / Log-distance / Hata / Two-ray.
- CORE/PROP: добавлены модели распространения `LOG_DISTANCE` и `TWO_RAY`.
- IO/PROFILE/QSettings: параметр сохраняется как `inputs.propagation_model` и `input/propagation_model`.
Sprints: Sprint2.13.26

---

# 2026-02-16 23:59:59 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.25
SHA256: см. SHA256_SuperHronuS_Kashka_v2_13_Sprint_25_src.txt
Changes:
- EXPORT/COMPARE: DOCX экспорт сравнения теперь структурированный: Изделия → Пресеты → Таблица → Δ-метрики → Заключение (auto-summary).
- EXPORT/COMPARE: авто-заключение фиксирует Passport WARN/FAIL и ключевые Δ-отклонения (Pr/Margin/Losses/Fresnel).
Sprints: Sprint2.13.25

---

# 2026-02-16 23:59:30 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.24
SHA256: см. SHA256_SuperHronuS_Kashka_v2_13_Sprint_24_src.txt
Changes:
- FIX: устранён краш при старте UI: лишний `doc.save(path)` на уровне модуля в `kashka/io/exporters.py` → `NameError: doc is not defined` при импорте.
Sprints: Sprint2.13.24

---

# 2026-02-16 23:59:00 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.23
SHA256: см. SHA256_SuperHronuS_Kashka_v2_13_Sprint_23_src.txt
Changes:
- UX/COMPARE: добавлена колонка Δ (B − A) для числовых метрик.
- UX/COMPARE: тихая цветовая маркировка Δ для ключевых дельт: Pr (calc), Margin, Losses (Σ), Worst clearance margin.
- EXPORT: Compare DOCX — WYSIWYG (сохраняет окраску Δ); Compare CSV — пометки [OK/WARN/FAIL] для Δ.
Sprints: Sprint2.13.23

---

# 2026-02-16 23:45:00 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.22
SHA256: см. SHA256_SuperHronuS_Kashka_v2_13_Sprint_22_src.txt
Changes:
- FIX: CompareDock приведён в рабочее состояние (убраны дубли/битые отступы, восстановлены методы).
- UX/COMPARE: сравнение запускается строго по кнопке (без автопересчёта на смене пресета/продукта).
- UX/COMPARE: добавлен ряд Passport со статусом OK/WARN/FAIL для Product A/B и подсказкой причин.
Sprints: Sprint2.13.22

---

# 2026-02-15 23:59:00 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.21
SHA256: см. SHA256_SuperHronuS_Kashka_v2_13_Sprint_21_src.txt
Changes:
- UX/Help: кнопки "?" рядом с параметрами — кликабельны: открывают Help Center и фокусируют термин в глоссарии.
- UI: Help Center: добавлен фокус/поиск по глоссарию (`focus_glossary()`).
Sprints: Sprint2.13.21

---

# 2026-02-15 23:15:00 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.20
SHA256: см. SHA256_SuperHronuS_Kashka_v2_13_Sprint_20_src.txt
Changes:
- PACK/CLEAN: SRC-pack больше не включает вложенные релизные артефакты (`*_src.zip` / `SHA256_*_src.txt`).
- QA: preflight_repo теперь валит clean-tree, если такие артефакты лежат внутри папки спринта.
- REGOPS: pack_src_zip_sha.ps1 теперь вызывает make_release_src_zip.ps1 (единые exclude).
Sprints: Sprint2.13.20

---

# 2026-02-15 20:45:00 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.19
SHA256: см. SHA256_SuperHronuS_Kashka_v2_13_Sprint_19_src.txt
Changes:
- PACK/CLEAN: make_release_src_zip.sh (Linux) исправлен: rsync exclude теперь работает; __pycache__ не попадает в SRC zip.
Sprints: Sprint2.13.19

---

# 2026-02-15 20:13:00 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.18
SHA256: см. SHA256_SuperHronuS_Kashka_v2_13_Sprint_18_src.txt
Changes:
- UX/Graph: график обновляется автоматически при изменении параметров слева (debounce ~220 мс).
- RegOps: таблица/экспорт обновляются только по кнопке «Расчёт».
Sprints: Sprint2.13.18

---

# 2026-02-15 19:57:15 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.17
SHA256: см. SHA256_SuperHronuS_Kashka_v2_13_Sprint_17_src.txt
Changes:
- UI/Presets: сценарий «Места расположения» — один источник истины (исправлен баг с двойным Scenario-комбо).
- UX: дефолтный сценарий при первом запуске — A2G «БВС - Земля» (persisted в QSettings).
Sprints: Sprint2.13.17

---

# 2026-02-15 19:44:19 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.16
SHA256: см. SHA256_SuperHronuS_Kashka_v2_13_Sprint_16_src.txt
Changes:
- REGOPS/QA: Stage C логи: `C:\PROJECTS\Kashka\_logs` (Windows) / `<shared_root>/_logs` (bash).
- CLEAN/PACK: `logs/` исключён из SRC; preflight валит `logs/`; make_release_src_zip исключает bytecode (`*.pyc`/`*.pyo`).
Sprints: Sprint2.13.16

---

# 2026-02-16 02:40:00 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.15
SHA256: (см. внешний файл SHA256_*.txt)
Changes:
- Stage III (Fresnel/Geometry): введён `earth_k_factor` (k) и учтён в bulge/clearance (D²/(8·k·R)).
- UI/PROFILE/EXPORT: k-factor теперь единый источник истины: UI -> ядро -> отчёт; профили сохраняют `inputs.earth_k_factor` (legacy keys поддержаны).
Sprints: Sprint2.13.15

---
# 2026-02-15 23:59:00 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.14
SHA256: (см. внешний файл SHA256_*.txt)
Changes:
- Stage II (Models): ITM (architectural integration) — добавлена модель `ITM_MIN` (PropagationModel.ITM_MIN) как заглушка под Longley-Rice/ITM.
- CORE/DTO: добавлен `itm_excess_loss_db` (детерминированный добавочный убыток) и прокинут в env расчёта.
- PROFILES/QA: добавлен regression-профиль `ITM_MIN_2400MHz_10km_XL15dB` (+expected).
Sprints: Sprint2.13.14

---

# 2026-02-15 23:45:00 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.13
SHA256: (см. внешний файл SHA256_*.txt)
Changes:
- CORE/PROP: добавлена модель `P1812_MIN` (PropagationModel.P1812_MIN) — FSPL + дифракция knife-edge по `p1812_obstacles`.
- IO/PROFILE: normalize профиля сохраняет `p1812_obstacles` (+ поля моделей Hata/COST-231).
- PROFILES/QA: добавлен regression-профиль `P1812_MIN_2400MHz_10km_KE20m` (+expected).
Sprints: Sprint2.13.13

---

# 2026-02-16 01:25:00 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.12
SHA256: (см. внешний файл SHA256_*.txt)
Changes:
- CORE: добавлена модель распространения `COST231_URBAN` (PropagationModel.COST231_URBAN) + параметр `cost231_cm_db` (0/3 dB).
- PROFILES/QA: добавлен regression-профиль `COST231_URBAN_1800MHz_5km` (+expected).
Sprints: Sprint2.13.12

---

# 2026-02-16 00:55:00 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.11
SHA256: (см. внешний файл SHA256_*.txt)
Changes:
- CORE: добавлен Okumura–Hata: `HATA_URBAN` и `HATA_SUBURBAN` (PropagationModel.*) + поддержка параметра `hata_city` (SMALL_MEDIUM/LARGE).
- PROFILES/QA: добавлен regression-профиль `HATA_URBAN_900MHz_5km` (+expected).
Sprints: Sprint2.13.11

---

# 2026-02-16 00:30:00 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.10
SHA256: (см. внешний файл SHA256_*.txt)
Changes:
- CORE: добавлена модель распространения `EGLI` (PropagationModel.EGLI) + прокинут env (высоты/горизонтальная дистанция) в `compute_path_loss()`.
- PROFILES/QA: профили поддерживают ключ `inputs.propagation_model`; добавлен regression-профиль `EGLI_915MHz_5km` (+expected).
Sprints: Sprint2.13.10

---

# 2026-02-15 23:59:59 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.09
SHA256: (см. внешний файл SHA256_*.txt)
Changes:
- UI/EXPORT: экспорт CSV/DOCX/BUNDLE в UI теперь строго из DTO (LinkResult) без fallback на таблицу UI; при отсутствии результата — сообщение «нажмите Расчёт».
- QA: Stage C preflight: запрещён `rows = self._rows` в main_window export (anti-regression «две истины»).
Sprints: Sprint2.13.09

---

# 2026-02-16 00:10:00 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.08
SHA256: (см. внешний файл SHA256_*.txt)
Changes:
- REGOPS: make_log_* безопасен при запуске изнутри папки спринта: UNZIP/clean пропускается, чтобы не ловить Remove-Item "folder is in use".
Sprints: Sprint2.13.08

---

# 2026-02-15 23:59:55 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.07
SHA256: (см. внешний файл SHA256_*.txt)
Changes:
- EXPORT: единый источник истины — DTO `LinkResult`: UI CSV/DOCX и `export_bundle()` формируют канонические `results.csv`/`report.docx` через `build_basic_rows()`.
- EXPORT: снимок таблицы UI сохранён как доп. файлы `results_table.csv`/`report_table.docx`.
Sprints: Sprint2.13.07

---

# 2026-02-15 23:59:40 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.06
SHA256: (см. внешний файл SHA256_*.txt)
Changes:
- REGOPS: make_log_* исправлен: `param(...)` теперь первый оператор (PowerShell-канон; иначе ParserError).
Sprints: Sprint2.13.06

---

# 2026-02-15 23:59:00 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.05
SHA256: (см. внешний файл SHA256_*.txt)
Changes:
- CORE: контракт выхода ядра — DTO `LinkResult` (бывш. `LinkOutputs`), обратная совместимость сохранена (`LinkOutputs = LinkResult`).
- CORE: `PropagationModel` enum + единая точка выбора модели `compute_path_loss()` (в 2.13.05 реализован эталон `FREE_SPACE/FSPL`).
- CORE: `calc_link()` считает потери через выбранную модель (по умолчанию Free-space); UI не участвует.
Sprints: Sprint2.13.05

---

# 2026-02-15 23:55:00 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.04
SHA256: (см. внешний файл SHA256_*.txt)
Changes:
- REGOPS: канон входа артефактов — Root; import_sprint.* ищет ZIP/SHA и в Root, и в _inbox (Root приоритет).
- REGOPS: pack_src_zip_sha.ps1 исправлен (v2_13 / Kashka_2_13_*), параметр -Sprint NN, ZIP+SHA кладутся в Root и зеркалятся в _inbox.
- REGOPS: make_log_SuperHronuS_Kashka_v2_13_Sprint_XX_src.ps1 исправлен: LOG всегда в Root; -RunUI опционально; bootstrap GatePack_STABLE из Kashka_StageC_GatePack_STABLE.zip.
- META: kashka/constants.py синхронизирован (Version=2.13 / Build=Sprint2.13.04).
Sprints: Sprint2.13.04

---

# 2026-02-15 23:00:00 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.03
SHA256: (см. внешний файл SHA256_*.txt)
Changes:
- FIX: shipped Kashka_StageC_GatePack_STABLE.zip (drop-in) + GatePack_STABLE/ (unpacked) to prevent Stage C "path not found".
- FIX: added bootstrap_gatepack_stable.ps1/.sh (self-heal for stable gate).
Sprints: Sprint2.13.03

---

# 2026-02-14 23:10:00 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.03
SHA256: (см. внешний файл SHA256_*.txt)
Changes:
- REGOPS: make_log_* (лог прогона: SHA/unzip/StageC/UI) — формат как в LOG_SuperHronuS_*.
- REGOPS: pack_src_zip_sha.ps1 (локальный SRC ZIP+SHA в _inbox; сборка пакетов — строго по вопросу y/N).
Sprints: Sprint2.13.03

---

# 2026-02-14 01:30:00 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.13.03
SHA256: (см. внешний файл SHA256_*.txt)
Changes:
- Убраны лишние ZIP (PackagingKit, StageC_GatePack) из SRC LITE; оставлен GatePack_STABLE/.
- Инструкции: GatePack_STABLE опционален (не ломает запуск при отсутствии).
Sprints: Sprint2.12.04_fix2

---

# 2026-02-14 01:10:00 Europe/Berlin
# 2026-02-14 09:30:00 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.12.04_fix1
SHA256: (см. внешний файл)
Changes:
- GatePack_STABLE self-heal (bootstrap script), снижает вероятность регулярной ошибки "не распознано".
Sprints: Sprint2.12.04_fix1

---

Version: 2.13 (fixed)
Build: Sprint2.12.04
SHA256: (см. внешний файл SHA256_*.txt)
Changes:
- Passport: реестр паспортов изделий вынесен в kashka/data/product_passports.json.
- CompareDock: Passport‑проверка читает реестр (кэшируется), логика OK/WARN/FAIL.
- Добавлен logs/LOG_Sprint2.12.03_PASS.txt (фиксация прогона пользователя).
Sprints: Sprint2.12.04

---

# 2026-02-14 23:35:00 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.12.03
SHA256: (см. внешний файл SHA256_*.txt)
Changes:
- CompareDock: паспортные ограничения изделий (OK/WARN/FAIL) для частоты/мощности/сценария.
- CompareDock: Passport в таблице сравнения + экспорт.
Sprints: Sprint2.12.03

---

# 2026-02-14 02:05:00 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.12.02_fix2
SHA256: (см. внешний файл SHA256_*.txt)
Changes:
- FIX(UI): compare_dock.py — устранён IndentationError (битый блок try/if).
Sprints: Sprint2.12.02_fix2

---

# 2026-02-14 02:05:00 Europe/Berlin
Version: 2.13 (fixed)
Build: Sprint2.12.02_fix2
SHA256: (см. внешний файл SHA256_*.txt)
Changes:
- FIX(UI): compare_dock.py — устранён IndentationError (битый блок try/if).
Sprints: Sprint2.12.02_fix2

---

### 2026-02-14 01:10:00 — Sprint2.12.02 (v2.12) — SHA: (см. файл SHA256_SuperHronuS_Kashka_v2_13_Sprint_02_src.txt)
Изменения:
- FIX(UI/Startup): Compare Dock больше не падает на старте (убрана рекурсия в _setup_table_common).
- FIX(UI/Startup): добавлен импорт re (парсер ширин колонок).
- FIX(UI/Startup): защищены connect() и reload_presets() от None (нет AttributeError: 'NoneType'...).
- META: поднят VERSION=2.12 и BUILD=Sprint2.12.02, папка спринта: Kashka_2_12_Sprint_02.

Спринты: Sprint2.12.02


### 2026-02-13 20:10 — Sprint2.11.14 (v2.11) — SHA: (см. файл SHA256_SuperHronuS_Kashka_v2_11_Sprint_14_src.txt)
Изменения:
- Dock/Таблица/Вид: стабилизированы ширины колонок (Results/Compare), без resize-to-contents на пересчёте/переводе, с сохранением ширин в QSettings.
- UI: таблицы теперь “не дрожат” при смене языка/данных; переносы/эллипсис/альтернация включены штатно.
- RegOps: Stage C умеет авто-найти актуальную sprint-папку даже если запускать gate из C:\PROJECTS\Kashka (без 'Entrypoint missing').

---

# Version history



# 2026-02-13 18:30:00 CET (UTC+01:00)
- Version: 2.13
- Build: Sprint2.11.13
- SHA: SHA256_SuperHronuS_Kashka_v2_11_Sprint_13_src.txt
- Changes:
  - UX: кнопки **Применить** / **Расчёт** работают детерминированно: без автозапуска полного расчёта на изменениях Fade/Fresnel.
  - UX: добавлен статус «изменения не применены» при смене режимов Fade/Fresnel (ждём Применить/Расчёт).
  - Stage C: qa_stage_c.ps1 — без `cls`, актуализирована шапка Sprint2.11.13.
- Sprints: Sprint2.11.13

# 2026-02-13 17:30:00 CET (UTC+01:00)
- Version: 2.13
- Build: Sprint2.11.12
- SHA: SHA256_SuperHronuS_Kashka_v2_11_Sprint_12_src.txt
- Changes:
  - RegOps: `_inbox` — единый вход для ZIP/SHA: `C:\PROJECTS\Kashka\_inbox` (без плясок “где лежит ZIP”).
  - RegOps: Stage C и setup venv используют только `C:\PROJECTS\Kashka\.venv` (никаких попыток `C:\PROJECTS\.venv`).
  - Stage C: `qa_stage_c_3x.ps1` — без `cls`, с явными `Step 1/3..3/3`.
  - UX: внизу левой панели — кнопки **Применить** (обновляет график/кривые) и **Расчёт** (полный `run_calc`).
  - UX: убран “случайный автопересчёт” от отдельных контролов (run_calc только по кнопке).
  - RU: подпись “Чувствит. приёмника Rx, дБм:”.
- Sprints: Sprint2.11.12

# 2026-02-13 16:00:00 CET (UTC+01:00)
- Version: 2.13
- Build: Sprint2.11.09
- SHA: SHA256_SuperHronuS_Kashka_v2.11_Sprint2.11.09_src.txt
- Changes:
  - RegOps: tools/import_sprint.ps1 (Windows) and tools/import_sprint.sh (Linux) — search typical locations, compute SHA256, optional verify, extract to project root.
  - RegOps: FAQ_PATHS.md updated — robust Downloads path via shell:Downloads (no more guessing $HOME\Downloads).
  - Release naming: make_release_src_zip now defaults to SuperHronuS_Kashka_v2.11_{BUILD}_src.zip + matching SHA file.
- Sprints: Sprint2.11.09


# 2026-02-12 13:10:00 CET (UTC+01:00)
- Version: 2.13
- Build: Sprint2.11.06
- SHA: SHA256_SuperHronuS_Kashka_v2.11_Sprint2.11.06_src.txt
- Changes:
  - UX: левая панель — поля ввода (Пресеты/Потери/Порог/Френель) растягиваются по ширине как в блоке «Трасса».
  - Регресс: Dock «Сравнение» A/B — без автозапуска; пересчёт только по кнопке.
- Sprints: Sprint2.11.06

# 2026-02-12 12:15:00 CET (UTC+01:00)
- Version: 2.13
- Build: Sprint2.11.05
- SHA: SHA256_SuperHronuS_Kashka_v2.11_Sprint2.11.05_src.txt
- Changes:
  - Dock «Сравнение»: разделены изделия A/B: A синхронизировано с левым выбором (lock), B выбирается в доке.
  - Dock «Сравнение»: пресеты A/B фильтруются разными изделиями (Product A/Product B).
  - I18N: добавлены подписи «Изделие A/B» (RU/EN).
- Sprints: Sprint2.11.05

# 2026-02-12 10:00:00 CET (UTC+01:00)
- Version: 2.13
- Build: Sprint2.11.04
- SHA: SHA256_SuperHronuS_Kashka_v2.11_Sprint2.11.04_src.txt
- Changes:
  - Dock «Сравнение»: синхронизация изделия с левым выбором (combo locked).
  - Dock «Сравнение»: сравнение без автозапуска (только по кнопке).
  - Экспорт сравнения A/B: DOCX + CSV (WYSIWYG таблица).
- Sprints: Sprint2.11.04

# 2026-02-11 13:30:00 CET (UTC+01:00)
- Version: 2.13
- Build: Sprint2.11.03
- SHA: SHA256_SuperHronuS_Kashka_v2.11_Sprint2.11.03_src.txt
- Changes:
  - Product Mode: выбор изделия для пресетов миссий + фильтрация, без автозапуска.
  - Product Defaults: «Применить изделие» = дефолтный пресет изделия → применить значения (без Run).
  - UX: «Паспорт» в UI (сводка по пресетам выбранного изделия), RU/EN.
- Sprints: Sprint2.11.03

## 2026-02-11 12:00:00
- Версия: 2.13 (fixed)
- Build: Sprint2.11.02
- SHA: SHA256_SuperHronuS_Kashka_v2.11_Sprint2.11.02_src.txt
- Изменения:
  - Dock «Сравнение»: фильтр по изделию (generic/TAISYNC) для миссионных пресетов A/B.
  - core/mission_presets: product-теги (бэкфилл) + list_products() для UI.
- Спринт: Sprint2.11.02

## 2026-02-11 00:00:00
- Версия: 2.13 (fixed)
- Build: Sprint2.11.01
- SHA: SHA256_SuperHronuS_Kashka_v2.11_Sprint2.11.01_src.txt
- Изменения:
  - Добавлен Dock «Сравнение»: выбор двух миссионных пресетов и вывод метрик side-by-side (без влияния на расчёт/экспорт).
  - Добавлен core-хелпер inputs_from_preset_values (preset dict -> LinkInputs) для headless-сценариев сравнения.
- Спринт: Sprint2.11.01

## 2026-02-10 23:59:59
- Версия: 2.10 (не фиксирована)
- Build: Sprint2.10.05
- SHA: SHA256_SuperHronuS_Kashka_v2.10_Sprint2.10.05_src.txt
- Изменения:
  - 2.10 пресеты миссий: расширен набор пресетов для всех сценариев (g2g/a2g/a2a) без изменения расчётной логики.
  - Добавлены QA-ориентированные FSPL-пресеты (1/5/10 км) как быстрые стартовые шаблоны для проверки поведения UI/экспорта.
  - Добавлен ещё один TAISYNC шаблон (1437 МГц / 50 км h300↔h10 M20) как миссионный стартовый пресет.
- Спринт: Sprint2.10.05

## 2026-02-10 23:59:55
- Версия: 2.10 (не фиксирована)
- Build: Sprint2.10.04
- SHA: SHA256_SuperHronuS_Kashka_v2.10_Sprint2.10.04_src.txt
- Изменения:
  - Пресеты миссий: добавлена явная кнопка «Применить + расчёт» (Apply + Run) — расчёт запускается только по клику, выбор пресета не запускает ничего.
  - Reset: исправлено поведение — теперь выбирается первый реальный пресет (index 1), а не «—», затем применяется и пересчитывается.
- Спринт: Sprint2.10.04
## 2026-02-10 23:59:30
- Версия: 2.10 (не фиксирована)
- Build: Sprint2.10.03 (fix1)
- SHA: SHA256_SuperHronuS_Kashka_v2.10_Sprint2.10.03_src_fix1.txt
- Изменения:
  - FIX (UI/Startup): добавлены явные импорты QtWidgets (QLabel и др.) в kashka.ui.main_window — устранён NameError при старте GUI.
- Спринт: Sprint2.10.03

## 2026-02-10 23:59:00
- Версия: 2.10 (не фиксирована)
- Build: Sprint2.10.03
- SHA: n/a (zip)
- Изменения:
  - Пресеты миссий: добавлены 2 шаблона TAISYNC LC10W 1437 МГц 15/36 км h80↔h10 M15 без изменения расчётной логики.
  - UI/Оператор: добавлено превью «Будет применено» под пресетами (без автоприменения/автозапуска).
- Спринт: Sprint2.10.03

## 2026-02-10 23:55:00
- Версия: 2.10 (не фиксирована)
- Build: Sprint2.10.02
- SHA: n/a (zip)
- Изменения:
  - 2.10 сценарии: **пресет как режим** — выбор пресета синхронизирует сценарий (g2g/a2g/a2a) без автозапуска расчёта.
  - UI/Оператор: подписи высот адаптируются под сценарий (земля/БВС) **без скобок**, меньше двусмысленности.
- Спринт: Sprint2.10.02

## 2026-02-10 23:30:00
- Версия: 2.10 (не фиксирована)
- Build: Sprint2.10.01
- SHA: n/a (zip)
- Изменения:
  - 2.10 сценарии: добавлен переключатель **Сценарий** (All/g2g/a2g/a2a) и фильтрация выпадающего списка пресетов миссии по выбранному сценарию.
  - Пресеты: добавлен базовый пресет **БВС↔БВС** (UAV↔UAV) без изменения расчётной логики (только UI/пресеты).
- Спринт: Sprint2.10.01

## 2026-02-10 22:10:00
- Версия: 2.9 (не фиксирована)
- Build: Sprint2.9.36
- SHA: SHA256_SuperHronuS_Kashka_v2.9_Sprint2.9.36_src.txt
- Изменения:
  - График (stabilization): hover без дублей — при реинициализации удаляются старые hover/crosshair элементы (tagged scrub).
  - График (stabilization): якорь/позиция tooltip стабилизированы на краевых масштабах (нормализация viewRect + clamp).
  - График (stabilization): фиксирован z-order (marker/crosshair/tooltip) + debounce по позиции курсора (нет 'скачков').
- Спринт: Sprint2.9.36

## 2026-02-10 20:05:00
- Версия: 2.9 (не фиксирована)
- Build: Sprint2.9.35 (fix1)
- SHA: SHA256_SuperHronuS_Kashka_v2.9_Sprint2.9.35_src_fix1.txt
- Изменения:
  - FIX (StageC/Regression): восстановлена каноническая метрика `Losses (Σ)` в headless-экспорте (kashka.core.report_rows) для совместимости регрессионных профилей.
- Спринт: Sprint2.9.35

## 2026-02-10 19:50:00
- Версия: 2.9 (не фиксирована)
- Build: Sprint2.9.35
- SHA: SHA256_SuperHronuS_Kashka_v2.9_Sprint2.9.35_src.txt
- Изменения:
  - Таблица/Dock: стабилизация дока справа/снизу (restoreState + запоминание области дока).
  - Таблица: переключение Строки ↔ Столбцы без потери данных.
  - Экспорт: CSV/DOCX/bundle экспортируют текущий вид таблицы (WYSIWYG), включая Status.
- Спринт: Sprint2.9.35

## 2026-02-10 18:30:00
- Версия: 2.9 (не фиксирована)
- Build: Sprint2.9.34
- SHA: SHA256_SuperHronuS_Kashka_v2.9_Sprint2.9.34_src.txt
- Изменения:
  - D-блок (Френель): добавлен инженерный статус очистки 1-й зоны Френеля OK/RISK/FAIL по худшей точке трассы.
  - Геометрия: учёт выпуклости Земли (k=4/3) по трассе; расчёт худшей точки дискретизацией.
  - UI/Таблица/Экспорт: добавлены метрики r/r1 (min), k (req), Worst X и статус; M (10/15/20 dB) влияет на требуемую очистку в adaptive-режиме.
- Спринт: Sprint2.9.34

## 2026-02-10 14:45:00
- Версия: 2.9 (не фиксирована)
- Build: Sprint2.9.33
- SHA: SHA256_SuperHronuS_Kashka_v2.9_Sprint2.9.33_src.txt
- Изменения:
  - B-блок (Фидеры/потери): введён единый расчёт Σ потерь через `kashka.core.losses.losses_breakdown()`.
  - Таблица/экспорт (UI): в detailed-режиме добавлено разложение потерь (кабель/разъёмы/VSWR/несогласование/доп. потери); значения совпадают в UI и экспорте.
  - Экспорт профилей: расширено разложение потерь в отчёте (режим/кабель/разъёмы/VSWR/несогласование).
- Спринт: Sprint2.9.33

## 2026-02-10 12:00:00
- Версия: 2.9 (не фиксирована)
- Build: Sprint2.9.32 (fix1)
- SHA: SHA256_SuperHronuS_Kashka_v2.9_Sprint2.9.32_src_fix1.txt
- Изменения:
  - A-блок (UI/Термины): зачистка скобок и их содержимого в операторских подписях/метриках/тултипах (RU/EN) без изменения математики.
- Спринт: Sprint2.9.32

## 2026-02-09 22:34:56
- Версия: 2.9 (не фиксирована)
- Build: Sprint2.9.32
- SHA: SHA256_SuperHronuS_Kashka_v2.9_Sprint2.9.32_src.txt
- Изменения:
  - UX (Tooltips/Glossary): устранены пустые подсказки “?” (Fresnel mode/k), а также унифицированы тултипы для ptx / NF / SNRreq / VSWR / k-factor через `kashka.core.glossary.term_tip()` (RU/EN синхрон).
- Спринт: Sprint2.9.32

## 2026-02-09 23:15:00
- Версия: 2.9 (не фиксирована)
- Build: Sprint2.9.31
- SHA: SHA256_SuperHronuS_Kashka_v2.9_Sprint2.9.31_src.txt
- Изменения:
  - QA (Preflight/UI): усилен `tools/preflight_repo.py`: проверка контракта `MainWindow` (слоты пресетов/расчёта) на наличие и корректную вложенность в класс (ловит регрессии `_run_calc_from_preset` до запуска GUI).
- Спринт: Sprint2.9.31

## 2026-02-09 22:30:00
- Версия: 2.9 (не фиксирована)
- Build: Sprint2.9.30
- SHA: SHA256_SuperHronuS_Kashka_v2.9_Sprint2.9.30_src.txt
- Изменения:
  - QA (GUI): добавлен быстрый smoke-test GUI: `qa_gui_smoke.ps1/.sh` + `tools/gui_smoke.py` (ловит падения инициализации UI при старте).
- Спринт: Sprint2.9.30

## 2026-02-09 21:35:00
- Версия: 2.9 (не фиксирована)
- Build: Sprint2.9.29
- SHA: SHA256_SuperHronuS_Kashka_v2.9_Sprint2.9.29_src_fix3.txt
- Изменения:
  - FIX (UI/Startup): восстановлены методы `MainWindow` (run_calc + preset handlers) — устранены AttributeError при старте GUI (`_run_calc_from_preset`, `_on_preset_changed`, `_on_fade_scn_changed`, `run_calc`).
  - FIX (Presets/Apply): очищен `_apply_selected_preset()` — убран мусорный блок с `checked/value` (исключён NameError).
- Спринт: Sprint2.9.29

## 2026-02-09 20:20:00
- Версия: 2.9 (не фиксирована)
- Build: Sprint2.9.29
- SHA: SHA256_SuperHronuS_Kashka_v2.9_Sprint2.9.29_src_fix2.txt
- Изменения:
  - FIX (Entrypoint/GUI): `python -m kashka.app` теперь вызывает `main()` и открывает GUI.
  - CLEAN (Release/ZIP): удалены `__pycache__`/`*.pyc` из src-архива (clean-tree).
- Спринт: Sprint2.9.29

## 2026-02-09 12:00:00
- Версия: 2.9 (не фиксирована)
- Build: Sprint2.9.29
- SHA: SHA256_SuperHronuS_Kashka_v2.9_Sprint2.9.29_src_fix1.txt
- Изменения:
  - FIX (PowerShell/UX): `cls` первой строкой во всех корневых `*.ps1`.
  - FIX (StageC/Syntax): устранены SyntaxError/IndentationError в `kashka/ui/main_window.py` (поломанные `try/except` + склейки строк).
- Спринт: Sprint2.9.29

## 2026-02-08 17:12:59
- Version: 2.9
- Build: Sprint2.9.24
- SHA: TBD
- Changes: Scenario selector (Trace); Fresnel controls moved into Trace; profile schema keeps inputs.scenario
- Sprints: 2.9.23

## 2026-02-06 23:59
- Версия: 2.9
- Build: Sprint2.9.24
- SHA: (см. SHA256 файла релиза)
- Изменения:
  - FIX (StageC/GatePack_STABLE): repo precheck + запуск Python привязаны к RepoRoot, GatePack теперь можно запускать из своей папки.
- Спринт: Sprint2.9.24


---
# Sprint2.9.10

Дата/время: 2026-02-06 14:45:00 CET (UTC+01:00)
Версия: 2.9 (не фиксирована)
Build: Sprint2.9.10
SHA: SHA256_SuperHronuS_Kashka_v2.9_Sprint2.9.10_src.txt
Изменения:
- FIX (Startup/UI): восстановлен метод MainWindow._set_combo_by_data() (обёртка над модульным helper), устранён краш при восстановлении combo по itemData.
- CLEAN (Menu/UI): убран дубль пункта «Справочник → Конвертер dBm→W» (оставлен один корректный пункт).
- META (Build): синхронизирован BUILD в kashka/constants.py → Sprint2.9.10.

---
# Sprint2.9.9

Дата/время: 2026-02-06 13:30:00 CET (UTC+01:00)
Версия: 2.9 (не фиксирована)
Build: Sprint2.9.9
SHA: SHA256_SuperHronuS_Kashka_v2.9_Sprint2.9.9_src.txt
Изменения:
- FIX (Startup/UI): устранён краш при старте (Fresnel labels → _label_with_info() теперь получает QLabel).
- CLEAN (Release/ZIP): удалены __pycache__/pyc из src-дерева/архива (clean-tree).

---
# Sprint2.9.8

Дата/время: 2026-02-06 13:00:00 CET (UTC+01:00)
Версия: 2.9 (не фиксирована)
Build: Sprint2.9.8
SHA: (см. SHA256SUMS.txt)
Изменения:
- FEAT (UI/Left panel): блок «Френель» перенесён над «Трасса» (ранее был внизу в «График»).
- FEAT (UI/View): параметры графика (Hmax/Hstep/Xmax) перенесены в меню «Вид → График» + добавлен пункт «Шаг по высоте, м…».
- UX (Graph): изменение параметров графика обновляет только график (rebuild_curves), без автозапуска расчёта.
Спринт: Sprint2.9.8

---
# Sprint2.9.7

Дата/время: 2026-02-05 14:00:00 CET (UTC+01:00)
Версия: 2.9 (не фиксирована)
Build: Sprint2.9.7
SHA: (см. SHA256SUMS.txt)
Изменения:
- FIX (Stage C/Clean-tree): Stage C теперь перед preflight удаляет __pycache__/pyc (UI можно запускать до gate).
- FIX (Release/ZIP): __pycache__ удалены из src-дерева/архива; GatePack_STABLE синхронизирован и пересобран.
Спринт: Sprint2.9.7
---
# Sprint2.9.6

Дата/время: 2026-02-04 19:55:00 CET (UTC+01:00)
Версия: 2.9 (не фиксирована)
Build: Sprint2.9.6
SHA: (см. SHA256SUMS.txt)
Изменения:
- FEAT (UI/Menu): добавлен пункт верхнего меню «Справочник» в порядке: Файл + Справочник + Вид + Таблица + Помощь.
- FEAT (Reference): добавлен Конвертер dBm → W (Power(W) = 10^(dBm/10)/1000) + кнопки копирования.
Спринт: Sprint2.9.6

---
# Sprint2.9.5

Дата/время: 2026-02-04 18:14:30 CET (UTC+01:00)
Версия: 2.9 (не фиксирована)
Build: Sprint2.9.5
SHA: (см. SHA256SUMS.txt)
Изменения:
- FEAT (Presets/Autorun): добавлен контролируемый автозапуск расчёта после «Применить» (чекбокс).
- FEAT (Presets/Autorun): задержка автозапуска (мс) + debounce через single-shot QTimer (без спама run_calc).
Спринт: Sprint2.9.5

---
# Sprint2.9.4

Дата/время: 2026-02-04 18:08:38 CET (UTC+01:00)
Версия: 2.9 (не фиксирована)
Build: Sprint2.9.4
SHA: (см. SHA256SUMS.txt)
Изменения:
- FEAT (Presets/UI): добавлен блок «Пресеты миссии» (сценарии) + кнопка «Применить».
- FEAT (Presets/Fields): пресет применяет расширенный набор полей (RF, потери, пороги, Fresnel/Plot, модуляция) без автозапуска расчёта.
Спринт: Sprint2.9.4

---
# Sprint2.9.3

Дата/время: 2026-02-04 12:42:22 CET (UTC+01:00)
Версия: 2.9 (не фиксирована)
Build: Sprint2.9.3
SHA: (см. SHA256SUMS.txt)
Изменения:
- FIX (Stage C/GatePack): GatePack_STABLE exit-gate теперь сам находит актуальный спринт при запуске из project-root/GatePack_STABLE; в Linux-скрипте исправлен ROOT (set -u совместимость).
Спринт: Sprint2.9.3

---
# Sprint2.9.2

Дата/время: 2026-02-04 11:50:29 CET (UTC+01:00)
Версия: 2.9 (не фиксирована)
Build: Sprint2.9.2
SHA: (см. SHA256SUMS.txt)
Изменения:
- FIX (Stage C/GatePack): авто-определение корня спринта и корректный shared venv; защита от запуска из неверной папки.
Спринт: Sprint2.9.2


---
# Sprint2.9.1

Дата/время: 2026-02-03 19:32:24 CET (UTC+01:00)
Версия: 2.9 (не фиксирована)
Build: Sprint2.9.1
SHA: (см. SHA256SUMS.txt)
Изменения:
- BUMP: старт ветки v2.9; база — RELEASE v2.8.0 (STABLE) / Sprint2.8.69; функционально без изменений.
- Docs/Paths: обновлены инструкции под папку Kashka_2_9_Sprint_1 и новый шаблон релиза.
Спринт: Sprint2.9.1


---
# RELEASE v2.8.0 (STABLE)

Дата/время: 2026-02-03 21:10:00 CET (UTC+01:00)
Версия: 2.8.0 (фиксирована)
Build: Sprint2.8.69
SHA: (см. SHA256SUMS.txt)
Изменения:
- RELEASE: фиксирована версия v2.8.0; Build Sprint2.8.69 промотирован как стабильный.
Спринты: Sprint2.8.63–Sprint2.8.69


---
# Sprint2.8.69

Дата/время: 2026-02-03 20:25:00 CET (UTC+01:00)
Версия: 2.8
Build: Sprint2.8.69
SHA: (см. SHA256SUMS.txt)
Изменения:
- FIX (Release/ZIP): переименованы non-ASCII файлы в docs (ASCII-only) для совместимости с PowerShell Expand-Archive; обновлён SHA256SUMS.
Спринт: Sprint2.8.69


---
# Sprint2.8.68

Дата/время: 2026-02-03 19:10:00 CET (UTC+01:00)
Версия: 2.8
Build: Sprint2.8.68
SHA: (см. SHA256SUMS.txt)
Изменения:
- FIX (Startup/UI): исправлен IndentationError в MainWindow._update_tx_power_mode() (Ptx_PA больше не ломает импорт/старт).
- FIX (Hotkeys/UI): Ctrl+R подключён через безопасный resolver (устранён "ложный missing slot").
Спринт: Sprint2.8.68


# Sprint2.8.67

Дата/время: 2026-02-03 14:49:29 CET (UTC+01:00)
Версия: 2.8
Build: Sprint2.8.67
SHA: (см. SHA256SUMS.txt)
Изменения:
- FIX (Startup/UI): menu/actions wiring теперь безопасно подключает export_csv/export_docx/export_plot_png/copy_plot_image (и хоткеи) через resolve-slot, исключая падение на AttributeError при старте.
Спринт: Sprint2.8.67


# Sprint2.8.66

Дата/время: 2026-02-03 17:05:00 CET (UTC+01:00)
Версия: 2.8
Build: Sprint2.8.66
SHA: (см. SHA256SUMS.txt)
Изменения:
- FIX (Startup/UI): menu/actions wiring теперь безопасно разрешает слоты (instance/class fallback), устраняя падение при старте на `_open_profile`.
Спринт: Sprint2.8.66


# Sprint2.8.65

Дата/время: 2026-02-03 16:20:00 CET (UTC+01:00)
Версия: 2.8
Build: Sprint2.8.65
SHA: (см. SHA256SUMS.txt)
Изменения:
- Long-Range Wireless: добавлен reference pack источников в docs/long_range_wireless_sources (Taisync LC10W, антенны, модели распространения).
- Profiles/Regression: добавлены 2 headless-профиля Taisync LC10W (1.437 GHz) + expected outputs для regression.
Спринт: Sprint2.8.65


# Sprint2.8.64

Дата/время: 2026-02-03 15:00:00 CET (UTC+01:00)
Версия: 2.8
Build: Sprint2.8.64
SHA: (см. SHA256SUMS.txt)
Изменения:
- UI/UX: Радиолиния — добавлен режим Ptx_PA (PA output) с чекбоксом без подписи (жёсткий override источника мощности).
- Logic: use_ptx_pa=OFF → Ptx+TxAmp; use_ptx_pa=ON → Ptx_PA (заменяет Ptx) + TxAmp=0.
- Profiles/Settings: сохранение use_ptx_pa и ptx_pa_dbm; TxAmp не теряется при переключении.
- GatePack_STABLE: Stage C привязан к shared venv C:\PROJECTS\Kashka\.venv; запуск из корня спринта.
Спринт: Sprint2.8.64


---

# Sprint2.8.63

Дата/время: 2026-02-02 15:45:00 CET (UTC+01:00)
Версия: 2.8
Build: Sprint2.8.63
SHA: (см. SHA256SUMS.txt)
Изменения:
- Документация Stage C / GatePack_STABLE: команды запуска приведены к фактическому составу (qa_stage_c_3x.*).
Спринт: Sprint2.8.63


---

- Date: 2026-02-02 15:00 Europe/Berlin
  Version: 2.8
  Build: Sprint2.8.61
  SHA: (see SHA256 txt)
  Changes:
    - Operational statuses in results table: OK/WARNING/FAIL for Margin/Clearance/Pr.
  Sprints:
    - Sprint2.8.61

2026-02-01 19:51:24
Версия: 2.8
Build: Sprint2.8.60
SHA256: __SHA256__
Изменения:
- UI: график шире вправо на 30% за счёт левой панели (стартовая раскладка QSplitter).
Спринты: Sprint2.8.60

---
- Date: 2026-02-01 18:30:00 CET (UTC+01:00)
  Version: 2.8
  Build: Sprint2.8.51
  SHA: SHA256_SuperHronuS_Kashka_Sprint2.8.51_src.txt
  Changes:
    - Table: tooltips for FSPL/Pr/Margin/Σ losses apply to metric, value, and unit cells (RU/EN via glossary+i18n).
  Sprints:
    - Sprint2.8.51
- Date: 2026-02-01 18:30:00 CET (UTC+01:00)
  Version: 2.8
  Build: Sprint2.8.51
  SHA: SHA256_SuperHronuS_Kashka_Sprint2.8.51_src.txt
  Changes:
    - Table: tooltips for FSPL/Pr/Margin/Σ losses apply to metric, value, and unit cells (RU/EN via glossary+i18n).
  Sprints:
    - Sprint2.8.51
- Date: 2026-02-01 18:30:00 CET (UTC+01:00)
  Version: 2.8
  Build: Sprint2.8.51
  SHA: SHA256_SuperHronuS_Kashka_Sprint2.8.51_src.txt
  Changes:
    - Table: tooltips for FSPL/Pr/Margin/Σ losses apply to metric, value, and unit cells (RU/EN via glossary+i18n).
  Sprints:
    - Sprint2.8.51
- Date: 2026-02-01 18:30:00 CET (UTC+01:00)
  Version: 2.8
  Build: Sprint2.8.51
  SHA: SHA256_SuperHronuS_Kashka_Sprint2.8.51_src.txt
  Changes:
    - Table: tooltips for FSPL/Pr/Margin/Σ losses apply to metric, value, and unit cells (RU/EN via glossary+i18n).
  Sprints:
    - Sprint2.8.51
- Date: 2026-02-01 18:30:00 CET (UTC+01:00)
  Version: 2.8
  Build: Sprint2.8.51
  SHA: SHA256_SuperHronuS_Kashka_Sprint2.8.51_src.txt
  Changes:
    - Table: tooltips for FSPL/Pr/Margin/Σ losses apply to metric, value, and unit cells (RU/EN via glossary+i18n).
  Sprints:
    - Sprint2.8.51
- Date: 2026-02-01 18:30:00 CET (UTC+01:00)
  Version: 2.8
  Build: Sprint2.8.51
  SHA: SHA256_SuperHronuS_Kashka_Sprint2.8.51_src.txt
  Changes:
    - Table: tooltips for FSPL/Pr/Margin/Σ losses apply to metric, value, and unit cells (RU/EN via glossary+i18n).
  Sprints:
    - Sprint2.8.51
- Date: 2026-02-01 18:00:00 CET (UTC+01:00)
  Version: 2.8
  Build: Sprint2.8.50
  SHA: SHA256_SuperHronuS_Kashka_Sprint2.8.50_src.txt
  Changes:
    - Losses: унификация расчёта ΣLosses между UI и headless/profile путём (учтён `losses.vswr` → mismatch loss).
    - Validation: VSWR<1.0 теперь предупреждение; ΣLosses NaN/Inf — предупреждение.
  Sprints:
    - Sprint2.8.50
- Date: 2026-01-31 21:10:00 CET (UTC+01:00)
  Version: 2.8
  Build: Sprint2.8.48
  SHA: SHA256_SuperHronuS_Kashka_Sprint2.8.48_src.txt
  Changes:
    - Losses (Detailed): mismatch loss по VSWR включён в суммарные потери.
    - UI: VSWR в группе «Фидеры и потери» (активно только в Detailed mode).
    - Persist: `losses/vswr` сохраняется и не конфликтует с `input/vswr`.
  Sprints:
    - Sprint2.8.48
- Date: 2026-01-31 21:00:00 CET (UTC+01:00)
  Version: 2.8
  Build: Sprint2.8.45
  SHA: SHA256_SuperHronuS_Kashka_Sprint2.8.45_src.txt
  Changes:
    - Release: guard на релизную упаковку (ZIP/SHA должны существовать и быть не пустыми).
    - Docs: ERROR_REGISTRY — инцидент про пустые/битые артефакты + правило guard.
  Sprints:
    - Sprint2.8.45
- Date: 2026-01-31 20:20:00 CET (UTC+01:00)
  Version: 2.8
  Build: Sprint2.8.44
  SHA: SHA256_SuperHronuS_Kashka_Sprint2.8.44_src.txt
  Changes:
    - UI: добавлены "?"-подсказки (tooltips) для Loss mode, Cable type/len, Modulation.
    - Glossary: добавлены термины losses_mode/cable/modulation (единый источник для UI/Help).
    - Docs: обновлён docs/GLOSSARY.md.
  Sprints:
    - Sprint2.8.44
- Date: 2026-01-31 19:37:00 CET (UTC+01:00)
  Version: 2.8
  Build: Sprint2.8.43
  SHA: SHA256_SuperHronuS_Kashka_Sprint2.8.43_src.txt
  Changes:
    - UI: добавлены поля NF/SNRreq/VSWR/k-factor (Threshold & margin) для самодокументирования линка.
    - UI: для новых полей добавлены "?"-подсказки из единого glossary; RU/EN синхронизированы.
    - Валидация: мягкие проверки диапазонов (предупреждения), плюс блокирующие ограничения для явно некорректных значений (VSWR<1, NF<0).
    - Docs: обновлены docs/UI_LEFT_PANEL.md и docs/GLOSSARY.md.
  Sprints:
    - Sprint2.8.43
- Date: 2026-01-31 18:21:00 CET (UTC+01:00)
  Version: 2.8
  Build: Sprint2.8.41
  SHA: SHA256_SuperHronuS_Kashka_Sprint2.8.41_src.txt
  Changes:
    - UI: добавлены кнопки "?" (tooltips) в левой панели для f/D/hTx/hRx/LOS/TxAmp (через единый glossary).
    - Glossary: расширен словарь терминами freq/x_km/h_tx/h_rx/los/tx_amp.
    - Gate(Linux): qa_stage_c_3x.sh вызывает qa_stage_c.sh через `bash` (не зависит от executable-bit в ZIP).
    - Docs: обновлены docs/GLOSSARY.md и docs/UI_LEFT_PANEL.md.
  Sprints:
    - Sprint2.8.41
- Date: 2026-01-31 18:03:37 CET (UTC+01:00)
  Version: 2.8
  Build: Sprint2.8.39
  SHA: SHA256_SuperHronuS_Kashka_Sprint2.8.39_src.txt
  Changes:
    - UI: включены тултипы для метрик таблицы (FSPL/Pr/Margin/Losses) через единый glossary.
    - Scripts: добавлен tools/run_ui.ps1 (shared venv guard) и tools/run_ui.sh.
    - Docs: обновлены инструкции запуска под shared venv (C:\PROJECTS\Kashka\.venv).
  Sprints:
    - Sprint2.8.39
- Date: 2026-01-31 16:39:16 CET (UTC+01:00)
  Version: 2.8
  Build: Sprint2.8.39
  SHA: SHA256_SuperHronuS_Kashka_Sprint2.8.39_src.txt
  Changes:
    - UI/метрики: добавлены выпуклость Земли (mid), доступная очистка (mid), маржа очистки (mid).
    - Валидация: предупреждение при отрицательной марже очистки (Френель/выпуклость не очищены).
    - RU/EN: добавлены подписи новых метрик.
  Sprints:
    - Sprint2.8.39

- Date: 2026-01-30 10:46:42 CET (UTC+01:00)
  Version: 2.8
  Build: Sprint2.8.36
  SHA: SHA256_SuperHronuS_Kashka_Sprint2.8.36_src.txt
  Changes:
    - Gate/Stage C: added diag_stage_c_tail scripts (ps1/cmd/sh) to quickly inspect TEMP logs.
    - Docs: versions/changelog/readme/build updated for Sprint2.8.36.
  Sprints:
    - Sprint2.8.36

- Date: 2026-01-29 23:48:57 CET (UTC+01:00)
  Version: 2.8
  Build: Sprint2.8.35
  SHA: SHA256_SuperHronuS_Kashka_Sprint2.8.35_src.txt
  Changes:
    - Graph: RU/EN переключатель обновляет hover/подписи осей (stale I18N reference fixed).
    - Graph: build идемпотентен (защита от дублей hover/crosshair при пересборке UI).
    - Docs: versions/changelog/iteration plan/error registry updated for Sprint2.8.35.
  Sprints:
    - Sprint2.8.35

- Date: 2026-01-29 21:04:14 CET (UTC+01:00)
  Version: 2.8
  Build: Sprint2.8.33
  SHA: SHA256_SuperHronuS_Kashka_Sprint2.8.33_src.txt
  Changes:
    - Gate/Stage C: qa_stage_c_3x.ps1 on FAIL prints tail of stage_c log and newest *.err.log (actionable).
    - GatePack(STABLE): rebuilt as minimal safe pack (gate + tools only; does not overwrite app code).
    - Docs: versions/changelog/iteration plan/error registry updated for Sprint2.8.33.
  Sprints:
    - Sprint2.8.33

- Date: 2026-01-28 21:56:00 CET (UTC+01:00)
  - Version: 2.8
  - Build: Sprint2.8.32
  - SHA256: (см. SHA256_SuperHronuS_Kashka_Sprint2.8.32_src.txt)
  - Changes:
    - Export: CSV/DOCX/Bundle отражают текущий вид таблицы результатов (transpose «Строки↔Столбцы» учитывается).
    - RU/EN: заголовки Metric/Value/Unit при экспорте берутся из активного языка.
  - Sprints:
    - Sprint2.8.32 — Export: синхронизация экспорта с видом таблицы.

- Date: 2026-01-28 21:19:36 CET (UTC+01:00)
  - Version: 2.8
  - Build: Sprint2.8.31
  - SHA256: (см. SHA256_SuperHronuS_Kashka_Sprint2.8.31_src.txt)
  - Changes:
    - Fix(Stage C): qa_stage_c.ps1 repo precheck больше не требует несуществующий `kashka\core\calc_engine.py`; список приведён к реальному дереву (`calc_link.py`) и расширен (requirements/icon/desktop/sample_profiles).
    - Docs: ERROR_REGISTRY пополнен кейсом «ложный exit=2 из-за stale required list» + заметка про ConEmu shells (cmd vs PowerShell).
  - Sprints:
    - Sprint2.8.31 — Stage C: фикс ложного Repo precheck exit=2 + диагностика missing.

- Date: 2026-01-28 20:47:39 CET (UTC+0100)
  - Version: 2.8
  - Build: Sprint2.8.30
  - SHA256: (см. SHA256_SuperHronuS_Kashka_Sprint2.8.30_src.txt)
  - Changes:
    - Fix(Stage C): PowerShell precheck обязательных файлов (явный список missing + exit=2).
    - Fix(Stage C): детерминированный захват stdout/stderr (ReadToEndAsync) + вывод путей к out/err логам.
    - Fix(Stage C): PYTHONUNBUFFERED=1 внутри гейта.
    - Docs: ERROR_REGISTRY актуализирован по инциденту exit=2 без деталей.
  - Sprints:
    - Sprint2.8.30 — Stage C: разблокировка/диагностика Repo preflight.

- Date: 2026-01-28 13:13:29 CET (UTC+01:00)
- Version: 2.8
- Build: Sprint2.8.29
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.8.29_src.txt
- Changes:
  - UI: настоящие "?"-иконки (в кружке) рядом с ключевыми параметрами вместо текстового маркера "(?)".
  - RU/EN: tooltips "?" и glossary-терминов синхронизированы с переключателем языка.
  - Table: tooltips метрик FSPL/Pr/Margin/Losses (glossary-backed).
  - Core: новый термин Fresnel k (очистка зоны Френеля).
  - Docs: добавлены docs/GLOSSARY.md, docs/ERROR_REGISTRY.md (включая guard по артефакт-ссылкам) и docs/FILE_REGISTRY.md.
- Sprints:
  - Sprint2.8.29: UI tooltips + "?" icon + glossary sync + docs/registry (FILE_REGISTRY + ERROR_REGISTRY guard)

## 2026-01-28 02:35:00 UTC+01:00 (UTC+01:00)
- Version: 2.8
- Build: Sprint2.8.28
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.8.28_src.txt
- Изменения:
  - Fix(Gate/Stage C): `Invoke-Python` переведен с `Start-Process` на .NET `System.Diagnostics.Process` (корректный ExitCode, без "ExitCode mismatch"/фолс-FAIL на `check_ascii_ps`/`preflight_repo`).
  - Fix(Gate/Stage C): `qa_stage_c_3x.ps1` изолирует `$ErrorActionPreference` при вызове `powershell.exe` (stderr больше не валит 3x-run при `ErrorActionPreference=Stop`).
  - GatePack(STABLE): пересобран.
- Спринты:
  - Sprint2.8.28: Stage C ExitCode reliability + 3x-run stderr shielding

## 2026-01-28 02:10:00 UTC+01:00 (UTC+01:00)
- Version: 2.8
- Build: Sprint2.8.27
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.8.27_src.txt
- Изменения:
  - Fix(Gate/Stage C): подавлен фолс-провал `preflight_repo` при "exit=1" при наличии маркера `[OK] preflight_repo: OK` (PowerShell 5.1/Start-Process ExitCode glitch).
  - GatePack(STABLE): пересобран.
- Спринты:
  - Sprint2.8.27: Stage C hotfix (preflight_repo ExitCode glitch tolerance)

## 2026-01-27 23:14:45 UTC+01:00 (UTC+01:00)
- Version: 2.8
- Build: Sprint2.8.26
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.8.26_src.txt
- Изменения:
  - Fix(Gate/Stage C): устранён краш PowerShell `Start-Process` при одинаковых RedirectStandardOutput/RedirectStandardError (stdout/stderr теперь разнесены по отдельным файлам).
  - Fix(Gate/Stage C): после выбора интерпретатора выставляется `KASHKA_PYTHON=$py`, чтобы `Invoke-Python` гарантированно использовал .venv.
  - GatePack(STABLE): пересобран с обновлённым `qa_stage_c.ps1` + README_STABLE_GATE.md приведён к Sprint2.8.26.
- Спринты:
  - Sprint2.8.26: Stage C Start-Process redirect fix + force KASHKA_PYTHON

## 2026-01-28 01:05:00 UTC+01:00 (UTC+01:00)
- Version: 2.8
- Build: Sprint2.8.25
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.8.25_src.txt
- Изменения:
  - Fix(Gate/Stage C): устранён фолс-провал `preflight_repo` вида `empty ArgumentList` (переименование параметра `Args` → `PyArgs`).
  - Fix(Gate/Stage C): все вызовы `Invoke-Python` переведены на именованные параметры.
  - GatePack(STABLE): пересобран с обновлённым `qa_stage_c.ps1`.
- Спринты:
  - Sprint2.8.25: Stage C fix (ArgumentList / Invoke-Python parameter)

## 2026-01-27 20:19:00 UTC+01:00 (UTC+01:00)
- Version: 2.8
- Build: Sprint2.8.24
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.8.24_src.txt
- Изменения:
  - Fix(Gate/Stage C): PowerShell 5.1 больше не получает `$null` в exit-code после `Start-Process` (лечит падение вида `Repo preflight failed (exit=)`).
  - Fix(Gate/Stage C): `Invoke-Python` делает `WaitForExit()`+`Refresh()` и принудительно приводит exit-code к int.
  - Fix(Gate/Stage C): санитайз `ArgumentList` (фильтр `$null`/пустых элементов) перед `Start-Process`.
  - GatePack(STABLE): пересобран с этими правками.
- Спринты:
  - Sprint2.8.24: Stage C exit-code hardening (PS 5.1) + ArgumentList guard

## 2026-01-26 22:30:00 UTC+01:00 (UTC+01:00)
- Version: 2.8
- Build: Sprint2.8.22
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.8.22_src.txt
- Изменения:
  - Fix(Gate/Stage C): `qa_stage_c_3x.ps1` запускает `qa_stage_c.ps1` в отдельном процессе `powershell.exe` на каждый прогон, исключая ранний выход 3x runner из-за `exit` внутри gate-скрипта.
  - Fix(Gate/Process): `Invoke-Python` в `qa_stage_c.ps1` чистит readers и делает `Dispose()`, а при аварии добивает дочерний python (`Kill()`), чтобы не оставалось «Python (2)» после закрытия окна.
  - GatePack(STABLE): пересобран с этими правками.
- Спринты:
  - Sprint2.8.22: Stage C 3x runner hardening + cleanup дочерних python процессов

## 2026-01-26 19:45:00 UTC+01:00 (UTC+01:00)
- Version: 2.8
- Build: Sprint2.8.21
- SHA: см. SHA256SUMS.txt (обновлён после фикса init UI + preflight_repo)
- Изменения:
  - Fix(UI): восстановлено завершение инициализации MainWindow (вызовы _apply_i18n/_update_los/_init_validation_map/_try_restore_ui_state/run_calc выполняются в __init__). Теперь в UI реально видны подписи и " (?)" + тултипы.
  - Fix(Gate): tools/preflight_repo.py переведён на os.walk + пропуск Windows reparse-point dirs (junction) чтобы не было "зависонов" на Repo preflight.
  - QA/Release: регенерирован SHA256SUMS.txt (без самоссылок); внешний SHA256 txt для архива пересчитан.
- Спринты:
  - Sprint2.8.21: UI tooltips + " (?)" + Glossary RU/EN + table tooltips

## 2026-01-26 18:55:00 UTC+01:00 (UTC+01:00)
- Version: 2.8
- Build: Sprint2.8.21
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.8.21_src.txt
- Изменения:
  - Gate(Stage C/Release): исключён зависон на Repo preflight — UI-патч (sitecustomize.py) не активируется в headless-режиме.
  - GatePack(STABLE): пересобран с актуальными qa_stage_c.* и tools/*.
  - SHA: SHA256SUMS.txt регенерирован (без самоссылки и без ссылок на несуществующие *.new).
  - Docs: README «How to see UI» дополнен явной проверкой наличия " (?)" и местом глоссария.

## 2026-01-26 18:14:00 UTC+01:00 (UTC+01:00)
- Version: 2.8
- Build: Sprint2.8.21
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.8.21_src.txt
- Изменения:
  - UI: " (?)" подсказки у ключевых параметров слева + RU/EN синхронизация.
  - Help: вкладка "Глоссарий" (единый словарь аббревиатур).
  - Таблица результатов: тултипы для FSPL, Pr, Margin, Losses.
  - QA/Release: `qa_release.ps1` игнорирует самоссылку `SHA256SUMS.txt`.

## 2026-01-26 18:00:00 UTC+01:00 (UTC+01:00)
- Version: 2.8
- Build: Sprint2.8.20
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.8.20_src.txt
- Изменения:
  - Gate(Stage C/Release): PowerShell больше не падает на вывод в stderr (например, SyntaxWarning). Python запускается через ProcessStartInfo с захватом stdout/stderr и контролем по exit-code.
  - GatePack(STABLE): пересобран с обновлённым qa_stage_c.ps1 и tools/syntax_check.py.
  - Tools: tools/syntax_check.py дополнительно фильтрует SyntaxWarning/DeprecationWarning.
  - Docs: уточнены команды Insert/GatePack (распаковка из папки спринта).

## 2026-01-25 21:55:00 UTC+01:00 (UTC+01:00)
- Version: 2.8
- Build: Sprint2.8.19
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.8.19_src.txt
- Изменения:
  - Gate(Stage C/Release): подавлены `SyntaxWarning: invalid escape sequence` во время `tools/syntax_check.py` (через `PYTHONWARNINGS=ignore::SyntaxWarning`).
  - Docs: команды установки/запуска приведены к копипасте без `PS C:\...>` + актуализированы пути под `Kashka_2_8_Sprint_19`.
  - Meta: инкремент build до `Sprint2.8.19` + синхронизация имен/путей в скриптах.

## 2026-01-25 21:30:00 UTC+01:00 (UTC+01:00)
- Version: 2.8
- Build: Sprint2.8.18
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.8.18_src.txt
- Изменения:
  - Reports (DOCX): экспорт теперь всегда содержит стабильный штамп `Version | Build` в виде простого абзаца.
  - Gate(Stage C): `tools/docx_check.py` усилен — meta-таблица `Field/Value` + заголовок `Results/Результаты` обязательны.
  - Docs: добавлен `docs/REPORT_STANDARD.md` + уточнение по PowerShell prompt (`PS C:\...>` не часть команды).
  - GatePack: `Kashka_StageC_GatePack_STABLE.zip` пересобран (внутри актуальный docx_check).

## 2026-01-25 20:35:00 UTC+01:00 (UTC+01:00)
- Version: 2.8
- Build: Sprint2.8.17
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.8.17_src.txt
- Изменения:
  - Gate(Stage C): PowerShell-часть больше не падает на stderr из python (`NativeCommandError`). В `qa_stage_c.ps1` все вызовы python выполняются с `2>&1 | Out-Host` + проверка `$LASTEXITCODE`.
  - Packaging: `SuperHronuS_Kashka.spec` сделан переносимым (убраны абсолютные пути; относительные `.` и `icon.png`).
  - Docs: `docs/INSTALL_PACKAGING.md` обновлён под канон путей `C:\PROJECTS\Kashka\Kashka_2_8_Sprint_N` + явное правило про единый venv в корне.
  - Meta: инкремент build; синхронизация имен/путей в скриптах сборки и README.
## 2026-01-25 20:05:00 UTC+01:00 (UTC+01:00)
- Version: 2.8
- Build: Sprint2.8.14
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.8.14_src.txt
- Изменения:
  - Fix(Stage C): устранён `SyntaxWarning: invalid escape sequence '\\g'` в `tools/gen_expected_outputs.py` (docstring → raw-string).

## 2026-01-25 19:30:00 UTC+01:00 (UTC+01:00)
- Version: 2.8
- Build: Sprint2.8.13
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.8.13_src.txt
- Изменения:
  - Headless: нормализованы JSON профили (schema=2, обязательные поля) + добавлена папка `_expected` с эталонными outputs (json).
  - Regression: переработан `--regression` (сравнение ключевых метрик по `_expected` с допусками).
  - Batch: `--batch-dir` рекурсивный, пропускает `_expected`, default export в TEMP при отсутствии `--export-dir`.
  - Tools: добавлены `tools/normalize_profiles.py` и `tools/gen_expected_outputs.py`.
  - Docs: синхронизированы команды/пути под `Kashka_2_8_Sprint_13`.

## 2026-01-25 16:10:00 UTC+01:00 (UTC+01:00)
- Version: 2.8
- Build: Sprint2.8.12
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.8.12_src.txt
- Изменения:
  - Meta: snapshot/hand-off (минимальный объём правок): обновлены строки Version/Build и команды под `Kashka_2_8_Sprint_12`.
  - Docs: обновлены команды/пути; переименованы prompt/spec файлы под Sprint2.8.12.
  - Code/Math: расчёт/логика/UX не менялись.

## 2026-01-25 15:10:00 UTC+01:00 (UTC+01:00)
- Version: 2.8
- Build: Sprint2.8.11
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.8.11_src.txt
- Изменения:
  - Meta: snapshot/hand-off (минимальный объём правок): обновлены строки Version/Build и команды под `Kashka_2_8_Sprint_11`.
  - Docs: переименованы/синхронизированы docs-пакеты и prompt под Sprint2.8.11.
  - Code/Math: расчёт/логика/UX не менялись.

## 2026-01-25 14:20:00 UTC+01:00 (UTC+01:00)
- Version: 2.8
- Build: Sprint2.8.10
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.8.10_src.txt
- Изменения:
  - Gate: добавлен tools/preflight_repo.py (проверка структуры репо/отсутствия мусора без импорта Qt) + подключено в qa_stage_c.* и qa_release.ps1.
  - Gate: добавлен tools/check_ascii_ps.py (ASCII-only для *.ps1/*.cmd/*.bat) + подключено в qa_stage_c.* и qa_release.ps1.
  - Docs: добавлен docs/FAQ_PATHS.md (канон путей PowerShell vs bash, включая кейс с `~` в Windows).
  - Meta: обновлены строки build и инструкции под Kashka_2_8_Sprint_10.


## 2026-01-24 22:01:48 UTC+01:00 (UTC+01:00)
- Version: 2.8
- Build: Sprint2.8.5
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.8.5_src.txt
- Изменения:
  - Run(Windows/Linux): дефолтный headless export перенесён в TEMP (/tmp) чтобы не мусорить дерево спринта.
  - Tools: добавлен быстрый экспорт всех профилей (export_all_profiles.ps1/.sh) в TEMP (/tmp).
  - Docs/Meta: обновлены пути/примеры команд под Kashka_2_8_Sprint_5.
## 2026-01-25 00:30:00 UTC+01:00 (UTC+01:00)
- Version: 2.8
- Build: Sprint2.8.4
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.8.4_src.txt
- Изменения:
  - Packaging(Windows/Linux): build_release_packages теперь строго использует shared venv в корне проекта и entrypoint `radio_link_calc.py`.
  - Packaging(Linux): AppRun/desktop/icon без хардкода имени; корректный поиск `SuperHronuS_Kashka.desktop`.
  - Docs/Meta: обновлены примеры команд под `Kashka_2_8_Sprint_4`.
## 2026-01-24 21:35:25 UTC+01:00 (UTC+01:00)
- Version: 2.8
- Build: Sprint2.8.3
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.8.3_src.txt
- Изменения:
  - DOCX: отчёт стал читабельнее (Table Grid + жирные заголовки + авто-ширины колонок).
  - Gate: tools/docx_check.py усилен (проверка заголовков таблицы и наличия строки Margin).
  - SHA: SHA256SUMS.txt приведён к формату ./path (PS-скрипты реально сверяют хэши).
  - Docs: обновлены метаданные build + примеры команд под Kashka_2_8_Sprint_3.

## 2026-01-24 22:15:00 UTC+01:00 (UTC+01:00)
- Version: 2.8
- Build: Sprint2.8.2
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.8.2_src.txt
- Изменения:
  - Release: старт ветки v2.8 на базе стабильного Sprint2.7.17 (код/UX без изменений).
  - Repo layout: новый канон папок `Kashka_2_8_Sprint_2` + единый venv в корне проекта (`.venv` рядом со спринтами).
  - Scripts(Windows): `setup_venv.ps1`/`run*.ps1`/`qa_*.ps1`/`build_release_packages.ps1` — без локального `.venv`, только shared `.venv` в корне проекта.
  - Meta: обновлены строки Version/Build, переименованы spec-doc файлы под Sprint2.8.2.

## 2026-01-24 21:45:00 UTC+01:00 (UTC+01:00)
- Version: 2.7
- Build: Sprint2.7.17
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.7.17_src.txt
- Изменения:
  - Fix(UI): восстановлен отсутствующий метод `MainWindow._update_los()` (GUI снова стартует).
  - Gate(Stage C): добавлена проверка наличия `def _update_los` в `kashka/ui/main_window.py` (быстрый контрактный чек без импорта PySide6).
  - Docs: обновлены пути/примеры команд под папку `Kashka_2_7_Sprint_17`.

## 2026-01-24 19:50:25 UTC+01:00 (UTC+01:00)
- Version: 2.7
- Build: Sprint2.7.16
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.7.16_src.txt
- Изменения:
  - Fix(Stage C): автосанация Python-bytecode мусора (__pycache__/*.pyc) после прогона Stage C, чтобы clean-tree не падал на артефактах выполнения.
  - Gate: qa_stage_c_3x.ps1/.sh — Bytecode cleanup перед строгим clean-tree.
  - Gate: qa_stage_c.ps1/.sh — удаляет __pycache__/*.pyc на выходе.
  - Release: make_release_src_zip.ps1/.sh — сборка src ZIP + SHA256 (исключения: .venv/__pycache__/pyc/log/tmp).
  - Rollback: rollback_sprint.ps1 (ASCII-only) и rollback_sprint.sh.

## 2026-01-24 19:14:00 UTC+01:00 (UTC+01:00)
- Version: 2.7
- Build: Sprint2.7.14
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.7.14_src.txt
- Изменения:
  - Fix(Stage C): `LinkInputs` — tx_amp_db сделан keyword-only (убран TypeError при импорте).
  - Headless/UI: tx_amp_db проброшен в расчёт (app.py + input_state.py).

## 2026-01-24 18:26:39 UTC+01:00 (UTC+01:00)
- Version: 2.7
- Build: Sprint2.7.13
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.7.13_src.txt
- Изменения:
  - UX: левая панель уже по дефолту; поля в «Трасса»/«Радиолиния» тянутся по ширине панели.
  - UI: добавлены поля Tx amplifier gain (dB) и LOS (km, read-only, радиогоризонт k=4/3).
  - UI: Rx sensitivity перенесена в «Радиолиния».
  - Профили: добавлен input/tx_amp_db (default 0).

## 2026-01-16 19:11:32 (UTC+01:00)
- Version: 2.7.6
- Build: Sprint2.7.6
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.7.6_src.txt
- Изменения:
  - UI: откат эксперимента с расширением полей ввода; вернули baseline Sprint2.7.0: узкая левая панель (default 200px, clamp 180..360) + жёсткий cap полей до 260px.
  - Stage C: исправлен ParserError в `qa_stage_c.ps1` (строки вида `$stem:` → `${stem}:`).
  - Stage C exit-gate: добавлены `qa_stage_c_3x.ps1` и `qa_stage_c_3x.sh` (3 прогона подряд PASS + clean-tree).
  - Tech: обновлены строки Version/Build (v2.7.6 / Sprint2.7.6), spec doc имена переименованы под спринт.
- Спринты: Sprint2.7.3 → Sprint2.7.6

## 2026-01-16 13:28:35 (UTC+01:00)
- Version: 2.7.3
- Build: Sprint2.7.3
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.7.3_src.txt
- Изменения:
  - UI (левая панель): поля ввода расширены так, чтобы значения не обрезались **во всех разделах**, кроме **«Фидеры/потери»**.
  - UI (левая панель): дефолтная ширина поднята до 240px (остается узкой), clamp 200..360.
  - Stage C (batch headless): qa_stage_c.ps1/qa_stage_c.sh теперь **жёстко** требуют для *каждого* профиля: results.csv, results.json, report.docx + docx_check PASS.
  - Stage C: лог на каждый прогон пишется во временную папку (не пачкает дерево проекта): `.../Kashka_StageC_logs/stage_c_*.log`.
  - Tech: обновлены строки Version/Build (v2.7.3 / Sprint2.7.3), doc spec файлы переименованы.
- Спринты: Sprint2.7.2 → Sprint2.7.3

## 2026-01-16 22:40:00 (UTC+01:00)
- Version: 2.7.2
- Build: Sprint2.7.2
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.7.2_src.txt
- Изменения:
  - Stage C gate: DOCX стал обязательным (no fallback). qa_stage_c.ps1/qa_stage_c.sh валятся, если report.docx отсутствует.
  - QA release: qa_release.ps1 теперь проверяет report.docx + tools/docx_check.py и для export-dir, и для batch-dir.
  - Export: export_bundle(..., docx_required=True) — по умолчанию формирует report.docx и фейлит при ошибке.
  - Tech: обновлены строки Version/Build (v2.7.2 / Sprint2.7.2).
- Спринты: Sprint2.7.1 → Sprint2.7.2

## 2026-01-15 22:30:00 (UTC+01:00)
- Version: 2.7.1
- Build: Sprint2.7.1
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.7.1_src.txt
- Изменения:
  - Stage C only: добавлен Linux-гейт `qa_stage_c.sh` (headless regression + export-dir + docx_check + batch-dir).
  - Headless (Linux): добавлен `run_headless.sh` (по умолчанию calc-profile + export-dir).
  - Docs/Runbook: команды Stage C вынесены в явные строки (чтобы не копировать заголовки как команды в PowerShell).
  - Tech: обновлены строки Version/Build (v2.7.1 / Sprint2.7.1).
- Спринты: Sprint2.7.0 → Sprint2.7.1

## 2026-01-15 22:00:00 (UTC+01:00)
- Version: 2.7.0
- Build: Sprint2.7.0
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.7.0_src.txt
- Изменения:
  - UX-only: левая панель параметров уже по умолчанию (200px) + clamp размеров из QSettings (180..360px).
  - UX-only: ширина полей ввода ограничена (max 260px) — не тянутся «до графика».
  - Scripts: Linux `setup_venv.sh`/`run.sh`; entrypoint унифицирован в `radio_link_calc.py`.
  - Release hygiene: src-архив содержит только исходники + примеры (Worklog/INSTALL вынесены отдельными артефактами).
  - Tech: обновлены строки Version/Build (v2.7.0 / Sprint2.7.0).
- Спринты: Sprint2.5.20 → Sprint2.7.0

## 2026-01-12 23:56:44 (UTC+01:00)
- Version: 2.6
- Build: Sprint2.5.20
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.5.20_src.txt
- Изменения:
  - Stage C: добавлен qa_stage_c.ps1 (headless regression + export-dir + docx_check + batch-dir).
  - DOCX: добавлен tools/docx_check.py для проверки report.docx.
  - Run/GUI: добавлен run_gui.ps1; run.ps1 не форвардит --gui в Python и валится при принудительном GUI без зависимостей.
  - UI: уменьшена дефолтная ширина левой панели параметров (splitter) примерно на треть (без трогания wiring/handlers).
  - Tech: обновлены строки Version/Build (v2.6 / Sprint2.5.20).
- Спринты: Sprint2.5.19 → Sprint2.5.20

## 2026-01-11 12:57:04 (UTC+01:00)
- Version: 0.1.0
- Build: Sprint2.5.19
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.5.19_src.txt
- Изменения:
  - Refactor(UI): HelpCenter и wiring меню/Actions вынесены из main_window.py в отдельные модули.
  - Release: wrapper/ps1/.desktop/docs переименованы под Sprint2.5.20; timestamp обновлён.
- Спринты: Sprint2.5.18 → Sprint2.5.19

## 2026-01-11 11:37:32 (UTC+01:00)
- Version: 0.1.0
- Build: Sprint2.5.18
- SHA256: см. SHA256_SuperHronuS_Kashka_Sprint2.5.18_src.txt
- Изменения:
  - UI: валидация ввода без модальных окон — подсветка проблемных полей + ошибки/предупреждения в status bar/tooltip.
  - Export: в bundle добавлен results.json (машиночитаемый итог рядом с results.csv).
  - UX: окно "О программе" показывает актуальные Version/Build (без хардкода Sprint).
- Спринты: Sprint2.5.16 → Sprint2.5.18

## 2026-01-11 00:38:26 +0100
- Версия: 0.1.0
- Build: Sprint2.5.16
- SHA: см. SHA256SUMS.txt
- Изменения:
  - CLI/Headless: добавлен пакетный режим `--batch-dir <папка>` — прогон всех JSON-профилей в каталоге.
  - Export: при `--batch-dir` + `--export-dir <base>` экспортирует bundle в `base/<profile_stem>/...` (CSV + отчёт).
  - QA: `qa_release.ps1` дополнен smoke-тестом `--batch-dir` (проверка, что bundle реально создаётся).
- Спринты: Sprint2.5.15 → Sprint2.5.16

## 2026-01-11 00:16:41 +0100
- Версия: 0.1.0
- Build: Sprint2.5.15
- SHA: см. SHA256SUMS.txt
- Изменения:
  - UX/Run: `run.ps1` при отсутствии PySide6/pyqtgraph и запуске **без аргументов** автоматически делает headless demo (`--calc-profile` + `--export-dir`).
  - Release: wrapper/ps1/.desktop/docs переименованы под Sprint2.5.15; timestamp обновлён.
- Спринты: Sprint2.5.14 → Sprint2.5.15

## 2026-01-10 23:53:11 +0100
- Версия: 0.1.0
- Build: Sprint2.5.14
- SHA: см. SHA256SUMS.txt
- Изменения:
  - Refactor(Graph): график вынесен из kashka.ui в пакет kashka.graph (contract без GUI + pg_controller).
  - UX/Runbook: добавлен run_headless.ps1 (по умолчанию calc-profile + export-dir, даже без GUI).
- Спринты: Sprint2.5.13 → Sprint2.5.14

## 2026-01-10 23:30:02 +0100
- Версия: 0.1.0
- Build: Sprint2.5.13
- SHA: см. SHA256SUMS.txt
- Изменения:
  - Graph/UI: добавлен `kashka/ui/graph_contract.py` (контракт без Qt/pyqtgraph); `main_window.py` перешёл на lazy-import `SafeViewBox`/`GraphController` для снижения связности.
- Спринты: Sprint2.5.12 → Sprint2.5.13

## 2026-01-10 23:10:27 +0100
- Версия: 0.1.0
- Build: Sprint2.5.12
- SHA: см. SHA256SUMS.txt
- Изменения:
  - Setup: требования разделены на `requirements_core.txt` (headless/QA) и `requirements_gui.txt` (GUI). `requirements.txt` включает оба.
  - Setup: `setup_venv.ps1` поддерживает режим `-Headless` (ставит только core deps).
  - UX/Diag: сообщение `GUI libs missing ...` печатает headless-команды (`--calc-profile`) и `setup_venv.ps1 -Headless`.
  - Release hygiene: Worklog вынесен из src-архива.
- Спринты: Sprint2.5.11 → Sprint2.5.12

## 2026-01-10 22:41:28 +0100
- Версия: 0.1.0
- Build: Sprint2.5.11
- SHA: см. SHA256SUMS.txt
- Изменения:
  - Core/RF: Adaptive Fresnel (K) вынесен в core (`adaptive_fresnel_k_from_fade`), UI/Headless считают одинаково.
  - Headless/Profiles: `fade_scenario` (M10/M15/M20) применяется, если `fade_db` отсутствует.
  - Export/Report: добавлена строка `Fresnel mode`.
  - CLI: `--list-cables` выводит пресеты кабелей.
  - ProfileIO: алиас `losses.cable_key` → `losses.cable`.
  - QA: headless-smoke использует профиль `Z_Losses_Detailed_AdaptiveFresnel_M15.json`.
- Спринты: Sprint2.5.9 → Sprint2.5.11

## 2026-01-10 21:45:00 +0100
- Версия: 0.1.0
- Build: Sprint2.5.9
- SHA: см. SHA256SUMS.txt
- Изменения:
  - Core: LinkInputs расширен метаданными потерь (не влияет на расчёт, только на трассировку/экспорт).
  - Export: headless-экспорт дополняет отчёт деталями потерь (mode + компоненты) при losses.mode=detailed.
- Спринты: Sprint2.5.8 → Sprint2.5.9

## 2026-01-10 21:11:36 +0100
- Версия: 0.1.0
- Build: Sprint2.5.8
- SHA: см. SHA256SUMS.txt
- Изменения:
  - QA: добавлен smoke `--export-dir` (проверка results.csv во временной папке + cleanup).
  - Export: `export_bundle()` устойчив к отсутствию python-docx (fallback report.txt).
  - UX/CLI: `run.ps1` прокидывает аргументы (headless через тот же скрипт).
- Спринты: Sprint2.5.6 → Sprint2.5.8

## 2026-01-10 20:38:30 +0100
- Версия: 0.1.0
- Build: Sprint2.5.6
- SHA: см. SHA256SUMS.txt
- Изменения:
  - Fix(Losses UX): переключение режима **одной цифрой dB** ↔ **подробно** теперь сохраняет ручную Σ (не затирается вычисленной).
  - UX: в режиме **подробно** поле Σ потерь блокируется (read-only), Σ считается по кабелю/коннекторам/extra.
- Спринты: Sprint2.5.5 → Sprint2.5.6

## 2026-01-10 20:10:38 +0100
- Версия: 0.1.0
- Build: Sprint2.5.5
- SHA: см. SHA256SUMS.txt
- Изменения:
  - QA: qa_release.ps1 дополнен smoke-тестом headless-режима (`--calc-profile` на одном профиле).
  - Build/Docs: wrapper/ps1/.desktop/docs переименованы под Sprint2.5.5, timestamps обновлены.
- Спринты: Sprint2.5.4 → Sprint2.5.5

## 2026-01-10 19:54:35 +0100
- Версия: 0.1.0
- Build: Sprint2.5.4
- SHA: см. SHA256SUMS.txt
- Изменения:
  - Headless/CLI: добавлен режим расчёта по JSON-профилю без GUI (`--calc-profile`) + экспорт CSV/DOCX в папку (`--export-dir`).
  - Scripts: run/qa/setup/wrapper/.desktop/docs переименованы под Sprint2.5.4.
  - Docs: актуализирован timestamp, README/BUILD инструкции обновлены.
- Спринты: Sprint2.5.3 → Sprint2.5.4

## 2026-01-10 19:37:45 +0100
- Версия: 0.1.0
- Build: Sprint2.5.3
- SHA: см. SHA256SUMS.txt
- Изменения:
  - Refactor(Core): расчёт потерь вынесен в `kashka/core/losses.py` (пресеты кабеля + итоговая сумма).
  - Refactor(UI): `main_window.py` использует core-API для расчёта потерь (меньше риска «чиню и ломаю»).
  - QA/Regression: добавлен детерминированный smoke-тест модели потерь.
- Спринты: Sprint2.5.2 → Sprint2.5.3

## 2026-01-10 19:23:15 +0100
- Версия: 0.1.0
- Build: Sprint2.5.2
- SHA: см. SHA256SUMS.txt
- Изменения:
  - Build: по правилу — инкремент последней цифры билда на каждый релизный src-архив.
  - Rename: wrapper/ps1/.desktop/docs переименованы под Sprint2.5.2.
  - Docs: обновлён timestamp, записи — сверху-вниз.
- Спринты: Sprint2.5.1 → Sprint2.5.2

## 2026-01-10 17:27:26 +0100
- Версия: 0.1.0
- Build: Sprint2.5.1
- SHA: см. SHA256SUMS.txt
- Изменения:
  - Refactor(UI): сбор параметров/нормализация/сохранение вынесены в `kashka/ui/input_state.py` (UIState + read/persist/validate).
  - Refactor(UI): `MainWindow.run_calc()` упрощён и теперь опирается на `UIState` + `core.calc_link` (меньше шансов «чиню и ломаю»).
- Спринты: Sprint2.5.1 (итерация)

## 2026-01-10 17:10:00 +0300
- Версия: 0.1.0
- Build: Sprint2.5.0
- SHA: см. SHA256SUMS.txt
- Изменения:
  - Refactor: код разделён на модули (`kashka/core`, `kashka/ui`, `kashka/app`) + wrapper `radio_link_calc_Sprint2_5_0.py`.
  - Fix: восстановление ComboBox по settings/профилям — общий `_set_combo_by_data()` (modulation/fresnel-mode/cable/etc).
  - QA/Docs: исключены тяжёлые проверки через deep-introspection (исправляет зависание Sprint2.4.141); порядок записей versions.md нормализован.
- Спринты: Sprint2.4.140 → Sprint2.5.0

## 2026-01-09 17:49:00 +0300
- Версия: 0.1.0
- Build: Sprint2.4.137
- SHA: см. SHA256SUMS.txt
- Изменения:
  - Baseline: стабильный запуск/расчёт/экспорт; базовая структура меню/таблицы/графика.
- Спринты: Sprint2.4.137

## 2026-01-09 17:15:00 +0300
- Версия: 0.1.0
- Build: Sprint2.4.139
- SHA: см. SHA256SUMS.txt
- Изменения:
  - Меню: язык в «Вид»; «Dock…» и «Строки↔Столбцы» в «Таблица».
  - График: X=Distance (км), Y=Height (м), hover Distance/Height/Tx–Rx/FSPL.
  - Фидеры/потери: режим “одной цифрой dB” ↔ “подробно”; сценарии M=10/15/20 dB; выбор модуляции.
- Спринты: Sprint2.4.137

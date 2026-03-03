# Docs Audit Report — Sprint2.7.13
Дата/время: 2026-01-24 18:26:39 UTC+01:00 (UTC+01:00)
Цель: найти остатки старых терминов/лейблов и убедиться, что новые поля (Tx amplifier gain, LOS) отражены в доках.
## Сводка по совпадениям
- `Дальность`: 21
- `Порог и запас`: 18
- `Rx sensitivity`: 6
- `Tx amplifier`: 6
- `LOS`: 16

## Детализация

### Дальность
- `docs/DOCS_AUDIT_REPORT.md`:4 — - Keys: Дальность, Порог и запас, Чувствительность, Прямая видимость, Расстояние между точками
- `docs/DOCS_AUDIT_REPORT.md`:8 — - L4: - Keys: Дальность, Порог и запас, Чувствительность, Прямая видимость, Расстояние между точками
- `docs/DOCS_AUDIT_REPORT.md`:9 — - L8: - L8: - Расстояние между точками — ввод пользователем (бывшая «Дальность», используется в расчётах)
- `docs/DOCS_AUDIT_REPORT.md`:10 — - L12: - L8: - Расстояние между точками — ввод пользователем (бывшая «Дальность», используется в расчётах)
- `docs/DOCS_AUDIT_REPORT.md`:11 — - L4: - Keys: Дальность, Порог и запас, Чувствительность, Прямая видимость, Расстояние между точками
- `docs/DOCS_AUDIT_REPORT.md`:14 — - L4: - Keys: Дальность, Порог и запас, Чувствительность, Прямая видимость, Расстояние между точками
- `docs/DOCS_AUDIT_REPORT.md`:17 — - L4: - Keys: Дальность, Порог и запас, Чувствительность, Прямая видимость, Расстояние между точками
- `docs/DOCS_AUDIT_REPORT.md`:19 — - L4: - Keys: Дальность, Порог и запас, Чувствительность, Прямая видимость, Расстояние между точками
- `docs/DOCS_AUDIT_REPORT.md`:20 — - L8: - L8: - Расстояние между точками — ввод пользователем (бывшая «Дальность», используется в расчётах)
- `docs/DOCS_AUDIT_REPORT.md`:21 — - L12: - L8: - Расстояние между точками — ввод пользователем (бывшая «Дальность», используется в расчётах)
- `docs/DOCS_AUDIT_REPORT.md`:23 — - L7: - Расстояние между точками, км: (ввод пользователем; бывшая «Дальность»)
- `docs/DOCS_AUDIT_REPORT.md`:27 — - L7: - Расстояние между точками, км: (ввод пользователем; бывшая «Дальность»)
- `docs/UI_LEFT_PANEL.md`:7 — - Расстояние между точками, км: (ввод пользователем; бывшая «Дальность»)
- `kashka/core/i18n.py`:101 — "metric_x": "Дальность (X), км",
- `kashka/core/i18n.py`:122 — "val_x_gt0": "Дальность (X) должна быть > 0",
- `kashka/core/i18n.py`:149 — "tip_plot": "График: X=Дальность, Y=Высота. Hover: Distance/Height/Tx–Rx/FSPL.",
- `kashka/core/i18n.py`:166 — "• Оси: X=Дальность (км), Y=Высота (м).\n"
- `kashka/core/i18n.py`:291 — "metric_x": "Дальность (X)",
- `tools/patch_ux_docs_2710.py`:4 — KEYS = ["Дальность","Порог и запас","Чувствительность","Прямая видимость","Расстояние между точками"]
- `tools/patch_ux_docs_2710.py`:349 — "- Расстояние между точками — ввод пользователем (бывшая «Дальность», используется в расчётах)\n\n"
- `tools/patch_ux_only_2711.py`:27 — - Conservative cleanup in docs/Help (if exists) for old mentions "Дальность" and "Порог и запас" in sensitivity context

### Порог и запас
- `docs/DOCS_AUDIT_REPORT.md`:4 — - Keys: Дальность, Порог и запас, Чувствительность, Прямая видимость, Расстояние между точками
- `docs/DOCS_AUDIT_REPORT.md`:8 — - L4: - Keys: Дальность, Порог и запас, Чувствительность, Прямая видимость, Расстояние между точками
- `docs/DOCS_AUDIT_REPORT.md`:11 — - L4: - Keys: Дальность, Порог и запас, Чувствительность, Прямая видимость, Расстояние между точками
- `docs/DOCS_AUDIT_REPORT.md`:12 — - L9: - L15: - Чувствительность приёмника Rx, дБм: (перенос из «Порог и запас», там не нужен)
- `docs/DOCS_AUDIT_REPORT.md`:13 — - L10: - L15: - Чувствительность приёмника Rx, дБм: (перенос из «Порог и запас», там не нужен)
- `docs/DOCS_AUDIT_REPORT.md`:14 — - L4: - Keys: Дальность, Порог и запас, Чувствительность, Прямая видимость, Расстояние между точками
- `docs/DOCS_AUDIT_REPORT.md`:15 — - L9: - L15: - Чувствительность приёмника Rx, дБм: (перенос из «Порог и запас», там не нужен)
- `docs/DOCS_AUDIT_REPORT.md`:16 — - L10: - L15: - Чувствительность приёмника Rx, дБм: (перенос из «Порог и запас», там не нужен)
- `docs/DOCS_AUDIT_REPORT.md`:17 — - L4: - Keys: Дальность, Порог и запас, Чувствительность, Прямая видимость, Расстояние между точками
- `docs/DOCS_AUDIT_REPORT.md`:19 — - L4: - Keys: Дальность, Порог и запас, Чувствительность, Прямая видимость, Расстояние между точками
- `docs/DOCS_AUDIT_REPORT.md`:24 — - L15: - Чувствительность приёмника Rx, дБм: (перенос из «Порог и запас», если найдена)
- `docs/DOCS_AUDIT_REPORT.md`:25 — - L15: - Чувствительность приёмника Rx, дБм: (перенос из «Порог и запас», если найдена)
- `docs/UI_LEFT_PANEL.md`:15 — - Чувствительность приёмника Rx, дБм: (перенос из «Порог и запас», если найдена)
- `kashka/core/i18n.py`:59 — "gb_thresh": "Порог и запас",
- `tools/patch_ux_docs_2710.py`:4 — KEYS = ["Дальность","Порог и запас","Чувствительность","Прямая видимость","Расстояние между точками"]
- `tools/patch_ux_docs_2710.py`:355 — "- Чувствительность приёмника Rx, дБм: (перенос из «Порог и запас», там не нужен)\n"
- `tools/patch_ux_only_2711.py`:21 — * Move Rx sensitivity from "Порог и запас" to Radiolink if found and not already there:
- `tools/patch_ux_only_2711.py`:27 — - Conservative cleanup in docs/Help (if exists) for old mentions "Дальность" and "Порог и запас" in sensitivity context

### Rx sensitivity
- `CHANGELOG.md`:6 — - UI: Rx sensitivity перенесена в «Радиолиния».
- `versions.md`:8 — - UI: Rx sensitivity перенесена в «Радиолиния».
- `kashka/core/i18n.py`:270 — "lbl_pr_req": "Rx sensitivity, dBm:",
- `kashka/core/i18n.py`:297 — "metric_pr_req": "Rx sensitivity",
- `tools/patch_ux_only_2710.py`:7 — * Group 'Радиолиния': Tx power, Tx antenna gain, Tx amplifier gain, separator, Rx sensitivity (moved), Rx antenna gain
- `tools/patch_ux_only_2711.py`:21 — * Move Rx sensitivity from "Порог и запас" to Radiolink if found and not already there:

### Tx amplifier
- `CHANGELOG.md`:5 — - UI: добавлены поля Tx amplifier gain (dB) и LOS (km, read-only, радиогоризонт k=4/3).
- `versions.md`:7 — - UI: добавлены поля Tx amplifier gain (dB) и LOS (km, read-only, радиогоризонт k=4/3).
- `docs/UI_LEFT_PANEL.md`:18 — - Tx amplifier gain (dB): дополнительное усиление/ослабление тракта Tx (default 0).
- `kashka/core/i18n.py`:259 — "lbl_tx_amp_gain": "Tx amplifier gain, dB:",
- `tools/patch_ux_only_2710.py`:7 — * Group 'Радиолиния': Tx power, Tx antenna gain, Tx amplifier gain, separator, Rx sensitivity (moved), Rx antenna gain
- `tools/patch_ux_only_2711.py`:19 — * Tx amplifier gain -> "Усиление амплифаера Tx, дБм:"

### LOS
- `CHANGELOG.md`:5 — - UI: добавлены поля Tx amplifier gain (dB) и LOS (km, read-only, радиогоризонт k=4/3).
- `radio_link_calc.py`:2 — # RULE_UI_COMMENTS (ALL PROJECTS): any UI logic / magic strings / signal->slot / auto-fields (LOS) / patch-logic must have explicit comments in code.
- `radio_link_calc.py`:4 — # - Comment UI variables/widgets/labels/tooltips, signal->slot connections, auto-fields (LOS), and any patch heuristics.
- `radio_link_calc.py`:7 — # RULE_UI_COMMENTS (ALL PROJECTS): любая UI-логика/магические строки/signal->slot/авто-поля (LOS)/патч-логика — всегда с явными комментариями в коде.
- `radio_link_calc.py`:11 — # any 'magic' strings, any signal->slot wiring, any auto-fields (LOS etc.) and any patch logic
- `versions.md`:7 — - UI: добавлены поля Tx amplifier gain (dB) и LOS (km, read-only, радиогоризонт k=4/3).
- `docs/DOCS_AUDIT_REPORT.md`:26 — - L8: - Прямая видимость, км: (LOS, авто, read-only)
- `docs/PROJECT_RULES.md`:5 — - RULE_UI_COMMENTS (ALL PROJECTS): any UI logic / magic strings / signal->slot / auto-fields (LOS) / patch-logic must have explicit comments in code.
- `docs/PROJECT_RULES.md`:10 — - RULE_UI_COMMENTS (ALL PROJECTS): любая UI-логика/магические строки/signal->slot/авто-поля (LOS)/патч-логика — всегда с явными комментариями в коде.
- `docs/UI_LEFT_PANEL.md`:8 — - Прямая видимость, км: (LOS, авто, read-only)
- `docs/UI_LEFT_PANEL.md`:20 — - LOS, km: расчётная дальность прямой видимости (радиогоризонт k=4/3), read-only.
- `kashka/core/i18n.py`:257 — "lbl_los": "LOS, km:",
- `kashka/core/i18n.py`:327 — "tip_los": "LOS range (radio horizon, k=4/3), km.",
- `kashka/ui/main_window.py`:71 — # LOS is derived from heights; update eagerly.
- `tools/patch_ux_only_2710.py`:6 — * Group 'Трасса': Frequency, Tx height, Rx height, Distance->(Distance between points) + add LOS (auto) field
- `tools/patch_ux_only_2711.py`:15 — * Add LOS (auto, read-only) -> "Прямая видимость, км:"

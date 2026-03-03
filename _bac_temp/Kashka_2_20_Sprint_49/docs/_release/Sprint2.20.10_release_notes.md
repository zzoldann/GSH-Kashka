# Release notes — SuperHronuS Kashka v2.20 / Sprint2.20.10

Дата/время: 2026-02-23 19:25:00 Europe/Berlin

## Изменения
- STATUS/PALETTE (P1): единый источник правды для палитры статусов OK/WARN/FAIL (UI Compare/Results, snapshot для DOCX, headless compare).
- DOCX (P2): добавлена опциональная легенда статусов OK/WARN/FAIL в DOCX экспорты (включается `KASHKA_DOCX_STATUS_LEGEND=1`, по умолчанию выключено).

## Приёмка
- UI: Compare/Results/Export используют одинаковые RGB для OK/WARN/FAIL.
- Headless compare: FAIL цвет совпадает с UI (нет дрейфа 210↔215).
- DOCX: легенда появляется только при `KASHKA_DOCX_STATUS_LEGEND=1`.
- Stage C: `qa_stage_c_3x` = 3/3 PASS.

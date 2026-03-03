# Release notes — SuperHronuS Kashka v2.20 / Sprint2.20.08

Дата/время: 2026-02-23 17:30:00 Europe/Berlin

## Изменения
- EXPORT/WYSIWYG (P0): `report_table.docx` теперь формируется через `export_table_matrix_to_docx_wysiwyg()` с заливками ячеек статуса (OK/WARNING/FAIL) по snapshot `cell_bg` (палитра как в Compare).
- UI/STATUS (P1): Status-ячейки в Results Dock подсвечиваются тем же фоном (оператор видит то же, что уходит в DOCX).

## Приёмка
- UI: после расчёта в Results Dock колонка/строка Status имеет фон (OK/WARN/FAIL) и текст статуса.
- Export: Bundle ZIP содержит `report_table.docx` с той же заливкой статусов.
- Stage C: `qa_stage_c_3x` = 3/3 PASS (ожидается при чистой распаковке).

# Release notes — SuperHronuS Kashka v2.20 / Sprint2.20.07

Дата/время: 2026-02-23 16:00:00 Europe/Berlin

## Изменения
- EXPORT/WYSIWYG (P0): `report_table.docx` (WYSIWYG снимок таблицы) приведён к тем же правилам, что и UI Export DOCX: RU/EN заголовки и паспортная структура (Device specs/Results). Детект языка идёт по snapshot матрицы/метаданным, а не по `title`.
- EXPORT/BUNDLE (P0): UI bundle ZIP теперь включает `results.json` + `results_table.csv` + `report_table.docx` вместе с каноническим `report.docx`.
- EXPORT/WYSIWYG (P1): `export_table_matrix_to_docx_wysiwyg()` синхронизирован с базовым экспортом (RU/EN + Build meta нормализация до Sprint2.*) — чтобы WYSIWYG с заливками не ломал `docx_check`.
- CLEAN (P0): SRC-дерево очищено от `__pycache__`/`*.pyc` (clean-tree hardening; preflight_repo не падает после распаковки).

## Приёмка
- UI/Services: `report_table.docx` использует язык UI (при локализованном snapshot таблицы) и открывается без ошибок.
- Stage C: `qa_stage_c_3x` = 3/3 PASS (ожидается при чистой распаковке).

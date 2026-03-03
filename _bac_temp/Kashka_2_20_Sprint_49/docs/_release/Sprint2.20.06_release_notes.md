# Release notes — SuperHronuS Kashka v2.20 / Sprint2.20.06

Дата/время: 2026-02-23 15:00:00 Europe/Berlin

## Изменения
- EXPORT/DOCX (P0): экспорт DOCX теперь включает WYSIWYG-таблицу результатов (как в Dock, включая колонку/строку Status) и отражает текущий вид Rows↔Columns.
- TRACE (P1): в meta-таблице DOCX фиксируются View (Rows/Columns) и Dock (right/bottom) для воспроизводимости.
- QA (P1): каноническая таблица Metric/Value/Unit сохранена для `tools/docx_check.py`; `compare_docx_check` не затронут.

## Приёмка
- Stage C: qa_stage_c_3x = 3/3 PASS (ожидается при чистой распаковке).
- UI: Export DOCX в режимах Rows и Columns содержит WYSIWYG-таблицу + каноническую таблицу; файл открывается без ошибок.

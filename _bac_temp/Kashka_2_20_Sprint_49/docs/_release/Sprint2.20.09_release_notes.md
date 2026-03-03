# Release notes — SuperHronuS Kashka v2.20 / Sprint2.20.09

Дата/время: 2026-02-23 18:45:00 Europe/Berlin

## Изменения
- EXPORT/DOCX (P0): WYSIWYG-таблица (как на экране) внутри `report.docx` теперь поддерживает заливки статусов (OK/WARNING/FAIL) по snapshot `cell_bg`.
- UI/EXPORT (P1): UI Export DOCX теперь прокидывает `cell_bg` в `export_rows_to_docx()`.

## Приёмка
- UI: Export DOCX (`Файл → Экспорт DOCX`) — в секции «Таблица (как на экране)» ячейки статуса имеют фон OK/WARN/FAIL.
- RU/EN: переключение языка не ломает заливку (фон определяется по токенам OK/WARN/FAIL и заголовку Status/Статус).
- Stage C: `qa_stage_c_3x` = 3/3 PASS.

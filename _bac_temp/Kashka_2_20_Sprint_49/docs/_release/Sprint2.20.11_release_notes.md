# Release notes — SuperHronuS Kashka v2.20 / Sprint2.20.11

Дата/время: 2026-02-23 20:10:00 Europe/Berlin

## Изменения
- GRAPH/HOVER (P1): hover tooltip на графике стабилизирован на краях/при сильном zoom: улучшен выбор якоря (anchor) и удаляется подвисший SignalProxy (исключены «дубли» hover/crosshair после реинициализации UI).

## Приёмка
- UI: при сильном zoom hover остаётся внутри видимой области; на краях не «улетает» за границы.
- UI: после reset UI/пересоздания окна нет дублей hover/crosshair.
- Stage C: `qa_stage_c_3x` = 3/3 PASS.

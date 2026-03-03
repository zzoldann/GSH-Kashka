# SuperHronuS Kashka

Калькулятор радиолинии дальнего действия (link budget) с профилями, пресетами миссий и инженерными метриками (FSPL, потери, запас, Френель и т.д.).

## Функционал
- Расчёт радиолинии: FSPL, потери (суммарно/по кабелю), Pr, запас (margin).
- Профили трасс/пресеты миссий.
- Графики профиля/Френеля.
- Док «Сравнение» (A/B) + экспорт.

## Версия
- Version: 2.20
- Build: Sprint2.20.28
## Изменения (актуальные)
- Sprint2.20.28: P1 — DOCX отчёт матрицы MAX RANGE: tools/export_max_range_matrix_docx.py (радиопороги + g2g/a2g/a2a таблицы).
- Sprint2.20.27: P0 — XK-F35x: добавлен MCS reference-профиль (SNRref из 802.11 MCS chart + NF fit под -103 dBm @5MHz) + max_range_table: --xk-mcs (Pr_req из профиля).

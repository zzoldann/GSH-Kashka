# Iteration Plan — Sprint2.20.20

Дата/время: 2026-02-24 19:40:00 CET (UTC+01:00)

## Фокус Sprint2.20.20
- PASSPORT (P0): исправить паспортные данные **Тень-4** по документу 21.01.2026 (единицы/диапазон/мощность/чувствительность).
- PRESETS/TOOLS (P0): пересчитать MAX RANGE матрицу для `ten4_gen4` и сохранить таблицу в `docs/_release/`.
- DOCS (P1): обновить `docs/PASSPORT_RADIO_PARAMS.md` (правильные единицы dBi/dB/dBm + фиксированные значения).

## Сделано (Sprint2.20.20)
- `kashka/data/product_passports.json`: ten4_gen4 → диапазон 280–490 МГц; `max_pt_dbm=36` (4W); `rx_sens_dbm=-115`; исправлены единицы; removed `incomplete`.
- `kashka/templates/passport_ten4_gen4_example.json`: синхронизирован с паспортом.
- `kashka/core/mission_presets.py`: обновлены ten4 baseline + пересчитана MAX-range матрица ten4_gen4.
- `tools/max_range_table.py`: ten4 параметры обновлены; таблица пересчитана.
- `docs/_release/`: сохранены `Sprint2.20.20_max_range_table.json/.csv` + `Sprint2.20.20_release_notes.md`.

## Самопроверка (операторский контракт)
- Никаких автозапусков расчёта при переключении изделия/сценария: только по кнопкам Apply/Run.
- Compare показывает паспортный статус даже если дальнейший расчёт сломается.

---

# History (коротко)

## Sprint2.20.19
- PASSPORT: таблица BW/MCS/SNRreq→Pr_req для TAISYNC (`kashka/data/product_mcs_profiles.json`) + синхронизация MAX пресетов/таблицы.

## Sprint2.20.18
- PRESETS: сравнительный пак "MAX дальность" (g2g/a2g/a2a по высотам 20..300 м) + headless инструмент `tools/max_range_table.py` + docs.

## Sprint2.20.17
- PASSPORT/PRESET: добавлен Xingkaitech XK‑F35x (паспорт + базовые пресеты) + паспортная сводка в UI.

## Sprint2.20.16
- MAT-10/MAT-20: golden math check в Stage C (`tools/golden_math_check.py` + `tests/golden/golden_math_cases.json`).

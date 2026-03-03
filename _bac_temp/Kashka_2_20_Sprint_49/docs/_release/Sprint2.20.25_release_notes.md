# Sprint2.20.25 — Release Notes

Build: Sprint2.20.25

## P0 — DATA (TAISYNC)
- Принято NF=6 dB (вместо 3 dB) для оценки порогов по MCS (BW=10 MHz).
- Пересчитаны `Pr_req_dbm_est` в `kashka/data/product_mcs_profiles.json`:
  - BPSK 1/2: -92 dBm
  - QPSK 1/2: -89 dBm
  - 16QAM 1/2: -82 dBm
- Паспорт TAISYNC (`kashka/data/product_passports.json`) обновлён: `rx_sens_dbm=-92 dBm` (BPSK 1/2).

## P0 — TOOLS
- `tools/max_range_table.py`: исправлено заполнение выходных колонок (раньше CSV был «витриной»):
  - теперь в каждой строке есть `prreq_mode`, `bw_mhz`, `nf_db`, `snrreq_db`, `pr_req_src`.
  - default `--nf-db=6`.

## P1 — PRESETS
- Актуализирована матрица MAX RANGE для TAISYNC (a2a) под новый Pr_req (энергетический лимит в FSPL):
  - `a2a h>=50m`: X≈16.6 км.

## Артефакты таблиц
- `docs/_release/Sprint2.20.25_max_range_table.json`
- `docs/_release/Sprint2.20.25_max_range_table.csv`
- `docs/_release/Sprint2.20.25_product_mcs_profiles.json`

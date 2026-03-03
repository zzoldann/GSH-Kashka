# Sprint2.20.27 — Release Notes

Build: Sprint2.20.27

## P0 — DATA (XK-F35x / XK-F355): MCS/SNR/Pr_req profile
- `kashka/data/product_mcs_profiles.json`:
  - добавлена полноценная **MCS reference-таблица** для `xk_f35x`:
    - SNRref по созвездиям/кодированию взят из **802.11 MCS SNR** таблицы (референс порогов);
    - рассчитан `NF_fit` так, чтобы `bpsk_1_2` при BW=5MHz соответствовал опубликованной чувствительности **-103 dBm @ 5 MHz**;
    - для каждого MCS сохранён `Pr_req_dbm_est`.
- `kashka/data/product_passports.json`:
  - `xk_f35x`: добавлены поля трассируемости/производных величин (`rx_sens_ref_thermal_dbm`, `rx_sens_ref_nf_plus_snr_db`, `rx_sens_ref_nf_db_fit`);
  - добавлен `mcs_default_id=bpsk_1_2` и ссылка `mcs_profiles_file`.

## P0 — TOOLS (max_range_table)
- `tools/max_range_table.py`:
  - добавлен флаг `--xk-mcs` для выбора MCS в ручном режиме (Pr_req берётся из `product_mcs_profiles.json` через `pr_req_dbm_est()`);
  - в CSV/JSON фиксируется источник `pr_req_src=mcs_ref:<mcs_id>`.

## DOCS
- `docs/PASSPORT_RADIO_PARAMS.md`: добавлена таблица **XK-F35x: MCS/SNRref/Pr_req_est** (с пояснением, что это reference/estimate до заводского паспорта).

## Артефакты снапшотов
- `docs/_release/Sprint2.20.27_max_range_table.json`
- `docs/_release/Sprint2.20.27_max_range_table.csv`
- `docs/_release/Sprint2.20.27_product_passports.json`
- `docs/_release/Sprint2.20.27_product_mcs_profiles.json`

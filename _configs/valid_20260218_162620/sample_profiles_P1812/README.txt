sample_profiles_P1812

Назначение:
- Набор входных профилей для headless режима (CLI: --calc-profile / --batch-dir)
- Регрессионные эталоны для QA (--regression)

Формат профиля (JSON):
- app / sprint / schema / timestamp / name
- inputs: freq_mhz, distance_km, tx_h_m, rx_h_m, pt_dbm, tx_amp_db, gt_dbi, gr_dbi, pr_req_dbm, fade_db или fade_scenario
- losses: mode (simple|detailed) + компоненты
- plot: fresnel_mode (adaptive|manual) + fresnel_k (если manual)

Эталонные outputs:
- лежат в подпапке _expected/<profile>.json
- генерируются скриптом tools/gen_expected_outputs.py (см. ниже)

Как прогнать:
- Regression: python radio_link_calc.py --regression --profiles sample_profiles_P1812
- Batch + экспорт в TEMP: python radio_link_calc.py --batch-dir sample_profiles_P1812
  (или указать --export-dir <папка>)


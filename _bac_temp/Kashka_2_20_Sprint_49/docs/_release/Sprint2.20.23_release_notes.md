# Release Notes — Sprint2.20.23

## Scope (P0)
Единый контракт BW/Prreq между UI, пресетами и headless-таблицей:
- Пресеты изделий (включая MAX дальность) теперь явно задают `bw_mhz` и `prreq_mode`.
- UI корректно применяет BW/режим из пресета; AUTO режим пересчитывает Prreq детерминированно.
- `tools/max_range_table.py` поддерживает `--prreq-mode manual|auto`, использует паспортный BW (`channel_bw_mhz`) и пишет источник Prreq (`pr_req_src`).

## Files touched
- `kashka/ui/main_window.py` — применение пресетов расширено (BW + Prreq mode), паспортная строка показывает BW.
- `kashka/core/mission_presets.py` — продуктовые и MAX пресеты дополнены `bw_mhz` + `prreq_mode`.
- `kashka/data/product_passports.json` — добавлен `channel_bw_mhz` для taisync/xk_f35x (ten4 уже имел).
- `tools/max_range_table.py` — новые флаги и поля в CSV/JSON.

## Artifacts
- Таблица: `docs/_release/Sprint2.20.23_max_range_table.json` / `.csv`

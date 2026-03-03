# MAX RANGE presets (comparative pack)


### TAISYNC: Pr_req и MCS
- Для TAISYNC `Pr_req` в MAX-паке берётся из `kashka/data/product_mcs_profiles.json` для `mcs_id=bpsk_1_2` (BW=10MHz, NF=6dB, SNRreq=6dB → Pr_req≈-92 dBm).

Назначение: дать оператору **сравнительные пресеты «максимальная практическая дальность»** для трёх изделий:
- **Тень-4.x Gen4**
- **TAISYNC LC10W**
- **Xingkaitech XK‑F35x**

Формат пресетов: `kashka/core/mission_presets.py` (пресеты с префиксом `*_max_*`).

## Что такое «максимальная практическая дальность» в этом пакете

Это **не “маркетинговая дальность”**. Это инженерный критерий (gate), который одновременно удовлетворяет:

1) `margin_eff_db >= 0`
   - margin учитывает Fade (M15) и эффективную чувствительность;
   - `margin_eff` дополнительно включает **штраф Fresnel knife‑edge** (эвристика, но детерминированная).

2) `clear_ratio_min >= 0.60`
   - по всей трассе, с учётом Earth bulge при `k=4/3`.

То есть: **и энергетика проходит, и 60% 1‑й зоны Френеля реально не “срезана в мясо”.**



## Prreq / BW контракт (Sprint2.20.23+)

Чтобы UI, MAX-пресеты и headless-таблица не расходились:
- MAX-пресеты теперь явно содержат `prreq_mode` и `bw_mhz`.
- `tools/max_range_table.py` принимает `--prreq-mode manual|auto` и фиксирует в выходной таблице:
  - `prreq_mode`, `bw_mhz`, `nf_db`, `snrreq_db`, `pr_req_src`.
- Если `--bw-mhz=0`, BW берётся из паспорта изделия (`channel_bw_mhz` в `kashka/data/product_passports.json`).

Рекомендация для сравнения изделий: **manual** (паспорт/MCS). AUTO — отдельный what-if режим (для инженерных игр NF/SNRreq/BW).

## Фиксированные допущения (единые для сравнения)

- Propagation model: `FREE_SPACE` (FSPL)
- Fade margin: **15 dB**
- Fresnel clearance: **>= 60%** (`fresnel_k=0.60`)
- Earth k‑factor: **1.333 (4/3)**
- Losses: **simple = 2.0 dB**
- Антенны:
  - **GND↔GND:** 16 dBi ↔ 16 dBi
  - **GND↔UAV:** 2.5 dBi ↔ 16 dBi (сумма усилений важнее порядка)
  - **UAV↔UAV:** 2.5 dBi ↔ 2.5 dBi

Примечание: эти допущения сделаны сознательно — чтобы сравнение не зависело от “сегодня на стенде был другой кабель”.

## Как получены числа

Числа `X≈... км` в названиях пресетов вычислены бинарным поиском по `x_km` (core API) до границы gate.
Инструмент для воспроизводимости:

```bash
python tools/max_range_table.py --prreq-mode manual --out-json /tmp/max_range.json --out-csv /tmp/max_range.csv
```

В релизе Sprint2.20.27 таблица сохранена в `docs/_release/` (JSON+CSV).

## Как использовать в UI

1) Presets → выбери изделие (Product) и пресет с префиксом **MAX дальность**.
2) Нажми **Применить пресет**.
3) Ожидаемо:
   - Margin_eff около нуля (± небольшая дельта),
   - Clearance status не ниже **WARN** (не FAIL).

Если хочешь «жёстко PASS только OK по очистке» — это отдельная политика, в этом пакете gate задан по запросу: **>= 60%**.

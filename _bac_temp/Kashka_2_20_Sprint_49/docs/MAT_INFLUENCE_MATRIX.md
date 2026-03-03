# MAT — Матрица влияния параметров (UI → Core → Outputs)

Новые записи должны быть выше старых.

---

## 2026-02-24 — Sprint2.20.15

Цель: убрать «мертвые» поля. Любой ключевой параметр из блоков слева **должен** влиять на расчёт (или быть помечен как trace-only / N/A), а Stage C должен это ловить.

### 1) Ключевые KPI (выходы)
- **Lpath (dB)**: `out.fspl_db` (исторически имя FSPL, фактически path loss выбранной модели)
- **Pr (dBm)**: `out.pr_dbm`
- **FSPLmax (dB)**: `out.fspl_max_db` (макс. допустимые потери канала)
- **Margin (dB)**: `out.margin_db`
- **Margin_eff (dB)**: `out.margin_eff_db` (с учётом Fresnel penalty)
- **Clearance**: `out.clear_*` (Fresnel/earth bulge/k-factor)
- **Status**: `out.clear_status` (OK/WARN/FAIL по очистке 1-й зоны)

### 2) Блок «Радиолиния» — что влияет
| Параметр (UI) | Поле Core (`LinkInputs`) | Должно менять | Комментарий |
|---|---|---|---|
| Частота (MHz) | `freq_mhz` | Lpath, Pr, Margin, Clearance | Влияет на FSPL/модели и на Френеля |
| Pt (dBm) | `pt_dbm` | Pr, FSPLmax, Margin | Абсолютная мощность Tx |
| TxAmp (dB) / PA (dBm) | `tx_amp_db` / `pt_dbm` | Pr, Margin | В PA mode tx_amp_db=0 |
| Gt/Gr (dBi) | `gt_dbi`/`gr_dbi` | Pr, FSPLmax, Margin | Только усиление антенн |
| ΣLosses (dB) | `losses_db` | Pr, FSPLmax, Margin | Simplified/Detailed сводится в одну цифру |
| Rx LNA (dB) | `rx_lna_db` | FSPLmax, Margin | Влияет через `Pr_req_eff = Pr_req - RxLNA` |
| Чувствительность Pr_req (dBm) | `pr_req_dbm` | FSPLmax, Margin | Должна влиять всегда, иначе это «мертвое» поле |
| Fade (dB) | `fade_db` | FSPLmax, Margin | Запас по замираниям |

### 3) Блок «Трасса» — что влияет
| Параметр (UI) | Поле Core (`LinkInputs`) | Должно менять | Комментарий |
|---|---|---|---|
| Расстояние (km) | `x_km` | Lpath, Pr, Margin, Clearance | Для некоторых моделей используется горизонтальная дальность |
| Высоты Tx/Rx (m) | `h_tx_m`/`h_rx_m` | Lpath (некоторые модели), Clearance | Для FSPL — через slant, для 2-ray/Hata — явно |
| Модель/«Среда» | `propagation_model` | Lpath, Pr, Margin | Stage C должен ловить, что выбор реально меняет KPI |
| Earth k-factor | `earth_k_factor` | Clearance | Влияет на bulge и на clearance status |
| Fresnel k | `fresnel_k` | Clearance, Margin_eff | Влияет на required clearance и penalty |

### 4) Trace-only (НЕ влияет на математику)
| Параметр | Где хранится | Зачем |
|---|---|---|
| `scenario`/`product_id` | `LinkInputs` metadata | Паспорта/экспорт/трассируемость |
| `losses_*` компоненты | `LinkInputs.losses_*` | Экспорт детальных потерь (доказуемость), но в расчёте участвует только `losses_db` |

### 5) Gate: автоматическая проверка влияния
- Инструмент: `tools/mat_influence_check.py`
- Запуск: включён в Stage C после regression.
- Политика: если KPI не меняется там, где обязан — **FAIL** (exit!=0).


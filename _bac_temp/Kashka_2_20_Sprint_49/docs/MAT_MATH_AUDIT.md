# MAT_MATH_AUDIT (Sprint2.20.16)

Цель: зафиксировать «контракт математики» (формулы/единицы/знаки) и поставить быстрые автоматические страховки от дрейфа.

## 1) Что именно проверяем

### 1.1 FSPL и единицы
- Формула: **FSPL = 32.44 + 20·log10(f_MHz) + 20·log10(d_km)**.
- Проверяем:
  - совпадение с golden значениями (f=2400 MHz, d=10 km);
  - корректность инверсии `inv_fspl_km()`.

### 1.2 Контракт линк-бюджета
В core `calc_link()` фиксируем равенство:
- **Pr = (Pt + TxAmp) + Gt + Gr − ΣLosses − Lpath**
- **FSPLmax = (Pt + TxAmp) + Gt + Gr − ΣLosses − Fade − Pr_req_eff**
- **Margin = Pr − Pr_req_eff − Fade**
- Следствие (важно для контроля знаков):
  - **Margin == FSPLmax − Lpath**

### 1.3 Влияние моделей
- Выбор модели распространения **должен** менять `Lpath` и, следовательно, `Pr/Margin`.
- Проверяем на паре: FREE_SPACE vs HATA_URBAN (sanity delta).

## 2) Где это живёт в коде
- Golden cases: `tests/golden/golden_math_cases.json`
- Runner (Stage C step): `tools/golden_math_check.py`
- Формулы и источники: `docs/FORMULAS_VERIFIED.md`

## 3) Как это проходит через Gate
- Stage C запускает `tools/golden_math_check.py` после `tools/mat_influence_check.py`.
- Падение golden = жёсткий fail-fast (иначе «тихий дрейф» уйдёт в релиз).

## 4) Политика допусков
- FSPL: tol по умолчанию 0.001 dB в golden.
- Равенства (Margin == FSPLmax − Lpath): tol 1e-6 (float-арифметика, но выражения эквивалентны).
- Модельные sanity delta: >= 1 dB (чтобы не ловить шум округления).

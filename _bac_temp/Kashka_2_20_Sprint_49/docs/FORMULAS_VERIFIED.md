# FORMULAS_VERIFIED (Sprint2.20.16)

Цель: зафиксировать используемые в Kashka базовые формулы, сверить коэффициенты/единицы по внешним доверенным источникам и привязать к точкам реализации в коде.

---

## 1) FSPL (Free-space basic transmission loss)

Опорная форма (через длину волны):
- **Lbf = 20·log10(4π·d/λ)**, dB.  [1]

Практическая форма (MHz / km):
- **Lbf = 32.44 + 20·log10(f_MHz) + 20·log10(d_km)**, dB.  [1]

Примечание по константе:
- Встречаются 32.4 / 32.44 / 32.45 dB из-за округления `c` и констант при пересчёте единиц. Канон Kashka: **32.44 dB** (округление; совместимо с распространённой инженерной формой). ITU/ITU‑R часто даёт 32.4 dB при округлении констант; gate допускает <= 0.10 dB различия.

Точка реализации:
- `kashka/core/rf.py::fspl_db()`
- `kashka/core/propagation_models.py::fspl_db()` (PropagationModel.FREE_SPACE)

---

## 2) 1‑я зона Френеля (радиус R1)

Общая формула Fresnel‑эллипсоида:
- **Rn = sqrt( n·λ·d1·d2 / (d1 + d2) )**  (метры), где d1,d2 — расстояния до передатчика/приёмника (метры).  [2]
- Для 1‑й зоны: **R1** при n=1.  [2]

Инженерный guard (типовая очистка):
- Переход в дифракционную зону в [2] описывается через критерий **0.6·R1** (60% первой зоны Френеля).  [2]

Точки реализации:
- `kashka/core/rf.py::fresnel_r1_mid_m()`
- `kashka/core/calc_link.py::_fresnel_clearance_min()` (worst‑point по трассе)

---

## 3) Эффективный радиус Земли и k‑factor

Определение:
- **Re = k·a**, где a — реальный радиус Земли, k — коэффициент эффективного радиуса.  [3]

Каноническое «среднее» значение:
- Для высот ниже ~1000 м экспоненциальная модель среднего профиля рефрактивности аппроксимируется линейной; соответствующий **k = 4/3**.  [3]

Точки реализации:
- Профиль/IO: `kashka/io/profile_io.py` (inputs.earth_k_factor + нормализация legacy ключей)
- Геометрия: `kashka/core/calc_link.py` (LOS/очистка)

---

## 4) Earth bulge (выпуклость Земли относительно хорды)

Приближённая «выпуклость» (bulge) в точке x вдоль трассы длиной d:
- **b(x) = x·(d − x) / (2·Re)**  (метры, если x,d в метрах).  [4]
- На середине трассы: **b_mid = d² / (8·Re)**.  [4]

Практическая форма (километры → метры):
- В инженерных методичках встречается эквивалентная форма через константу, выводимую из a≈6370 км и пересчёта единиц; Kashka использует первичную форму через Re и SI.  [4]

Точка реализации:
- `kashka/core/calc_link.py::_fresnel_clearance_min()` (bulge + worst‑point)

---

## 5) Okumura–Hata (Hata) — базовые уравнения

Urban:
- **L_urban = 69.55 + 26.16·log10(f_MHz) − 13.82·log10(hb_m) − a(hm) + (44.9 − 6.55·log10(hb_m))·log10(d_km)**.  [5]

Suburban:
- **L_suburban = L_urban − 2·(log10(f/28))² − 5.4**.  [5]

Rural / Open:
- **L_open = L_urban − 4.78·(log10 f)² + 18.33·log10 f − 40.94**.  [5]

Точки реализации:
- `kashka/core/propagation_models.py::hata_urban_db()`
- `kashka/core/propagation_models.py::hata_suburban_db()`
- `kashka/core/propagation_models.py::hata_rural_db()`
- `kashka/core/propagation_models.py::_hata_a_hm_db()` (коррекция a(hm))

---

## 6) COST‑231 Hata (PCS extension)

Urban:
- **L_cost231 = 46.3 + 33.9·log10(f_MHz) − 13.82·log10(hb_m) − a(hm) + (44.9 − 6.55·log10(hb_m))·log10(d_km) + C_m**.  [6]

Где:
- a(hm) — коррекция как в Hata.  [6]
- C_m — 0 dB (обычно) или 3 dB (metropolitan), задаётся профилем/окружением.  [6]

Точка реализации:
- `kashka/core/propagation_models.py::cost231_urban_db()`

---

## 7) Gate‑guard (регрессии)

Чтобы формулы и единицы не «уплывали»:
- `tools/preflight_repo.py` содержит regression-check по FSPL/Fresnel/bulge/k-factor (база для дальнейшего расширения на Hata/COST231).

---

# Библиография (внешние доверенные источники)

[1] ITU-R, Recommendation ITU‑R P.525‑4, Calculation of free-space attenuation, International Telecommunication Union, Geneva, 2019. Режим доступа: https://www.itu.int/dms_pubrec/itu-r/rec/p/R-REC-P.525-4-201908-S%21%21PDF-E.pdf

[2] ITU-R, Recommendation ITU‑R P.526‑15, Propagation by diffraction, International Telecommunication Union, Geneva, 2019. Режим доступа: https://www.itu.int/dms_pubrec/itu-r/rec/p/R-REC-P.526-15-201910-S%21%21PDF-E.pdf

[3] ITU-R, Recommendation ITU‑R P.834‑9, Effects of tropospheric refraction on radiowave propagation, International Telecommunication Union, Geneva, 2017. Режим доступа: https://www.itu.int/dms_pubrec/itu-r/rec/p/R-REC-P.834-9-201712-I%21%21PDF-E.pdf

[4] Dougherty H.T., Dutton E.J., Quantifying the Effects of Terrain for VHF and Higher Frequency Application, NTIA Report 86‑200, U.S. Department of Commerce / ITS, 1986. Режим доступа: https://its.ntia.gov/publications/download/86-200_ocr.pdf

[5] Hata M., Empirical Formula for Propagation Loss in Land Mobile Radio Services, IEEE Transactions on Vehicular Technology, 1980, Vol. VT‑29, No. 3, pp. 317–325. DOI: 10.1109/T-VT.1980.23859. Режим доступа: https://ee.eng.usm.my/eeacad/nazriee/EEE440/Propagation%20loss-hata%20paper.pdf

[6] COST Action 231, Digital mobile radio towards future generation systems — Final report, Chapter 4 (Propagation prediction models), 1999. Режим доступа: https://www.winlab.rutgers.edu/~andrej/research/docs/cost231/ch4.pdf

# Glossary / Глоссарий

Единый словарь аббревиатур/терминов. Источник истины: `kashka/core/glossary.py` (в UI и в Help Center используется этот же словарь).

Обновлено: 2026-01-31 19:37:00 CET (UTC+01:00)

## RU

| Key | Термин | Описание |
|---|---|---|
| `eirp` | EIRP | Эквивалентная изотропно-излучаемая мощность: Ptx + Gt − потери Tx (дБм). |
| `freq` | f | Несущая частота (МГц). Влияет на FSPL и на размер зоны Френеля. |
| `cable` | Cable | Коаксиальный кабель (тип + длина). Используется для оценки потерь фидера по пресетам. |
| `fresnel` | Fresnel | 1-я зона Френеля — область вокруг луча, которая должна быть частично свободна. Обычно контролируют очистку k·r1 (например 0.6·r1). |
| `fresnel_k` | Fresnel k | Коэффициент очистки 1‑й зоны Френеля: требуемая доля радиуса r1 (например 0.6). Используется для требования чистоты зоны. |
| `fspl` | FSPL | Свободнопространственные потери (дБ): 20·log10(4πR/λ). Базовый компонент затухания в прямой видимости. |
| `gr` | Gr | Усиление антенны приёмника (дБи). Повышает Pr при прочих равных. |
| `gt` | Gt | Усиление антенны передатчика (дБи). Используется в расчёте EIRP. |
| `h_rx` | hRx | Высота приёмника над уровнем земли (м). Влияет на радиогоризонт и очистку зоны Френеля. |
| `h_tx` | hTx | Высота передатчика над уровнем земли (м). Влияет на радиогоризонт и очистку зоны Френеля. |
| `kfactor` | k-factor | Эффективный коэффициент преломления (радиус Земли) для радиогоризонта. Часто берут k=4/3. |
| `losses` | Losses | Суммарные потери фидеров/соединителей/доп. элементов (дБ). В расчёте учитываются со знаком «минус». |
| `losses_mode` | Loss mode | Режим задания потерь: упрощённо одной цифрой ΣL (dB) или подробно (кабель/разъёмы/доп. потери). |
| `los` | LOS | Оценка дальности прямой видимости (радиогоризонт) при k=4/3. Read-only поле. |
| `m` | FadeMargin (M) | Запас на замирания/помехи (дБ). По сути «платим» частью бюджета, чтобы переживать жизнь на земле. |
| `modulation` | Modulation | Тип модуляции/кодирования для справки и будущей увязки с SNRreq/скоростью. Сейчас не меняет расчёт. |
| `margin` | Margin | Запас по бюджету (дБ): насколько текущий FSPL меньше/больше допустимого FSPL_max. |
| `nf` | NF | Коэффициент шума приёмника (дБ). Чем меньше — тем лучше чувствительность. |
| `pr` | Pr | Оценка уровня сигнала на входе приёмника (дБм): EIRP + Gr − FSPL − потери Rx. |
| `prreq` | Pr_req | Пороговый требуемый уровень на входе Rx (чувствительность), дБм. |
| `ptx` | Ptx | Мощность передатчика на выходе (дБм). Входит в бюджет линии и влияет на FSPL_max. |
| `snrreq` | SNRreq | Требуемое отношение сигнал/шум (дБ) для выбранной модуляции/кодирования при целевом BER/PER. |
| `tx_amp` | TxAmp | Доп. усиление/ослабление тракта Tx (дБ). Например, усилитель или потери до антенны. |
| `vswr` | VSWR | КСВН: мера согласования антенны/тракта. Большой VSWR повышает отражения и потери. |
| `x_km` | D | Дальность (км) между точками. Влияет на FSPL, радиогоризонт и размер зоны Френеля. |

## EN

| Key | Term | Description |
|---|---|---|
| `eirp` | EIRP | Equivalent isotropically radiated power: Ptx + Gt − Tx losses (dBm). |
| `freq` | f | Carrier frequency (MHz). Affects FSPL and the Fresnel zone size. |
| `cable` | Cable | Coax cable (type + length). Used to estimate feeder losses using presets. |
| `fresnel` | Fresnel | 1st Fresnel zone — area around the ray that should be partially clear. Often use clearance k·r1 (e.g., 0.6·r1). |
| `fresnel_k` | Fresnel k | 1st Fresnel clearance factor: required fraction of r1 (e.g., 0.6). Used as a clearance requirement. |
| `fspl` | FSPL | Free-space path loss (dB): 20·log10(4πR/λ). The baseline LOS attenuation term. |
| `gr` | Gr | Receiver antenna gain (dBi). Improves Pr all else equal. |
| `gt` | Gt | Transmitter antenna gain (dBi). Used in the EIRP calculation. |
| `h_rx` | hRx | Receiver height above ground (m). Affects radio horizon and Fresnel clearance. |
| `h_tx` | hTx | Transmitter height above ground (m). Affects radio horizon and Fresnel clearance. |
| `kfactor` | k-factor | Effective Earth radius factor for radio horizon (refraction). A common value is k=4/3. |
| `losses` | Losses | Total feeder/connector/extra losses (dB). Applied as a negative term in the budget. |
| `losses_mode` | Loss mode | How losses are entered: a single ΣL (dB) value or detailed (cable/connectors/extra). |
| `los` | LOS | Line-of-sight distance estimate (radio horizon) using k=4/3. Read-only field. |
| `m` | FadeMargin (M) | Fade/interference margin (dB). You spend part of the budget to survive real-world fading. |
| `modulation` | Modulation | Modulation/coding hint for future linking to SNRreq/data rate. Does not change the calc yet. |
| `margin` | Margin | Budget margin (dB): how far current FSPL is from allowable FSPL_max. |
| `nf` | NF | Receiver noise figure (dB). Lower NF means better sensitivity. |
| `pr` | Pr | Estimated received power at Rx input (dBm): EIRP + Gr − FSPL − Rx losses. |
| `prreq` | Pr_req | Required Rx input level (sensitivity threshold), dBm. |
| `ptx` | Ptx | Transmitter output power (dBm). Used in the link budget and affects FSPL_max. |
| `snrreq` | SNRreq | Required SNR (dB) for a given modulation/coding at a target BER/PER. |
| `tx_amp` | TxAmp | Extra Tx chain gain/loss (dB). E.g., an amplifier or feeder loss before the antenna. |
| `vswr` | VSWR | Voltage Standing Wave Ratio. Poor matching increases reflections and losses. |
| `x_km` | D | Distance (km) between points. Affects FSPL, radio horizon and the Fresnel zone size. |

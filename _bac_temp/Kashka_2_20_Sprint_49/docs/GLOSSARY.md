# Глоссарий (Glossary)

## RU

### Легенда единиц (мини-справочник)
- **dB** — относительный коэффициент (отношение мощностей/напряжений).
- **dBm** — абсолютная мощность относительно 1 мВт.
- **dBi** — усиление антенны относительно изотропного излучателя.

- **Cable** — Коаксиальный кабель (тип + длина). Используется для оценки потерь фидера по пресетам.
- **EIRP** — Эквивалентная изотропно-излучаемая мощность: Ptx + Gt − потери Tx (дБм).
- **f** — Несущая частота (МГц). Влияет на FSPL и на размер зоны Френеля.
- **Fresnel** — 1-я зона Френеля — область вокруг луча, которая должна быть частично свободна. Обычно контролируют очистку k·r1 (например 0.6·r1).
- **Fresnel k** — Коэффициент очистки 1‑й зоны Френеля: требуемая доля радиуса r1 (например 0.6). Используется для требования чистоты зоны.
- **FSPL** — Свободнопространственные потери (дБ): 20·log10(4πR/λ). Базовый компонент затухания в прямой видимости.
- **Gr** — Усиление антенны приёмника (дБи). Повышает Pr при прочих равных.
- **Gt** — Усиление антенны передатчика (дБи). Используется в расчёте EIRP.
- **hRx** — Высота приёмника над уровнем земли (м). Влияет на радиогоризонт и очистку зоны Френеля.
- **hTx** — Высота передатчика над уровнем земли (м). Влияет на радиогоризонт и очистку зоны Френеля.
- **Hmax** — Верхняя граница высоты на графике (м). Влияет только на масштаб/пределы отображения.
- **Hstep** — Шаг по высоте на графике (м). Влияет на детализацию и скорость отрисовки.
- **k-factor** — Эффективный коэффициент преломления (радиус Земли) для радиогоризонта. Часто берут k=4/3.
- **LOS** — Оценка дальности прямой видимости (радиогоризонт) с учётом k-factor. Read-only поле.
- **Losses** — Суммарные потери фидеров/соединителей/доп. элементов (дБ). В расчёте учитываются со знаком «минус».
- **Loss mode** — Режим задания потерь: упрощённо одной цифрой ΣL (dB) или подробно (кабель/разъёмы/доп. потери).
- **FadeMargin** — Запас на замирания/помехи (дБ). По сути «платим» частью бюджета, чтобы переживать жизнь на земле.
- **Margin** — Запас по бюджету (дБ): насколько текущий FSPL меньше/больше допустимого FSPL_max.
- **Среда** — Выбор модели потерь распространения (FSPL / Log-distance / Hata / Two-ray). Влияет на расчёт по кнопке «Расчёт».
- **Modulation** — Тип модуляции/кодирования для справки и будущей увязки с SNRreq/скоростью. Сейчас не меняет расчёт.
- **NF** — Коэффициент шума приёмника (дБ). Чем меньше — тем лучше чувствительность.
- **Pr** — Оценка уровня сигнала на входе приёмника (дБм): EIRP + Gr − FSPL − потери Rx.
- **Pr_req** — Пороговый требуемый уровень на входе Rx (чувствительность), дБм. Если задан RxLNA, то в расчёте используется эффективный порог: Pr_req_eff = Pr_req − RxLNA (это не увеличивает Pr на антенне).
- **Ptx** — Мощность передатчика на выходе (дБм). Входит в бюджет линии и влияет на FSPL_max.
- **Ptx_PA** — Фактическая мощность на выходе усилителя/PA (дБм). При включённом переключателе подставляется вместо Ptx (жёсткий override).
- **RxLNA** — Усиление/ослабление LNA на входе Rx (дБ). Моделируется как улучшение эффективной чувствительности: Pr_req_eff = Pr_req − RxLNA. Не добавляет мощность «на антенне», а сдвигает порог приёма.
- **SNRreq** — Требуемое отношение сигнал/шум (дБ) для выбранной модуляции/кодирования при целевом BER/PER.
- **TxAmp** — Доп. усиление/ослабление тракта Tx (дБ). Используется, если режим Ptx_PA выключен.
- **Ptx_PA → расчёт** — Переключатель источника мощности: OFF — считаем по Ptx+TxAmp; ON — считаем по Ptx_PA (заменяет Ptx).
- **VSWR** — КСВН: мера согласования антенны/тракта. Большой VSWR повышает отражения и потери.
- **D** — Дальность (км) между точками. Влияет на FSPL, радиогоризонт и размер зоны Френеля.
- **Xmax** — Максимальная дальность на графике (км). Влияет только на масштаб/пределы отображения.

## EN

### Units legend (mini)
- **dB** — relative ratio (power/voltage).
- **dBm** — absolute power referenced to 1 mW.
- **dBi** — antenna gain relative to isotropic radiator.

- **Cable** — Coax cable (type + length). Used to estimate feeder losses using presets.
- **EIRP** — Equivalent isotropically radiated power: Ptx + Gt − Tx losses (dBm).
- **f** — Carrier frequency (MHz). Affects FSPL and the Fresnel zone size.
- **Fresnel** — 1st Fresnel zone — area around the ray that should be partially clear. Often use clearance k·r1 (e.g., 0.6·r1).
- **Fresnel k** — 1st Fresnel clearance factor: required fraction of r1 (e.g., 0.6). Used as a clearance requirement.
- **FSPL** — Free-space path loss (dB): 20·log10(4πR/λ). The baseline LOS attenuation term.
- **Gr** — Receiver antenna gain (dBi). Improves Pr all else equal.
- **Gt** — Transmitter antenna gain (dBi). Used in the EIRP calculation.
- **hRx** — Receiver height above ground (m). Affects radio horizon and Fresnel clearance.
- **hTx** — Transmitter height above ground (m). Affects radio horizon and Fresnel clearance.
- **Hmax** — Max height on the plot (m). Affects display scaling only.
- **Hstep** — Height step on the plot (m). Affects detail level and rendering time.
- **k-factor** — Effective Earth radius factor for radio horizon (refraction). A common value is k=4/3.
- **LOS** — Line-of-sight distance estimate (radio horizon) using k-factor. Read-only field.
- **Losses** — Total feeder/connector/extra losses (dB). Applied as a negative term in the budget.
- **Loss mode** — How losses are entered: a single ΣL (dB) value or detailed (cable/connectors/extra).
- **FadeMargin** — Fade/interference margin (dB). You spend part of the budget to survive real-world fading.
- **Margin** — Budget margin (dB): how far current FSPL is from allowable FSPL_max.
- **Medium** — Propagation loss model selection (FSPL / Log-distance / Hata / Two-ray). Affects calculation when you press “Run/Calc”.
- **Modulation** — Modulation/coding hint for future linking to SNRreq/data rate. Does not change the calc yet.
- **NF** — Receiver noise figure (dB). Lower NF means better sensitivity.
- **Pr** — Estimated received power at Rx input (dBm): EIRP + Gr − FSPL − Rx losses.
- **Pr_req** — Required Rx input level (sensitivity threshold), dBm. If RxLNA is set, the calc uses an effective threshold: Pr_req_eff = Pr_req − RxLNA (it does not increase Pr at the antenna).
- **Ptx** — Transmitter output power (dBm). Used in the link budget and affects FSPL_max.
- **Ptx_PA** — Actual PA output power (dBm). When the switch is ON, it overrides Ptx (hard override).
- **RxLNA** — Rx front-end LNA gain/loss (dB). Modeled as improved effective sensitivity: Pr_req_eff = Pr_req − RxLNA. It does not add power at the antenna; it shifts the receive threshold.
- **SNRreq** — Required SNR (dB) for a given modulation/coding at a target BER/PER.
- **TxAmp** — Extra Tx chain gain/loss (dB). Used when Ptx_PA mode is OFF.
- **Use Ptx_PA** — Power source switch: OFF — use Ptx+TxAmp; ON — use Ptx_PA (overrides Ptx).
- **VSWR** — Voltage Standing Wave Ratio. Poor matching increases reflections and losses.
- **D** — Distance (km) between points. Affects FSPL, radio horizon and the Fresnel zone size.
- **Xmax** — Max distance on the plot (km). Affects display scaling only.

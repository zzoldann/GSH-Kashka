# -*- coding: utf-8 -*-
"""kashka.core.glossary

Single-source glossary for UI tooltips and Help dialog.

Notes
-----
* Keep this module free of Qt imports (safe for headless QA).
* Terms are intentionally short and stable; UI labels / help pages can refer
  to them.
"""

from __future__ import annotations

from typing import Dict, Tuple


# term -> (RU title, RU text, EN title, EN text)
_G: Dict[str, Tuple[str, str, str, str]] = {
    "freq": (
        "f",
        "Несущая частота (МГц). Влияет на FSPL и на размер зоны Френеля.",
        "f",
        "Carrier frequency (MHz). Affects FSPL and the Fresnel zone size.",
    ),
    "x_km": (
        "D",
        "Дальность (км) между точками. Влияет на FSPL, радиогоризонт и размер зоны Френеля.",
        "D",
        "Distance (km) between points. Affects FSPL, radio horizon and the Fresnel zone size.",
    ),
    "xmax": (
        "Xmax",
        "Максимальная дальность на графике (км). Влияет только на масштаб/пределы отображения.",
        "Xmax",
        "Max distance on the plot (km). Affects display scaling only.",
    ),
    "hmax": (
        "Hmax",
        "Верхняя граница высоты на графике (м). Влияет только на масштаб/пределы отображения.",
        "Hmax",
        "Max height on the plot (m). Affects display scaling only.",
    ),
    "hstep": (
        "Hstep",
        "Шаг по высоте на графике (м). Влияет на детализацию и скорость отрисовки.",
        "Hstep",
        "Height step on the plot (m). Affects detail level and rendering time.",
    ),
    "h_tx": (
        "hTx",
        "Высота передатчика над уровнем земли (м). Влияет на радиогоризонт и очистку зоны Френеля.",
        "hTx",
        "Transmitter height above ground (m). Affects radio horizon and Fresnel clearance.",
    ),
    "h_rx": (
        "hRx",
        "Высота приёмника над уровнем земли (м). Влияет на радиогоризонт и очистку зоны Френеля.",
        "hRx",
        "Receiver height above ground (m). Affects radio horizon and Fresnel clearance.",
    ),
    "los": (
        "LOS",
        "Оценка дальности прямой видимости (радиогоризонт) с учётом k-factor. Read-only поле.",
        "LOS",
        "Line-of-sight distance estimate (radio horizon) using k-factor. Read-only field.",
    ),
    "medium": (
        "Среда",
        "Выбор модели потерь распространения (FSPL / Log-distance / Hata / Two-ray). Влияет на расчёт по кнопке «Расчёт».",
        "Medium",
        "Propagation loss model selection (FSPL / Log-distance / Hata / Two-ray). Affects calculation when you press “Run/Calc”.",
    ),
"tx_amp": (
    "TxAmp",
    "Доп. усиление/ослабление тракта Tx (дБ). Используется, если режим Ptx_PA выключен.",
    "TxAmp",
    "Extra Tx chain gain/loss (dB). Used when Ptx_PA mode is OFF.",
),
"ptx_pa": (
    "Ptx_PA",
    "Фактическая мощность на выходе усилителя/PA (дБм). При включённом переключателе подставляется вместо Ptx (жёсткий override).",
    "Ptx_PA",
    "Actual PA output power (dBm). When the switch is ON, it overrides Ptx (hard override).",
),
"use_ptx_pa": (
    "Ptx_PA → расчёт",
    "Переключатель источника мощности: OFF — считаем по Ptx+TxAmp; ON — считаем по Ptx_PA (заменяет Ptx).",
    "Use Ptx_PA",
    "Power source switch: OFF — use Ptx+TxAmp; ON — use Ptx_PA (overrides Ptx).",
),
    "ptx": (
        "Ptx",
        "Мощность передатчика на выходе (дБм). Входит в бюджет линии и влияет на FSPL_max.",
        "Ptx",
        "Transmitter output power (dBm). Used in the link budget and affects FSPL_max.",
    ),
    "gt": (
        "Gt",
        "Усиление антенны передатчика (дБи). Используется в расчёте EIRP.",
        "Gt",
        "Transmitter antenna gain (dBi). Used in the EIRP calculation.",
    ),
    "gr": (
        "Gr",
        "Усиление антенны приёмника (дБи). Повышает Pr при прочих равных.",
        "Gr",
        "Receiver antenna gain (dBi). Improves Pr all else equal.",
    ),
    "prreq": (
        "Pr_req",
        "Пороговый требуемый уровень на входе Rx (чувствительность), дБм. Если задан RxLNA, то в расчёте используется эффективный порог: Pr_req_eff = Pr_req − RxLNA (это не увеличивает Pr на антенне).",
        "Pr_req",
        "Required Rx input level (sensitivity threshold), dBm. If RxLNA is set, the calc uses an effective threshold: Pr_req_eff = Pr_req − RxLNA (it does not increase Pr at the antenna).",
    ),
    "rx_lna": (
        "RxLNA",
        "Усиление/ослабление LNA на входе Rx (дБ). Моделируется как улучшение эффективной чувствительности: Pr_req_eff = Pr_req − RxLNA. Не добавляет мощность «на антенне», а сдвигает порог приёма.",
        "RxLNA",
        "Rx front-end LNA gain/loss (dB). Modeled as improved effective sensitivity: Pr_req_eff = Pr_req − RxLNA. It does not add power at the antenna; it shifts the receive threshold.",
    ),
    "nf": (
        "NF",
        "Коэффициент шума приёмника (дБ). Чем меньше — тем лучше чувствительность.",
        "NF",
        "Receiver noise figure (dB). Lower NF means better sensitivity.",
    ),
    "bw": (
        "Bandwidth (noise BW)",
        "Полоса (noise bandwidth) для расчёта шумовой полки и Prreq. Обычно BW задаётся модемом/фильтром. Единицы: MHz.",
        "Noise bandwidth used to estimate noise floor and Prreq. Usually set by modem/filter. Units: MHz.",
    ),

    "snrreq": (
        "SNRreq",
        "Требуемое отношение сигнал/шум (дБ) для выбранной модуляции/кодирования при целевом BER/PER.",
        "SNRreq",
        "Required SNR (dB) for a given modulation/coding at a target BER/PER.",
    ),
    "m": (
        "FadeMargin",
        "Запас на замирания/помехи (дБ). По сути «платим» частью бюджета, чтобы переживать жизнь на земле.",
        "FadeMargin",
        "Fade/interference margin (dB). You spend part of the budget to survive real-world fading.",
    ),
    "kfactor": (
        "k-factor",
        "Эффективный коэффициент преломления (радиус Земли) для радиогоризонта. Часто берут k=4/3.",
        "k-factor",
        "Effective Earth radius factor for radio horizon (refraction). A common value is k=4/3.",
    ),
    "fresnel": (
        "Fresnel",
        "1-я зона Френеля — область вокруг луча, которая должна быть частично свободна. Обычно контролируют очистку k·r1 (например 0.6·r1).",
        "Fresnel",
        "1st Fresnel zone — area around the ray that should be partially clear. Often use clearance k·r1 (e.g., 0.6·r1).",
    ),
    "fresnel_k": (
        "Fresnel k",
        "Коэффициент очистки 1‑й зоны Френеля: требуемая доля радиуса r1 (например 0.6). Используется для требования чистоты зоны.",
        "Fresnel k",
        "1st Fresnel clearance factor: required fraction of r1 (e.g., 0.6). Used as a clearance requirement.",
    ),
    "vswr": (
        "VSWR",
        "КСВН: мера согласования антенны/тракта. Большой VSWR повышает отражения и потери.",
        "VSWR",
        "Voltage Standing Wave Ratio. Poor matching increases reflections and losses.",
    ),
    "fspl": (
        "FSPL",
        "Свободнопространственные потери (дБ): 20·log10(4πR/λ). Базовый компонент затухания в прямой видимости.",
        "FSPL",
        "Free-space path loss (dB): 20·log10(4πR/λ). The baseline LOS attenuation term.",
    ),
    "eirp": (
        "EIRP",
        "Эквивалентная изотропно-излучаемая мощность: Ptx + Gt − потери Tx (дБм).",
        "EIRP",
        "Equivalent isotropically radiated power: Ptx + Gt − Tx losses (dBm).",
    ),
    "pr": (
        "Pr",
        "Оценка уровня сигнала на входе приёмника (дБм): EIRP + Gr − FSPL − потери Rx.",
        "Pr",
        "Estimated received power at Rx input (dBm): EIRP + Gr − FSPL − Rx losses.",
    ),
    "losses": (
        "Losses",
        "Суммарные потери фидеров/соединителей/доп. элементов (дБ). В расчёте учитываются со знаком «минус».",
        "Losses",
        "Total feeder/connector/extra losses (dB). Applied as a negative term in the budget.",
    ),
    "losses_mode": (
        "Loss mode",
        "Режим задания потерь: упрощённо одной цифрой ΣL (dB) или подробно (кабель/разъёмы/доп. потери).",
        "Loss mode",
        "How losses are entered: a single ΣL (dB) value or detailed (cable/connectors/extra).",
    ),
    "cable": (
        "Cable",
        "Коаксиальный кабель (тип + длина). Используется для оценки потерь фидера по пресетам.",
        "Cable",
        "Coax cable (type + length). Used to estimate feeder losses using presets.",
    ),
    "modulation": (
        "Modulation",
        "Тип модуляции/кодирования для справки и будущей увязки с SNRreq/скоростью. Сейчас не меняет расчёт.",
        "Modulation",
        "Modulation/coding hint for future linking to SNRreq/data rate. Does not change the calc yet.",
    ),
    "margin": (
        "Margin",
        "Запас по бюджету (дБ): насколько текущий FSPL меньше/больше допустимого FSPL_max.",
        "Margin",
        "Budget margin (dB): how far current FSPL is from allowable FSPL_max.",
    ),
}


def term_tip(term: str, lang: str) -> str:
    """Return a short tooltip for a term."""
    t = _G.get(term.lower().strip())
    if not t:
        return ""
    if lang == "en":
        return f"{t[2]} — {t[3]}"
    return f"{t[0]} — {t[1]}"


def glossary_text(lang: str) -> str:
    """Render glossary as plain text for the Help dialog."""
    lines = []
    for key in sorted(_G.keys()):
        ru_title, ru_text, en_title, en_text = _G[key]
        if lang == "en":
            lines.append(f"{en_title}:\n{en_text}\n")
        else:
            lines.append(f"{ru_title}:\n{ru_text}\n")
    return "\n".join(lines).strip() + "\n"


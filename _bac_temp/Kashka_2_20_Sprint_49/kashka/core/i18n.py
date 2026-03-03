# -*- coding: utf-8 -*-
"""
Minimal i18n dictionary-based helper.

Note: we intentionally keep it dumb and deterministic.
"""
from __future__ import annotations

from typing import Dict

from ..constants import APP_TITLE, BUILD

__all__ = ["I18N"]

class I18N:
    RU = "ru"
    EN = "en"

    def __init__(self, lang: str):
        self.lang = lang if lang in (self.RU, self.EN) else self.RU

    def t(self, key: str) -> str:
        d = self._RU if self.lang == self.RU else self._EN
        return d.get(key) or self._RU.get(key) or key

    _RU: Dict[str, str] = {
        "m_file": "Файл",
        "m_ref": "Справочник",
        "m_view": "Вид",
        "m_plot": "График",
        "m_table": "Таблица",
        "m_help": "Помощь",
        "m_lang": "Язык",
        "m_dock": "Таблица профилей…",
        "act_open": "Импорт профиля…",
        "act_save": "Экспорт профиля…",
        "act_dbm_to_w": "Конвертер dBm → W…",
        "act_bundle": "Пакетный экспорт (ZIP)…",
        "act_plot_png": "Экспорт графика в PNG…",
        "act_plot_copy": "Копировать график (изображение)",
        "act_exit": "Выход",
        "act_reset_layout": "Сброс раскладки UI",
        "act_reset_view": "Сброс вида графика",
        "act_toggle_dock": "Показать/скрыть таблицу",
        "act_dock_right": "Таблица справа",
        "act_dock_bottom": "Таблица снизу",
        "act_dock_left": "Таблица слева",
        "act_dock_top": "Таблица сверху",
        "act_transpose": "Поменять Строки ↔ Столбцы таблицы",
        "act_lang_ru": "Русский",
        "act_lang_en": "English",
        "act_help": "Справка",
        "act_about": "О программе",

        "dbm_title": "Конвертер dBm → W",
        "dbm_lbl_dbm": "Значение, dBm:",
        "dbm_lbl_w": "Мощность, W:",
        "dbm_lbl_mw": "Мощность, mW:",
        "dbm_btn_copy_w": "Копировать W",
        "dbm_btn_copy_mw": "Копировать mW",
        "dbm_btn_close": "Закрыть",
        "dbm_help_text": (
            "Формула:\n"
            "Power (Watts) = 10^(dBm/10) / 1000\n\n"
            "Пояснение:\n"
            "• dBm/10 — переход от логарифмической шкалы к линейной.\n"
            "• 10^(...) — обратное логарифмическое преобразование.\n"
            "• /1000 — перевод мВт в Вт.\n\n"
            "Пример: 20 dBm → W\n"
            "1) 20/10 = 2\n"
            "2) 10^2 = 100\n"
            "3) 100 мВт\n"
            "4) 100/1000 = 0.1 Вт\n"
        ),

        "btn_run": "Расчёт",
        "btn_csv": "Экспорт таблицы, CSV",
        "btn_docx": "Экспорт таблицы, DOCX",
        "btn_reset": "Сброс установок",
        "gb_path": "Трасса",
        "gb_rf": "Радиолиния",
        "gb_losses": "Фидеры и потери",
        "gb_thresh": "Порог и запас",
        "gb_fresnel": "Френель",
        "gb_plot": "График",
        "gb_presets": "Пресеты миссии",
        "lbl_scenario": "Места расположения:",
        "lbl_product": "Изделие:",
        "product_apply_defaults": "Применить изделие",
        "product_msg_no_default": "Для выбранного изделия нет дефолтного пресета.",
        "product_msg_applied": "Применено изделие: {name}",
        "product_passport_none": "Паспорт: —",
        "product_passport": "Паспорт (по пресетам): f {fmin:g}…{fmax:g} МГц; Ptx {ptmin:g}…{ptmax:g} dBm; Pr_req {prmin:g}…{prmax:g} dBm\nДефолт: {preset}",
        "scenario_all": "Все",
        "scenario_g2g": "Земля - Земля",
        "scenario_a2g": "БВС - Земля",
        "scenario_a2a": "БВС - БВС",
        "lbl_preset": "Пресет:",
        "preset_apply": "Применить",
        "preset_apply_run": "Применить + расчёт",
        "preset_autorun": "Авторасчёт после применения",
        "preset_delay_ms": "Задержка, мс:",
        "preset_msg_queued": "Авторасчёт поставлен в очередь...",
        "preset_none": "— нет —",
        "preset_msg_none": "Пресет не выбран.",
        "preset_msg_applied": "Применено: {name}",
        "preset_preview": "Будет применено: {items}",
        "preset_preview_none": "Будет применено: —",
        "lbl_freq": "Частота, МГц:",
        "lbl_tx_h": "Высота антенны Tx, м:",
        "lbl_rx_h": "Высота антенны Rx, м:",
        "lbl_tx_h_g2g": "Высота антенны Tx, земля, м:",
        "lbl_rx_h_g2g": "Высота антенны Rx, земля, м:",
        "lbl_tx_h_a2g": "Высота антенны Tx, БВС, м:",
        "lbl_rx_h_a2g": "Высота антенны Rx, земля, м:",
        "lbl_tx_h_a2a": "Высота антенны Tx, БВС, м:",
        "lbl_rx_h_a2a": "Высота антенны Rx, БВС, м:",
        "lbl_dist": "Расстояние между точками",
        "lbl_dist_inp": "Расстояние между точками, км:",
        "lbl_dist_axis": "Расстояние между точками",
        "lbl_los": "Прямая видимость, км:",
        "lbl_medium": "Среда (модель):",
        "lbl_pt": "Мощность передатчика Tx, дБм:",
        "lbl_tx_amp_gain": "Усиление усилителя Tx, дБ:",
        "lbl_ptx_pa": "Мощность усилителя Tx, дБм:",
        "lbl_gt": "Усиление антенны Tx, дБи:",
        "lbl_pr_req": "Чувствит. приёмника Rx, дБм:",
        "lbl_rx_lna_gain": "Усиление LNA Rx, дБ:",
        "lbl_gr": "Усиление антенны Rx, дБи:",
        "lbl_losses_mode": "Режим потерь",
        "loss_mode_simple": "Одним значением",
        "loss_mode_detailed": "Детальный расчёт",
        "lbl_loss_total": "Σ потерь, дБ:",
        "lbl_cable_type": "Кабель, тип:",
        "lbl_cable_len": "Длина кабеля, м:",
        "lbl_conn_n": "Коннекторы, шт.:",
        "lbl_loss_extra": "Доп. потери, дБ:",
        "lbl_fade": "Запас затухания, дБ:",
        "lbl_nf": "Коэффициент шума Rx, дБ:",
        "lbl_snrreq": "Требуемый SNR, дБ:",
        "lbl_vswr": "КСВН:",
        "lbl_kfactor": "Коэф. радиуса Земли (k):",
        "lbl_fresnel_k": "Очистка зоны Френеля, коэф.:",
        "lbl_hmax": "Высота графика, м:",
        "lbl_hstep": "Шаг по высоте, м:",
        "lbl_xmax": "Ширина графика, км:",

        # Propagation medium (models)
        "medium_free_space": "Свободное пространство (FSPL)",
        "medium_log_distance": "Log-distance (упр.)",
        "medium_hata": "Hata (город/пригород)",
        "medium_hata_urban": "Hata (город)",
        "medium_hata_suburban": "Hata (пригород)",
        "medium_hata_rural": "Hata (сельская/открытая)",
        "medium_two_ray": "Two-ray (земля)",

        "u_mhz": "МГц",
        "u_km": "км",
        "u_m": "м",
        "u_db": "дБ",
        "u_dbm": "дБм",
        "u_dbi": "дБи",
        "u_db_m": "дБ/м",
        "u_pcs": "шт.",

        "dock_results": "Результаты",
        "dock_compare": "Сравнение",
        "cmp_product": "Изделие:",
        "cmp_product_a": "Изделие A:",
        "cmp_product_b": "Изделие B:",
        "cmp_preset_a": "A:",
        "cmp_preset_b": "B:",
        "cmp_run": "Сравнить",
        "cmp_export_docx": "Экспорт DOCX",
        "cmp_export_csv": "Экспорт CSV",
        "cmp_reasons": "Причины (Passport)",
        "cmp_reasons_a": "A: причины",
        "cmp_reasons_b": "B: причины",
        "cmp_copy_a": "Копировать A",
        "cmp_copy_b": "Копировать B",
        "cmp_hint": "Выбрано → нажми «Сравнить»",
        "cmp_col_a": "A",
        "cmp_col_b": "B",
        "th_metric": "Параметр",
        "th_value": "Значение",
        "th_unit": "Ед.",
        "th_status": "Статус",

        "metric_freq": "Частота, МГц",
        "metric_modulation": "Модуляция, тип",
        "metric_x": "Дальность, км",
        "metric_h": "Высота, км",
        "metric_tx_rx": "Расстояние Tx–Rx, км",
        "metric_fspl": "FSPL",
        "metric_fspl_max": "FSPL_max, бюджет",
        "metric_pr": "Уровень на Rx, оценка",
        "metric_pr_req": "Чувствительность Rx",
        "metric_margin": "Запас по FSPL",
        "metric_margin_eff": "Запас (с учётом Френеля)",
        "metric_fresnel_overlap": "Перекрытие Френеля",
        "metric_fresnel_penalty": "Потери Френеля (оценка)",
        "metric_losses": "Σ потерь",
        "metric_losses_mode": "Режим потерь",
        "metric_cable": "Кабель",
        "metric_cable_len": "Длина кабеля",
        "metric_cable_preset": "Пресет кабеля при 1 ГГц",
        "metric_cable_loss": "Потери кабеля",
        "metric_connectors_n": "Разъёмы",
        "metric_connectors_loss": "Потери разъёмов",
        "metric_vswr": "VSWR",
        "metric_mismatch_loss": "Потери несогласования",
        "metric_extra_losses": "Доп. потери",

        "loss_mode_simple": "Упрощённый",
        "loss_mode_detailed": "Детальный",
        "metric_fade": "Запас M",
        "metric_fresnel_status": "Статус Френеля",
        "fresnel_status_ok": "OK",
        "fresnel_status_risk": "WARN",
        "fresnel_status_warn": "WARN",
        "fresnel_status_fail": "FAIL",
        "metric_clear_ratio_min": "Очистка r/r1, min",
        "metric_clear_ratio_req": "Треб. очистка, k",
        "metric_clear_worst_x": "Худшая точка, X",
        "metric_r1": "r1 Френеля, mid",
        "metric_clear_need": "Треб. очистка k·r1",
        "metric_clear_line": "Высота луча в середине",
        "metric_bulge_mid": "Выпуклость Земли, mid",
        "metric_clear_avail": "Доступная очистка, mid",
        "metric_clear_margin": "Маржа очистки, mid",

        "msg_calc": "Расчёт выполнен",
        "msg_apply": "Применено",
        # Sprint2.13.18: live plot auto-apply (table still requires explicit Calculate)
        "msg_pending": "График обновится автоматически — для таблицы нажмите Расчёт",
        "msg_export_need_calc": "Нет данных расчёта — нажмите «Расчёт» перед экспортом",
        "msg_saved": "Сохранено: ",
        "msg_loaded": "Загружено: ",
        "msg_fail": "Ошибка: ",
        "msg_need_gui": "GUI недоступен. Сначала setup_venv.ps1",

        "val_freq_gt0": "Частота должна быть > 0",
        "val_x_gt0": "Дальность (X) должна быть > 0",
        "val_h_tx_ge0": "Высота Tx должна быть ≥ 0",
        "val_h_rx_ge0": "Высота Rx должна быть ≥ 0",
        "val_nf_ge0": "NF должна быть ≥ 0",
        "val_vswr_ge1": "VSWR должна быть ≥ 1.0",
        "val_kfactor_range": "k-factor должен быть в диапазоне {lo}…{hi}",
        "val_prreq_mode": "Неизвестный режим Prreq (manual/auto)",
        "val_snrreq_range": "SNRreq должен быть в диапазоне {lo}…{hi}",
        "val_hstep_gt0": "Шаг по высоте должен быть > 0",
        "val_hmax_gt0": "Hmax графика должен быть > 0",
        "val_xmax_gt0": "Xmax графика должен быть > 0",
        "val_fresnel_mode_invalid": "Неверный режим Френеля",
        "val_x_gt_xmax_warn": "Предупреждение: X ({x:g} км) больше Xmax ({xmax:g} км) — маркер/кривые могут обрезаться",
        "val_h_gt_hmax_warn": "Предупреждение: высота ({h:g} м) больше Hmax ({hmax:g} м) — маркер/кривые могут обрезаться",
        "val_clearance_negative": "Предупреждение: маржа очистки в середине трассы отрицательная ({margin_m:.2f} м) — 1-я зона Френеля/выпуклость не очищены",
        "val_losses_ge0_warn": "Предупреждение: Σ потерь отрицательная ({losses:g} dB) — проверь ввод",
        "val_losses_notfinite_warn": "Предупреждение: Σ потерь некорректна (NaN/Inf) — проверь ввод",

        "tip_freq": "Несущая частота. Влияет на FSPL и зону Френеля.",
        "tip_tx_h": "Высота наземной станции, м.",
        "tip_rx_h": "Высота БВС/приёмника, м. Используется для точки-маркера и расчётов под курсором.",
        "tip_dist": "Расстояние по земле, км. Используется для точки-маркера и расчёта в таблице.",
        "tip_los": "Расчётная дальность прямой видимости (радиогоризонт) с учётом k-factor, км.",
        "tip_pt": "Мощность передатчика, дБм.",
        "tip_ptx_pa": "Режим PA: задай выходную мощность усилителя Tx (дБм). В этом режиме усиление тракта Tx не применяется.",
        "tip_tx_amp_gain": "Усиление/ослабление тракта Tx, дБ. По умолчанию 0.",
        "tip_gt": "Усиление передающей антенны, дБи.",
        "tip_gr": "Усиление приёмной антенны, дБи.",
        "tip_losses_mode": "Переключатель «одной цифрой» ↔ «подробно». Σ потерь синхронизирована во всех режимах.",
        "tip_loss_total": "Суммарные потери: кабель, коннекторы, доп. Используется в бюджете и экспортах.",
        "tip_cable": "Выбор типа кабеля и длины. Потери оцениваются по пресету и частоте.",
        "tip_pr_req": "Требуемый уровень на входе приёмника, чувствительность, дБм.",
        "tip_fade": "Запас на замирания/помехи, дБ. Уменьшает допустимый FSPL_max.",
        "tip_fresnel": "Коэффициент очистки 1-й зоны Френеля. Типично 0.6.",
        "tip_plot_range": "Диапазоны построения: Hmax/шаг и Xmax для ограниченности кривых.",
        "tip_plot": "График: X=Дальность, Y=Высота. Hover: Дальность/Высота/Tx–Rx/FSPL.",
        "tip_table": "Таблица результатов. Ctrl+C копирует выделенное как TSV. Есть режим строки↔столбцы.",
        "tip_menu_file": "Файл: импорт/экспорт профиля, пакетный экспорт, график.",
        "tip_menu_view": "Вид: сбросы, язык.",
        "tip_menu_table": "Таблица: dock, раскладка dock, строки↔столбцы.",
        "tip_menu_dock": "Готовые пресеты размещения dock результатов.",
        "tip_menu_lang": "Переключение языка интерфейса.",
        "tip_menu_help": "Справка, горячие клавиши, подсказки, инструкции.",

        "help_title": "Справка",
        "about_title": "О программе",
        "about_text": "SuperHronuS Kashka\nVersion {version}\nBuild {build}\nPython + PySide6 + pyqtgraph",


        "help_hotkeys": "Горячие клавиши",
        "help_tooltips": "Тултипы (?)",
        "help_glossary": "Глоссарий",
        "help_guides": "Инструкции",
        "help_glossary_text": "Справка: глоссарий заполняется из кода (kashka.core.glossary).",
        "help_guide_text": (
            "График:\n"
            "• Оси: X=Дальность (км), Y=Высота (м).\n"
            "• Hover у курсора: Distance/Height/Tx–Rx/FSPL.\n"
            "• Кривые: FSPL-limited (по бюджету) и Fresnel-limited (по очистке).\n"
            "• Ctrl+0 — сброс вида.\n\n"
            "Таблица результатов:\n"
            "• Ctrl+C — копировать выделенное (TSV).\n"
            "• Ctrl+W — строки↔столбцы.\n"
        ),
        "help_hotkeys_text": (
            "Ctrl+Q — Выход\n"
            "Ctrl+R — Расчёт\n"
            "Ctrl+E — Экспорт CSV\n"
            "Ctrl+D — Экспорт DOCX\n"
            "Ctrl+P — Пакетный экспорт\n"
            "Ctrl+G — Экспорт PNG\n"
            "Ctrl+Shift+C — Копировать график\n"
            "Ctrl+0 — Сброс вида\n"
            "Ctrl+T — Показать/скрыть Dock\n"
            "Ctrl+W — Строки↔столбцы\n"
            "Ctrl+C — Копировать выделенное (TSV)\n"
            "Ctrl+O — Открыть профиль\n"
            "Ctrl+S — Сохранить профиль\n"
            "Ctrl+Shift+0 — Сброс раскладки\n"
            "Ctrl+1 — Русский\n"
            "Ctrl+2 — English\n"
        ),
        "lbl_height": "Высота",
        "hover_distance": "Дистанция",
        "hover_height": "Высота",
        "hover_txrx": "Расстояние Tx–Rx",
        "hover_fspl": "FSPL",
        "act_export_csv": "Экспорт CSV…",
        "act_export_docx": "Экспорт DOCX…",
        "lbl_modulation": "Модуляция:",
        "tip_modulation": "Тип модуляции/режим. На расчёт пока не влияет.",
        "lbl_fresnel_mode": "Френель: режим",
        "tip_fresnel_mode": "Adaptive: K выбирается по сценарию запаса M. Manual: K задаёшь вручную.",
        "fade_custom": "Свой… ({v:g} dB)",
        "fade_custom_title": "Сценарий запаса (M)",
        "fade_custom_prompt": "Введи свой запас M (dB):",
        "fresnel_mode_adaptive": "Адаптивно",
        "fresnel_mode_manual": "Вручную",
        "mod_ofdm_bpsk_1_2": "OFDM BPSK (1/2)",
        "mod_ofdm_qpsk_1_2": "OFDM QPSK (1/2)",
        "mod_ofdm_16qam_3_4": "OFDM 16QAM (3/4)",
        "mod_lora": "LoRa",
        "mod_other": "Другое",

"lbl_scenario": "Сценарий",
"sc_gnd_gnd": "Земля ↔ Земля",
"sc_gnd_air": "Земля ↔ БВС",
"sc_air_air": "БВС ↔ БВС",
"help_search": "Поиск:",
"help_search_hint": "Найти в глоссарии…",
"help_search_next": "Далее",
"help_search_prev": "Назад",
"help_search_clear": "Очистить",
"help_units_legend": "Легенда единиц",
"help_units_legend_text": (
    "• dB — относительный коэффициент (отношение мощностей/напряжений).\n"
    "• dBm — абсолютная мощность относительно 1 мВт.\n"
    "• dBi — усиление антенны относительно изотропного излучателя.\n"
),



    }

    _EN: Dict[str, str] = {
        "m_file": "File",
        "m_ref": "Reference",
        "m_view": "View",
        "m_plot": "Plot",
        "m_table": "Table",
        "m_help": "Help",
        "m_lang": "Language",
        "m_dock": "Dock…",
        "act_open": "Import profile…",
        "act_save": "Export profile…",
        "act_dbm_to_w": "dBm → W Converter…",
        "act_bundle": "Export bundle (ZIP)…",
        "act_plot_png": "Export plot to PNG…",
        "act_plot_copy": "Copy plot (image)",
        "act_exit": "Exit",
        "act_reset_layout": "Reset UI layout",
        "act_reset_view": "Reset plot view",
        "act_toggle_dock": "Show/hide results",
        "act_dock_right": "Dock right",
        "act_dock_bottom": "Dock bottom",
        "act_dock_left": "Dock left",
        "act_dock_top": "Dock top",
        "act_transpose": "Transpose table",
        "act_lang_ru": "Русский",
        "act_lang_en": "English",
        "act_help": "Help",
        "act_about": "About",

        "dbm_title": "dBm → W Converter",
        "dbm_lbl_dbm": "Value, dBm:",
        "dbm_lbl_w": "Power, W:",
        "dbm_lbl_mw": "Power, mW:",
        "dbm_btn_copy_w": "Copy W",
        "dbm_btn_copy_mw": "Copy mW",
        "dbm_btn_close": "Close",
        "dbm_help_text": (
            "Formula:\n"
            "Power (Watts) = 10^(dBm/10) / 1000\n\n"
            "Notes:\n"
            "• dBm/10 converts log scale to linear.\n"
            "• 10^(...) inverts the log transform.\n"
            "• /1000 converts mW to W.\n\n"
            "Example: 20 dBm → W\n"
            "1) 20/10 = 2\n"
            "2) 10^2 = 100\n"
            "3) 100 mW\n"
            "4) 100/1000 = 0.1 W\n"
        ),

        "btn_run": "Calculate",
        "btn_csv": "Export CSV",
        "btn_docx": "Export DOCX",
        "btn_reset": "Reset view",
        "gb_path": "Path",
        "gb_rf": "Radio link",
        "gb_losses": "Feeders / losses",
        "gb_thresh": "Threshold & margin",
        "gb_plot": "Plot",
        "gb_presets": "Mission Presets",
        "lbl_scenario": "Placement:",
        "lbl_product": "Product:",
        "product_apply_defaults": "Apply product",
        "product_msg_no_default": "No default preset for selected product.",
        "product_msg_applied": "Applied product: {name}",
        "product_passport_none": "Passport: —",
        "product_passport": "Passport (from presets): f {fmin:g}…{fmax:g} MHz; Ptx {ptmin:g}…{ptmax:g} dBm; Pr_req {prmin:g}…{prmax:g} dBm\nDefault: {preset}",
        "scenario_all": "All",
        "scenario_g2g": "Ground - Ground",
        "scenario_a2g": "UAV - Ground",
        "scenario_a2a": "UAV - UAV",
        "lbl_preset": "Preset:",
        "preset_apply": "Apply",
        "preset_apply_run": "Apply + Run",
        "preset_autorun": "Auto-calc after apply",
        "preset_delay_ms": "Delay, ms:",
        "preset_msg_queued": "Auto-calc queued...",
        "preset_none": "— none —",
        "preset_msg_none": "No preset selected.",
        "preset_msg_applied": "Applied: {name}",
        "preset_preview": "Will apply: {items}",
        "preset_preview_none": "Will apply: —",
        "lbl_freq": "Frequency, MHz:",
        "lbl_tx_h": "Tx antenna height, m:",
        "lbl_rx_h": "Rx antenna height, m:",
        "lbl_tx_h_g2g": "Tx antenna height, ground, m:",
        "lbl_rx_h_g2g": "Rx antenna height, ground, m:",
        "lbl_tx_h_a2g": "Tx antenna height, UAV, m:",
        "lbl_rx_h_a2g": "Rx antenna height, ground, m:",
        "lbl_tx_h_a2a": "Tx antenna height, UAV, m:",
        "lbl_rx_h_a2a": "Rx antenna height, UAV, m:",
        "lbl_dist": "Distance between points",
        "lbl_dist_inp": "Distance between points, km:",
        "lbl_dist_axis": "Distance between points",
        "lbl_los": "LOS, km:",
        "lbl_medium": "Medium (model):",
        "lbl_pt": "Tx power, dBm:",
        "lbl_tx_amp_gain": "Tx amplifier gain, dB:",
        "lbl_ptx_pa": "Tx amplifier output, dBm:",
        "lbl_gt": "Tx antenna gain, dBi:",
        "lbl_gr": "Rx antenna gain, dBi:",
        "lbl_losses_mode": "Losses mode",
        "loss_mode_simple": "One number (dB)",
        "loss_mode_detailed": "Detailed",
        "lbl_loss_total": "Σ losses, dB:",
        "lbl_cable_type": "Cable type:",
        "lbl_cable_len": "Cable length, m:",
        "lbl_conn_n": "Connectors, qty:",
        "lbl_loss_extra": "Extra losses, dB:",
        "lbl_pr_req": "Rx sensitivity, dBm:",
        "lbl_rx_lna_gain": "Rx LNA gain, dB:",
        "lbl_fade": "Fade margin, dB:",
        "lbl_nf": "Rx noise figure, dB:",
        "lbl_snrreq": "Required SNR, dB:",
        "lbl_vswr": "VSWR:",
        "lbl_kfactor": "Earth radius factor (k):",
        "lbl_fresnel_k": "Fresnel clearance factor:",
        "lbl_hmax": "Plot Hmax, m:",
        "lbl_hstep": "Height step, m:",
        "lbl_xmax": "Plot Xmax, km:",

        # Propagation medium (models)
        "medium_free_space": "Free space (FSPL)",
        "medium_log_distance": "Log-distance (simple)",
        "medium_hata": "Hata (urban/suburban)",
        "medium_hata_urban": "Hata (urban)",
        "medium_hata_suburban": "Hata (suburban)",
        "medium_hata_rural": "Hata (rural/open)",
        "medium_two_ray": "Two-ray (ground)",

        "u_mhz": "MHz",
        "u_km": "km",
        "u_m": "m",
        "u_db": "dB",
        "u_dbm": "dBm",
        "u_dbi": "dBi",
        "u_db_m": "dB/m",
        "u_pcs": "pcs",

        "dock_results": "Results",
        "dock_compare": "Compare",
        "cmp_product": "Product:",
        "cmp_product_a": "Product A:",
        "cmp_product_b": "Product B:",
        "cmp_preset_a": "A:",
        "cmp_preset_b": "B:",
        "cmp_run": "Compare",
        "cmp_export_docx": "Export DOCX",
        "cmp_export_csv": "Export CSV",
        "cmp_reasons": "Reasons (Passport)",
        "cmp_reasons_a": "A: reasons",
        "cmp_reasons_b": "B: reasons",
        "cmp_copy_a": "Copy A",
        "cmp_copy_b": "Copy B",
        "cmp_hint": "Selected → press Compare",
        "cmp_col_a": "A",
        "cmp_col_b": "B",
        "th_metric": "Metric",
        "th_value": "Value",
        "th_unit": "Unit",
        "th_status": "Status",

        "metric_freq": "Frequency",
        "metric_modulation": "Modulation",
        "metric_x": "Distance",
        "metric_h": "Height",
        "metric_tx_rx": "Tx–Rx range",
        "metric_fspl": "FSPL",
        "metric_fspl_max": "FSPL_max, budget",
        "metric_pr": "Rx power, est.",
        "metric_pr_req": "Rx sensitivity",
        "metric_margin": "FSPL margin",
        "metric_losses": "Σ losses",
        "metric_losses_mode": "Losses mode",
        "metric_cable": "Cable",
        "metric_cable_len": "Cable length",
        "metric_cable_preset": "Cable preset at 1 GHz",
        "metric_cable_loss": "Cable loss",
        "metric_connectors_n": "Connectors",
        "metric_connectors_loss": "Connectors loss",
        "metric_vswr": "VSWR",
        "metric_mismatch_loss": "Mismatch loss",
        "metric_extra_losses": "Extra losses",

        "loss_mode_simple": "Simplified",
        "loss_mode_detailed": "Detailed",
        "metric_fade": "Fade margin M",
        "metric_fresnel_status": "Fresnel status",
        "fresnel_status_ok": "OK",
        "fresnel_status_risk": "WARN",
        "fresnel_status_warn": "WARN",
        "fresnel_status_fail": "FAIL",
        "metric_clear_ratio_min": "Clearance r/r1, min",
        "metric_clear_ratio_req": "Required clearance, k",
        "metric_clear_worst_x": "Worst point, X",
        "metric_r1": "Fresnel r1, mid",
        "metric_clear_need": "Required clear k·r1",
        "metric_clear_line": "Mid-line height",
        "metric_bulge_mid": "Earth bulge, mid",
        "metric_clear_avail": "Available clearance, mid",
        "metric_clear_margin": "Clearance margin, mid",

        "msg_calc": "Calculated",
        "msg_apply": "Applied",
        # Sprint2.13.18: live plot auto-apply (table still requires explicit Calculate)
        "msg_pending": "Plot updates automatically — press Calculate for table",
        "msg_export_need_calc": "No calculation data — press Calculate before export",
        "msg_saved": "Saved: ",
        "msg_loaded": "Loaded: ",
        "msg_fail": "Error: ",
        "msg_need_gui": "GUI not available. Run setup_venv.ps1 first.",

        "val_freq_gt0": "Frequency must be > 0",
        "val_x_gt0": "Distance (X) must be > 0",
        "val_h_tx_ge0": "Tx height must be ≥ 0",
        "val_h_rx_ge0": "Rx height must be ≥ 0",
        "val_nf_ge0": "NF must be ≥ 0",
        "val_vswr_ge1": "VSWR must be ≥ 1.0",
        "val_kfactor_range": "k-factor must be in range {lo}…{hi}",
        "val_prreq_mode": "Unknown Prreq mode (manual/auto)",
        "val_snrreq_range": "SNRreq must be in range {lo}…{hi}",
        "val_hstep_gt0": "Height step must be > 0",
        "val_hmax_gt0": "Plot Hmax must be > 0",
        "val_xmax_gt0": "Plot Xmax must be > 0",
        "val_fresnel_mode_invalid": "Invalid Fresnel mode",
        "val_x_gt_xmax_warn": "Warning: X ({x:g} km) is greater than Xmax ({xmax:g} km) — marker/curves may be clipped",
        "val_h_gt_hmax_warn": "Warning: height ({h:g} m) is greater than Hmax ({hmax:g} m) — marker/curves may be clipped",
        "val_clearance_negative": "Warning: mid-path clearance margin is negative ({margin_m:.2f} m) — 1st Fresnel/bulge is not cleared",
        "val_losses_ge0_warn": "Warning: total losses are negative ({losses:g} dB) — check input",
        "val_losses_notfinite_warn": "Warning: total losses are invalid (NaN/Inf) — check input",

        "tip_freq": "Carrier frequency. Affects FSPL and Fresnel.",
        "tip_tx_h": "Ground station height, m.",
        "tip_rx_h": "UAV/receiver height, m. Used for point marker and hover.",
        "tip_dist": "Ground distance, km. Used for point marker and table.",
        "tip_los": "LOS range (radio horizon) using k-factor, km.",
        "tip_pt": "Transmitter power, dBm.",
        "tip_ptx_pa": "PA mode: set Tx amplifier output power (dBm). In this mode, Tx chain gain is not applied.",
        "tip_tx_amp_gain": "Tx chain gain/attenuation, dB. Default 0.",
        "tip_gt": "Tx antenna gain, dBi.",
        "tip_gr": "Rx antenna gain, dBi.",
        "tip_losses_mode": "Switch between one-number and detailed losses. Σ losses is consistent.",
        "tip_loss_total": "Total losses: cable, connectors, extra. Used in budget and exports.",
        "tip_cable": "Cable preset and length. Losses estimated vs frequency.",
        "tip_pr_req": "Required Rx level, sensitivity, dBm.",
        "tip_fade": "Fade/interference margin, dB.",
        "tip_fresnel": "Fresnel clearance factor. Typical 0.6.",
        "tip_plot_range": "Plot ranges: Hmax/step and Xmax to keep curves bounded.",
        "tip_plot": "Plot: X=Distance, Y=Height. Hover shows Distance/Height/Tx-Rx/FSPL.",
        "tip_table": "Results table. Ctrl+C copies selection as TSV. Transpose is available.",
        "tip_menu_view": "View: resets and language.",
        "tip_menu_table": "Table: dock and transpose.",
        "tip_menu_dock": "Dock placement presets.",
        "tip_menu_lang": "Switch UI language.",
        "tip_menu_help": "Help, hotkeys, tooltips, guides.",

        "help_title": "Help",
        "about_title": "About",
        "about_text": "SuperHronuS Kashka\nVersion {version}\nBuild {build}\nPython + PySide6 + pyqtgraph",
        "help_hotkeys": "Hotkeys",
        "help_tooltips": "Tooltips (?)",
        "help_glossary": "Glossary",
        "help_guides": "Guides",
        "help_glossary_text": "Help: glossary is generated from code (kashka.core.glossary).",
        "help_guide_text": (
            "Plot:\n"
            "• Axes: X=Distance (km), Y=Height (m).\n"
            "• Hover: Дальность/Высота/Tx–Rx/FSPL.\n"
            "• Curves: FSPL-limited (budget) and Fresnel-limited (clearance).\n"
            "• Ctrl+0 resets view.\n\n"
            "Results table:\n"
            "• Ctrl+C copies selection (TSV).\n"
            "• Ctrl+W transposes.\n"
        ),
        "help_hotkeys_text": (
            "Ctrl+Q — Exit\n"
            "Ctrl+R — Calculate\n"
            "Ctrl+E — Export CSV\n"
            "Ctrl+D — Export DOCX\n"
            "Ctrl+P — Export bundle (ZIP)\n"
            "Ctrl+G — Export PNG\n"
            "Ctrl+Shift+C — Copy plot\n"
            "Ctrl+0 — Reset view\n"
            "Ctrl+T — Toggle Dock\n"
            "Ctrl+W — Transpose\n"
            "Ctrl+C — Copy selection (TSV)\n"
            "Ctrl+O — Open profile\n"
            "Ctrl+S — Save profile\n"
            "Ctrl+Shift+0 — Reset layout\n"
            "Ctrl+1 — Русский\n"
            "Ctrl+2 — English\n"
        ),
        "lbl_height": "Height",
        "hover_distance": "Distance",
        "hover_height": "Height",
        "hover_txrx": "Tx–Rx distance",
        "hover_fspl": "FSPL",
        "act_export_csv": "Export CSV…",
        "act_export_docx": "Export DOCX…",
        "lbl_modulation": "Modulation:",
        "tip_modulation": "Modulation/mode metadata. Does not change calculation yet.",
        "lbl_fresnel_mode": "Fresnel: mode",
        "tip_fresnel_mode": "Adaptive: K follows margin scenario M. Manual: set K yourself.",
        "fade_custom": "Custom… ({v:g} dB)",
        "fade_custom_title": "Margin scenario (M)",
        "fade_custom_prompt": "Enter custom margin M (dB):",
        "fresnel_mode_adaptive": "Adaptive",
        "fresnel_mode_manual": "Manual",
        "mod_ofdm_bpsk_1_2": "OFDM BPSK (1/2)",
        "mod_ofdm_qpsk_1_2": "OFDM QPSK (1/2)",
        "mod_ofdm_16qam_3_4": "OFDM 16QAM (3/4)",
        "mod_lora": "LoRa",
        "mod_other": "Other",


"lbl_scenario": "Scenario",
"sc_gnd_gnd": "Ground ↔ Ground",
"sc_gnd_air": "Ground ↔ UAV",
"sc_air_air": "UAV ↔ UAV",
"help_search": "Search:",
"help_search_hint": "Find in glossary…",
"help_search_next": "Next",
"help_search_prev": "Prev",
"help_search_clear": "Clear",
"help_units_legend": "Units legend",
"help_units_legend_text": (
    "• dB — relative ratio (power/voltage).\n"
    "• dBm — absolute power referenced to 1 mW.\n"
    "• dBi — antenna gain relative to isotropic radiator.\n"
),


    }

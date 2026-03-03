# -*- coding: utf-8 -*-
"""
UI layer (PySide6 + pyqtgraph).

Contract:
- UI code must not run on import in headless mode (app.py guards this module import).
- Keep UI logic stable; "math" lives in kashka.core.*
"""
from __future__ import annotations

import math
import time
import json
from pathlib import Path
from typing import List, Optional, Tuple

from PySide6 import QtCore, QtGui, QtWidgets

# QtWidgets classes are used unqualified throughout this module.
# Keep explicit imports to avoid NameError at runtime.
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QSplitter,
    QStyle,
    QStyleOptionSpinBox,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

import pyqtgraph as pg
import pyqtgraph.exporters

from .graph_contract import GraphParams
from .results_dock import ResultsDockController
from .compare_dock import CompareDockController

from .help_center import HelpCenter
from .menu_actions import build_menus_and_actions

from .input_state import read_ui_state, persist_ui_state, to_link_inputs, validate_state

from ..constants import APP_TITLE, BUILD, VERSION
from ..core.i18n import I18N
from ..core.glossary import glossary_text, term_tip
from ..core.rf import fspl_db, pr_req_dbm_from_bw_nf_snr
from ..core.calc_link import calc_link
from ..core.propagation_models import PropagationModel
from ..core.report_rows import build_basic_rows
from ..core.losses import CABLE_PRESETS_DB_M_1GHZ, total_losses_db, losses_breakdown
from ..core.status_palette import status_rgb
from ..core.mission_presets import (
    list_presets,
    get_preset,
    list_products,
    get_default_preset_id,
    get_product_facts,
)
from ..io.profile_io import load_profile_json, save_profile_json
from ..io.exporters import (
    export_rows_to_csv,
    export_rows_to_docx,
    export_table_matrix_to_csv,
    export_table_matrix_to_docx,
    export_plot_to_png,
    copy_plot_to_clipboard,
    export_bundle,
    export_bundle_zip,
)

__all__ = ["MainWindow"]

def _set_combo_by_data(combo: QtWidgets.QComboBox, data) -> None:
    """Select first item with matching itemData (no exception if not found)."""
    for idx in range(combo.count()):
        if combo.itemData(idx) == data:
            combo.setCurrentIndex(idx)
            return


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self._settings = QtCore.QSettings("SuperHronuS", "Kashka")
        self._i18n = I18N(str(self._settings.value("ui/lang", I18N.RU)))
        self._transpose = bool(int(self._settings.value("table/transpose", 0)))
        self._dock_collapsed = bool(int(self._settings.value("dock/collapsed", 0)))
        self._help: Optional[HelpCenter] = None
        self._applying_preset = False
        self._preset_run_timer = QtCore.QTimer(self)
        self._preset_run_timer.setSingleShot(True)
        self._preset_run_timer.timeout.connect(self._run_calc_from_preset)

        # Sprint2.13.18: live plot update on input changes (debounced).
        # Heavy table recalculation still requires explicit "Расчёт".
        self._pending_apply = False
        self._pending_msg_shown = False
        self._auto_apply_timer = QtCore.QTimer(self)
        self._auto_apply_timer.setSingleShot(True)
        self._auto_apply_timer.timeout.connect(self._auto_apply_curves)
        self._slot_errors: List[str] = []  # collect slot exceptions (for preflight)
        self._info_btns = {}  # term -> QToolButton (tooltip sync on lang switch)

        self._ui_building = True  # suppress slots during init
        # Таблица результатов: инициализируем до _apply_i18n(), чтобы preflight не падал.
        self._rows = []
        self.setWindowTitle(APP_TITLE)
        self.resize(1400, 900)
        self.setStatusBar(QtWidgets.QStatusBar(self))

        self._build_actions()
        self._build_ui()
        try:
            self._chk_use_ptx_pa.stateChanged.connect(lambda *_: self._update_tx_power_mode())
        except Exception:
            pass
        try:
            self._update_tx_power_mode()
        except Exception:
            pass
        # LOS is derived from heights; update eagerly.
        try:
            self._spin_tx_h.valueChanged.connect(lambda *_: self._update_los())
            self._spin_rx_h.valueChanged.connect(lambda *_: self._update_los())
        except Exception:
            pass
        self._build_plot()
        self._build_dock()
        self._build_compare_dock()
        self._sync_fade_combo_from_spin()
        self._update_fresnel_mode_ui()

        # Finalize init: apply language texts/tooltips, update derived fields, restore UI, first calc
        self._apply_i18n()
        self._update_los()
        self._init_validation_map()
        self._try_restore_ui_state()
        # Apply AUTO Prreq wiring after widgets exist
        try:
            self._sync_prreq_auto()
        except Exception:
            pass

        self._ui_building = False
        self.run_calc()

    def _glossary_text(self) -> str:
        """Plain-text glossary for HelpCenter (RU/EN aware)."""
        return glossary_text(self._i18n.lang)

    def _build_actions(self):
        build_menus_and_actions(self)

    def _make_info_button(self, term: str) -> QtWidgets.QToolButton:
        """Small round '?' button bound to a glossary term."""
        btn = QtWidgets.QToolButton()
        btn.setText("?")
        btn.setAutoRaise(True)
        btn.setCursor(QtGui.QCursor(QtCore.Qt.WhatsThisCursor))
        btn.setFocusPolicy(QtCore.Qt.NoFocus)
        btn.setFixedSize(18, 18)
        # Keep styling minimal and palette-friendly.
        btn.setStyleSheet(
            "QToolButton{border:1px solid palette(mid);border-radius:9px;padding:0px;font-weight:700;}"
            "QToolButton:hover{background:palette(base);}"
        )
        btn.setToolTip(term_tip(term, self._i18n.lang))
        btn.clicked.connect(lambda _checked=False, t=term: self._on_help_term(t))
        self._info_btns[term] = btn
        return btn

    def _label_with_info(self, label: QtWidgets.QLabel, term: str) -> QtWidgets.QWidget:
        """Wrap a label with a right-side info button."""
        w = QtWidgets.QWidget()
        lay = QtWidgets.QHBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)
        lay.addWidget(label, 1)
        lay.addWidget(self._make_info_button(term), 0, QtCore.Qt.AlignVCenter)
        return w

    def _set_combo_by_data(self, combo: QtWidgets.QComboBox, data) -> None:
        """Compat helper: select item by itemData (calls module-level helper)."""
        _set_combo_by_data(combo, data)

    def _sync_info_tooltips(self) -> None:
        """Update tooltips on all info buttons (after lang change)."""
        for term, btn in self._info_btns.items():
            try:
                btn.setToolTip(term_tip(term, self._i18n.lang))
            except Exception:
                pass

    def _build_ui(self):
        # Sprint2.9.27: Run/Reset UI contract will be added later in this method

        
        # UX-only sizing policy (Sprint2.7.0 baseline): narrow left panel + cap input widths.
        # Sprint2.7.6: reverted the field-widening experiment; back to strict width caps.
        
        # Левая панель
        LEFT_PANEL_MIN_W = 420
        LEFT_PANEL_DEFAULT_W = 460
        LEFT_PANEL_MAX_W = 480
        FIELD_MAX_W = 420

        central = QtWidgets.QWidget(); self.setCentralWidget(central)
        lay = QtWidgets.QHBoxLayout(central); lay.setContentsMargins(8, 8, 8, 8)
        self._split = QtWidgets.QSplitter(QtCore.Qt.Horizontal); lay.addWidget(self._split, 1)

        # Left 
        left = QtWidgets.QWidget()
        left.setMinimumWidth(LEFT_PANEL_MIN_W)
        left.setMaximumWidth(LEFT_PANEL_MAX_W)
        left_lay = QtWidgets.QVBoxLayout(left); left_lay.setContentsMargins(0, 0, 0, 0)
        self._params_w = QtWidgets.QWidget()
        self._params_w.setStyleSheet(
            "QGroupBox{border:1px solid #9a9a9a;border-radius:10px;margin-top:10px;}"
            "QGroupBox::title{subcontrol-origin:margin;left:10px;padding:0 3px 0 3px;}"
        )
        pw = QtWidgets.QVBoxLayout(self._params_w)
        pw.setContentsMargins(10, 10, 10, 10); pw.setSpacing(10)

        # Group Presets / Группа Пресеты (миссия/сценарии)
        self._gb_presets = QtWidgets.QGroupBox("")
        gp0 = QtWidgets.QGridLayout(self._gb_presets)
        gp0.setColumnStretch(0, 1)
        gp0.setColumnStretch(1, 1)

        self._lbl_scenario = QtWidgets.QLabel("")
        self._cmb_scenario = QtWidgets.QComboBox()
        self._cmb_scenario.setObjectName("cmb_scenario")
        self._cmb_scenario.currentIndexChanged.connect(self._on_scenario_changed)

        self._lbl_product = QtWidgets.QLabel("")
        self._cmb_product = QtWidgets.QComboBox()
        self._cmb_product.setObjectName("cmb_product")
        self._cmb_product.currentIndexChanged.connect(self._on_product_changed)

        self._lbl_preset = QtWidgets.QLabel("")
        self._cmb_preset = QtWidgets.QComboBox()
        self._cmb_preset.setObjectName("cmb_preset")
        self._cmb_preset.currentIndexChanged.connect(self._on_preset_changed)

        self._btn_apply_preset = QtWidgets.QPushButton("")
        self._btn_apply_preset.clicked.connect(self._apply_selected_preset)


        self._btn_apply_run_preset = QtWidgets.QPushButton("")
        self._btn_apply_run_preset.clicked.connect(self._apply_selected_preset_and_run)

        self._btn_apply_product_defaults = QtWidgets.QPushButton("")
        self._btn_apply_product_defaults.clicked.connect(self._apply_product_defaults)

        self._w_preset_btns = QtWidgets.QWidget()
        hb_p = QtWidgets.QHBoxLayout(self._w_preset_btns)
        hb_p.setContentsMargins(0, 0, 0, 0)
        hb_p.setSpacing(6)
        hb_p.addWidget(self._btn_apply_preset, 1)
        hb_p.addWidget(self._btn_apply_run_preset, 1)
        gp0.addWidget(self._lbl_scenario, 0, 0)
        gp0.addWidget(self._cmb_scenario, 0, 1)
        gp0.addWidget(self._lbl_product, 1, 0)
        gp0.addWidget(self._cmb_product, 1, 1)
        gp0.addWidget(self._lbl_preset, 2, 0)
        gp0.addWidget(self._cmb_preset, 2, 1)
        gp0.addWidget(self._w_preset_btns, 3, 0, 1, 2)
        gp0.addWidget(self._btn_apply_product_defaults, 4, 0, 1, 2)

        # Preset preview (does not auto-apply; only shows what will be changed)
        self._lbl_preset_preview = QLabel(self._i18n.t("preset_preview_none"))
        self._lbl_preset_preview.setWordWrap(True)
        self._lbl_preset_preview.setStyleSheet("color: #666;")
        gp0.addWidget(self._lbl_preset_preview, 5, 0, 1, 2)

        # Product passport summary (derived from presets; operator aid)
        self._lbl_product_passport = QLabel("-")
        self._lbl_product_passport.setWordWrap(True)
        self._lbl_product_passport.setStyleSheet("color: #666;")
        gp0.addWidget(self._lbl_product_passport, 6, 0, 1, 2)

        self._refresh_product_combo(initial=True)
        self._refresh_scenario_combo(initial=True)
        self._refresh_presets_combo(initial=True)
        self._update_product_passport()
        pw.addWidget(self._gb_presets)

        # Group Path / Группа Трасса
        self._gb_path = QtWidgets.QGroupBox("")
        g = QtWidgets.QGridLayout(self._gb_path)
        self._path_grid = g
        g.setColumnStretch(0, 1)
        g.setColumnStretch(1, 1)       
         
        self._lbl_freq = QtWidgets.QLabel("")
        self._w_lbl_freq = self._label_with_info(self._lbl_freq, 'freq')
        self._spin_freq = QtWidgets.QDoubleSpinBox(); self._spin_freq.setRange(1.0, 50000.0); self._spin_freq.setDecimals(1)
        
        def set_spinbox_width_chars(spin: QtWidgets.QDoubleSpinBox, sample_text: str):
            # sample_text — строка эталонной длины, например "300.0" или "-300.0"
            fm = spin.fontMetrics()
            text_w = fm.horizontalAdvance(sample_text)

            opt = QtWidgets.QStyleOptionSpinBox()
            spin.initStyleOption(opt)

            sz = QtCore.QSize(text_w, spin.sizeHint().height())
            w = spin.style().sizeFromContents(QtWidgets.QStyle.CT_SpinBox, opt, sz, spin).width()

            spin.setMinimumWidth(w)   # рекомендую так (не ломает адаптивность)
            # spin.setFixedWidth(w)   # если нужно железобетонно
        
        # set_spinbox_width_chars(self._spin_freq, "2000000.0") # пример под твой кейс (1 знак до точки + 3 цифры + точка + 1 знак)
        
        sb_width_chars = 20
        set_spinbox_width_chars(self._spin_freq, "0" * sb_width_chars) # УСТАНОВКА ШИРИНЫ        
        self._spin_freq.setValue(float(self._settings.value("input/freq_mhz", 300.0)))
      
        self._lbl_tx_h = QtWidgets.QLabel("")
        self._w_lbl_tx_h = self._label_with_info(self._lbl_tx_h, 'h_tx')
        self._spin_tx_h = QtWidgets.QDoubleSpinBox(); self._spin_tx_h.setRange(0.0, 6000.0); self._spin_tx_h.setDecimals(1)
        self._spin_tx_h.setValue(float(self._settings.value("input/tx_h_m", 100.0)))
        
        self._lbl_rx_h = QtWidgets.QLabel("")
        self._w_lbl_rx_h = self._label_with_info(self._lbl_rx_h, 'h_rx')
        self._spin_rx_h = QtWidgets.QDoubleSpinBox(); self._spin_rx_h.setRange(0.0, 6000.0); self._spin_rx_h.setDecimals(1)
        self._spin_rx_h.setValue(float(self._settings.value("input/rx_h_m", 150.0)))
        
        self._lbl_dist = QtWidgets.QLabel("")
        self._w_lbl_dist = self._label_with_info(self._lbl_dist, 'x_km')
        self._spin_dist = QtWidgets.QDoubleSpinBox(); self._spin_dist.setRange(0.01, 1000.00); self._spin_dist.setDecimals(2)
        self._spin_dist.setValue(float(self._settings.value("input/x_km", 10.0)))
        self._lbl_los = QtWidgets.QLabel("")
        self._w_lbl_los = self._label_with_info(self._lbl_los, 'los')
        self._edit_los = QtWidgets.QLineEdit(); self._edit_los.setReadOnly(True)
        self._edit_los.setPlaceholderText("—")

        # Medium / propagation model (applies on Run/Calc)
        self._lbl_medium = QtWidgets.QLabel("")
        self._w_lbl_medium = self._label_with_info(self._lbl_medium, 'medium')
        self._cmb_medium = QtWidgets.QComboBox()
        try:
            i = self._i18n
            self._cmb_medium.addItem(i.t("medium_free_space"), PropagationModel.FREE_SPACE.value)
            self._cmb_medium.addItem(i.t("medium_log_distance"), PropagationModel.LOG_DISTANCE.value)
            self._cmb_medium.addItem(i.t("medium_hata_urban"), PropagationModel.HATA_URBAN.value)
            self._cmb_medium.addItem(i.t("medium_hata_suburban"), PropagationModel.HATA_SUBURBAN.value)
            self._cmb_medium.addItem(i.t("medium_hata_rural"), PropagationModel.HATA_RURAL.value)
            self._cmb_medium.addItem(i.t("medium_two_ray"), PropagationModel.TWO_RAY.value)
        except Exception:
            self._cmb_medium.addItem("Free space (FSPL)", PropagationModel.FREE_SPACE.value)
            self._cmb_medium.addItem("Log-distance", PropagationModel.LOG_DISTANCE.value)
            self._cmb_medium.addItem("Hata (urban)", PropagationModel.HATA_URBAN.value)
            self._cmb_medium.addItem("Hata (suburban)", PropagationModel.HATA_SUBURBAN.value)
            self._cmb_medium.addItem("Hata (rural/open)", PropagationModel.HATA_RURAL.value)
            self._cmb_medium.addItem("Two-ray", PropagationModel.TWO_RAY.value)
        try:
            saved = str(self._settings.value("input/propagation_model", PropagationModel.FREE_SPACE.value))
            pm = (saved or "").strip()
            up = pm.upper()
            # Legacy compatibility: old UI stored plain "HATA".
            if up == "HATA" or up == "OKUMURA_HATA":
                pm = PropagationModel.HATA_URBAN.value
            elif "HATA_SUB" in up:
                pm = PropagationModel.HATA_SUBURBAN.value
            elif "HATA_RUR" in up or "OPEN" in up or up == "RURAL":
                pm = PropagationModel.HATA_RURAL.value
            elif "HATA_URB" in up:
                pm = PropagationModel.HATA_URBAN.value
            _set_combo_by_data(self._cmb_medium, pm)
        except Exception:
            pass

        r = 0
        g.addWidget(self._w_lbl_freq, r, 0); g.addWidget(self._spin_freq, r, 1); r += 1
        g.addWidget(self._w_lbl_tx_h, r, 0); g.addWidget(self._spin_tx_h, r, 1); r += 1
        g.addWidget(self._w_lbl_rx_h, r, 0); g.addWidget(self._spin_rx_h, r, 1); r += 1
        g.addWidget(self._w_lbl_dist, r, 0); g.addWidget(self._spin_dist, r, 1); r += 1
        g.addWidget(self._w_lbl_los, r, 0); g.addWidget(self._edit_los, r, 1); r += 1
        g.addWidget(self._w_lbl_medium, r, 0); g.addWidget(self._cmb_medium, r, 1); r += 1
        self._path_row_end = r
        pw.addWidget(self._gb_path)

        # Group RF / Группа Радиолиния
        self._gb_rf = QtWidgets.QGroupBox("")
        g2 = QtWidgets.QGridLayout(self._gb_rf)
        g2.setColumnStretch(0, 1)
        g2.setColumnStretch(1, 1)
        
        self._lbl_pt = QtWidgets.QLabel("")
        self._w_lbl_pt = self._label_with_info(self._lbl_pt, 'ptx')
        # Pt is an absolute power in dBm (contract UI_LEFT_PANEL.md): keep range realistic.
        self._spin_pt = QtWidgets.QDoubleSpinBox(); self._spin_pt.setRange(-100.0, 80.0); self._spin_pt.setDecimals(1)
        
        sb_width_chars = 20
        set_spinbox_width_chars(self._spin_pt, "0" * sb_width_chars) # УСТАНОВКА ШИРИНЫ
        self._spin_pt.setValue(float(self._settings.value("input/pt_dbm", 30.0)))
        self._lbl_tx_amp = QtWidgets.QLabel("")
        self._chk_use_ptx_pa = QtWidgets.QCheckBox()  # no label
        try:
            self._chk_use_ptx_pa.setChecked(bool(int(self._settings.value('input/use_ptx_pa', 0))))
        except Exception:
            self._chk_use_ptx_pa.setChecked(False)
        try:
            self._chk_use_ptx_pa.setToolTip(term_tip('use_ptx_pa', self._i18n.lang))
        except Exception:
            pass
        self._w_lbl_tx_amp = self._label_with_info(self._lbl_tx_amp, 'tx_amp')
        self._spin_tx_amp = QtWidgets.QDoubleSpinBox(); self._spin_tx_amp.setRange(-30.0, 80.0); self._spin_tx_amp.setDecimals(1)
        self._spin_tx_amp.setValue(float(self._settings.value("input/ptx_pa_dbm", float(self._settings.value("input/pt_dbm", 30.0)))) if bool(int(self._settings.value("input/use_ptx_pa", 0))) else float(self._settings.value("input/tx_amp_db", 0.0)))
        set_spinbox_width_chars(self._spin_tx_amp, "80.0")
        
        self._lbl_gt = QtWidgets.QLabel("")
        self._w_lbl_gt = self._label_with_info(self._lbl_gt, 'gt')
        self._spin_gt = QtWidgets.QDoubleSpinBox(); self._spin_gt.setRange(-20.0, 60.0); self._spin_gt.setDecimals(1); self._spin_gt.adjustSize()
        self._spin_gt.setValue(float(self._settings.value("input/gt_dbi", 16.0)))
        
        self._lbl_gr = QtWidgets.QLabel("")
        self._w_lbl_gr = self._label_with_info(self._lbl_gr, 'gr')
        self._spin_gr = QtWidgets.QDoubleSpinBox(); self._spin_gr.setRange(-20.0, 60.0); self._spin_gr.setDecimals(1); self._spin_gr.adjustSize()
        self._spin_gr.setValue(float(self._settings.value("input/gr_dbi", 2.5)))
        self._lbl_pr_req = QtWidgets.QLabel("")
        self._w_lbl_pr_req = self._label_with_info(self._lbl_pr_req, 'prreq')
        self._spin_pr_req = QtWidgets.QDoubleSpinBox(); self._spin_pr_req.setRange(-160.0, 0.0); self._spin_pr_req.setDecimals(1)
        self._spin_pr_req.setValue(float(self._settings.value("input/pr_req_dbm", -95.0)))

        # Prreq source: Manual vs Auto (BW+NF+SNRreq)
        self._lbl_prreq_mode = QtWidgets.QLabel("")
        self._w_lbl_prreq_mode = self._label_with_info(self._lbl_prreq_mode, "prreq")
        self._cmb_prreq_mode = QtWidgets.QComboBox()
        self._cmb_prreq_mode.setObjectName("cmb_prreq_mode")
        self._cmb_prreq_mode.addItem("Manual", "manual")
        self._cmb_prreq_mode.addItem("Auto (BW+NF+SNRreq)", "auto")
        try:
            _set_combo_by_data(self._cmb_prreq_mode, str(self._settings.value("input/prreq_mode", "manual")))
        except Exception:
            pass
        self._lbl_rx_lna = QtWidgets.QLabel("")
        self._w_lbl_rx_lna = self._label_with_info(self._lbl_rx_lna, 'rx_lna')
        self._spin_rx_lna = QtWidgets.QDoubleSpinBox(); self._spin_rx_lna.setRange(-30.0, 80.0); self._spin_rx_lna.setDecimals(1)
        self._spin_rx_lna.setValue(float(self._settings.value("input/rx_lna_db", 0.0)))
        set_spinbox_width_chars(self._spin_pr_req, "-160.0")
        set_spinbox_width_chars(self._spin_rx_lna, "80.0")

        r = 0
        g2.addWidget(self._w_lbl_pt, r, 0); g2.addWidget(self._spin_pt, r, 1); r += 1
        # Tx power source toggle: checkbox + label/info aligned as one unit
        self._w_lbl_tx_amp_row = QtWidgets.QWidget()
        _h_txamp = QtWidgets.QHBoxLayout(self._w_lbl_tx_amp_row)
        _h_txamp.setContentsMargins(0, 0, 0, 0)
        _h_txamp.setSpacing(6)
        _h_txamp.addWidget(self._chk_use_ptx_pa, 0)
        _h_txamp.addWidget(self._w_lbl_tx_amp, 1)
        g2.addWidget(self._w_lbl_tx_amp_row, r, 0); g2.addWidget(self._spin_tx_amp, r, 1); r += 1
        g2.addWidget(self._w_lbl_gt, r, 0); g2.addWidget(self._spin_gt, r, 1); r += 1
        # Tx/Rx separator
        self._line_txrx = QtWidgets.QFrame(); self._line_txrx.setFrameShape(QtWidgets.QFrame.HLine); self._line_txrx.setFrameShadow(QtWidgets.QFrame.Sunken)
        g2.addWidget(self._line_txrx, r, 0, 1, 2); r += 1
        g2.addWidget(self._w_lbl_gr, r, 0); g2.addWidget(self._spin_gr, r, 1); r += 1
        g2.addWidget(self._w_lbl_pr_req, r, 0); g2.addWidget(self._spin_pr_req, r, 1); r += 1
        g2.addWidget(self._w_lbl_prreq_mode, r, 0); g2.addWidget(self._cmb_prreq_mode, r, 1); r += 1
        g2.addWidget(self._w_lbl_rx_lna, r, 0); g2.addWidget(self._spin_rx_lna, r, 1); r += 1
        pw.addWidget(self._gb_rf)

        # Group Losses / Группа Фидеры и потери
        self._gb_losses = QtWidgets.QGroupBox("")
        g3 = QtWidgets.QGridLayout(self._gb_losses)
        g3.setColumnStretch(0, 1)
        g3.setColumnStretch(1, 1)
        
        self._lbl_losses_mode = QtWidgets.QLabel("")
        self._w_lbl_losses_mode = self._label_with_info(self._lbl_losses_mode, 'losses_mode')
        self._cmb_losses_mode = QtWidgets.QComboBox()
        self._cmb_losses_mode.addItem(self._i18n.t("loss_mode_simple"), "simple")
        self._cmb_losses_mode.addItem(self._i18n.t("loss_mode_detailed"), "detailed")
        
        mode_saved = str(self._settings.value("losses/mode", "simple"))
        self._cmb_losses_mode.setCurrentIndex(0 if mode_saved != "detailed" else 1)
        
        # Track mode transitions so we can preserve the manual (simple) Σ-losses
        # when switching into detailed mode (detailed Σ is computed).
        self._last_losses_mode = "detailed" if mode_saved == "detailed" else "simple"
        self._cmb_losses_mode.currentIndexChanged.connect(self._update_losses_mode_ui)

        self._lbl_loss_total = QtWidgets.QLabel("")
        self._w_lbl_loss_total = self._label_with_info(self._lbl_loss_total, 'losses')
        self._spin_loss_total = QtWidgets.QDoubleSpinBox(); self._spin_loss_total.setRange(0.0, 200.0); self._spin_loss_total.setDecimals(2)
        
        self._spin_loss_total.setMinimumWidth(60) # Установка ШИРИНЫ
        self._spin_loss_total.setValue(float(self._settings.value("losses/total_db", 2.0)))

        self._lbl_cable_type = QtWidgets.QLabel("")
        self._w_lbl_cable_type = self._label_with_info(self._lbl_cable_type, 'cable')
        self._cmb_cable = QtWidgets.QComboBox()
        # NOTE: presets live in core to make расчёт тестируемым и одинаковым везде
        self._cable_presets = dict(CABLE_PRESETS_DB_M_1GHZ)
        for k in self._cable_presets.keys():
            self._cmb_cable.addItem(k, k)
        saved_cable = str(self._settings.value("losses/cable", "RG-213"))
        i = self._cmb_cable.findData(saved_cable); self._cmb_cable.setCurrentIndex(i if i >= 0 else 0)

        self._lbl_cable_len = QtWidgets.QLabel("")
        self._w_lbl_cable_len = self._label_with_info(self._lbl_cable_len, 'cable')
        self._spin_cable_len = QtWidgets.QDoubleSpinBox(); self._spin_cable_len.setRange(0.0, 500.0); self._spin_cable_len.setDecimals(1)
        self._spin_cable_len.setValue(float(self._settings.value("losses/cable_len_m", 10.0)))

        self._lbl_conn_n = QtWidgets.QLabel("")
        self._spin_conn_n = QtWidgets.QSpinBox(); self._spin_conn_n.setRange(0, 20); self._spin_conn_n.setValue(int(self._settings.value("losses/conn_n", 2)))

        self._lbl_loss_vswr = QtWidgets.QLabel("")
        self._w_lbl_loss_vswr = self._label_with_info(self._lbl_loss_vswr, 'vswr')
        self._spin_loss_vswr = QtWidgets.QDoubleSpinBox(); self._spin_loss_vswr.setRange(1.0, 20.0); self._spin_loss_vswr.setDecimals(2)
        self._spin_loss_vswr.setValue(float(self._settings.value("losses/vswr", 1.20)))

        self._lbl_loss_extra = QtWidgets.QLabel("")
        self._spin_loss_extra = QtWidgets.QDoubleSpinBox(); self._spin_loss_extra.setRange(0.0, 100.0); self._spin_loss_extra.setDecimals(2)
        self._spin_loss_extra.setValue(float(self._settings.value("losses/extra_db", 0.5)))

        r = 0
        g3.addWidget(self._w_lbl_losses_mode, r, 0); g3.addWidget(self._cmb_losses_mode, r, 1); r += 1
        g3.addWidget(self._w_lbl_loss_total, r, 0); g3.addWidget(self._spin_loss_total, r, 1); r += 1
        g3.addWidget(self._w_lbl_cable_type, r, 0); g3.addWidget(self._cmb_cable, r, 1); r += 1
        g3.addWidget(self._w_lbl_cable_len, r, 0); g3.addWidget(self._spin_cable_len, r, 1); r += 1
        g3.addWidget(self._lbl_conn_n, r, 0); g3.addWidget(self._spin_conn_n, r, 1); r += 1
        g3.addWidget(self._w_lbl_loss_vswr, r, 0); g3.addWidget(self._spin_loss_vswr, r, 1); r += 1
        g3.addWidget(self._lbl_loss_extra, r, 0); g3.addWidget(self._spin_loss_extra, r, 1); r += 1
        pw.addWidget(self._gb_losses)

        # Group Threshold / 
        self._gb_thresh = QtWidgets.QGroupBox("")
        g4 = QtWidgets.QGridLayout(self._gb_thresh)
        g4.setColumnStretch(0, 1)
        g4.setColumnStretch(1, 1)        
        self._lbl_fade = QtWidgets.QLabel("")
        self._w_lbl_fade = self._label_with_info(self._lbl_fade, 'm')
        self._spin_fade = QtWidgets.QDoubleSpinBox(); self._spin_fade.setRange(0.0, 60.0); self._spin_fade.setDecimals(1)
        self._spin_fade.setValue(float(self._settings.value("input/fade_db", 15.0)))
        
        # Fade margin scenario (M=10/15/20 dB) + optional custom
        self._cmb_fade = QtWidgets.QComboBox()
        self._cmb_fade.setObjectName("cmb_fade")
        self._cmb_fade.addItem("10 dB", 10.0)
        self._cmb_fade.addItem("15 dB", 15.0)
        self._cmb_fade.addItem("20 dB", 20.0)
        self._cmb_fade.addItem("Custom…", None)
        self._cmb_fade.currentIndexChanged.connect(self._on_fade_scn_changed)
        
        # Initialize combo from current spin value
        self._sync_fade_combo_from_spin()
        self._spin_fade.setVisible(False)

        # Modulation (UI/metadata; does not change calc yet)
        self._lbl_mod = QtWidgets.QLabel("")
        self._w_lbl_mod = self._label_with_info(self._lbl_mod, 'modulation')
        self._cmb_mod = QtWidgets.QComboBox()
        self._cmb_mod.setObjectName("cmb_mod")
        self._cmb_mod.addItem("OFDM BPSK (1/2)", "ofdm_bpsk_1_2")
        self._cmb_mod.addItem("OFDM QPSK (1/2)", "ofdm_qpsk_1_2")
        self._cmb_mod.addItem("OFDM 16QAM (3/4)", "ofdm_16qam_3_4")
        self._cmb_mod.addItem("LoRa", "lora")
        self._cmb_mod.addItem("Other", "other")
        
        try:
            _set_combo_by_data(self._cmb_mod, str(self._settings.value("input/modulation", "lora")))
        except Exception:
            pass
            

        # Optional engineering inputs (can drive Prreq in AUTO mode).
        # Purpose: make the UI self-documenting (NF/SNRreq/VSWR/k-factor) and
        # prepare future calc extensions without breaking Stage C.
        self._lbl_bw = QtWidgets.QLabel("")
        self._w_lbl_bw = self._label_with_info(self._lbl_bw, "bw")
        self._spin_bw = QtWidgets.QDoubleSpinBox(); self._spin_bw.setRange(0.001, 1000.0); self._spin_bw.setDecimals(3)
        self._spin_bw.setValue(float(self._settings.value("input/bw_mhz", 10.0)))

        self._lbl_nf = QtWidgets.QLabel("")
        self._w_lbl_nf = self._label_with_info(self._lbl_nf, 'nf')
        self._spin_nf = QtWidgets.QDoubleSpinBox(); self._spin_nf.setRange(0.0, 30.0); self._spin_nf.setDecimals(1)
        self._spin_nf.setValue(float(self._settings.value("input/nf_db", 3.0)))

        self._lbl_snrreq = QtWidgets.QLabel("")
        self._w_lbl_snrreq = self._label_with_info(self._lbl_snrreq, 'snrreq')
        self._spin_snrreq = QtWidgets.QDoubleSpinBox(); self._spin_snrreq.setRange(-10.0, 40.0); self._spin_snrreq.setDecimals(1)
        self._spin_snrreq.setValue(float(self._settings.value("input/snrreq_db", 10.0)))

        self._lbl_vswr = QtWidgets.QLabel("")
        self._w_lbl_vswr = self._label_with_info(self._lbl_vswr, 'vswr')
        self._spin_vswr = QtWidgets.QDoubleSpinBox(); self._spin_vswr.setRange(1.0, 10.0); self._spin_vswr.setDecimals(2)
        self._spin_vswr.setValue(float(self._settings.value("input/vswr", 1.50)))

        self._lbl_kfactor = QtWidgets.QLabel("")
        self._w_lbl_kfactor = self._label_with_info(self._lbl_kfactor, 'kfactor')
        self._spin_kfactor = QtWidgets.QDoubleSpinBox(); self._spin_kfactor.setRange(0.5, 5.0); self._spin_kfactor.setDecimals(2)
        self._spin_kfactor.setSingleStep(0.05)
        self._spin_kfactor.setValue(float(self._settings.value("input/kfactor", 1.0)))

        # AUTO Prreq wiring: recompute on BW/NF/SNRreq edits
        try:
            self._spin_bw.valueChanged.connect(self._sync_prreq_auto)
            self._spin_nf.valueChanged.connect(self._sync_prreq_auto)
            self._spin_snrreq.valueChanged.connect(self._sync_prreq_auto)
        except Exception:
            pass

        r = 0
        g4.addWidget(self._w_lbl_fade, r, 0); g4.addWidget(self._cmb_fade, r, 1); r += 1
        g4.addWidget(self._w_lbl_mod, r, 0); g4.addWidget(self._cmb_mod, r, 1); r += 1
        g4.addWidget(self._w_lbl_bw, r, 0); g4.addWidget(self._spin_bw, r, 1); r += 1
        g4.addWidget(self._w_lbl_nf, r, 0); g4.addWidget(self._spin_nf, r, 1); r += 1
        g4.addWidget(self._w_lbl_snrreq, r, 0); g4.addWidget(self._spin_snrreq, r, 1); r += 1
        g4.addWidget(self._w_lbl_vswr, r, 0); g4.addWidget(self._spin_vswr, r, 1); r += 1
        g4.addWidget(self._w_lbl_kfactor, r, 0); g4.addWidget(self._spin_kfactor, r, 1); r += 1
        pw.addWidget(self._gb_thresh)

        # Group Fresnel / Группа Френель (moved above Trace)
        self._gb_fresnel = QtWidgets.QGroupBox("")
        g5 = QtWidgets.QGridLayout(self._gb_fresnel)
        g5.setColumnStretch(0, 1)
        g5.setColumnStretch(1, 1)
        r = 0

        self._lbl_fresnel_mode = QtWidgets.QLabel("")
        self._w_lbl_fresnel_mode = self._label_with_info(self._lbl_fresnel_mode, "fresnel")
        self._cmb_fresnel_mode = QtWidgets.QComboBox()
        self._cmb_fresnel_mode.addItem("Adaptive", userData="adaptive")
        self._cmb_fresnel_mode.addItem("Manual", userData="manual")
        self._set_combo_by_data(
            self._cmb_fresnel_mode, self._settings.value("plot/fresnel_mode", "adaptive")
        )
        self._cmb_fresnel_mode.currentIndexChanged.connect(self._on_fresnel_mode_changed)
        g5.addWidget(self._w_lbl_fresnel_mode, r, 0)
        g5.addWidget(self._cmb_fresnel_mode, r, 1)
        r += 1

        self._lbl_fresnel_k = QtWidgets.QLabel("")
        self._w_lbl_fresnel_k = self._label_with_info(self._lbl_fresnel_k, "fresnel_k")
        self._spin_fresnel_k = QtWidgets.QDoubleSpinBox()
        self._spin_fresnel_k.setDecimals(3)
        self._spin_fresnel_k.setRange(0.05, 1.50)
        self._spin_fresnel_k.setSingleStep(0.05)
        self._spin_fresnel_k.setValue(float(self._settings.value("plot/fresnel_k", 0.60)))
        g5.addWidget(self._w_lbl_fresnel_k, r, 0)
        g5.addWidget(self._spin_fresnel_k, r, 1)
        r += 1

        self._lbl_hmax = QtWidgets.QLabel("")
        self._w_lbl_hmax = self._label_with_info(self._lbl_hmax, "hmax")
        self._spin_hmax = QtWidgets.QDoubleSpinBox()
        self._spin_hmax.setRange(10, 100000)
        self._spin_hmax.setValue(float(self._settings.value("plot/hmax_m", 1500)))

        self._lbl_hstep = QtWidgets.QLabel("")
        self._w_lbl_hstep = self._label_with_info(self._lbl_hstep, "hstep")
        self._spin_hstep = QtWidgets.QDoubleSpinBox()
        self._spin_hstep.setRange(1, 1000)
        self._spin_hstep.setValue(float(self._settings.value("plot/hstep_m", 10)))
        self._spin_hstep.setMinimumWidth(120)

        self._lbl_xmax = QtWidgets.QLabel("")
        self._w_lbl_xmax = self._label_with_info(self._lbl_xmax, "xmax")
        self._spin_xmax = QtWidgets.QDoubleSpinBox()
        self._spin_xmax.setRange(0.1, 50000.0)
        self._spin_xmax.setDecimals(1)
        self._spin_xmax.setValue(float(self._settings.value("plot/xmax_km", 300)))

        # Move Fresnel controls into Path/Trace group (append at end)
        # NOTE: re-parenting is best-effort; UI skeleton (split/plot) must always be built.
        # IMPORTANT: scenario selector is defined in Mission Presets block and must remain a single source of truth.

        try:
            path_grid = getattr(self, "_path_grid", None)
            pr = int(getattr(self, "_path_row_end", 0))
            if path_grid is not None:
                path_grid.addWidget(self._w_lbl_fresnel_mode, pr, 0); path_grid.addWidget(self._cmb_fresnel_mode, pr, 1); pr += 1
                path_grid.addWidget(self._w_lbl_fresnel_k, pr, 0); path_grid.addWidget(self._spin_fresnel_k, pr, 1); pr += 1
                path_grid.addWidget(self._w_lbl_hmax, pr, 0); path_grid.addWidget(self._spin_hmax, pr, 1); pr += 1
                path_grid.addWidget(self._w_lbl_hstep, pr, 0); path_grid.addWidget(self._spin_hstep, pr, 1); pr += 1
                path_grid.addWidget(self._w_lbl_xmax, pr, 0); path_grid.addWidget(self._spin_xmax, pr, 1); pr += 1
                self._path_row_end = pr
        except Exception:
            pass

        scroll = QtWidgets.QScrollArea(); scroll.setWidgetResizable(True); scroll.setWidget(self._params_w)

        # UX Sprint2.11.06: make left-panel data fields as wide as in "Трасса" (fill column)
        try:
            for _cls in (QtWidgets.QComboBox, QtWidgets.QSpinBox, QtWidgets.QDoubleSpinBox, QtWidgets.QLineEdit):
                for _w in left.findChildren(_cls):
                    try:
                        _sp = _w.sizePolicy()
                        _sp.setHorizontalPolicy(QtWidgets.QSizePolicy.Expanding)
                        _w.setSizePolicy(_sp)
                        if FIELD_MAX_W:
                            _w.setMaximumWidth(FIELD_MAX_W)
                    except Exception:
                        pass
        except Exception:
            pass

        left_lay.addWidget(scroll, 1)

        # === Actions (explicit Apply / Calculate) ===
        actions = QtWidgets.QWidget()
        actions_lay = QtWidgets.QHBoxLayout(actions)
        actions_lay.setContentsMargins(0, 6, 0, 0)
        actions_lay.setSpacing(8)

        self._btn_apply = QtWidgets.QPushButton(self._i18n.t("preset_apply"))
        self._btn_apply.clicked.connect(self._on_apply_clicked)

        self._btn_run = QtWidgets.QPushButton(self._i18n.t("btn_run"))
        self._btn_run.clicked.connect(self.run_calc)

        actions_lay.addWidget(self._btn_apply, 1)
        actions_lay.addWidget(self._btn_run, 1)
        left_lay.addWidget(actions, 0)
        self._split.addWidget(left)

        # Right container (plot created later)
        right = QtWidgets.QWidget()
        right_lay = QtWidgets.QVBoxLayout(right); right_lay.setContentsMargins(0, 0, 0, 0)
        from .graph import SafeViewBox
        self._plot = pg.PlotWidget(viewBox=SafeViewBox())
        right_lay.addWidget(self._plot, 1)
        self._split.addWidget(right)
        self._split.setStretchFactor(1, 1)

        # Sync losses
        for w in [self._spin_freq, self._cmb_losses_mode, self._spin_loss_total, self._cmb_cable,
                  self._spin_cable_len, self._spin_conn_n, self._spin_loss_vswr, self._spin_loss_extra]:
            try:
                w.valueChanged.connect(lambda *_: self._sync_losses())
            except Exception:
                pass
            try:
                w.currentIndexChanged.connect(lambda *_: self._sync_losses())
            except Exception:
                pass

        # Ensure Fresnel UI reflects current fade scenario (safe during init)
        self._update_fresnel_mode_ui()

        self._update_losses_mode_ui()
        self._sync_losses()

        # Sprint2.13.18: keep the plot responsive — auto-apply light redraw on edits.
        # (Table/results stay manual via "Расчёт".)
        self._bind_live_plot_autoupdate()

    def _build_plot(self):
        # Graph is separated into kashka.graph.pg_controller
        if not hasattr(self, '_graph') or self._graph is None:
            from ..graph.pg_controller import GraphController
            self._graph = GraphController(self._plot, get_params=self._get_graph_params, i18n=self._i18n)
        self._graph.build()

    def _build_dock(self):
        self._dock_ctl = ResultsDockController(self)
        self._dock_ctl.build()

    def _losses_total_db(self) -> float:
        mode = str(self._cmb_losses_mode.currentData() or "simple")
        cable = str(self._cmb_cable.currentData() or self._cmb_cable.currentText())
        return float(
            total_losses_db(
                mode=mode,
                total_db=float(self._spin_loss_total.value()),
                freq_mhz=float(self._spin_freq.value()),
                cable_key=cable,
                cable_len_m=float(self._spin_cable_len.value()),
                conn_n=int(self._spin_conn_n.value()),
                extra_db=float(self._spin_loss_extra.value()),
                vswr=float(getattr(self, '_spin_loss_vswr', self._spin_loss_total).value()),
            )
        )

    def _build_compare_dock(self):
        self._compare_ctl = CompareDockController(self)
        self._compare_ctl.build()

        # Link left-side product selection with Compare dock.
        # Sprint2.11.05: Product A is locked to left selection; Product B is selectable in the dock.
        try:
            pid = str(self._cmb_product.currentData() or "all")
        except Exception:
            pid = "all"
        try:
            self._compare_ctl.sync_product_a(pid, lock=True)
        except Exception:
            pass

    def _get_graph_params(self) -> GraphParams:
        """Собираем параметры графика в один снимок.

        График не трогает UI напрямую: уменьшаем связность и шанс регрессий.
        """

        try:
            k = float(self._spin_fresnel_k.value())
        except Exception:
            k = float(self._settings.value("plot/fresnel_k", 0.6))

        return GraphParams(
            freq_mhz=float(self._spin_freq.value()),
            h_tx_m=float(self._spin_tx_h.value()),
            h_rx_m=float(self._spin_rx_h.value()),
            pt_dbm=float(self._spin_pt.value()),
            gt_dbi=float(self._spin_gt.value()),
            gr_dbi=float(self._spin_gr.value()),
            pr_req_dbm=float(self._spin_pr_req.value()),
            fade_db=float(self._spin_fade.value()),
            losses_db=float(self._losses_total_db()),
            fresnel_k=float(k),
            hmax_m=float(self._spin_hmax.value()),
            hstep_m=float(self._spin_hstep.value()),
            xmax_km=float(self._spin_xmax.value()),
        )

    def _sync_losses(self):
        mode = str(self._cmb_losses_mode.currentData() or "simple")
        if mode == "detailed":
            # In detailed mode Σ is derived; do not overwrite the manual (simple) value.
            total = self._losses_total_db()
            self._spin_loss_total.blockSignals(True)
            self._spin_loss_total.setValue(float(total))
            self._spin_loss_total.blockSignals(False)
            self._settings.setValue("losses/total_db_calc", float(total))
        else:
            # Simple mode: user controls Σ directly.
            self._settings.setValue("losses/total_db", float(self._spin_loss_total.value()))
        self._settings.setValue("losses/mode", mode)
        self._settings.setValue("losses/cable", str(self._cmb_cable.currentData()))
        self._settings.setValue("losses/cable_len_m", float(self._spin_cable_len.value()))
        self._settings.setValue("losses/conn_n", int(self._spin_conn_n.value()))
        try:
            self._settings.setValue("losses/vswr", float(self._spin_loss_vswr.value()))
        except Exception:
            pass
        self._settings.setValue("losses/extra_db", float(self._spin_loss_extra.value()))


    def _sync_prreq_auto(self) -> None:
        """Wire NF/SNRreq/BW into Prreq when AUTO mode is selected."""
        try:
            mode = str(self._cmb_prreq_mode.currentData() or "manual")
        except Exception:
            mode = str(self._settings.value("input/prreq_mode", "manual"))

        mode = (mode or "manual").strip().lower()
        self._settings.setValue("input/prreq_mode", mode)

        if mode != "auto":
            try:
                self._spin_pr_req.setEnabled(True)
            except Exception:
                pass
            return

        try:
            bw_mhz = float(getattr(self, "_spin_bw").value())
            nf_db = float(getattr(self, "_spin_nf").value())
            snr_db = float(getattr(self, "_spin_snrreq").value())
        except Exception:
            return

        if bw_mhz <= 0.0:
            return

        pr = pr_req_dbm_from_bw_nf_snr(float(bw_mhz) * 1e6, float(nf_db), float(snr_db))
        try:
            self._spin_pr_req.blockSignals(True)
            self._spin_pr_req.setValue(float(pr))
        finally:
            try:
                self._spin_pr_req.blockSignals(False)
            except Exception:
                pass
        try:
            self._spin_pr_req.setEnabled(False)
        except Exception:
            pass

        try:
            self._settings.setValue("input/bw_mhz", float(bw_mhz))
            self._settings.setValue("input/nf_db", float(nf_db))
            self._settings.setValue("input/snrreq_db", float(snr_db))
        except Exception:
            pass


    def _update_los(self) -> None:
        """Update LOS (radio horizon) field in km.

        Uses effective Earth radius factor k (same as Fresnel k-factor input).
        Safe to call during init; failures leave placeholder.
        """
        try:
            h_tx = float(self._spin_tx_h.value())
            h_rx = float(self._spin_rx_h.value())
        except Exception:
            try:
                self._edit_los.setText("")
            except Exception:
                pass
            return

        try:
            k = float(getattr(self, "_spin_kfactor", None).value()) if getattr(self, "_spin_kfactor", None) is not None else 1.0
        except Exception:
            k = 1.0
        if (not math.isfinite(float(k))) or float(k) <= 0.0:
            k = 1.0
        re_m = 6371000.0 * float(k)

        def horizon_m(h_m: float) -> float:
            if h_m <= 0.0:
                return 0.0
            return math.sqrt(2.0 * re_m * h_m)

        try:
            los_km = (horizon_m(h_tx) + horizon_m(h_rx)) / 1000.0
            if not math.isfinite(los_km):
                raise ValueError("LOS not finite")
            self._edit_los.setText(f"{los_km:.2f}")
        except Exception:
            try:
                self._edit_los.setText("")
            except Exception:
                pass


    def _update_losses_mode_ui(self):
        new_mode = str(self._cmb_losses_mode.currentData() or "simple")
        old_mode = str(getattr(self, "_last_losses_mode", new_mode))
        detailed = (new_mode == "detailed")
        for w in [
            self._w_lbl_cable_type, self._cmb_cable,
            self._w_lbl_cable_len, self._spin_cable_len,
            self._lbl_conn_n, self._spin_conn_n,
            self._w_lbl_loss_vswr, self._spin_loss_vswr,
            self._lbl_loss_extra, self._spin_loss_extra,
        ]:
            w.setVisible(detailed)
        # UX: in detailed mode Σ is computed and therefore read-only.
        try:
            self._spin_loss_total.setEnabled(not detailed)
        except Exception:
            pass

        # Preserve manual Σ-losses when switching modes.
        try:
            if old_mode != new_mode:
                if old_mode == "simple" and new_mode == "detailed":
                    # cache user's manual Σ before switching to computed mode
                    self._settings.setValue("losses/total_db", float(self._spin_loss_total.value()))
                if old_mode == "detailed" and new_mode == "simple":
                    # restore cached manual Σ
                    v = float(self._settings.value("losses/total_db", float(self._spin_loss_total.value())))
                    self._spin_loss_total.blockSignals(True)
                    self._spin_loss_total.setValue(float(v))
                    self._spin_loss_total.blockSignals(False)
        except Exception:
            pass

        self._last_losses_mode = new_mode
        self._sync_losses()


    # --- Mission presets (UI convenience) ---

    def _refresh_product_combo(self, initial: bool = False) -> None:
        """Rebuild product combo items.

        Product selection is UI-only. It never changes math automatically.
        """
        if not hasattr(self, "_cmb_product"):
            return

        current_id = "all"
        try:
            current_id = str(self._cmb_product.currentData() or "all")
        except Exception:
            pass
        if initial:
            try:
                current_id = str(self._settings.value("presets/product_id", "all"))
            except Exception:
                pass

        blocker = QtCore.QSignalBlocker(self._cmb_product)
        self._cmb_product.clear()
        for pr in list_products():
            pid = str(pr.get("id"))
            name = pr.get("name_ru") if self._i18n.lang == I18N.RU else pr.get("name_en")
            self._cmb_product.addItem(str(name), pid)
        del blocker

        _set_combo_by_data(self._cmb_product, current_id)

    def _on_product_changed(self) -> None:
        if getattr(self, "_ui_building", False):
            return
        try:
            pid = str(self._cmb_product.currentData() or "all")
        except Exception:
            pid = "all"
        try:
            self._settings.setValue("presets/product_id", pid)
        except Exception:
            pass
        try:
            self._refresh_presets_combo()
        except Exception:
            pass
        try:
            self._update_product_passport()
        except Exception:
            pass

        # Keep Compare dock in sync with selected product.
        try:
            if getattr(self, '_compare_ctl', None) is not None:
                self._compare_ctl.sync_product_a(pid, lock=True)
        except Exception:
            pass

    def _apply_product_defaults(self) -> None:
        """Apply product defaults by selecting a deterministic default preset.

        No auto-run: we only apply values (same as applying a preset).
        """
        try:
            product = str(self._cmb_product.currentData() or "all")
        except Exception:
            product = "all"
        try:
            scenario = str(self._cmb_scenario.currentData() or "all")
        except Exception:
            scenario = "all"

        default_id = get_default_preset_id(product, scenario)
        if not default_id:
            try:
                self.statusBar().showMessage(self._i18n.t("product_msg_no_default"), 6000)
            except Exception:
                pass
            return

        try:
            _set_combo_by_data(self._cmb_preset, default_id)
        except Exception:
            pass

        try:
            # Apply selected preset values (keeps UI/table/export consistent).
            self._apply_selected_preset()
        except Exception:
            pass

        try:
            # Status line only.
            name = None
            p = get_preset(default_id)
            if p is not None:
                name = p.get("name_ru") if self._i18n.lang == I18N.RU else p.get("name_en")
            if not name:
                name = default_id
            self.statusBar().showMessage(self._i18n.t("product_msg_applied").format(name=name), 6000)
        except Exception:
            pass

    def _update_product_passport(self) -> None:
        """Show passport constraints + derived preset facts (operator hint).

        Passport source of truth: kashka/data/product_passports.json.
        Preset facts are shown as a secondary line (how many presets exist + which default).
        """
        if not hasattr(self, "_lbl_product_passport"):
            return
        try:
            product = str(self._cmb_product.currentData() or "all")
        except Exception:
            product = "all"
        try:
            scenario = str(self._cmb_scenario.currentData() or "all")
        except Exception:
            scenario = "all"

        # 1) Passport (source of truth)
        pp = None
        try:
            pid = str(product or "").strip().lower()
            if pid not in ("", "all", "__all__", "generic"):
                if getattr(self, "_product_passports_cache", None) is None:
                    p = Path(__file__).resolve().parent.parent / "data" / "product_passports.json"
                    self._product_passports_cache = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
                if isinstance(self._product_passports_cache, dict):
                    pp = self._product_passports_cache.get(pid)
        except Exception:
            pp = None

        head = "Паспорт: " if self._i18n.lang == I18N.RU else "Passport: "
        if not pp:
            line = head + ("—" if self._i18n.lang == I18N.RU else "—")
        else:
            title = pp.get("title") or product
            incomplete = bool(pp.get("incomplete"))
            fmin = pp.get("freq_min_mhz")
            fmax = pp.get("freq_max_mhz")
            pt = pp.get("max_pt_dbm")
            rx = pp.get("rx_sens_dbm")

            parts = [str(title)]
            if incomplete:
                parts.append("(черновик)" if self._i18n.lang == I18N.RU else "(draft)")
            try:
                if fmin is not None and fmax is not None:
                    if abs(float(fmin) - float(fmax)) < 1e-6:
                        parts.append(f"f={float(fmin):g} MHz")
                    else:
                        parts.append(f"f={float(fmin):g}…{float(fmax):g} MHz")
            except Exception:
                pass
            try:
                if pt is not None:
                    parts.append(f"Ptx≤{float(pt):g} dBm")
            except Exception:
                pass
            try:
                if rx is not None:
                    parts.append(f"RxSens≈{float(rx):g} dBm")
            except Exception:
                pass

            line = head + "; ".join(parts)

        # 2) Derived preset facts (secondary)
        try:
            facts = get_product_facts(product, scenario)
        except Exception:
            facts = {}

        n = facts.get("presets_n")
        dname = facts.get("default_preset_name_ru") if self._i18n.lang == I18N.RU else facts.get("default_preset_name_en")

        try:
            pfx = "Пресеты" if self._i18n.lang == I18N.RU else "Presets"
            line += "\n" + f"{pfx}: {int(n)}"
        except Exception:
            pass
        if dname:
            line += "; " + ("Дефолт" if self._i18n.lang == I18N.RU else "Default") + ": " + str(dname)

        try:
            self._lbl_product_passport.setText(line)
        except Exception:
            pass

    def _refresh_scenario_combo(self, initial: bool = False) -> None:
        """Rebuild scenario combo items according to current language."""
        if not hasattr(self, "_cmb_scenario"):
            return
        current_id = "all"
        try:
            current_id = str(self._cmb_scenario.currentData() or "all")
        except Exception:
            pass
        if initial:
            try:
                # Default scenario: A2G ("БВС - Земля"). Operator can override via UI; value is persisted.
                current_id = str(self._settings.value("presets/scenario_id", "a2g"))
            except Exception:
                pass

        blocker = QtCore.QSignalBlocker(self._cmb_scenario)
        self._cmb_scenario.clear()
        self._cmb_scenario.addItem(self._i18n.t("scenario_all"), "all")
        self._cmb_scenario.addItem(self._i18n.t("scenario_g2g"), "g2g")
        self._cmb_scenario.addItem(self._i18n.t("scenario_a2g"), "a2g")
        self._cmb_scenario.addItem(self._i18n.t("scenario_a2a"), "a2a")
        del blocker

        _set_combo_by_data(self._cmb_scenario, current_id)

        try:
            self._apply_scenario_semantics(current_id)
        except Exception:
            pass

    def _on_scenario_changed(self) -> None:
        if getattr(self, "_ui_building", False):
            return
        try:
            sid = str(self._cmb_scenario.currentData() or "all")
        except Exception:
            sid = "all"
        try:
            self._settings.setValue("presets/scenario_id", sid)
        except Exception:
            pass
        try:
            self._apply_scenario_semantics(sid)
        except Exception:
            pass
        try:
            self._refresh_presets_combo()
        except Exception:
            pass
        try:
            self._update_product_passport()
        except Exception:
            pass

        # Keep Compare dock in sync with selected product.
        try:
            if getattr(self, '_compare_ctl', None) is not None:
                self._compare_ctl.sync_product_a(pid, lock=True)
        except Exception:
            pass

    def _apply_scenario_semantics(self, sid: str) -> None:
        """Scenario-as-mode: make height fields unambiguous (operator UI only)."""
        try:
            sid = str(sid or "all").lower().strip()
        except Exception:
            sid = "all"
        key_tx = "lbl_tx_h"
        key_rx = "lbl_rx_h"
        if sid == "g2g":
            key_tx, key_rx = "lbl_tx_h_g2g", "lbl_rx_h_g2g"
        elif sid == "a2g":
            key_tx, key_rx = "lbl_tx_h_a2g", "lbl_rx_h_a2g"
        elif sid == "a2a":
            key_tx, key_rx = "lbl_tx_h_a2a", "lbl_rx_h_a2a"
        try:
            if hasattr(self, "_lbl_tx_h"):
                self._lbl_tx_h.setText(self._i18n.t(key_tx))
            if hasattr(self, "_lbl_rx_h"):
                self._lbl_rx_h.setText(self._i18n.t(key_rx))
        except Exception:
            pass

    def _refresh_presets_combo(self, initial: bool = False) -> None:
        """Rebuild presets combo items according to current language."""
        if not hasattr(self, "_cmb_preset"):
            return
        current_id = "__none__"
        try:
            current_id = str(self._cmb_preset.currentData() or "__none__")
        except Exception:
            pass
        if initial:
            try:
                current_id = str(self._settings.value("presets/last_id", "__none__"))
            except Exception:
                pass

        # rebuild
        blocker = QtCore.QSignalBlocker(self._cmb_preset)
        self._cmb_preset.clear()
        self._cmb_preset.addItem(self._i18n.t("preset_none"), "__none__")
        scenario = None
        try:
            scenario = str(self._cmb_scenario.currentData() or "all")
        except Exception:
            scenario = None

        product = None
        try:
            product = str(self._cmb_product.currentData() or "all")
        except Exception:
            product = None

        for p in list_presets(scenario=scenario, product=product):
            name = p.get("name_ru") if self._i18n.lang == I18N.RU else p.get("name_en")
            self._cmb_preset.addItem(str(name), str(p.get("id")))
        del blocker

        _set_combo_by_data(self._cmb_preset, current_id)

    
    def _on_run_clicked(self) -> None:
        """Run button handler (UI contract)."""
        try:
            self.run_calc()
        except Exception:
            try:
                self.statusBar().showMessage(self._i18n.t("msg_fail") + "run failed", 6000)
            except Exception:
                pass

    def _on_reset_clicked(self) -> None:
        """Reset to defaults via first mission preset + reset view/layout."""
        try:
            # Select first preset as deterministic "defaults"
            if hasattr(self, "_cmb_preset"):
                try:
                    self._cmb_preset.setCurrentIndex(1 if self._cmb_preset.count() > 1 else 0)
                except Exception:
                    pass
            # Apply selected preset values
            if hasattr(self, "_apply_selected_preset"):
                try:
                    self._apply_selected_preset()
                except Exception:
                    pass
            # Reset view/layout (best-effort)
            if hasattr(self, "_reset_view"):
                try:
                    self._reset_view()
                except Exception:
                    pass
            if hasattr(self, "_reset_layout"):
                try:
                    self._reset_layout()
                except Exception:
                    pass
            # Recalculate to reflect defaults
            try:
                self.run_calc()
            except Exception:
                pass
        except Exception:
            pass

    def _on_preset_changed(self) -> None:
        if getattr(self, "_ui_building", False):
            return
        try:
            pid = str(self._cmb_preset.currentData() or "__none__")
        except Exception:
            pid = "__none__"
        try:
            self._settings.setValue("presets/last_id", pid)
        except Exception:
            pass

        # Preview only (no auto-apply/run): show what will change when user clicks Apply
        try:
            self._update_preset_preview(pid)
        except Exception:
            pass


    def _update_preset_preview(self, preset_id: str) -> None:
        if not hasattr(self, "_lbl_preset_preview") or self._lbl_preset_preview is None:
            return
        pid = str(preset_id or "__none__")
        if pid == "__none__":
            self._lbl_preset_preview.setText(self._i18n.t("preset_preview_none"))
            return
        p = get_preset(pid)
        if not p:
            self._lbl_preset_preview.setText(self._i18n.t("preset_preview_none"))
            return
        try:
            v = dict(p.get("values") or {})
        except Exception:
            v = {}

        items: list[str] = []
        try:
            if "freq_mhz" in v and v["freq_mhz"] is not None:
                items.append(f"f={float(v['freq_mhz']):.0f} MHz")
        except Exception:
            pass
        try:
            if "x_km" in v and v["x_km"] is not None:
                items.append(f"x={float(v['x_km']):.1f} km")
        except Exception:
            pass
        try:
            if "h_tx_m" in v and v["h_tx_m"] is not None:
                items.append(f"hTx={float(v['h_tx_m']):.0f} m")
        except Exception:
            pass
        try:
            if "h_rx_m" in v and v["h_rx_m"] is not None:
                items.append(f"hRx={float(v['h_rx_m']):.0f} m")
        except Exception:
            pass
        try:
            if "fade_scenario" in v and v["fade_scenario"] is not None:
                items.append(f"M={str(v['fade_scenario'])} dB")
            elif "fade_db" in v and v["fade_db"] is not None:
                items.append(f"M={float(v['fade_db']):.0f} dB")
        except Exception:
            pass
        try:
            if "losses_mode" in v and v["losses_mode"] is not None:
                lm = str(v["losses_mode"]).strip().lower()
                if lm == "simple":
                    items.append(self._i18n.t("loss_mode_simple"))
                elif lm == "detailed":
                    items.append(self._i18n.t("loss_mode_detailed"))
                else:
                    items.append(f"losses={lm}")
        except Exception:
            pass
        try:
            if "pr_req_dbm" in v and v["pr_req_dbm"] is not None:
                items.append(f"Prreq={float(v['pr_req_dbm']):.0f} dBm")
        except Exception:
            pass

        summary = ", ".join(items) if items else "—"
        try:
            self._lbl_preset_preview.setText(self._i18n.t("preset_preview").format(items=summary))
        except Exception:
            self._lbl_preset_preview.setText(summary)

    def _apply_selected_preset(self) -> None:
        try:
            pid = str(self._cmb_preset.currentData() or "__none__")
        except Exception:
            pid = "__none__"
        if pid == "__none__":
            self.statusBar().showMessage(self._i18n.t("preset_msg_none"), 2500)
            return
        p = get_preset(pid)
        if not p:
            self.statusBar().showMessage(self._i18n.t("msg_fail") + "preset not found", 4500)
            return
        # Scenario-as-mode: preset may force scenario semantics (operator labels only)
        try:
            psid = str(p.get("scenario") or "").lower().strip()
        except Exception:
            psid = ""
        if psid in ("g2g", "a2g", "a2a"):
            try:
                if hasattr(self, "_cmb_scenario"):
                    blocker = QtCore.QSignalBlocker(self._cmb_scenario)
                    _set_combo_by_data(self._cmb_scenario, psid)
                    del blocker
            except Exception:
                pass
            try:
                self._settings.setValue("presets/scenario_id", psid)
            except Exception:
                pass
            try:
                self._apply_scenario_semantics(psid)
            except Exception:
                pass
            try:
                self._refresh_presets_combo()
                _set_combo_by_data(self._cmb_preset, pid)
            except Exception:
                pass
        values = dict(p.get("values") or {})
        self._apply_preset_values(values)
        self.statusBar().showMessage(self._i18n.t("preset_msg_applied").format(name=self._cmb_preset.currentText()), 2500)

        return

    def _apply_selected_preset_and_run(self) -> None:
        """Apply selected preset values and run calculation (explicit user action)."""
        try:
            self._apply_selected_preset()
        except Exception:
            return
        # Run only on explicit click; selection changes do not trigger calc.
        try:
            if getattr(self, "_ui_building", False) or getattr(self, "_applying_preset", False):
                return
            self.run_calc()
        except Exception:
            pass

    def _run_calc_from_preset(self) -> None:
        if self._ui_building or self._applying_preset:
            return
        try:
            self.run_calc()
        except Exception:
            pass

    def _apply_preset_values(self, values: dict) -> None:
        """Apply preset values to UI widgets, without triggering auto-calculation."""
        self._applying_preset = True
        try:
            blockers = []
            for attr in [
                "_spin_freq", "_spin_dist", "_spin_tx_h", "_spin_rx_h",
                "_spin_pt", "_spin_tx_amp", "_spin_gt", "_spin_gr",
                "_spin_pr_req", "_spin_bw", "_spin_fade", "_spin_nf", "_spin_snrreq",
                "_spin_vswr", "_spin_kfactor",
                "_spin_loss_total", "_spin_cable_len", "_spin_conn_n", "_spin_loss_vswr", "_spin_loss_extra",
                "_spin_fresnel_k", "_spin_hmax", "_spin_hstep", "_spin_xmax",
            ]:
                w = getattr(self, attr, None)
                if w is not None:
                    blockers.append(QtCore.QSignalBlocker(w))
            for attr in ["_cmb_mod", "_cmb_fade", "_cmb_fresnel_mode", "_cmb_losses_mode", "_cmb_cable", "_cmb_prreq_mode"]:
                w = getattr(self, attr, None)
                if w is not None:
                    blockers.append(QtCore.QSignalBlocker(w))
            if hasattr(self, "_cmb_medium"):
                blockers.append(QtCore.QSignalBlocker(self._cmb_medium))

            # Core numeric inputs
            if "freq_mhz" in values:
                self._spin_freq.setValue(float(values["freq_mhz"]))
            if "x_km" in values:
                self._spin_dist.setValue(float(values["x_km"]))
            if "h_tx_m" in values:
                self._spin_tx_h.setValue(float(values["h_tx_m"]))
            if "h_rx_m" in values:
                self._spin_rx_h.setValue(float(values["h_rx_m"]))

            # Propagation model (optional)
            if "propagation_model" in values and hasattr(self, "_cmb_medium"):
                try:
                    pm = str(values.get("propagation_model"))
                    up = pm.upper()
                    if up == "HATA" or up == "OKUMURA_HATA":
                        pm = PropagationModel.HATA_URBAN.value
                    elif "HATA_SUB" in up:
                        pm = PropagationModel.HATA_SUBURBAN.value
                    elif "HATA_RUR" in up or "OPEN" in up or up == "RURAL":
                        pm = PropagationModel.HATA_RURAL.value
                    elif "HATA_URB" in up:
                        pm = PropagationModel.HATA_URBAN.value
                    _set_combo_by_data(self._cmb_medium, pm)
                except Exception:
                    pass
            if "pt_dbm" in values:
                self._spin_pt.setValue(float(values["pt_dbm"]))
            if "gt_dbi" in values:
                self._spin_gt.setValue(float(values["gt_dbi"]))
            if "gr_dbi" in values:
                self._spin_gr.setValue(float(values["gr_dbi"]))
            if "pr_req_dbm" in values:
                self._spin_pr_req.setValue(float(values["pr_req_dbm"]))

            if "bw_mhz" in values and hasattr(self, "_spin_bw"):
                try:
                    self._spin_bw.setValue(float(values["bw_mhz"]))
                except Exception:
                    pass
            if "prreq_mode" in values and hasattr(self, "_cmb_prreq_mode"):
                try:
                    _set_combo_by_data(self._cmb_prreq_mode, str(values["prreq_mode"]))
                except Exception:
                    pass

            # TX power mode (Ptx_PA vs Tx amp gain)
            if "use_ptx_pa" in values and hasattr(self, "_chk_use_ptx_pa"):
                try:
                    self._chk_use_ptx_pa.setChecked(bool(values["use_ptx_pa"]))
                except Exception:
                    pass
            if hasattr(self, "_update_tx_power_mode"):
                try:
                    self._update_tx_power_mode()
                except Exception:
                    pass
            if bool(getattr(self, "_chk_use_ptx_pa", None).isChecked()) if hasattr(self, "_chk_use_ptx_pa") else False:
                if "ptx_pa_dbm" in values:
                    self._spin_tx_amp.setValue(float(values["ptx_pa_dbm"]))
            else:
                if "tx_amp_db" in values:
                    self._spin_tx_amp.setValue(float(values["tx_amp_db"]))

            # Threshold/scenario
            if "fade_db" in values:
                self._spin_fade.setValue(float(values["fade_db"]))
            if "fade_scenario" in values:
                scn = str(values["fade_scenario"])
                if scn in ("10.0", "15.0", "20.0"):
                    self._spin_fade.setValue(float(scn))
                # custom: keep fade_db as set above
            try:
                self._sync_fade_combo_from_spin()
            except Exception:
                pass

            if "nf_db" in values and hasattr(self, "_spin_nf"):
                self._spin_nf.setValue(float(values["nf_db"]))
            if "snrreq_db" in values and hasattr(self, "_spin_snrreq"):
                self._spin_snrreq.setValue(float(values["snrreq_db"]))
            if "vswr" in values and hasattr(self, "_spin_vswr"):
                self._spin_vswr.setValue(float(values["vswr"]))
            if ("kfactor" in values or "earth_k_factor" in values) and hasattr(self, "_spin_kfactor"):
                v = values.get("kfactor", values.get("earth_k_factor"))
                self._spin_kfactor.setValue(float(v))

            try:
                # Ensure Prreq/UI state is consistent after applying BW/NF/SNRreq and mode.
                self._sync_prreq_auto()
            except Exception:
                pass

            if "modulation" in values and hasattr(self, "_cmb_mod"):
                _set_combo_by_data(self._cmb_mod, str(values["modulation"]))

            # Losses UI
            if "losses_mode" in values and hasattr(self, "_cmb_losses_mode"):
                _set_combo_by_data(self._cmb_losses_mode, str(values["losses_mode"]))
            if "losses_total_db" in values and hasattr(self, "_spin_loss_total"):
                self._spin_loss_total.setValue(float(values["losses_total_db"]))
            if "cable" in values and hasattr(self, "_cmb_cable"):
                _set_combo_by_data(self._cmb_cable, str(values["cable"]))
            if "cable_len_m" in values and hasattr(self, "_spin_cable_len"):
                self._spin_cable_len.setValue(float(values["cable_len_m"]))
            if "conn_n" in values and hasattr(self, "_spin_conn_n"):
                self._spin_conn_n.setValue(int(values["conn_n"]))
            if "vswr" in values and hasattr(self, "_spin_loss_vswr"):
                self._spin_loss_vswr.setValue(float(values["vswr"]))
            if "extra_db" in values and hasattr(self, "_spin_loss_extra"):
                self._spin_loss_extra.setValue(float(values["extra_db"]))
            try:
                self._update_losses_mode_ui()
            except Exception:
                try:
                    self._sync_losses()
                except Exception:
                    pass

            # Fresnel/plot
            if "fresnel_mode" in values and hasattr(self, "_cmb_fresnel_mode"):
                _set_combo_by_data(self._cmb_fresnel_mode, str(values["fresnel_mode"]))
            if "fresnel_k" in values and hasattr(self, "_spin_fresnel_k"):
                self._spin_fresnel_k.setValue(float(values["fresnel_k"]))
            try:
                self._update_fresnel_mode_ui()
            except Exception:
                pass

            if "hmax_m" in values:
                self._spin_hmax.setValue(float(values["hmax_m"]))
            if "hstep_m" in values:
                self._spin_hstep.setValue(float(values["hstep_m"]))
            if "xmax_km" in values:
                self._spin_xmax.setValue(float(values["xmax_km"]))

        finally:
            self._applying_preset = False

    def _sync_fade_combo_from_spin(self):
        # Ensure combo reflects current fade margin value (supports custom)
        v = float(self._spin_fade.value())
        known = [10.0, 15.0, 20.0]
        # update Custom label
        custom_idx = self._cmb_fade.findData(None)
        if custom_idx >= 0:
            self._cmb_fade.setItemText(custom_idx, self._i18n.t("fade_custom").format(v=v))
        # select appropriate
        if v in known:
            idx = self._cmb_fade.findData(v)
            if idx >= 0:
                self._cmb_fade.setCurrentIndex(idx)
        else:
            if custom_idx >= 0:
                self._cmb_fade.setCurrentIndex(custom_idx)

    def _on_fade_scn_changed(self):
        if getattr(self, "_ui_building", False):
            return
        try:
            data = self._cmb_fade.currentData()
        except Exception:
            return
        if data is None:
            # Custom
            val, ok = QtWidgets.QInputDialog.getDouble(
                self, self._i18n.t("fade_custom_title"),
                self._i18n.t("fade_custom_prompt"),
                float(self._spin_fade.value()), 0.0, 60.0, 1
            )
            if ok:
                self._spin_fade.setValue(float(val))
            self._sync_fade_combo_from_spin()
        else:
            self._spin_fade.setValue(float(data))
            self._spin_fade.setVisible(False)
        # Adaptive Fresnel depends on M
        self._update_fresnel_mode_ui()
        # No auto-calc here. User decides via Apply/Calculate buttons.
        self._mark_pending_changes()

    def _adaptive_fresnel_k_from_fade(self) -> float:
        # Core-owned heuristic (kept here as a thin delegate to avoid logic drift).
        from ..core.rf import adaptive_fresnel_k_from_fade

        return adaptive_fresnel_k_from_fade(float(self._spin_fade.value()))

    def _on_fresnel_mode_changed(self):
        self._update_fresnel_mode_ui()
        # No auto-calc here. User decides via Apply/Calculate buttons.
        self._mark_pending_changes()

    def _update_fresnel_mode_ui(self):
        if not hasattr(self, "_cmb_fresnel_mode") or not hasattr(self, "_spin_fresnel_k"):
            return
        try:
            mode = str(self._cmb_fresnel_mode.currentData())
        except Exception:
            return
        if mode == "adaptive":
            self._spin_fresnel_k.setEnabled(False)
            self._spin_fresnel_k.setValue(self._adaptive_fresnel_k_from_fade())
        else:
            self._spin_fresnel_k.setEnabled(True)

    def _rebuild_curves(self) -> float:
        return self._graph.rebuild_curves()

    def _init_validation_map(self) -> None:
        """Map logical fields to widgets for non-modal validation highlighting."""
        self._val_error_css = "border: 1px solid #b00020;"
        self._val_warn_css = "border: 1px solid #d98c00;"
        self._val_widgets = {
            "freq_mhz": getattr(self, "_spin_freq", None),
            "pt_dbm": getattr(self, "_spin_pt", None),
            "tx_amp_db": getattr(self, "_spin_tx_amp", None),
            "x_km": getattr(self, "_spin_dist", None),
            "h_tx_m": getattr(self, "_spin_tx_h", None),
            "h_rx_m": getattr(self, "_spin_rx_h", None),
            "propagation_model": getattr(self, "_cmb_medium", None),
            "nf_db": getattr(self, "_spin_nf", None),
            "snrreq_db": getattr(self, "_spin_snrreq", None),
            "vswr": getattr(self, "_spin_vswr", None),
            "kfactor": getattr(self, "_spin_kfactor", None),
            "hstep_m": getattr(self, "_spin_hstep", None),
            "hmax_m": getattr(self, "_spin_hmax", None),
            "xmax_km": getattr(self, "_spin_xmax", None),
            "losses_db": getattr(self, "_spin_loss_total", None),
            "fresnel_mode": getattr(self, "_cmb_fresnel_mode", None),
        }
        # Keep original tooltip/style so we can restore after fixes.
        self._val_orig_style = {}
        self._val_orig_tip = {}
        for k, w in self._val_widgets.items():
            if w is None:
                continue
            try:
                self._val_orig_style[k] = w.styleSheet()
            except Exception:
                self._val_orig_style[k] = ""
            try:
                self._val_orig_tip[k] = w.toolTip()
            except Exception:
                self._val_orig_tip[k] = ""

    def _clear_validation_marks(self) -> None:
        if not hasattr(self, "_val_widgets"):
            return
        for k, w in self._val_widgets.items():
            if w is None:
                continue
            try:
                w.setStyleSheet(self._val_orig_style.get(k, ""))
            except Exception:
                pass
            try:
                w.setToolTip(self._val_orig_tip.get(k, w.toolTip()))
            except Exception:
                pass

    def _apply_validation_issues(self, issues) -> None:
        """Highlight fields for errors/warnings and enrich tooltips."""
        self._clear_validation_marks()
        if not hasattr(self, "_val_widgets"):
            return

        for it in issues:
            try:
                field = getattr(it, "field", "")
                sev = getattr(it, "severity", "error")
            except Exception:
                continue
            w = self._val_widgets.get(field)
            if w is None:
                continue

            css = self._val_error_css if sev == "error" else self._val_warn_css
            try:
                w.setStyleSheet(css)
            except Exception:
                pass

            # Tooltip: keep original + append issue text.
            try:
                base = self._val_orig_tip.get(field, w.toolTip())
                msg = it.format(self._i18n) if hasattr(it, "format") else str(it)
                if base:
                    w.setToolTip(base + "\n\n" + msg)
                else:
                    w.setToolTip(msg)
            except Exception:
                pass



    def _update_tx_power_mode(self) -> None:
        """Persist and switch TxAmp ↔ Ptx_PA UI mode (one spinbox)."""
        use_pa = False
        try:
            use_pa = bool(self._chk_use_ptx_pa.isChecked())
        except Exception:
            use_pa = False

        # Save current displayed value into the mode-specific storage
        try:
            v = float(self._spin_tx_amp.value())
        except Exception:
            v = 0.0

        try:
            if use_pa:
                # leaving OFF -> store tx_amp_db
                self._settings.setValue("input/tx_amp_db", v)
                # load ptx_pa_dbm (fallback to pt_dbm)
                v2 = float(self._settings.value("input/ptx_pa_dbm", float(self._settings.value("input/pt_dbm", 30.0))))
                self._spin_tx_amp.setValue(v2)
                self._lbl_tx_amp.setText(self._i18n.t("lbl_ptx_pa"))
            else:
                # leaving ON -> store ptx_pa_dbm
                self._settings.setValue("input/ptx_pa_dbm", v)
                # load tx_amp_db
                v2 = float(self._settings.value("input/tx_amp_db", 0.0))
                self._spin_tx_amp.setValue(v2)
                self._lbl_tx_amp.setText(self._i18n.t("lbl_tx_amp_gain"))
        except Exception:
            pass

        try:
            self._settings.setValue("input/use_ptx_pa", 1 if use_pa else 0)
        except Exception:
            pass

        # Update units + tooltip for the shared spinbox (depends on mode + current language).
        try:
            self._apply_tx_amp_contract()
        except Exception:
            pass


    def _apply_tx_amp_contract(self) -> None:
        """Apply unit/tooltip contract for the shared TxAmp/Ptx_PA spinbox."""
        use_pa = False
        try:
            use_pa = bool(self._chk_use_ptx_pa.isChecked())
        except Exception:
            use_pa = False

        i = getattr(self, "_i18n", None)
        if i is None:
            return

        # Suffix: dB (gain mode) vs dBm (PA mode)
        try:
            self._spin_tx_amp.setSuffix(" " + (i.t("u_dbm") if use_pa else i.t("u_db")))
        except Exception:
            pass

        # Tooltip: mode-aware
        try:
            self._spin_tx_amp.setToolTip(i.t("tip_ptx_pa") if use_pa else i.t("tip_tx_amp_gain"))
        except Exception:
            pass


    def _on_apply_clicked(self, checked: bool = False, *, quiet: bool = False):
        """Light apply: update plot/curves only (no heavy table recalculation)."""
        _ = checked  # QPushButton.clicked emits bool for checkable buttons
        i = self._i18n

        # Clear pending flags (both manual and auto)
        try:
            self._pending_apply = False
            self._pending_msg_shown = False
        except Exception:
            pass

        try:
            st = read_ui_state(self)
            persist_ui_state(self, st)
            self._rebuild_curves()
            try:
                self._graph.set_marker(st.x_km, st.h_rx_m)
            except Exception:
                pass
            if not quiet:
                self.statusBar().showMessage(i.t("msg_apply"), 2500)
        except Exception as e:
            if not quiet:
                self.statusBar().showMessage(str(e), 5000)

    # === Sprint2.13.18: Live plot update on edits (debounced) ===
    def _bind_live_plot_autoupdate(self) -> None:
        """Bind left-panel inputs to a debounced light apply.

        This keeps the plot responsive when user edits inputs, while keeping the
        heavier table/results recalculation manual via "Расчёт".
        """
        if getattr(self, "_auto_apply_bound", False):
            return
        self._auto_apply_bound = True

        root = getattr(self, "_params_w", None)
        if root is None:
            return

        def _safe_connect(obj, signal_name: str):
            try:
                sig = getattr(obj, signal_name, None)
                if sig is None:
                    return
                sig.connect(self._on_any_input_changed)
            except Exception:
                pass

        # Combos
        for w in root.findChildren(QtWidgets.QComboBox):
            _safe_connect(w, "currentIndexChanged")

        # Numeric spinners
        for w in root.findChildren(QtWidgets.QSpinBox):
            _safe_connect(w, "valueChanged")
        for w in root.findChildren(QtWidgets.QDoubleSpinBox):
            _safe_connect(w, "valueChanged")

        # Edits (rare for core calc, but keep behavior consistent)
        for w in root.findChildren(QtWidgets.QLineEdit):
            try:
                w.editingFinished.connect(self._on_any_input_changed)
            except Exception:
                pass

        # Toggles
        for w in root.findChildren(QtWidgets.QCheckBox):
            _safe_connect(w, "stateChanged")
        for w in root.findChildren(QtWidgets.QRadioButton):
            _safe_connect(w, "toggled")

    def _on_any_input_changed(self, *args):
        _ = args
        if getattr(self, "_ui_building", False):
            return
        if getattr(self, "_applying_preset", False):
            return

        try:
            self._pending_apply = True
            if not self._pending_msg_shown:
                self._pending_msg_shown = True
                self.statusBar().showMessage(self._i18n.t("msg_pending"), 2000)
        except Exception:
            pass

        # Debounce: restart timer on every edit.
        try:
            self._auto_apply_timer.start(220)
        except Exception:
            pass

    def _auto_apply_curves(self):
        if getattr(self, "_ui_building", False):
            return
        if not getattr(self, "_pending_apply", False):
            return
        # Quiet apply (no status spam)
        try:
            self._pending_apply = False
            self._pending_msg_shown = False
        except Exception:
            pass
        try:
            self._on_apply_clicked(quiet=True)
        except Exception:
            pass

    def run_calc(self):
        try:

            s = read_ui_state(self)
            issues = validate_state(s)

            errs = [it for it in issues if getattr(it, 'severity', 'error') == 'error']
            warns = [it for it in issues if getattr(it, 'severity', '') == 'warn']

            if errs:
                # Non-modal: highlight fields + statusbar message, then abort.
                self._apply_validation_issues(issues)
                msg = "; ".join([it.format(self._i18n) for it in errs[:3]])
                self.statusBar().showMessage(self._i18n.t('msg_fail') + msg, 8000)
                return

            # Warnings: highlight, but allow расчёт.
            if warns:
                self._apply_validation_issues(issues)

            persist_ui_state(self, s)


            # Перерисовка огибающих кривых на графике.
            # Математика самих кривых живёт в core.plot_math.
            _ = self._rebuild_curves()

            inp_core = to_link_inputs(s)
            out = calc_link(inp_core)

            # Source-of-truth for exports (DTO based, headless-compatible).
            try:
                self._export_rows = build_basic_rows(inp_core, out)
                self._last_inp = inp_core
                self._last_out = out
            except Exception:
                self._export_rows = []

            i = self._i18n
            self._rows = [
                (i.t("metric_freq"), f"{s.freq_mhz:.3f}", i.t("u_mhz")),
                (i.t("metric_modulation"), str(s.modulation_text), ""),
                (i.t("metric_x"), f"{s.x_km:.3f}", i.t("u_km")),
                (i.t("metric_h"), f"{s.h_rx_m:.1f}", i.t("u_m")),
                (i.t("metric_tx_rx"), f"{out.slant_km:.3f}", i.t("u_km")),
                (i.t("metric_fspl"), f"{out.fspl_db:.2f}", i.t("u_db")),
                (i.t("metric_fspl_max"), f"{out.fspl_max_db:.2f}", i.t("u_db")),
                (i.t("metric_margin"), f"{out.margin_db:.2f}", i.t("u_db")),
                (i.t("metric_margin_eff"), f"{getattr(out, 'margin_eff_db', out.margin_db):.2f}", i.t("u_db")),
                (i.t("metric_pr"), f"{out.pr_dbm:.2f}", i.t("u_dbm")),
                (i.t("metric_pr_req"), f"{s.pr_req_dbm:.2f}", i.t("u_dbm")),
                (i.t("metric_losses"), f"{s.losses_db:.2f}", i.t("u_db")),
            ]

            # B-блок (Фидеры/потери): simplified ↔ detailed без рассинхрона.
            # Один источник истины для Σ потерь: core.losses.losses_breakdown().
            try:
                l_mode = str(self._cmb_losses_mode.currentData() or "simple")
            except Exception:
                l_mode = "simple"

            try:
                l_mode_txt = i.t("loss_mode_detailed") if l_mode == "detailed" else i.t("loss_mode_simple")
                self._rows.append((i.t("metric_losses_mode"), str(l_mode_txt), ""))
            except Exception:
                pass

            if l_mode == "detailed":
                try:
                    bd = losses_breakdown(
                        mode="detailed",
                        total_db=float(self._spin_loss_total.value()),
                        freq_mhz=float(s.freq_mhz),
                        cable_key=str(self._cmb_cable.currentData()),
                        cable_len_m=float(self._spin_cable_len.value()),
                        conn_n=int(self._spin_conn_n.value()),
                        extra_db=float(self._spin_loss_extra.value()),
                        vswr=float(self._spin_loss_vswr.value()),
                        conn_loss_db_each=0.1,
                    )

                    self._rows.extend([
                        (i.t("metric_cable"), str(bd.cable_key), ""),
                        (i.t("metric_cable_len"), f"{float(bd.cable_len_m):.3f}", i.t("u_m")),
                        (i.t("metric_cable_preset"), f"{float(bd.cable_att_1ghz_db_m):.3f}", i.t("u_db_m")),
                        (i.t("metric_cable_loss"), f"{float(bd.cable_loss_db):.3f}", i.t("u_db")),
                        (i.t("metric_connectors_n"), f"{int(bd.conn_n):d}", i.t("u_pcs")),
                        (i.t("metric_connectors_loss"), f"{float(bd.conn_loss_db):.3f}", i.t("u_db")),
                        (i.t("metric_vswr"), f"{float(bd.vswr):.3f}", ""),
                        (i.t("metric_mismatch_loss"), f"{float(bd.mismatch_loss_db):.3f}", i.t("u_db")),
                        (i.t("metric_extra_losses"), f"{float(bd.extra_db):.3f}", i.t("u_db")),
                    ])
                except Exception:
                    pass

            # Fresnel/clearance block (kept after losses for operator readability)
            self._rows.extend([
                (i.t("metric_fade"), f"{s.fade_db:.1f}", i.t("u_db")),
                (i.t("metric_fresnel_status"), i.t(f"fresnel_status_{str(out.clear_status).lower()}"), ""),
                (i.t("metric_clear_ratio_min"), f"{out.clear_ratio_min:.3f}", ""),
                (i.t("metric_clear_ratio_req"), f"{out.clear_ratio_req:.3f}", ""),
                (i.t("metric_clear_worst_x"), f"{out.clear_worst_x_km:.3f}", i.t("u_km")),
                (i.t("metric_r1"), f"{out.r1_mid_m:.2f}", i.t("u_m")),
                (i.t("metric_clear_need"), f"{out.clear_need_m:.2f}", i.t("u_m")),
                (i.t("metric_clear_line"), f"{out.clear_line_m:.2f}", i.t("u_m")),
                (i.t("metric_bulge_mid"), f"{out.bulge_mid_m:.2f}", i.t("u_m")),
                (i.t("metric_clear_avail"), f"{out.clear_avail_m:.2f}", i.t("u_m")),
                (i.t("metric_clear_margin"), f"{out.clear_margin_m:.2f}", i.t("u_m")),
                (i.t("metric_fresnel_overlap"), f"{getattr(out, 'clear_overlap_pct', 0.0):.1f}", "%"),
                (i.t("metric_fresnel_penalty"), f"{getattr(out, 'fresnel_penalty_db', 0.0):.2f}", i.t("u_db")),
            ])

            self._refresh_table()
            self._graph.set_marker(s.x_km, s.h_rx_m)
            if warns:
                self.statusBar().showMessage('; '.join([it.format(self._i18n) for it in warns[:3]]), 6000)
            else:
                self._clear_validation_marks()
                self.statusBar().showMessage(i.t("msg_calc"), 2000)

        except Exception as e:
            try:
                self._slot_errors.append(f"run_calc: {e!r}")
            except Exception:
                pass
            try:
                self.statusBar().showMessage(self._i18n.t("msg_fail") + str(e), 8000)
            except Exception:
                pass
            import traceback
            traceback.print_exc()
    def _refresh_table(self):
        if not hasattr(self, '_rows') or self._rows is None:
            self._rows = []
        try:
            self._dock_ctl.refresh_table(self._rows, transpose=self._transpose, i18n=self._i18n)
        except Exception:
            pass

    def _toggle_transpose(self):
        self._transpose = self._act_transpose.isChecked()
        self._settings.setValue("table/transpose", 1 if self._transpose else 0)
        self._refresh_table()

    def toggle_dock_collapsed(self):
        self._dock_collapsed = not self._dock_collapsed
        self._settings.setValue("dock/collapsed", 1 if self._dock_collapsed else 0)
        self._apply_collapsed(self._dock_collapsed)

    def _apply_collapsed(self, collapsed: bool):
        if collapsed:
            if self._dock.widget():
                self._dock.widget().setVisible(False)
            self._title.set_collapsed(True)
        else:
            if self._dock.widget():
                self._dock.widget().setVisible(True)
            self._title.set_collapsed(False)

    def _toggle_dock(self):
        self._dock.setVisible(self._act_toggle_dock.isChecked())

    def _dock_preset(self, where: str):
        areas = {
            "right": QtCore.Qt.RightDockWidgetArea,
            "bottom": QtCore.Qt.BottomDockWidgetArea,
            "left": QtCore.Qt.LeftDockWidgetArea,
            "top": QtCore.Qt.TopDockWidgetArea,
        }
        where = (where or "right").strip().lower()
        self._dock.setFloating(False)
        self._dock.setVisible(True)
        self._act_toggle_dock.setChecked(True)
        self.addDockWidget(areas.get(where, QtCore.Qt.RightDockWidgetArea), self._dock)
        try:
            self._settings.setValue("dock/results_area", where)
        except Exception:
            pass

    def _table_snapshot(self):
        """Return current results table as a matrix matching the visible view.

        Normal view:
          [header_row]
          [row...]

        Transposed view:
          rows are vertically headed (Metric/Value/Unit/Status), so we export:
          [vheader, c1, c2, ...]
        """
        try:
            t = self._dock_ctl.table
        except Exception:
            return [], 1, 0

        if not bool(self._transpose):
            headers: list[str] = []
            for c in range(t.columnCount()):
                h = t.horizontalHeaderItem(c)
                headers.append(h.text() if h is not None else "")
            matrix: list[list[str]] = [headers]
            for r in range(t.rowCount()):
                row: list[str] = []
                for c in range(t.columnCount()):
                    it = t.item(r, c)
                    row.append(it.text() if it is not None else "")
                matrix.append(row)
            return matrix, 1, 0

        # Transposed view (vertical headers)
        matrix: list[list[str]] = []
        for r in range(t.rowCount()):
            vh = t.verticalHeaderItem(r)
            row: list[str] = [vh.text() if vh is not None else ""]
            for c in range(t.columnCount()):
                it = t.item(r, c)
                row.append(it.text() if it is not None else "")
            matrix.append(row)
        return matrix, 0, 1

    def _table_snapshot_cell_bg(self, matrix, header_rows: int, header_cols: int):
        """Return cell_bg matrix aligned with _table_snapshot() result.

        Only status cells are shaded (OK/WARNING/FAIL), aligned with Compare dock colors.
        """
        if not matrix:
            return None
        try:
            cols = max(1, max(len(r or []) for r in matrix))
        except Exception:
            cols = 1

        bg = [[None for _ in range(cols)] for _ in range(len(matrix))]

        ru_status = "\u0441\u0442\u0430\u0442\u0443\u0441"  # 'статус'

        def _col_for_token(tok: str):
            return status_rgb(tok)

        # Transposed view: header column at 0, status row is the row whose header is Status/Статус.
        if header_cols and header_cols > 0:
            srow = None
            try:
                for r, row in enumerate(matrix):
                    h = str((row or [""])[0]).strip().lower()
                    if h == "status" or h == ru_status:
                        srow = r
                        break
            except Exception:
                srow = None
            if srow is None:
                srow = max(0, len(matrix) - 1)

            for c in range(int(header_cols), cols):
                tok = ""
                try:
                    tok = str((matrix[srow] or [""])[c])
                except Exception:
                    tok = ""
                bg[srow][c] = _col_for_token(tok)
            return bg

        # Normal view: header row at 0, status column detected by header label.
        scol = None
        try:
            hdr = matrix[0] or []
            for c, h in enumerate(hdr):
                hs = str(h).strip().lower()
                if hs == "status" or hs == ru_status or "status" in hs or ru_status in hs:
                    scol = c
                    break
        except Exception:
            scol = None
        if scol is None:
            scol = max(0, cols - 1)

        for r in range(int(header_rows), len(matrix)):
            tok = ""
            try:
                tok = str((matrix[r] or [""])[scol])
            except Exception:
                tok = ""
            bg[r][scol] = _col_for_token(tok)

        return bg

    def _hide_hover(self):
        self._graph.hide_hover()

    def export_csv(self):
        try:
            ts = time.strftime("%Y%m%d_%H%M%S")
            path, _ = QtWidgets.QFileDialog.getSaveFileName(self, "CSV", f"kashka_{ts}.csv", "CSV (*.csv)")
            if not path:
                return
            if not path.lower().endswith(".csv"):
                path += ".csv"
            rows = getattr(self, "_export_rows", None)
            if not rows:
                self.statusBar().showMessage(self._i18n.t("msg_fail") + self._i18n.t("msg_export_need_calc"), 6000)
                return
            export_rows_to_csv(
                rows,
                path,
                transpose=bool(self._transpose),
                th_metric=self._i18n.t("th_metric"),
                th_value=self._i18n.t("th_value"),
                th_unit=self._i18n.t("th_unit"),
            )
            self.statusBar().showMessage(self._i18n.t("msg_saved") + path, 3500)
        except Exception as e:
            self.statusBar().showMessage(self._i18n.t("msg_fail") + str(e), 6000)

    def export_docx(self):
        try:
            ts = time.strftime("%Y%m%d_%H%M%S")
            path, _ = QtWidgets.QFileDialog.getSaveFileName(self, "DOCX", f"kashka_{ts}.docx", "DOCX (*.docx)")
            if not path:
                return
            if not path.lower().endswith(".docx"):
                path += ".docx"
            rows = getattr(self, "_export_rows", None)
            if not rows:
                self.statusBar().showMessage(self._i18n.t("msg_fail") + self._i18n.t("msg_export_need_calc"), 6000)
                return
            matrix, hr, hc = self._table_snapshot()
            bg = self._table_snapshot_cell_bg(matrix, hr, hc)
            export_rows_to_docx(
                rows,
                path,
                title=APP_TITLE,
                th_metric=self._i18n.t("th_metric"),
                th_value=self._i18n.t("th_value"),
                th_unit=self._i18n.t("th_unit"),
                transpose=bool(self._transpose),
                meta={
                    ("View" if self._i18n.lang == "en" else "Вид"): ("Columns" if self._i18n.lang == "en" else "Столбцы") if bool(self._transpose) else ("Rows" if self._i18n.lang == "en" else "Строки"),
                    ("Dock" if self._i18n.lang == "en" else "Dock"): str(self._settings.value("dock/results_area", "right")),
                },
                ui_table_matrix=matrix,
                ui_header_rows=hr,
                ui_header_cols=hc,
                ui_table_cell_bg=bg,
            )
            self.statusBar().showMessage(self._i18n.t("msg_saved") + path, 3500)
        except Exception as e:
            self.statusBar().showMessage(self._i18n.t("msg_fail") + str(e), 6000)

    def export_plot_png(self):
        try:
            ts = time.strftime("%Y%m%d_%H%M%S")
            path, _ = QtWidgets.QFileDialog.getSaveFileName(self, "PNG", f"kashka_plot_{ts}.png", "PNG (*.png)")
            if not path:
                return
            if not path.lower().endswith(".png"):
                path += ".png"
            export_plot_to_png(self._plot, path)
            self.statusBar().showMessage(self._i18n.t("msg_saved") + path, 3500)
        except Exception as e:
            self.statusBar().showMessage(self._i18n.t("msg_fail") + str(e), 6000)

    def copy_plot_image(self):
        try:
            copy_plot_to_clipboard(self._plot)
        except Exception as e:
            self.statusBar().showMessage(self._i18n.t("msg_fail") + str(e), 6000)

    def _export_bundle(self):
        try:
            ts = time.strftime("%Y%m%d_%H%M%S")
            path, _ = QtWidgets.QFileDialog.getSaveFileName(
                self,
                self._i18n.t("act_bundle"),
                f"kashka_bundle_{ts}.zip",
                "ZIP (*.zip)",
            )
            if not path:
                return
            if not path.lower().endswith(".zip"):
                path += ".zip"

            matrix, hr, hc = self._table_snapshot()
            bg = self._table_snapshot_cell_bg(matrix, hr, hc)
            rows = getattr(self, "_export_rows", None)
            if not rows:
                self.statusBar().showMessage(self._i18n.t("msg_fail") + self._i18n.t("msg_export_need_calc"), 6000)
                return

            # Profile snapshot (same schema as Save Profile)
            profile = {
                "app": "SuperHronuS Kashka",
                "sprint": str(BUILD),
                "schema": 1,
                "timestamp": ts,
                "name": Path(path).stem,
                "inputs": {
                    "freq_mhz": float(self._spin_freq.value()),
                    "distance_km": float(self._spin_dist.value()),
                    "tx_h_m": float(self._spin_tx_h.value()),
                    "rx_h_m": float(self._spin_rx_h.value()),
                    "earth_k_factor": float(self._spin_kfactor.value()),
                    "propagation_model": str(self._cmb_medium.currentData()) if hasattr(self, "_cmb_medium") else PropagationModel.FREE_SPACE.value,
                    "scenario": str(self._cmb_scenario.currentData()) if hasattr(self, "_cmb_scenario") and self._cmb_scenario.currentData() is not None else "all",
                    "product_id": str(self._cmb_product.currentData()) if hasattr(self, "_cmb_product") and self._cmb_product.currentData() is not None else "all",
                    "pt_dbm": float(self._spin_pt.value()),
                    "tx_amp_db": float(self._spin_tx_amp.value()),
                    "gt_dbi": float(self._spin_gt.value()),
                    "gr_dbi": float(self._spin_gr.value()),
                    "pr_req_dbm": float(self._spin_pr_req.value()),
                    "rx_lna_db": float(self._spin_rx_lna.value()),
                    "fade_db": float(self._spin_fade.value()),
                    "fade_scenario": str(self._cmb_fade.currentData()) if self._cmb_fade.currentData() is not None else "custom",
                    "modulation": str(self._cmb_mod.currentData()),
                },
                "losses": {
                    "mode": str(self._cmb_losses_mode.currentData()),
                    "total_db": float(self._spin_loss_total.value()),
                    "cable": self._cmb_cable.currentData(),
                    "cable_len_m": float(self._spin_cable_len.value()),
                    "conn_n": int(self._spin_conn_n.value()),
                    "extra_db": float(self._spin_loss_extra.value()),
                    "vswr": float(self._spin_loss_vswr.value()),
                },
                "plot": {
                    "fresnel_mode": str(self._cmb_fresnel_mode.currentData()),
                    "fresnel_k": float(self._spin_fresnel_k.value()),
                    "hmax_m": float(self._spin_hmax.value()),
                    "hstep_m": float(self._spin_hstep.value()),
                    "xmax_km": float(self._spin_xmax.value()),
                },
                "expected_fspl_db": fspl_db(float(self._spin_freq.value()), float(self._spin_dist.value())),
            }

            export_bundle_zip(
                rows,
                out_zip_path=path,
                title=APP_TITLE,
                th_metric=self._i18n.t("th_metric"),
                th_value=self._i18n.t("th_value"),
                th_unit=self._i18n.t("th_unit"),
                transpose=bool(self._transpose),
                plot_widget=self._plot,
                table_matrix=matrix,
                header_rows=hr,
                header_cols=hc,
                profile=profile,
                include_results_json=True,
                table_cell_bg=bg,
            )

            self.statusBar().showMessage(self._i18n.t("msg_saved") + str(path), 4500)
        except Exception as e:
            self.statusBar().showMessage(self._i18n.t("msg_fail") + str(e), 6000)

    def _open_profile(self):
        try:
            path, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Profile", "", "JSON (*.json)")
            if not path:
                return
            prof = load_profile_json(Path(path))
            inp = prof.get("inputs", {}) if isinstance(prof, dict) else {}
            losses = prof.get("losses", {}) if isinstance(prof, dict) else {}
            plot = prof.get("plot", {}) if isinstance(prof, dict) else {}

            # Apply values without triggering recalcs mid-way
            widgets = [
                self._spin_freq, self._spin_dist, self._spin_tx_h, self._spin_rx_h,
                self._cmb_medium,
                self._spin_pt, self._spin_gt, self._spin_gr, self._spin_pr_req, self._spin_fade,
                self._spin_fresnel_k, self._spin_hmax, self._spin_hstep, self._spin_xmax,
                self._cmb_losses_mode, self._spin_loss_total,
                self._cmb_cable, self._spin_cable_len, self._spin_conn_n, self._spin_loss_extra,
                self._cmb_mod, self._cmb_fade, self._cmb_fresnel_mode,
            ]
            for w in widgets:
                try: w.blockSignals(True)
                except Exception: pass

            # Inputs
            if "freq_mhz" in inp: self._spin_freq.setValue(float(inp.get("freq_mhz")))
            if "distance_km" in inp: self._spin_dist.setValue(float(inp.get("distance_km")))
            if "tx_h_m" in inp: self._spin_tx_h.setValue(float(inp.get("tx_h_m")))
            if "rx_h_m" in inp: self._spin_rx_h.setValue(float(inp.get("rx_h_m")))
            if "pt_dbm" in inp: self._spin_pt.setValue(float(inp.get("pt_dbm")))
            if "gt_dbi" in inp: self._spin_gt.setValue(float(inp.get("gt_dbi")))
            if "gr_dbi" in inp: self._spin_gr.setValue(float(inp.get("gr_dbi")))
            if "pr_req_dbm" in inp: self._spin_pr_req.setValue(float(inp.get("pr_req_dbm")))
            if "fade_db" in inp: self._spin_fade.setValue(float(inp.get("fade_db")))

            # Propagation model (optional)
            try:
                pm = str(inp.get("propagation_model", self._settings.value("input/propagation_model", PropagationModel.FREE_SPACE.value)))
                up = pm.upper()
                if up == "HATA" or up == "OKUMURA_HATA":
                    pm = PropagationModel.HATA_URBAN.value
                elif "HATA_SUB" in up:
                    pm = PropagationModel.HATA_SUBURBAN.value
                elif "HATA_RUR" in up or "OPEN" in up or up == "RURAL":
                    pm = PropagationModel.HATA_RURAL.value
                elif "HATA_URB" in up:
                    pm = PropagationModel.HATA_URBAN.value
                if hasattr(self, "_cmb_medium"):
                    _set_combo_by_data(self._cmb_medium, pm)
            except Exception:
                pass

            # Optional inputs (schema>=1)
            if "modulation" in inp:
                _set_combo_by_data(self._cmb_mod, str(inp.get("modulation")))
            if "fade_scenario" in inp:
                fs = str(inp.get("fade_scenario"))
                if fs.lower() in ("custom", "none"):
                    _set_combo_by_data(self._cmb_fade, None)
                else:
                    try:
                        _set_combo_by_data(self._cmb_fade, float(fs))
                    except Exception:
                        _set_combo_by_data(self._cmb_fade, None)

            # Losses (mirror export)
            mode = losses.get("mode") if isinstance(losses, dict) else None
            if mode in ("simple", "detailed"):
                _set_combo_by_data(self._cmb_losses_mode, mode)
            if "total_db" in losses: self._spin_loss_total.setValue(float(losses.get("total_db")))
            if "cable" in losses: _set_combo_by_data(self._cmb_cable, losses.get("cable"))
            if "cable_len_m" in losses: self._spin_cable_len.setValue(float(losses.get("cable_len_m")))
            if "conn_n" in losses: self._spin_conn_n.setValue(int(losses.get("conn_n")))
            if "extra_db" in losses: self._spin_loss_extra.setValue(float(losses.get("extra_db")))
            if "vswr" in losses and hasattr(self, "_spin_loss_vswr"): self._spin_loss_vswr.setValue(float(losses.get("vswr")))

            # Plot
            if "fresnel_mode" in plot:
                _set_combo_by_data(self._cmb_fresnel_mode, str(plot.get("fresnel_mode")))
            if "fresnel_k" in plot: self._spin_fresnel_k.setValue(float(plot.get("fresnel_k")))
            if "hmax_m" in plot: self._spin_hmax.setValue(float(plot.get("hmax_m")))
            if "hstep_m" in plot: self._spin_hstep.setValue(float(plot.get("hstep_m")))
            if "xmax_km" in plot: self._spin_xmax.setValue(float(plot.get("xmax_km")))

            for w in widgets:
                try: w.blockSignals(False)
                except Exception: pass

            self._update_losses_mode_ui()
            self._update_fresnel_mode_ui()
            self._sync_fade_combo_from_spin()
            self.run_calc()
            self.statusBar().showMessage(self._i18n.t("msg_loaded") + path, 3500)
        except Exception as e:
            self.statusBar().showMessage(self._i18n.t("msg_fail") + str(e), 6000)
    def _save_profile(self):
        try:
            ts = time.strftime("%Y%m%d_%H%M%S")
            path, _ = QtWidgets.QFileDialog.getSaveFileName(self, "Profile", f"kashka_profile_{ts}.json", "JSON (*.json)")
            if not path:
                return
            if not path.lower().endswith(".json"):
                path += ".json"

            profile = {
                "app": "SuperHronuS Kashka",
                "sprint": str(BUILD),
                "schema": 1,
                "timestamp": ts,
                "name": Path(path).stem,
                "inputs": {
                    "freq_mhz": float(self._spin_freq.value()),
                    "distance_km": float(self._spin_dist.value()),
                    "tx_h_m": float(self._spin_tx_h.value()),
                    "rx_h_m": float(self._spin_rx_h.value()),
                    "earth_k_factor": float(self._spin_kfactor.value()),
                    "propagation_model": str(self._cmb_medium.currentData()) if hasattr(self, "_cmb_medium") else PropagationModel.FREE_SPACE.value,
                    "pt_dbm": float(self._spin_pt.value()),
                    "gt_dbi": float(self._spin_gt.value()),
                    "gr_dbi": float(self._spin_gr.value()),
                    "pr_req_dbm": float(self._spin_pr_req.value()),
                "rx_lna_db": float(getattr(self, "_spin_rx_lna", None).value() if getattr(self, "_spin_rx_lna", None) is not None else float(self._settings.value("input/rx_lna_db", 0.0))),
            "rx_lna_db": float(self._spin_rx_lna.value()),
                    "fade_db": float(self._spin_fade.value()),
                    "fade_scenario": str(self._cmb_fade.currentData()) if self._cmb_fade.currentData() is not None else "custom",
                    "modulation": str(self._cmb_mod.currentData()),
                },
                "losses": {
                    "mode": str(self._cmb_losses_mode.currentData()),
                    "total_db": float(self._spin_loss_total.value()),
                    "cable": self._cmb_cable.currentData(),
                    "cable_len_m": float(self._spin_cable_len.value()),
                    "conn_n": int(self._spin_conn_n.value()),
                    "extra_db": float(self._spin_loss_extra.value()),
                    "vswr": float(self._spin_loss_vswr.value()),
                },
                "plot": {
                    "fresnel_mode": str(self._cmb_fresnel_mode.currentData()),
                    "fresnel_k": float(self._spin_fresnel_k.value()),
                    "hmax_m": float(self._spin_hmax.value()),
                    "hstep_m": float(self._spin_hstep.value()),
                    "xmax_km": float(self._spin_xmax.value()),
                },
                "expected_fspl_db": fspl_db(float(self._spin_freq.value()), float(self._spin_dist.value())),
            }
            save_profile_json(Path(path), profile)
            self.statusBar().showMessage(self._i18n.t("msg_saved") + path, 3500)
        except Exception as e:
            self.statusBar().showMessage(self._i18n.t("msg_fail") + str(e), 6000)
    def _reset_view(self):
        try:
            self._plot.enableAutoRange()
            self._hide_hover()
        except Exception:
            pass

    def _reset_layout(self):
        try:
            # UX-only (Sprint2.7.0 baseline): keep left panel narrow by default.
            self._split.setSizes([140, 1260])  # +30% chart width vs left
            self._dock_preset("right")
            self._act_toggle_dock.setChecked(True)
            self._toggle_dock()
        except Exception:
            pass

    def _set_lang(self, lang: str):
        self._i18n = I18N(lang)
        self._settings.setValue("ui/lang", lang)
        self._apply_i18n()
        if self._help:
            self._help.refresh()
        # Plot hover/axis labels use a stored I18N reference inside GraphController.
        # When language is switched, MainWindow replaces the I18N object, so we must update the controller too.
        try:
            if getattr(self, '_graph', None) is not None:
                self._graph.set_i18n(self._i18n)
        except Exception:
            pass

    def _on_help(self):
        if self._help is None:
            self._help = HelpCenter(self)
        else:
            try:
                self._help.refresh()
            except Exception:
                pass
        self._help.show(); self._help.raise_(); self._help.activateWindow()

    def _on_help_term(self, term: str) -> None:
        """Open HelpCenter and focus the glossary entry for a given term."""
        if self._help is None:
            self._help = HelpCenter(self)
        else:
            try:
                self._help.refresh()
            except Exception:
                pass
        self._help.show(); self._help.raise_(); self._help.activateWindow()
        try:
            tip = term_tip(term, self._i18n.lang) or term
            title = tip.split("—", 1)[0].strip()
            self._help.focus_glossary(title)
        except Exception:
            pass

    def _on_about(self):
        QtWidgets.QMessageBox.information(self, self._i18n.t("about_title"), self._i18n.t("about_text").format(version=VERSION, build=BUILD))

    def _open_dbm_to_w(self):
        """Open Reference dialog: dBm -> W converter."""
        try:
            from .dbm_to_w_dialog import DbmToWDialog
        except Exception:
            QtWidgets.QMessageBox.warning(self, "Error", "dBm converter not available")
            return

        dlg = DbmToWDialog(self, i18n=self._i18n)
        dlg.exec()

    def _view_set_plot_hmax(self):
        """View -> Plot height (meters). Updates graph only (no auto-calc)."""
        self._view_set_plot_param(
            key="plot/hmax_m",
            spin=self._spin_hmax,
            title=self._i18n.t("act_view_hmax").replace("…", "").replace("...", ""),
            suffix=" m",
        )

    def _view_set_plot_hstep(self):
        """View -> Plot height step (meters). Updates graph only (no auto-calc)."""
        self._view_set_plot_param(
            key="plot/hstep_m",
            spin=self._spin_hstep,
            title=self._i18n.t("act_view_hstep").replace("…", "").replace("...", ""),
            suffix=" m",
        )

    def _view_set_plot_xmax(self):
        """View -> Plot width (km). Updates graph only (no auto-calc)."""
        self._view_set_plot_param(
            key="plot/xmax_km",
            spin=self._spin_xmax,
            title=self._i18n.t("act_view_xmax").replace("…", "").replace("...", ""),
            suffix=" km",
        )

    def _view_set_plot_param(self, key: str, spin: QtWidgets.QDoubleSpinBox, title: str, suffix: str):
        cur = float(spin.value())
        dec = int(spin.decimals())
        min_v = float(spin.minimum())
        max_v = float(spin.maximum())
        step = float(spin.singleStep()) if spin.singleStep() else 1.0

        val, ok = QtWidgets.QInputDialog.getDouble(
            self,
            title,
            title,
            cur,
            min_v,
            max_v,
            dec,
        )
        if not ok:
            return

        spin.setValue(val)
        self._settings.setValue(key, float(val))

        # Update only the plot, not the full calculation
        try:
            self._rebuild_curves()
        except Exception:
            # If graph is not ready yet, ignore
            pass


    def _tooltips_index(self) -> List[Tuple[str, str]]:
        return [
            (self._lbl_freq.text(), self._spin_freq.toolTip()),
            (self._lbl_tx_h.text(), self._spin_tx_h.toolTip()),
            (self._lbl_rx_h.text(), self._spin_rx_h.toolTip()),
            (self._lbl_dist.text(), self._spin_dist.toolTip()),
            (self._lbl_los.text(), self._edit_los.toolTip()),
            (self._lbl_pt.text(), self._spin_pt.toolTip()),
            (self._lbl_tx_amp.text(), self._spin_tx_amp.toolTip()),
            (self._lbl_gt.text(), self._spin_gt.toolTip()),
            (self._lbl_gr.text(), self._spin_gr.toolTip()),
            (self._lbl_losses_mode.text(), self._cmb_losses_mode.toolTip()),
            (self._lbl_loss_total.text(), self._spin_loss_total.toolTip()),
            (self._lbl_cable_type.text(), self._cmb_cable.toolTip()),
            (self._lbl_cable_len.text(), self._spin_cable_len.toolTip()),
            (self._lbl_loss_vswr.text(), self._spin_loss_vswr.toolTip()),
            (self._lbl_pr_req.text(), self._spin_pr_req.toolTip()),
            (self._lbl_rx_lna.text(), self._spin_rx_lna.toolTip()),
            (self._lbl_nf.text(), self._spin_nf.toolTip()),
            (self._lbl_snrreq.text(), self._spin_snrreq.toolTip()),
            (self._lbl_vswr.text(), self._spin_vswr.toolTip()),
            (self._lbl_kfactor.text(), self._spin_kfactor.toolTip()),
            (self._lbl_fade.text(), self._cmb_fade.toolTip()),
            (self._lbl_mod.text(), self._cmb_mod.toolTip()),
            (self._lbl_fresnel_mode.text(), self._cmb_fresnel_mode.toolTip()),
            (self._lbl_fresnel_k.text(), self._spin_fresnel_k.toolTip()),
            ("Plot", self._plot.toolTip()),
            ("Results Table", self._table.toolTip()),
            (self._m_file.title(), self._m_file.toolTip()),
            (getattr(self, "_m_ref", self._m_help).title(), getattr(self, "_m_ref", self._m_help).toolTip()),
            (self._m_view.title(), self._m_view.toolTip()),
            (self._m_table.title(), self._m_table.toolTip()),
            (self._m_dock.title(), self._m_dock.toolTip()),
            (self._m_lang.title(), self._m_lang.toolTip()),
            (self._m_help.title(), self._m_help.toolTip()),
        ]


    def _i18n_set_text(self, attr_name: str, key: str) -> None:
        w = getattr(self, attr_name, None)
        if w is None:
            return
        try:
            w.setText(self._i18n.t(key))
        except Exception:
            return

    def _i18n_set_tip(self, attr_name: str, key: str) -> None:
        w = getattr(self, attr_name, None)
        if w is None:
            return
        try:
            w.setToolTip(self._i18n.t(key))
        except Exception:
            return

    def _apply_i18n(self):
        try:
            i = self._i18n
            self._m_file.setTitle(i.t("m_file"))
            if hasattr(self, "_m_ref"):
                self._m_ref.setTitle(i.t("m_ref"))
            self._m_view.setTitle(i.t("m_view"))

            # View -> Plot / Вид -> График
            if hasattr(self, "_m_plot"):
                self._m_plot.setTitle(i.t("m_plot"))
                self._i18n_set_text("_act_view_hmax", "act_view_hmax")
            self._i18n_set_text("_act_view_hstep", "act_view_hstep")
            self._i18n_set_text("_act_view_xmax", "act_view_xmax")
            self._m_table.setTitle(i.t("m_table"))
            self._m_help.setTitle(i.t("m_help"))
            self._m_lang.setTitle(i.t("m_lang"))
            self._m_dock.setTitle(i.t("m_dock"))

            self._i18n_set_text("_act_open", "act_open")
            self._i18n_set_text("_act_save", "act_save")
            self._i18n_set_text("_act_export_csv", "act_export_csv")
            self._i18n_set_text("_act_export_docx", "act_export_docx")
            self._i18n_set_text("_act_bundle", "act_bundle")
            self._i18n_set_text("_act_plot_png", "act_plot_png")
            self._i18n_set_text("_act_plot_copy", "act_plot_copy")
            self._i18n_set_text("_act_exit", "act_exit")
            if hasattr(self, "_act_dbm_to_w"):
                self._i18n_set_text("_act_dbm_to_w", "act_dbm_to_w")
            self._i18n_set_text("_act_reset_layout", "act_reset_layout")
            self._i18n_set_text("_act_reset_view", "act_reset_view")
            self._i18n_set_text("_act_toggle_dock", "act_toggle_dock")
            self._i18n_set_text("_act_dock_right", "act_dock_right")
            self._i18n_set_text("_act_dock_bottom", "act_dock_bottom")
            self._i18n_set_text("_act_dock_left", "act_dock_left")
            self._i18n_set_text("_act_dock_top", "act_dock_top")
            self._i18n_set_text("_act_transpose", "act_transpose")
            self._i18n_set_text("_act_ru", "act_lang_ru")
            self._i18n_set_text("_act_en", "act_lang_en")
            self._i18n_set_text("_act_help", "act_help")
            self._i18n_set_text("_act_about", "act_about")
            self._act_ru.setChecked(i.lang == I18N.RU)
            self._act_en.setChecked(i.lang == I18N.EN)

            self._gb_path.setTitle(i.t("gb_path"))
            self._gb_rf.setTitle(i.t("gb_rf"))
            self._gb_losses.setTitle(i.t("gb_losses"))
            self._gb_thresh.setTitle(i.t("gb_thresh"))
            self._gb_fresnel.setTitle(i.t("gb_fresnel"))

            if hasattr(self, "_gb_presets"):
                self._gb_presets.setTitle(i.t("gb_presets"))
                self._i18n_set_text("_lbl_scenario", "lbl_scenario")
                self._i18n_set_text("_lbl_product", "lbl_product")
                self._i18n_set_text("_lbl_preset", "lbl_preset")
            self._i18n_set_text("_btn_apply_preset", "preset_apply")
            self._i18n_set_text("_btn_apply_run_preset", "preset_apply_run")
            self._i18n_set_text("_btn_apply_product_defaults", "product_apply_defaults")
            try:
                self._refresh_product_combo()
                self._refresh_scenario_combo()
                self._refresh_presets_combo()
                self._update_product_passport()
            except Exception:
                pass

            # UI hint markers: keep them minimal and purely informational.

            self._i18n_set_text("_lbl_freq", "lbl_freq")
            self._i18n_set_text("_lbl_tx_h", "lbl_tx_h")
            self._i18n_set_text("_lbl_rx_h", "lbl_rx_h")

            # Scenario-as-mode: keep height labels aligned with scenario selection
            try:
                sid = str(self._cmb_scenario.currentData() or "all") if hasattr(self, "_cmb_scenario") else "all"
            except Exception:
                sid = "all"
            try:
                self._apply_scenario_semantics(sid)
            except Exception:
                pass
            self._i18n_set_text("_lbl_dist", "lbl_dist_inp")
            self._i18n_set_text("_lbl_los", "lbl_los")
            if hasattr(self, "_lbl_medium"):
                self._i18n_set_text("_lbl_medium", "lbl_medium")
            self._i18n_set_text("_lbl_pt", "lbl_pt")
            # Dynamic label: TX amplifier can be expressed as gain or absolute PA power, depending on mode.
            try:
                use_ptx_pa = bool(getattr(self, "_chk_use_ptx_pa", None) and self._chk_use_ptx_pa.isChecked())
            except Exception:
                use_ptx_pa = False
            try:
                self._lbl_tx_amp.setText(i.t("lbl_ptx_pa") if use_ptx_pa else i.t("lbl_tx_amp_gain"))
            except Exception:
                pass
            self._i18n_set_text("_lbl_gt", "lbl_gt")
            self._i18n_set_text("_lbl_gr", "lbl_gr")
            self._i18n_set_text("_lbl_losses_mode", "lbl_losses_mode")
            self._i18n_set_text("_lbl_loss_total", "lbl_loss_total")
            self._i18n_set_text("_lbl_cable_type", "lbl_cable_type")
            self._i18n_set_text("_lbl_cable_len", "lbl_cable_len")
            self._i18n_set_text("_lbl_conn_n", "lbl_conn_n")
            self._i18n_set_text("_lbl_loss_vswr", "lbl_vswr")
            self._i18n_set_text("_lbl_loss_extra", "lbl_loss_extra")
            self._i18n_set_text("_lbl_pr_req", "lbl_pr_req")
            if hasattr(self, "_lbl_prreq_mode"):
                self._i18n_set_text("_lbl_prreq_mode", "lbl_prreq_mode")
            self._i18n_set_text("_lbl_rx_lna", "lbl_rx_lna_gain")
            self._i18n_set_text("_lbl_fade", "lbl_fade")
            self._i18n_set_text("_lbl_mod", "lbl_modulation")
            if hasattr(self, "_lbl_bw"):
                self._i18n_set_text("_lbl_bw", "lbl_bw")
            self._i18n_set_text("_lbl_nf", "lbl_nf")
            self._i18n_set_text("_lbl_snrreq", "lbl_snrreq")
            self._i18n_set_text("_lbl_vswr", "lbl_vswr")
            self._i18n_set_text("_lbl_kfactor", "lbl_kfactor")
            self._i18n_set_text("_lbl_fresnel_mode", "lbl_fresnel_mode")
            self._i18n_set_text("_lbl_fresnel_k", "lbl_fresnel_k")
            if hasattr(self, "_lbl_scenario"):
                self._i18n_set_text("_lbl_scenario", "lbl_scenario")# Combo item texts (language)
            try:
                self._cmb_fresnel_mode.setItemText(self._cmb_fresnel_mode.findData("adaptive"), i.t("fresnel_mode_adaptive"))
                self._cmb_fresnel_mode.setItemText(self._cmb_fresnel_mode.findData("manual"), i.t("fresnel_mode_manual"))
            except Exception:
                pass

            # Medium combo item texts (language)
            try:
                if hasattr(self, "_cmb_medium"):
                    self._cmb_medium.setItemText(self._cmb_medium.findData(PropagationModel.FREE_SPACE.value), i.t("medium_free_space"))
                    self._cmb_medium.setItemText(self._cmb_medium.findData(PropagationModel.LOG_DISTANCE.value), i.t("medium_log_distance"))
                    self._cmb_medium.setItemText(self._cmb_medium.findData(PropagationModel.HATA_URBAN.value), i.t("medium_hata_urban"))
                    self._cmb_medium.setItemText(self._cmb_medium.findData(PropagationModel.HATA_SUBURBAN.value), i.t("medium_hata_suburban"))
                    self._cmb_medium.setItemText(self._cmb_medium.findData(PropagationModel.HATA_RURAL.value), i.t("medium_hata_rural"))
                    self._cmb_medium.setItemText(self._cmb_medium.findData(PropagationModel.TWO_RAY.value), i.t("medium_two_ray"))
            except Exception:
                pass
            try:
                if hasattr(self, "_cmb_scenario"):
                    self._cmb_scenario.setItemText(self._cmb_scenario.findData("gnd_gnd"), i.t("sc_gnd_gnd"))
                    self._cmb_scenario.setItemText(self._cmb_scenario.findData("gnd_air"), i.t("sc_gnd_air"))
                    self._cmb_scenario.setItemText(self._cmb_scenario.findData("air_air"), i.t("sc_air_air"))
            except Exception:
                pass
            try:
                self._cmb_mod.setItemText(self._cmb_mod.findData("ofdm_bpsk_1_2"), i.t("mod_ofdm_bpsk_1_2"))
                self._cmb_mod.setItemText(self._cmb_mod.findData("ofdm_qpsk_1_2"), i.t("mod_ofdm_qpsk_1_2"))
                self._cmb_mod.setItemText(self._cmb_mod.findData("ofdm_16qam_3_4"), i.t("mod_ofdm_16qam_3_4"))
                self._cmb_mod.setItemText(self._cmb_mod.findData("lora"), i.t("mod_lora"))
                self._cmb_mod.setItemText(self._cmb_mod.findData("other"), i.t("mod_other"))
            except Exception:
                pass
            self._sync_fade_combo_from_spin()
            self._i18n_set_text("_lbl_hmax", "lbl_hmax")
            self._i18n_set_text("_lbl_hstep", "lbl_hstep")
            self._i18n_set_text("_lbl_xmax", "lbl_xmax")
            btn = getattr(self, "_btn_apply", None)
            if btn is not None:
                btn.setText(i.t("preset_apply"))

            btn = getattr(self, "_btn_run", None)
            if btn is not None:
                btn.setText(i.t("btn_run"))

            btn = getattr(self, "_btn_reset", None)
            if btn is not None:
                btn.setText(i.t("btn_reset"))

            cur = self._cmb_losses_mode.currentData()
            self._cmb_losses_mode.blockSignals(True)
            self._cmb_losses_mode.clear()
            self._cmb_losses_mode.addItem(i.t("loss_mode_simple"), "simple")
            self._cmb_losses_mode.addItem(i.t("loss_mode_detailed"), "detailed")
            self._cmb_losses_mode.setCurrentIndex(0 if cur != "detailed" else 1)
            self._cmb_losses_mode.blockSignals(False)

            # Tooltips
            # Glossary-backed label hints (the visible marker is the "?" icon)
            lang = i.lang
            self._lbl_pt.setToolTip(term_tip("ptx", lang))
            self._lbl_gt.setToolTip(term_tip("gt", lang))
            self._lbl_gr.setToolTip(term_tip("gr", lang))
            self._lbl_pr_req.setToolTip(term_tip("prreq", lang))
            try:
                if hasattr(self, "_cmb_prreq_mode"):
                    self._cmb_prreq_mode.setToolTip(term_tip("prreq", lang))
            except Exception:
                pass
            self._lbl_rx_lna.setToolTip(term_tip("rx_lna", lang))
            self._lbl_fade.setToolTip(term_tip("m", lang))
            self._lbl_fresnel_mode.setToolTip(term_tip("fresnel", lang))
            self._lbl_fresnel_k.setToolTip(term_tip("fresnel_k", lang))
            self._lbl_hmax.setToolTip(term_tip("hmax", lang))
            self._lbl_hstep.setToolTip(term_tip("hstep", lang))
            self._lbl_xmax.setToolTip(term_tip("xmax", lang))
            self._lbl_loss_total.setToolTip(term_tip("losses", lang))
            try:
                if hasattr(self, "_lbl_medium"):
                    self._lbl_medium.setToolTip(term_tip("medium", lang))
                if hasattr(self, "_cmb_medium"):
                    self._cmb_medium.setToolTip(term_tip("medium", lang))
            except Exception:
                pass

            self._sync_info_tooltips()

            self._i18n_set_tip("_spin_freq", "tip_freq")
            self._i18n_set_tip("_spin_tx_h", "tip_tx_h")
            self._i18n_set_tip("_spin_rx_h", "tip_rx_h")
            self._i18n_set_tip("_spin_dist", "tip_dist")
            self._i18n_set_tip("_edit_los", "tip_los")
            self._i18n_set_tip("_spin_pt", "tip_pt")
            # NOTE: _spin_tx_amp tooltip depends on mode (gain vs PA). Applied below via _apply_tx_amp_contract().
            self._i18n_set_tip("_spin_gt", "tip_gt")
            self._i18n_set_tip("_spin_gr", "tip_gr")
            self._i18n_set_tip("_cmb_losses_mode", "tip_losses_mode")
            self._i18n_set_tip("_spin_loss_total", "tip_loss_total")
            self._i18n_set_tip("_cmb_cable", "tip_cable")
            self._i18n_set_tip("_spin_cable_len", "tip_cable")
            try:
                self._spin_loss_vswr.setToolTip(term_tip("vswr", lang))

            except Exception:
                pass
            # A-блок: unified glossary tooltips для ключевых RF терминов
            # (левая панель / справочник / экспорт). Ни одного '?' без текста.
            self._spin_pt.setToolTip(term_tip("ptx", lang))
            if hasattr(self, "_lbl_bw"):
                self._lbl_bw.setToolTip(term_tip("bw", lang))
            if hasattr(self, "_spin_bw"):
                self._spin_bw.setToolTip(term_tip("bw", lang))

            self._lbl_nf.setToolTip(term_tip("nf", lang))
            self._spin_nf.setToolTip(term_tip("nf", lang))
            self._lbl_snrreq.setToolTip(term_tip("snrreq", lang))
            self._spin_snrreq.setToolTip(term_tip("snrreq", lang))
            self._lbl_vswr.setToolTip(term_tip("vswr", lang))
            self._spin_vswr.setToolTip(term_tip("vswr", lang))
            self._lbl_kfactor.setToolTip(term_tip("kfactor", lang))
            self._spin_kfactor.setToolTip(term_tip("kfactor", lang))
            self._i18n_set_tip("_spin_conn_n", "tip_cable")
            self._i18n_set_tip("_spin_loss_extra", "tip_cable")
            self._i18n_set_tip("_spin_pr_req", "tip_pr_req")
            self._i18n_set_tip("_cmb_fade", "tip_fade")
            self._i18n_set_tip("_spin_fade", "tip_fade")
            self._i18n_set_tip("_cmb_mod", "tip_modulation")
            self._i18n_set_tip("_cmb_fresnel_mode", "tip_fresnel_mode")
            self._i18n_set_tip("_spin_fresnel_k", "tip_fresnel")
            self._i18n_set_tip("_spin_hmax", "tip_plot_range")
            self._i18n_set_tip("_spin_hstep", "tip_plot_range")
            self._i18n_set_tip("_spin_xmax", "tip_plot_range")
            self._i18n_set_tip("_plot", "tip_plot")
            self._i18n_set_tip("_table", "tip_table")
            self._i18n_set_tip("_m_view", "tip_menu_view")
            self._i18n_set_tip("_m_table", "tip_menu_table")
            self._i18n_set_tip("_m_dock", "tip_menu_dock")
            self._i18n_set_tip("_m_lang", "tip_menu_lang")
            self._i18n_set_tip("_m_help", "tip_menu_help")
            self._dock.setWindowTitle(i.t("dock_results"))
            self._title.set_i18n(i); self._title.set_collapsed(self._dock_collapsed)

            # Compare dock (2.11)
            try:
                if getattr(self, "_compare_ctl", None) is not None:
                    self._compare_ctl.set_i18n(i)
            except Exception:
                pass

            # suffixes
            self._spin_freq.setSuffix(" " + i.t("u_mhz"))
            self._spin_tx_h.setSuffix(" " + i.t("u_m"))
            self._spin_rx_h.setSuffix(" " + i.t("u_m"))
            self._spin_dist.setSuffix(" " + i.t("u_km"))
            self._spin_pt.setSuffix(" " + i.t("u_dbm"))
            # TxAmp/Ptx_PA suffix depends on mode (gain vs PA)
            self._spin_gt.setSuffix(" " + i.t("u_dbi"))
            self._spin_gr.setSuffix(" " + i.t("u_dbi"))
            self._spin_loss_total.setSuffix(" " + i.t("u_db"))
            self._spin_cable_len.setSuffix(" " + i.t("u_m"))
            self._spin_loss_extra.setSuffix(" " + i.t("u_db"))
            self._spin_pr_req.setSuffix(" " + i.t("u_dbm"))
            self._spin_fade.setSuffix(" " + i.t("u_db"))
            try:
                self._spin_rx_lna.setSuffix(" " + i.t("u_db"))
                self._spin_nf.setSuffix(" " + i.t("u_db"))
                self._spin_snrreq.setSuffix(" " + i.t("u_db"))
            except Exception:
                pass
            self._spin_hmax.setSuffix(" " + i.t("u_m"))
            self._spin_hstep.setSuffix(" " + i.t("u_m"))
            self._spin_xmax.setSuffix(" " + i.t("u_km"))

            # Mode-aware contract for TxAmp/Ptx_PA (suffix + tooltip)
            try:
                self._apply_tx_amp_contract()
            except Exception:
                pass

            # axis labels
            self._plot.setLabel("bottom", i.t("lbl_dist_axis"), units=i.t("u_km"))
            self._plot.setLabel("left", i.t("lbl_height"), units=i.t("u_m"))

            self._refresh_table()



        except AttributeError:
            pass

        # Preset autorun / delay (clean)
        try:
            if hasattr(self, "_chk_preset_autorun"):
                self._i18n_set_text("_chk_preset_autorun", "preset_autorun")
            if hasattr(self, "_lbl_preset_delay"):
                self._i18n_set_text("_lbl_preset_delay", "preset_delay_ms")
        except Exception:
            pass
    def _try_restore_ui_state(self):
        """Restore UI state from settings (best effort)."""

        # Main window dock/toolbars layout (robust for dock right/bottom stability)
        try:
            st = self._settings.value("ui/mw_state", None)
            if st:
                if isinstance(st, QtCore.QByteArray):
                    self.restoreState(st)
                elif isinstance(st, (bytes, bytearray)):
                    self.restoreState(QtCore.QByteArray(st))
                elif isinstance(st, str):
                    s = st.strip()
                    if s:
                        self.restoreState(QtCore.QByteArray.fromHex(s.encode("ascii", errors="ignore")))
        except Exception:
            pass

        # Splitter sizes
        left_v = self._settings.value("ui/split_left", 140)
        right_v = self._settings.value("ui/split_right", 1260)

        def _coerce_int(v, default):
            if isinstance(v, bool):
                return default
            if isinstance(v, (int, float)):
                return int(v)
            if isinstance(v, str):
                s = v.strip()
                if s.isdigit() or (s.startswith("-") and s[1:].isdigit()):
                    return int(s)
            return default

        left = _coerce_int(left_v, 140)
        right = _coerce_int(right_v, 1260)
        left = max(120, min(320, left))
        right = max(400, right)
        if hasattr(self, "_split") and self._split is not None:
            self._split.setSizes([left, right])

    def closeEvent(self, e: "QtGui.QCloseEvent"):
        """Persist UI state on close (best effort)."""
        if hasattr(self, "_split") and self._split is not None and hasattr(self, "_settings") and self._settings is not None:
            sizes = self._split.sizes()
            if isinstance(sizes, (list, tuple)) and len(sizes) >= 2:
                self._settings.setValue("ui/split_left", int(sizes[0]))
                self._settings.setValue("ui/split_right", int(sizes[1]))

        try:
            self._settings.setValue("ui/mw_state", self.saveState())
        except Exception:
            pass

        # Redundant explicit dock area (useful if restoreState fails)
        try:
            area = self.dockWidgetArea(self._dock)
            name = {
                QtCore.Qt.RightDockWidgetArea: "right",
                QtCore.Qt.BottomDockWidgetArea: "bottom",
                QtCore.Qt.LeftDockWidgetArea: "left",
                QtCore.Qt.TopDockWidgetArea: "top",
            }.get(area, "right")
            self._settings.setValue("dock/results_area", name)
        except Exception:
            pass
        super().closeEvent(e)

    def _mark_pending_changes(self):
        """Mark UI as dirty: user must press Apply or Calculate."""
        try:
            self.statusBar().showMessage(self._i18n.t("msg_pending"), 3500)
        except Exception:
            pass

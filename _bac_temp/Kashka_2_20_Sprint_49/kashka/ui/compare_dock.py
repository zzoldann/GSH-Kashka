# -*- coding: utf-8 -*-
"""kashka.ui.compare_dock

Dock: compare two mission presets side-by-side.

Contracts:
- Compare is UI-only: does not change core calculations.
- Compare runs ONLY by button (no auto-run on selection changes).

Sprint2.13.22:
- Fix CompareDock structural regressions (indentation/duplicate methods).
- Add product passport compliance status (OK/WARN/FAIL) with reason tooltip.
"""

from __future__ import annotations

from pathlib import Path
import json
import re

from PySide6 import QtCore, QtGui, QtWidgets

from ..core.mission_presets import (
    list_presets,
    get_preset,
    list_products,
    get_default_preset_id,
)
from ..core.preset_inputs import inputs_from_preset_values
from ..core.calc_link import calc_link
from ..core.report_rows import build_basic_rows
from ..core.passport_contract import check_passport
from ..core.status_palette import status_rgb
from ..io.exporters import export_compare_docx_engineering, export_table_matrix_to_csv


def _set_combo_by_data(combo: QtWidgets.QComboBox, data) -> None:
    for idx in range(combo.count()):
        if combo.itemData(idx) == data:
            combo.setCurrentIndex(idx)
            return


class CompareDockController:
    def __init__(self, outer):
        self._o = outer

        self._dock: QtWidgets.QDockWidget | None = None
        self._table: QtWidgets.QTableWidget | None = None

        self._cmb_prod_a: QtWidgets.QComboBox | None = None
        self._cmb_prod_b: QtWidgets.QComboBox | None = None
        self._lbl_prod_a: QtWidgets.QLabel | None = None
        self._lbl_prod_b: QtWidgets.QLabel | None = None

        self._cmb_a: QtWidgets.QComboBox | None = None
        self._cmb_b: QtWidgets.QComboBox | None = None
        self._lbl_a: QtWidgets.QLabel | None = None
        self._lbl_b: QtWidgets.QLabel | None = None

        self._btn_run: QtWidgets.QPushButton | None = None
        self._btn_docx: QtWidgets.QPushButton | None = None
        self._btn_csv: QtWidgets.QPushButton | None = None
        self._lbl_hint: QtWidgets.QLabel | None = None
        # Reasons panel (Sprint2.18.19): show Passport reasons A/B without relying on tooltip.
        self._grp_reasons: QtWidgets.QGroupBox | None = None
        self._lbl_ra: QtWidgets.QLabel | None = None
        self._lbl_rb: QtWidgets.QLabel | None = None
        self._txt_ra: QtWidgets.QPlainTextEdit | None = None
        self._txt_rb: QtWidgets.QPlainTextEdit | None = None
        self._btn_copy_a: QtWidgets.QPushButton | None = None
        self._btn_copy_b: QtWidgets.QPushButton | None = None


        self._product_a_locked: bool = True
        self._passports_cache: dict | None = None

        # Stable table layout persistence.
        self._table_layout_timer: QtCore.QTimer | None = None

        # Metric order is a UI contract (deterministic ordering).
        self._metric_order = [
            "Propagation model",
            "Frequency",
            "Distance (x)",
            "Slant distance",
            "Tx height",
            "Rx height",
            "Pt",
            "Gt",
            "Gr",
            "Losses (Σ)",
            "Fade margin",
            "Pr required",
            "Passport",
            "Pr (calc)",
            "FSPL",
            "FSPL max",
            "Margin",
            "Margin (eff)",
            "Fresnel status",
            "Clearance ratio min",
            "Clearance ratio required",
            "Worst point X",
            "Worst clearance margin",
            "Fresnel overlap",
            "Fresnel penalty",
        ]

    # ---- QSettings helpers ----
    def _qs(self):
        return getattr(self._o, "_settings", None)

    def _qset(self, key: str, value) -> None:
        s = self._qs()
        if s is None:
            return
        try:
            s.setValue(key, value)
        except Exception:
            pass

    def _qget(self, key: str, default=None):
        s = self._qs()
        if s is None:
            return default
        try:
            return s.value(key, default)
        except Exception:
            return default

    @staticmethod
    def _parse_int_list(v):
        if v is None:
            return []
        if isinstance(v, (list, tuple)):
            out = []
            for it in v:
                try:
                    out.append(int(it))
                except Exception:
                    pass
            return out
        try:
            s = str(v).strip()
        except Exception:
            return []
        if not s:
            return []
        parts = re.split(r"[;,\s]+", s)
        out = []
        for p in parts:
            if not p:
                continue
            try:
                out.append(int(p))
            except Exception:
                pass
        return out

    def _save_col_widths(self, key: str, table: QtWidgets.QTableWidget) -> None:
        try:
            widths = [table.columnWidth(i) for i in range(table.columnCount())]
            self._qset(key, ",".join(str(int(x)) for x in widths))
        except Exception:
            pass

    def _restore_col_widths(self, key: str, table: QtWidgets.QTableWidget, *, defaults) -> None:
        widths = self._parse_int_list(self._qget(key, ""))
        if len(widths) != table.columnCount():
            widths = list(defaults)
        for i, w in enumerate(widths[: table.columnCount()]):
            try:
                table.setColumnWidth(i, int(w))
            except Exception:
                pass
        # Persist defaults on first run (when settings are empty).
        if self._parse_int_list(self._qget(key, "")) == [] and widths:
            try:
                self._qset(key, ",".join(str(int(x)) for x in widths))
            except Exception:
                pass

    def _wire_width_persist(self, table: QtWidgets.QTableWidget, key: str, *, throttle_ms: int = 250) -> None:
        hdr = table.horizontalHeader()
        timer = QtCore.QTimer()
        timer.setSingleShot(True)
        timer.setInterval(int(throttle_ms))

        def _commit():
            self._save_col_widths(key, table)

        def _schedule(*_args):
            try:
                timer.stop()
                timer.start()
            except Exception:
                _commit()

        try:
            timer.timeout.connect(_commit)
            hdr.sectionResized.connect(_schedule)
        except Exception:
            pass

        self._table_layout_timer = timer

    def _setup_table_common(self, table: QtWidgets.QTableWidget) -> None:
        table.setWordWrap(True)
        table.setAlternatingRowColors(True)
        table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        table.setSelectionMode(QtWidgets.QAbstractItemView.NoSelection)
        table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        table.horizontalHeader().setHighlightSections(False)
        table.verticalHeader().setHighlightSections(False)
        table.verticalHeader().setVisible(False)
        table.setShowGrid(True)
        table.setSortingEnabled(False)
        try:
            table.setTextElideMode(QtCore.Qt.ElideRight)
        except Exception:
            pass

        hdr = table.horizontalHeader()
        try:
            hdr.setSectionResizeMode(QtWidgets.QHeaderView.Interactive)
            hdr.setStretchLastSection(False)
        except Exception:
            pass

        # 4 columns: Metric / A / B / Unit.
        self._restore_col_widths("table/compare/widths", table, defaults=(320, 140, 140, 120, 90))
        self._wire_width_persist(table, "table/compare/widths")

    @property
    def dock(self):
        return self._dock

    def build(self) -> None:
        o = self._o

        dock = QtWidgets.QDockWidget()
        dock.setObjectName("dock_compare")
        dock.setAllowedAreas(QtCore.Qt.AllDockWidgetAreas)
        dock.setFeatures(
            QtWidgets.QDockWidget.DockWidgetMovable
            | QtWidgets.QDockWidget.DockWidgetFloatable
            | QtWidgets.QDockWidget.DockWidgetClosable
        )

        root = QtWidgets.QWidget()
        v = QtWidgets.QVBoxLayout(root)
        v.setContentsMargins(8, 6, 8, 6)

        # Products row: Product A (synced/locked) + Product B (free)
        row_prod = QtWidgets.QHBoxLayout()
        self._lbl_prod_a = QtWidgets.QLabel("Product A:")
        self._cmb_prod_a = QtWidgets.QComboBox()
        self._lbl_prod_b = QtWidgets.QLabel("Product B:")
        self._cmb_prod_b = QtWidgets.QComboBox()

        # Fill products
        lang = getattr(getattr(o, "_i18n", None), "lang", "ru")
        for pr in list_products():
            if not pr.get("enabled", True):
                continue
            pid = pr.get("id")
            label = (pr.get("name_en") or pid) if lang == "en" else (pr.get("name_ru") or pid)
            self._cmb_prod_a.addItem(label, pid)
            self._cmb_prod_b.addItem(label, pid)

        # Default: A=all, B=generic
        _set_combo_by_data(self._cmb_prod_a, "all")
        _set_combo_by_data(self._cmb_prod_b, "generic")

        row_prod.addWidget(self._lbl_prod_a)
        row_prod.addWidget(self._cmb_prod_a, 2)
        row_prod.addSpacing(8)
        row_prod.addWidget(self._lbl_prod_b)
        row_prod.addWidget(self._cmb_prod_b, 2)
        row_prod.addStretch(2)
        v.addLayout(row_prod)

        # Presets row
        top = QtWidgets.QHBoxLayout()
        self._lbl_a = QtWidgets.QLabel("A:")
        self._cmb_a = QtWidgets.QComboBox()
        self._lbl_b = QtWidgets.QLabel("B:")
        self._cmb_b = QtWidgets.QComboBox()
        self._btn_run = QtWidgets.QPushButton("Compare")

        top.addWidget(self._lbl_a)
        top.addWidget(self._cmb_a, 2)
        top.addSpacing(8)
        top.addWidget(self._lbl_b)
        top.addWidget(self._cmb_b, 2)
        top.addSpacing(8)
        top.addWidget(self._btn_run)
        v.addLayout(top)

        # Export row
        row_exp = QtWidgets.QHBoxLayout()
        self._btn_docx = QtWidgets.QPushButton("Export DOCX")
        self._btn_csv = QtWidgets.QPushButton("Export CSV")
        row_exp.addWidget(self._btn_docx)
        row_exp.addWidget(self._btn_csv)
        row_exp.addStretch(2)
        self._lbl_hint = QtWidgets.QLabel("")
        self._lbl_hint.setStyleSheet("color: palette(mid);")
        row_exp.addWidget(self._lbl_hint)
        v.addLayout(row_exp)

        table = QtWidgets.QTableWidget()
        table.setObjectName("table_compare")
        table.setColumnCount(5)
        table.setHorizontalHeaderLabels(["Metric", "A", "B", "Δ", "Unit"])
        self._setup_table_common(table)
        v.addWidget(table, 1)

        # Reasons panel (Passport A/B). Compact, always visible, empty until Compare is run.
        grp = QtWidgets.QGroupBox("Reasons")
        self._grp_reasons = grp
        hg = QtWidgets.QHBoxLayout(grp)
        hg.setContentsMargins(8, 6, 8, 6)

        # A column
        col_a = QtWidgets.QVBoxLayout()
        row_a = QtWidgets.QHBoxLayout()
        self._lbl_ra = QtWidgets.QLabel("A:")
        self._btn_copy_a = QtWidgets.QPushButton("Copy A")
        row_a.addWidget(self._lbl_ra)
        row_a.addStretch(1)
        row_a.addWidget(self._btn_copy_a)
        col_a.addLayout(row_a)
        self._txt_ra = QtWidgets.QPlainTextEdit()
        self._txt_ra.setReadOnly(True)
        self._txt_ra.setMaximumBlockCount(200)
        self._txt_ra.setPlaceholderText("")
        col_a.addWidget(self._txt_ra, 1)

        # B column
        col_b = QtWidgets.QVBoxLayout()
        row_b = QtWidgets.QHBoxLayout()
        self._lbl_rb = QtWidgets.QLabel("B:")
        self._btn_copy_b = QtWidgets.QPushButton("Copy B")
        row_b.addWidget(self._lbl_rb)
        row_b.addStretch(1)
        row_b.addWidget(self._btn_copy_b)
        col_b.addLayout(row_b)
        self._txt_rb = QtWidgets.QPlainTextEdit()
        self._txt_rb.setReadOnly(True)
        self._txt_rb.setMaximumBlockCount(200)
        self._txt_rb.setPlaceholderText("")
        col_b.addWidget(self._txt_rb, 1)

        hg.addLayout(col_a, 1)
        hg.addSpacing(8)
        hg.addLayout(col_b, 1)

        v.addWidget(grp, 0)

        dock.setWidget(root)
        try:
            o.addDockWidget(QtCore.Qt.RightDockWidgetArea, dock)
        except Exception:
            pass

        self._dock = dock
        self._table = table

        # Signals
        if self._btn_run is not None:
            self._btn_run.clicked.connect(self.run_compare)
        if self._btn_docx is not None:
            self._btn_docx.clicked.connect(self._export_docx)
        if self._btn_csv is not None:
            self._btn_csv.clicked.connect(self._export_csv)

        if self._btn_copy_a is not None:
            self._btn_copy_a.clicked.connect(lambda: self._copy_reasons("a"))
        if self._btn_copy_b is not None:
            self._btn_copy_b.clicked.connect(lambda: self._copy_reasons("b"))

        # IMPORTANT: do not auto-run compare on selection changes.
        if self._cmb_prod_a is not None:
            self._cmb_prod_a.currentIndexChanged.connect(self.reload_presets)
        if self._cmb_prod_b is not None:
            self._cmb_prod_b.currentIndexChanged.connect(self._on_product_b_changed)

        self.reload_presets()
        self._set_hint_ready()

        self._update_reasons_panel("-", "", "-", "")

        # By default, Product A is locked (synced from MainWindow).
        try:
            self._cmb_prod_a.setEnabled(False)
        except Exception:
            pass

    def set_i18n(self, i18n) -> None:
        try:
            self._dock.setWindowTitle(i18n.t("dock_compare"))
        except Exception:
            try:
                self._dock.setWindowTitle("Compare")
            except Exception:
                pass

        try:
            self._lbl_a.setText(i18n.t("cmp_preset_a"))
            self._lbl_b.setText(i18n.t("cmp_preset_b"))
            self._btn_run.setText(i18n.t("cmp_run"))

            self._lbl_prod_a.setText(i18n.t("cmp_product_a"))
            self._lbl_prod_b.setText(i18n.t("cmp_product_b"))

            self._btn_docx.setText(i18n.t("cmp_export_docx"))
            self._btn_csv.setText(i18n.t("cmp_export_csv"))

            if self._grp_reasons is not None:
                self._grp_reasons.setTitle(i18n.t("cmp_reasons"))
            if self._lbl_ra is not None:
                self._lbl_ra.setText(i18n.t("cmp_reasons_a"))
            if self._lbl_rb is not None:
                self._lbl_rb.setText(i18n.t("cmp_reasons_b"))
            if self._btn_copy_a is not None:
                self._btn_copy_a.setText(i18n.t("cmp_copy_a"))
            if self._btn_copy_b is not None:
                self._btn_copy_b.setText(i18n.t("cmp_copy_b"))

            if self._table is not None:
                self._table.setHorizontalHeaderLabels([i18n.t("th_metric"), i18n.t("cmp_col_a"), i18n.t("cmp_col_b"), "Δ", i18n.t("th_unit")])
        except Exception:
            pass

        try:
            self._rebuild_products(lang=getattr(i18n, "lang", "ru"))
        except Exception:
            pass

        self.reload_presets()
        self._set_hint_ready()

    def _rebuild_products(self, lang: str = "ru") -> None:
        if self._cmb_prod_a is None or self._cmb_prod_b is None:
            return

        cur_a = self._cmb_prod_a.currentData()
        cur_b = self._cmb_prod_b.currentData()

        self._cmb_prod_a.blockSignals(True)
        self._cmb_prod_b.blockSignals(True)
        self._cmb_prod_a.clear()
        self._cmb_prod_b.clear()

        for pr in list_products():
            if not pr.get("enabled", True):
                continue
            pid = pr.get("id")
            label = (pr.get("name_en") or pid) if lang == "en" else (pr.get("name_ru") or pid)
            self._cmb_prod_a.addItem(label, pid)
            self._cmb_prod_b.addItem(label, pid)

        _set_combo_by_data(self._cmb_prod_a, cur_a)
        _set_combo_by_data(self._cmb_prod_b, cur_b)

        self._cmb_prod_a.blockSignals(False)
        self._cmb_prod_b.blockSignals(False)

    def sync_product_a(self, product_id: str, *, lock: bool = True) -> None:
        if self._cmb_prod_a is None:
            return

        pid = str(product_id or "all")
        self._product_a_locked = bool(lock)

        try:
            self._cmb_prod_a.blockSignals(True)
            _set_combo_by_data(self._cmb_prod_a, pid)
        except Exception:
            pass
        finally:
            try:
                self._cmb_prod_a.blockSignals(False)
            except Exception:
                pass

        try:
            self._cmb_prod_a.setEnabled(not self._product_a_locked)
        except Exception:
            pass

        self.reload_presets()

    def _set_hint_ready(self) -> None:
        i18n = getattr(self._o, "_i18n", None)
        try:
            txt = i18n.t("cmp_hint") if i18n is not None else ""
        except Exception:
            txt = ""
        try:
            self._lbl_hint.setText(txt)
        except Exception:
            pass

    def _set_hint_status(self, text: str) -> None:
        try:
            self._lbl_hint.setText(str(text or ""))
        except Exception:
            pass

    def _clear_table(self) -> None:
        try:
            self._table.setRowCount(0)
        except Exception:
            pass

    def _on_product_b_changed(self) -> None:
        pb = "all"
        try:
            pb = str(self._cmb_prod_b.currentData() or "all")
        except Exception:
            pb = "all"

        try:
            default_id = get_default_preset_id(pb)
            if default_id and self._cmb_b is not None:
                _set_combo_by_data(self._cmb_b, default_id)
        except Exception:
            pass

        self.reload_presets()

    # ---- Reasons panel helpers (Sprint2.18.19) ----
    def _update_reasons_panel(self, st_a: str, rs_a: str, st_b: str, rs_b: str) -> None:
        def _fmt(st: str, rs: str) -> str:
            st = ("" if st is None else str(st)).strip()
            rs = ("" if rs is None else str(rs)).strip()
            if not st and not rs:
                return ""
            if rs:
                return f"{st}: {rs}" if st else rs
            return st

        ta = _fmt(st_a, rs_a)
        tb = _fmt(st_b, rs_b)

        try:
            if self._txt_ra is not None:
                self._txt_ra.setPlainText(ta)
            if self._txt_rb is not None:
                self._txt_rb.setPlainText(tb)
        except Exception:
            pass

        try:
            if self._btn_copy_a is not None:
                self._btn_copy_a.setEnabled(bool(ta.strip()))
            if self._btn_copy_b is not None:
                self._btn_copy_b.setEnabled(bool(tb.strip()))
        except Exception:
            pass

    def _copy_reasons(self, side: str) -> None:
        side = ("" if side is None else str(side)).strip().lower()
        txt = ""
        try:
            if side == "b":
                txt = self._txt_rb.toPlainText() if self._txt_rb is not None else ""
            else:
                txt = self._txt_ra.toPlainText() if self._txt_ra is not None else ""
        except Exception:
            txt = ""

        try:
            cb = QtGui.QGuiApplication.clipboard()
            cb.setText(txt or "")
        except Exception:
            pass


    def reload_presets(self) -> None:
        if self._cmb_a is None or self._cmb_b is None:
            return

        cur_a = self._cmb_a.currentData()
        cur_b = self._cmb_b.currentData()

        prod_a = self._cmb_prod_a.currentData() if self._cmb_prod_a is not None else None
        prod_b = self._cmb_prod_b.currentData() if self._cmb_prod_b is not None else None

        presets_a = list_presets(product=prod_a)
        presets_b = list_presets(product=prod_b)

        i18n = getattr(self._o, "_i18n", None)
        is_en = bool(i18n is not None and getattr(i18n, "lang", "ru") == "en")

        self._cmb_a.blockSignals(True)
        self._cmb_a.clear()
        for p in presets_a:
            pid = p.get("id")
            if not pid:
                continue
            txt = (p.get("name_en") or pid) if is_en else (p.get("name_ru") or pid)
            self._cmb_a.addItem(txt, pid)
        self._cmb_a.blockSignals(False)

        self._cmb_b.blockSignals(True)
        self._cmb_b.clear()
        for p in presets_b:
            pid = p.get("id")
            if not pid:
                continue
            txt = (p.get("name_en") or pid) if is_en else (p.get("name_ru") or pid)
            self._cmb_b.addItem(txt, pid)
        self._cmb_b.blockSignals(False)

        if cur_a is not None:
            i = self._cmb_a.findData(cur_a)
            if i >= 0:
                self._cmb_a.setCurrentIndex(i)
        if cur_b is not None:
            i = self._cmb_b.findData(cur_b)
            if i >= 0:
                self._cmb_b.setCurrentIndex(i)

        if self._cmb_a.count() > 0 and self._cmb_a.currentIndex() < 0:
            try:
                da = get_default_preset_id(str(prod_a or "all"))
                if da:
                    _set_combo_by_data(self._cmb_a, da)
            except Exception:
                pass
            if self._cmb_a.currentIndex() < 0:
                self._cmb_a.setCurrentIndex(0)

        if self._cmb_b.count() > 0 and self._cmb_b.currentIndex() < 0:
            try:
                db = get_default_preset_id(str(prod_b or "all"))
                if db:
                    _set_combo_by_data(self._cmb_b, db)
            except Exception:
                pass
            if self._cmb_b.currentIndex() < 0:
                self._cmb_b.setCurrentIndex(0)

        if (
            self._cmb_a.count() > 1
            and self._cmb_b.count() > 1
            and (self._cmb_prod_a is not None and self._cmb_prod_b is not None)
            and (self._cmb_prod_a.currentData() == self._cmb_prod_b.currentData())
            and (self._cmb_a.currentData() == self._cmb_b.currentData())
        ):
            self._cmb_b.setCurrentIndex(min(self._cmb_b.currentIndex() + 1, self._cmb_b.count() - 1))

        self._clear_table()
        self._set_hint_ready()

    # ---- Passport compliance ----
    def _load_passports(self) -> dict:
        if self._passports_cache is not None:
            return self._passports_cache

        p = Path(__file__).resolve().parent.parent / "data" / "product_passports.json"
        if p.exists():
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    self._passports_cache = data
                    return data
            except Exception:
                pass

        self._passports_cache = {}
        return self._passports_cache

    def _passport_status(self, product_id: str, scenario: str, inp) -> tuple[str, str]:
        """Return (status, reasons). Status in {"-","OK","WARN","FAIL"}.

        Sprint2.13.35: единый инженерный контракт (core.passport_contract).
        ВАЖНО: проверка без calc_link, только по входам.
        """

        pid = (product_id or "").strip().lower()
        if pid in ("", "all", "generic"):
            return "-", ""

        pp = self._load_passports().get(pid)
        res = check_passport(pp, product_id=pid, scenario=scenario, inp=inp)
        return res.status, (res.reasons or "")

    @staticmethod
    def _map_with_tooltip(value: str, unit: str = "", tip: str = "") -> tuple[str, str, str]:
        return (value, unit, tip)

    @staticmethod
    def _status_brush(status: str):
        """Subtle background brush for status tokens (OK/WARN/FAIL)."""
        rgb = status_rgb(status)
        if rgb is None:
            return None
        return QtGui.QBrush(QtGui.QColor(*rgb))

    # ---- Compare run ----
    def run_compare(self) -> None:
        if self._table is None or self._cmb_a is None or self._cmb_b is None:
            return

        try:
            preset_id_a = self._cmb_a.currentData()
            preset_id_b = self._cmb_b.currentData()
        except Exception:
            self._set_hint_status("ERR")
            return

        pa = get_preset(preset_id_a) if preset_id_a else None
        pb = get_preset(preset_id_b) if preset_id_b else None
        if not pa or not pb:
            self._set_hint_status("ERR")
            return

        # 1) Inputs (no calc yet) — passport validation must not depend on calc_link.
        try:
            inp_a = inputs_from_preset_values(pa.get("values", {}))
            inp_b = inputs_from_preset_values(pb.get("values", {}))
        except Exception:
            self._set_hint_status("ERR")
            return

        # 2) Passport compliance (contract) — always available, even if calc fails later.
        try:
            prod_a = str(self._cmb_prod_a.currentData() if self._cmb_prod_a is not None else "")
            prod_b = str(self._cmb_prod_b.currentData() if self._cmb_prod_b is not None else "")
        except Exception:
            prod_a, prod_b = "", ""

        st_a, rs_a = self._passport_status(prod_a, str(pa.get("scenario", "")), inp_a)
        st_b, rs_b = self._passport_status(prod_b, str(pb.get("scenario", "")), inp_b)

        self._update_reasons_panel(st_a, rs_a, st_b, rs_b)

        map_a = {"Passport": self._map_with_tooltip(st_a, "", rs_a)}
        map_b = {"Passport": self._map_with_tooltip(st_b, "", rs_b)}

        # 3) Link calc (best-effort). Compare must not die before showing contract warnings.
        had_err = False
        try:
            out_a = calc_link(inp_a)
            rows_a = build_basic_rows(inp_a, out_a)
            map_a.update({m: (v, u) for (m, v, u) in rows_a})
        except Exception:
            had_err = True

        try:
            out_b = calc_link(inp_b)
            rows_b = build_basic_rows(inp_b, out_b)
            map_b.update({m: (v, u) for (m, v, u) in rows_b})
        except Exception:
            had_err = True

        self._fill_table(map_a, map_b)
        self._set_hint_status("OK" if not had_err else "WARN")

    def _fill_table(self, map_a, map_b) -> None:
        if self._table is None:
            return
        t = self._table
        metrics = list(self._metric_order)
        t.setRowCount(len(metrics))

        def _norm_tuple(x):
            if isinstance(x, (tuple, list)):
                if len(x) >= 3:
                    return str(x[0]), str(x[1]), str(x[2] or "")
                if len(x) == 2:
                    return str(x[0]), str(x[1]), ""
            return str(x), "", ""

        def _item(x: str) -> QtWidgets.QTableWidgetItem:
            it = QtWidgets.QTableWidgetItem(str(x))
            it.setFlags(it.flags() & ~QtCore.Qt.ItemIsEditable)
            return it

        for r, m in enumerate(metrics):
            va, ua, ta = _norm_tuple(map_a.get(m, ("", "", "")))
            vb, ub, tb = _norm_tuple(map_b.get(m, ("", "", "")))
            unit = ua or ub

            t.setItem(r, 0, _item(m))

            it_a = _item(va)
            it_b = _item(vb)
            if ta:
                it_a.setToolTip(ta)
            if tb:
                it_b.setToolTip(tb)

            # Passport compliance: paint the status itself for fast operator scan.
            # Reasons remain in tooltip and are exported into Compare DOCX (cell_bg snapshot).
            if m == "Passport":
                br_a = self._status_brush(va)
                br_b = self._status_brush(vb)
                if br_a is not None:
                    it_a.setBackground(br_a)
                if br_b is not None:
                    it_b.setBackground(br_b)
            t.setItem(r, 1, it_a)
            t.setItem(r, 2, it_b)

            # Δ contract: numeric only, Δ = B - A (UI-only).
            d_txt, d_bg, d_tip = self._delta_cell(m, va, vb, unit)
            it_d = _item(d_txt)
            if d_tip:
                it_d.setToolTip(d_tip)
            if d_bg is not None:
                it_d.setBackground(d_bg)
            t.setItem(r, 3, it_d)

            t.setItem(r, 4, _item(unit))

        try:
            self._restore_col_widths("table/compare/widths", t, defaults=(320, 140, 140, 120, 90))
        except Exception:
            pass


    # ---- Δ helpers (Sprint2.13.23) ----
    @staticmethod
    def _try_float(x: str):
        try:
            s = "" if x is None else str(x).strip()
        except Exception:
            return None
        if not s:
            return None
        # Normalize decimal separator and remove thin noise.
        s = s.replace(" ", "").replace(",", ".")
        # Keep only numeric tokens (best-effort).
        m = re.match(r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$", s)
        if not m:
            return None
        try:
            v = float(s)
        except Exception:
            return None
        if v != v:  # NaN
            return None
        return v

    def _delta_cell(self, metric: str, va: str, vb: str, unit: str):
        """Return (text, QBrush|None, tooltip) for Δ column.

        Δ = B - A. Color is applied ONLY for key engineering deltas
        (Pr, Margin, Losses, Fresnel clearance) to avoid visual noise.
        """
        a = self._try_float(va)
        b = self._try_float(vb)
        if a is None or b is None:
            return "", None, ""
        d = b - a

        # Formatting by unit.
        fmt = "{:+.3f}"
        if str(unit).strip() in ("km", "m"):
            fmt = "{:+.6f}"
        txt = fmt.format(d)

        # Key metrics only.
        good_up = {"Pr (calc)", "Margin", "Margin (eff)", "Worst clearance margin"}
        good_down = {"Losses (Σ)", "Fresnel overlap", "Fresnel penalty"}

        thr = 1.0
        if str(unit).strip() == "m":
            thr = 0.5
        if str(unit).strip() == "km":
            thr = 0.001

        cls = None
        if metric in good_up:
            if d >= thr:
                cls = "OK"
            elif d <= -thr:
                cls = "FAIL"
            else:
                cls = "WARN"
        elif metric in good_down:
            if d <= -thr:
                cls = "OK"
            elif d >= thr:
                cls = "FAIL"
            else:
                cls = "WARN"

        if cls is None:
            return txt, None, "Δ = B − A"

        # Subtle (non-toxic) shading.
        rgb = status_rgb(cls)
        brush = QtGui.QBrush(QtGui.QColor(*rgb)) if rgb is not None else None
        tip = f"Δ = B − A | {cls} | thr=±{thr:g} {unit}".strip()
        return txt, brush, tip

    # ---- Export ----
    def _snapshot_matrix(self, *, color_tags: bool = False) -> list[list[str]]:
        """Snapshot as shown. For CSV, `color_tags=True` appends OK/WARN/FAIL to Δ cells."""
        t = self._table
        if t is None:
            return [[]]

        hdr = []
        for c in range(t.columnCount()):
            hi = t.horizontalHeaderItem(c)
            hdr.append(hi.text() if hi is not None else "")

        matrix: list[list[str]] = [hdr]
        for r in range(t.rowCount()):
            row: list[str] = []
            for c in range(t.columnCount()):
                it = t.item(r, c)
                txt = it.text() if it is not None else ""
                if color_tags and c == 3 and it is not None:
                    tip = it.toolTip() or ""
                    # Δ tooltip contains class token (OK/WARN/FAIL) when colored.
                    m = re.search(r"(OK|WARN|FAIL)", tip)
                    if m and txt:
                        txt = f"{txt} [{m.group(1)}]"
                row.append(txt)
            matrix.append(row)
        return matrix

    def _snapshot_bg(self):
        """Return background color matrix as RGB tuples (or None)."""
        t = self._table
        if t is None:
            return [[]]
        bg = []
        # header row
        bg.append([None for _ in range(t.columnCount())])
        for r in range(t.rowCount()):
            row = []
            for c in range(t.columnCount()):
                it = t.item(r, c)
                if it is None:
                    row.append(None)
                    continue
                br = it.background()
                try:
                    if br.style() == getattr(QtCore.Qt, 'NoBrush', getattr(QtCore.Qt.BrushStyle, 'NoBrush', None)):
                        row.append(None)
                        continue
                except Exception:
                    pass
                try:
                    col = br.color()
                    if not col.isValid():
                        row.append(None)
                        continue
                    row.append((int(col.red()), int(col.green()), int(col.blue())))
                except Exception:
                    row.append(None)
            bg.append(row)
        return bg

    def _export_docx(self) -> None:
        if self._table is None or self._table.rowCount() <= 0:
            i18n = getattr(self._o, "_i18n", None)
            msg = "Сначала нажмите «Сравнить»." if i18n is None or i18n.lang == "ru" else "Press Compare first."
            QtWidgets.QMessageBox.information(self._dock, "", msg)
            return

        i18n = getattr(self._o, "_i18n", None)
        title = "Сравнение пресетов (A/B)" if i18n is None or i18n.lang == "ru" else "Preset comparison (A/B)"

        try:
            pa = str(self._cmb_a.currentText())
            pb = str(self._cmb_b.currentText())
        except Exception:
            pa, pb = "A", "B"

        default_name = f"compare_{pa}_{pb}".replace(" ", "_")
        default_name = "".join([ch for ch in default_name if ch.isalnum() or ch in "-_."]).strip("._")
        if not default_name:
            default_name = "compare"
        default_path = str(Path.home() / f"{default_name}.docx")

        path, _ = QtWidgets.QFileDialog.getSaveFileName(self._dock, title, default_path, "DOCX (*.docx)")
        if not path:
            return
        if not path.lower().endswith(".docx"):
            path += ".docx"

        meta = {
            "Version": getattr(__import__("kashka.constants", fromlist=["VERSION"]), "VERSION", ""),
            "Build": getattr(__import__("kashka.constants", fromlist=["BUILD"]), "BUILD", ""),
            "Date": __import__("datetime").datetime.utcnow().strftime("%Y-%m-%d"),
            "Product A": str(self._cmb_prod_a.currentText()) if self._cmb_prod_a is not None else "",
            "Product B": str(self._cmb_prod_b.currentText()) if self._cmb_prod_b is not None else "",
            "Preset A": str(self._cmb_a.currentText()) if self._cmb_a is not None else "",
            "Preset B": str(self._cmb_b.currentText()) if self._cmb_b is not None else "",
        }

        matrix = self._snapshot_matrix()
        bg = self._snapshot_bg()

        # Engineering DOCX: build auto-summary from tooltips (Passport + key Δ metrics).
        summary = {"passport": {}, "deltas": []}
        try:
            tt = self._table
            if tt is not None:
                # Passport row tooltips
                pr = None
                for r in range(tt.rowCount()):
                    it0 = tt.item(r, 0)
                    if it0 and it0.text().strip() == "Passport":
                        pr = r
                        break
                if pr is not None:
                    ia = tt.item(pr, 1)
                    ib = tt.item(pr, 2)
                    summary["passport"] = {
                        "a": (ia.text() if ia else ""),
                        "b": (ib.text() if ib else ""),
                        "a_tip": (ia.toolTip() if ia else ""),
                        "b_tip": (ib.toolTip() if ib else ""),
                    }

                # Key Δ metrics tooltips (OK/WARN/FAIL class is embedded into tooltip).
                key = {"Pr (calc)", "Margin", "Losses (Σ)", "Worst clearance margin"}
                for r in range(tt.rowCount()):
                    it0 = tt.item(r, 0)
                    if not it0:
                        continue
                    metric = it0.text().strip()
                    if metric not in key:
                        continue
                    ia = tt.item(r, 1)
                    ib = tt.item(r, 2)
                    idl = tt.item(r, 3)
                    iu = tt.item(r, 4)
                    summary["deltas"].append({
                        "metric": metric,
                        "a": (ia.text() if ia else ""),
                        "b": (ib.text() if ib else ""),
                        "d": (idl.text() if idl else ""),
                        "d_tip": (idl.toolTip() if idl else ""),
                        "unit": (iu.text() if iu else ""),
                    })
        except Exception:
            summary = {"passport": {}, "deltas": []}

        export_compare_docx_engineering(matrix, path, title=title, meta=meta, header_rows=1, header_cols=1, cell_bg=bg, summary=summary)

        try:
            self._o.statusBar().showMessage(
                ("Сохранено: " if i18n is None or i18n.lang == "ru" else "Saved: ") + str(path), 6000
            )
        except Exception:
            pass

    def _export_csv(self) -> None:
        if self._table is None or self._table.rowCount() <= 0:
            i18n = getattr(self._o, "_i18n", None)
            msg = "Сначала нажмите «Сравнить»." if i18n is None or i18n.lang == "ru" else "Press Compare first."
            QtWidgets.QMessageBox.information(self._dock, "", msg)
            return

        i18n = getattr(self._o, "_i18n", None)
        title = "Экспорт сравнения" if i18n is None or i18n.lang == "ru" else "Export comparison"

        try:
            pa = str(self._cmb_a.currentText())
            pb = str(self._cmb_b.currentText())
        except Exception:
            pa, pb = "A", "B"

        default_name = f"compare_{pa}_{pb}".replace(" ", "_")
        default_name = "".join([ch for ch in default_name if ch.isalnum() or ch in "-_."]).strip("._")
        if not default_name:
            default_name = "compare"
        default_path = str(Path.home() / f"{default_name}.csv")

        path, _ = QtWidgets.QFileDialog.getSaveFileName(self._dock, title, default_path, "CSV (*.csv)")
        if not path:
            return
        if not path.lower().endswith(".csv"):
            path += ".csv"

        matrix = self._snapshot_matrix(color_tags=True)
        export_table_matrix_to_csv(matrix, path)

        try:
            self._o.statusBar().showMessage(
                ("Сохранено: " if i18n is None or i18n.lang == "ru" else "Saved: ") + str(path), 6000
            )
        except Exception:
            pass

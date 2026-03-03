# -*- coding: utf-8 -*-
"""kashka.ui.results_dock

Dock + таблица результатов отделены от main_window.py.

Задача: снизить связность MainWindow и локализовать логику таблицы/дока.
"""

from __future__ import annotations

import re

from PySide6 import QtCore, QtWidgets, QtGui

from ..core.glossary import term_tip
from ..core.status_palette import status_rgb


class CollapsibleDockTitle(QtWidgets.QWidget):
    def __init__(self, outer):
        super().__init__()
        self._outer = outer
        self._lbl = QtWidgets.QLabel("")
        self._btn = QtWidgets.QToolButton()
        self._btn.setText("▸")

        lay = QtWidgets.QHBoxLayout(self)
        lay.setContentsMargins(6, 3, 6, 3)
        lay.addWidget(self._btn)
        lay.addWidget(self._lbl, 1)

        self._btn.clicked.connect(self.toggle_collapsed)

    def set_i18n(self, i18n):
        # i18n is kashka.core.i18n.I18N, but keep it duck-typed here.
        try:
            self._lbl.setText(i18n.t("dock_results"))
        except Exception:
            self._lbl.setText("Results")

    def set_collapsed(self, collapsed: bool):
        self._btn.setText("▸" if collapsed else "▾")

    def toggle_collapsed(self):
        try:
            self._outer.toggle_dock_collapsed()
        except Exception:
            pass


class ResultsDockController:
    """Контроллер дока и таблицы результатов.

    Контроллер хранит объекты, но также заполняет совместимые поля outer:
    - outer._dock, outer._table, outer._title
    """

    def __init__(self, outer):
        self._o = outer
        self._dock = None
        self._table = None
        self._title = None

    # ---- Table layout stabilization (Dock/Таблица/Вид) ----
    def _qs(self):
        return getattr(self._o, "_settings", None)

    def _qset(self, key: str, value):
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
        # QSettings may return list/tuple or a string.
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

    def _save_col_widths(self, key: str, widths):
        try:
            widths = [int(x) for x in widths]
        except Exception:
            return
        self._qset(key, ",".join(str(x) for x in widths))

    def _restore_col_widths(self, table: QtWidgets.QTableWidget, key: str, *, defaults):
        hdr = table.horizontalHeader()
        widths = self._parse_int_list(self._qget(key, ""))
        if len(widths) != table.columnCount():
            widths = list(defaults)
        for i, w in enumerate(widths[: table.columnCount()]):
            try:
                table.setColumnWidth(i, int(w))
            except Exception:
                pass
        # Persist defaults if nothing was stored yet.
        if self._parse_int_list(self._qget(key, "")) == [] and widths:
            self._save_col_widths(key, widths)

    def _setup_table_common(self, table: QtWidgets.QTableWidget):
        table.setWordWrap(True)
        table.setAlternatingRowColors(True)
        table.verticalHeader().setVisible(False)
        table.setSortingEnabled(False)
        try:
            table.setTextElideMode(QtCore.Qt.ElideRight)
        except Exception:
            pass
        hdr = table.horizontalHeader()
        try:
            hdr.setSectionsMovable(False)
        except Exception:
            pass
        try:
            hdr.setSectionResizeMode(QtWidgets.QHeaderView.Interactive)
            hdr.setStretchLastSection(False)
        except Exception:
            pass

    def _wire_width_persist(self, table: QtWidgets.QTableWidget, key: str, *, throttle_ms: int = 250):
        # Save widths on user resize (throttled to avoid spam).
        hdr = table.horizontalHeader()
        timer = QtCore.QTimer()
        timer.setSingleShot(True)
        timer.setInterval(int(throttle_ms))

        def _commit():
            try:
                widths = [table.columnWidth(i) for i in range(table.columnCount())]
                self._save_col_widths(key, widths)
            except Exception:
                pass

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

        # Keep references alive.
        self._table_layout_timer = timer

    @property
    def dock(self):
        return self._dock

    @property
    def table(self):
        return self._table

    def build(self) -> None:
        o = self._o

        def _area_from_name(name: str):
            name = (name or "").strip().lower()
            return {
                "right": QtCore.Qt.RightDockWidgetArea,
                "bottom": QtCore.Qt.BottomDockWidgetArea,
                "left": QtCore.Qt.LeftDockWidgetArea,
                "top": QtCore.Qt.TopDockWidgetArea,
            }.get(name, QtCore.Qt.RightDockWidgetArea)

        def _name_from_area(area) -> str:
            return {
                QtCore.Qt.RightDockWidgetArea: "right",
                QtCore.Qt.BottomDockWidgetArea: "bottom",
                QtCore.Qt.LeftDockWidgetArea: "left",
                QtCore.Qt.TopDockWidgetArea: "top",
            }.get(area, "right")

        dock = QtWidgets.QDockWidget()
        dock.setObjectName("dock_results")
        dock.setAllowedAreas(QtCore.Qt.AllDockWidgetAreas)
        dock.setFeatures(
            QtWidgets.QDockWidget.DockWidgetMovable
            | QtWidgets.QDockWidget.DockWidgetFloatable
            | QtWidgets.QDockWidget.DockWidgetClosable
        )

        table = QtWidgets.QTableWidget()
        table.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)
        table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        dock.setWidget(table)

        # Stable table UX (no jitter on re-calc / language switch).
        self._setup_table_common(table)
        # 4 columns in normal mode: Metric / Value / Unit / Status.
        self._restore_col_widths(
            table,
            "table/results/widths",
            defaults=(320, 140, 90, 160),
        )
        self._wire_width_persist(table, "table/results/widths")

        # Restore last dock area (stable right/bottom UX).
        try:
            where = str(o._settings.value("dock/results_area", "right"))
        except Exception:
            where = "right"
        o.addDockWidget(_area_from_name(where), dock)

        # Track user-driven dock moves (drag/drop) and remember area.
        try:
            dock.dockLocationChanged.connect(lambda area: o._settings.setValue("dock/results_area", _name_from_area(area)))
        except Exception:
            pass

        # Remember visibility/floating as best-effort (do not force UI).
        try:
            dock.visibilityChanged.connect(lambda vis: o._settings.setValue("dock/visible", 1 if vis else 0))
        except Exception:
            pass
        try:
            dock.topLevelChanged.connect(lambda floating: o._settings.setValue("dock/floating", 1 if floating else 0))
        except Exception:
            pass

        title = CollapsibleDockTitle(o)
        dock.setTitleBarWidget(title)

        # Apply stored state (best effort).
        try:
            vis = int(o._settings.value("dock/visible", 1))
            dock.setVisible(bool(vis))
        except Exception:
            pass
        # Floating dock is allowed, but default is docked.
        try:
            floating = int(o._settings.value("dock/floating", 0))
            dock.setFloating(bool(floating))
        except Exception:
            pass

        self._dock = dock
        self._table = table
        self._title = title

        # compatibility fields on outer
        o._dock = dock
        o._table = table
        o._title = title

        # apply initial collapsed state
        try:
            o._apply_collapsed(o._dock_collapsed)
        except Exception:
            pass

    def refresh_table(self, rows, *, transpose: bool, i18n) -> None:
        """Заполнить таблицу текущими результатами."""
        t = self._table
        if t is None:
            return

        # Minimal table tooltips required by Sprint2.8.23:
        # FSPL, Pr, Margin, Losses (RU/EN safe, matched by i18n metric strings).
        metric_term = {
            i18n.t("metric_fspl"): "fspl",
            i18n.t("metric_pr"): "pr",
            i18n.t("metric_margin"): "margin",
            i18n.t("metric_losses"): "losses",
        }
        def _tip_for_metric(m: str) -> str:
            term = metric_term.get(m)
            return term_tip(term, i18n.lang) if term else ""

        def _parse_float(s: str):
            try:
                s = str(s).strip().replace(",", ".")
                # keep leading sign and digits/dot only
                m = []
                for ch in s:
                    if ch.isdigit() or ch in "+-.":
                        m.append(ch)
                    elif ch == " ":
                        continue
                    else:
                        break
                return float("".join(m))
            except Exception:
                return None

        def _status_for_row(metric: str, value_s: str, unit: str) -> str:
            """
            Operational status heuristic:
            - Margin (dB): FAIL <0, WARN 0..10, OK >10
            - Clearance ratio: use Clearance line / Clearance needed. FAIL <0.6, WARN 0.6..1.0, OK >=1.0
            - Pr vs required: compare Pr(calc) to Pr required. FAIL if below, WARN if within 3 dB above, else OK.
            Fallback: empty.
            """
            m = (metric or "").strip().lower()
            v = _parse_float(value_s)
            if v is None:
                return ""
            if m in ("margin",) and unit.lower() == "db":
                if v < 0:
                    return "FAIL"
                if v < 10:
                    return "WARNING"
                return "OK"
            if m in ("pr (calc)", "pr") and unit.lower() == "dbm":
                # find required row in current dataset is handled in second pass
                return ""  # computed later
            if m in ("clearance line", "clearance needed"):
                return ""  # computed later
            return ""

        def _status_brush(status: str):
            """Background brush for status tokens (OK/WARN/FAIL), aligned with Compare dock."""
            rgb = status_rgb(status)
            if rgb is None:
                return None
            return QtGui.QBrush(QtGui.QColor(*rgb))

        if not transpose:
            # two-pass helpers
            m2v = {str(m): (str(v), str(u)) for (m, v, u) in rows}
            pr = _parse_float(m2v.get('Pr (calc)', ('', ''))[0])
            pr_req = _parse_float(m2v.get('Pr required', ('', ''))[0])
            cl = _parse_float(m2v.get('Clearance line', ('', ''))[0])
            cn = _parse_float(m2v.get('Clearance needed', ('', ''))[0])
            t.clear()
            t.setColumnCount(4)
            t.setRowCount(len(rows))
            t.setHorizontalHeaderLabels([i18n.t("th_metric"), i18n.t("th_value"), i18n.t("th_unit"), getattr(i18n, "t", lambda k: {"th_status":"Status"}.get(k,k))("th_status")])
            for r, (m, v, u) in enumerate(rows):
                it_m = QtWidgets.QTableWidgetItem(m)
                tt = _tip_for_metric(m)
                if tt:
                    it_m.setToolTip(tt)
                t.setItem(r, 0, it_m)
                it_v = QtWidgets.QTableWidgetItem(v)
                it_u = QtWidgets.QTableWidgetItem(u)
                # Apply same tooltip to the entire row cells (metric/value/unit)
                # for required key metrics to make discovery easier.
                if tt:
                    it_v.setToolTip(tt)
                    it_u.setToolTip(tt)
                t.setItem(r, 1, it_v)
                t.setItem(r, 2, it_u)
                # Status column
                st = _status_for_row(m, v, u)
                # compute composite statuses
                if (m or '').strip() == 'Pr (calc)' and pr is not None and pr_req is not None:
                    if pr < pr_req:
                        st = 'FAIL'
                    elif pr < (pr_req + 3.0):
                        st = 'WARNING'
                    else:
                        st = 'OK'
                if (m or '').strip() == 'Clearance line' and cl is not None and cn is not None and cn > 0:
                    ratio = cl / cn
                    if ratio < 0.6:
                        st = 'FAIL'
                    elif ratio < 1.0:
                        st = 'WARNING'
                    else:
                        st = 'OK'
                it_s = QtWidgets.QTableWidgetItem(st)
                br = _status_brush(st)
                if br is not None:
                    try:
                        it_s.setBackground(br)
                    except Exception:
                        pass
                t.setItem(r, 3, it_s)
            # No content-driven auto-resize: keep deterministic column widths.
            self._restore_col_widths(t, "table/results/widths", defaults=(320, 140, 90, 160))
            return
            return

        t.clear()
        t.setRowCount(4)
        t.setColumnCount(len(rows))
        t.setVerticalHeaderLabels([i18n.t("th_metric"), i18n.t("th_value"), i18n.t("th_unit"), getattr(i18n, "t", lambda k: {"th_status":"Status"}.get(k,k))("th_status")])
        for c, (m, v, u) in enumerate(rows):
            it_m = QtWidgets.QTableWidgetItem(m)
            tt = _tip_for_metric(m)
            if tt:
                it_m.setToolTip(tt)
            t.setItem(0, c, it_m)
            it_v = QtWidgets.QTableWidgetItem(v)
            it_u = QtWidgets.QTableWidgetItem(u)
            if tt:
                it_v.setToolTip(tt)
                it_u.setToolTip(tt)
            t.setItem(1, c, it_v)
            t.setItem(2, c, it_u)
            st = _status_for_row(m, v, u)
            # compute Pr and clearance statuses using dataset
            # (simple map, recomputed each call)
            m2v = {str(m): (str(v), str(u)) for (m, v, u) in rows}
            pr = _parse_float(m2v.get('Pr (calc)', ('', ''))[0])
            pr_req = _parse_float(m2v.get('Pr required', ('', ''))[0])
            cl = _parse_float(m2v.get('Clearance line', ('', ''))[0])
            cn = _parse_float(m2v.get('Clearance needed', ('', ''))[0])
            if (m or '').strip() == 'Pr (calc)' and pr is not None and pr_req is not None:
                if pr < pr_req:
                    st = 'FAIL'
                elif pr < (pr_req + 3.0):
                    st = 'WARNING'
                else:
                    st = 'OK'
            if (m or '').strip() == 'Clearance line' and cl is not None and cn is not None and cn > 0:
                ratio = cl / cn
                if ratio < 0.6:
                    st = 'FAIL'
                elif ratio < 1.0:
                    st = 'WARNING'
                else:
                    st = 'OK'
            it_s = QtWidgets.QTableWidgetItem(st)
            br = _status_brush(st)
            if br is not None:
                try:
                    it_s.setBackground(br)
                except Exception:
                    pass
            t.setItem(3, c, it_s)
        # Transpose mode: keep stable per-column width (operator can scroll).
        try:
            w = int(self._qget("table/results/trans_col_w", 170))
        except Exception:
            w = 170
        for i in range(t.columnCount()):
            try:
                t.setColumnWidth(i, w)
            except Exception:
                pass
        try:
            t.horizontalHeader().sectionResized.connect(lambda *_a: self._qset("table/results/trans_col_w", t.columnWidth(0)))
        except Exception:
            pass

# -*- coding: utf-8 -*-
"""kashka.graph.pg_controller

График (pyqtgraph) отделён от main_window.py.

Задача: держать UI-слой и график раздельно, чтобы:
- не править 1000+ строк ради одного hover-а;
- уменьшить шанс регрессий ("чиню и ломаю");
- подготовить базу для дальнейшей декомпозиции UI.

Контракт:
- при импорте модуль не создаёт Qt-объекты и не запускает расчёты;
- GraphController управляет только отображением.
"""

from __future__ import annotations

import math
import time
from typing import Tuple, Callable

from PySide6 import QtCore
import pyqtgraph as pg

from ..core.rf import fspl_db
from ..core.calc_link import fspl_max_db
from ..core.plot_math import build_fspl_and_fresnel_curves
from ..core.i18n import I18N
from .contract import GraphParams


class SafeViewBox(pg.ViewBox):
    """Защита от вложенных setRange (pyqtgraph иногда может зациклиться)."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self._in_range = False

    def setRange(self, *a, **k):
        if self._in_range:
            return
        self._in_range = True
        try:
            return super().setRange(*a, **k)
        finally:
            self._in_range = False


def _rect_bounds(vr: "QtCore.QRectF") -> Tuple[float, float, float, float]:
    """Return (x_min, x_max, y_min, y_max) robustly for a QRectF.

    pyqtgraph может отдавать QRectF с перевёрнутыми границами при инверсиях/масштабах;
    здесь нормализуем.
    """
    x1 = float(min(vr.left(), vr.right()))
    x2 = float(max(vr.left(), vr.right()))
    y1 = float(min(vr.top(), vr.bottom()))
    y2 = float(max(vr.top(), vr.bottom()))
    return (x1, x2, y1, y2)


def _pick_anchor(vr: "QtCore.QRectF", x: float, y: float) -> Tuple[float, float]:
    """Pick tooltip anchor to avoid clipping near plot edges.

    Rationale:
    - hover tooltip is drawn in scene space; when user zooms hard or stays at borders,
      anchor based only on center may place the tooltip outside the view.
    - we use an edge threshold (fraction of current view range) to bias anchor to
      the inside, and fall back to 0.5 for the mid area.
    """
    x1, x2, y1, y2 = _rect_bounds(vr)
    w = max(1e-9, x2 - x1)
    h = max(1e-9, y2 - y1)

    thx = w * 0.18
    thy = h * 0.18

    if (x - x1) < thx:
        ax = 0.0
    elif (x2 - x) < thx:
        ax = 1.0
    else:
        ax = 0.5

    if (y - y1) < thy:
        ay = 0.0
    elif (y2 - y) < thy:
        ay = 1.0
    else:
        ay = 0.5

    return (ax, ay)


def _clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def _clamp_to_view(vr: "QtCore.QRectF", x: float, y: float, mx: float, my: float) -> Tuple[float, float]:
    x1, x2, y1, y2 = _rect_bounds(vr)
    return (_clamp(x, x1 + mx, x2 - mx), _clamp(y, y1 + my, y2 - my))




_TAG_HOVER = 'kashka_hover'
_TAG_VLINE = 'kashka_vline'
_TAG_HLINE = 'kashka_hline'


def _scrub_plot_items(plot: pg.PlotWidget) -> None:
    """Remove stale hover items if they exist.

    Причина: при реинициализации UI (или пересоздании контроллера)
    в сцене могут остаться старые TextItem/InfiniteLine.
    Это выглядит как 'hover с дублями' и странный z-order.

    Мы удаляем только помеченные элементы (tag через setData(0, ...)).
    """
    try:
        pi = plot.getPlotItem()
        # PlotItem.items может быть list/set; делаем копию.
        items = list(getattr(pi, 'items', []) or [])
        for it in items:
            try:
                tag = it.data(0)
            except Exception:
                continue
            if tag in (_TAG_HOVER, _TAG_VLINE, _TAG_HLINE):
                try:
                    pi.removeItem(it)
                except Exception:
                    try:
                        plot.removeItem(it)
                    except Exception:
                        pass
    except Exception:
        return


def _scrub_scene_proxy(plot: pg.PlotWidget) -> None:
    """Remove stale SignalProxy from the plot scene.

    Symptom: duplicated hover / crosshair updates after UI re-init.
    Root cause: old controllers may stay alive for a short time, but their
    SignalProxy objects remain connected to scene.sigMouseMoved.

    We store the last proxy on the scene as `_kashka_mouse_proxy` and delete it
    before installing a new one.
    """
    try:
        sc = plot.scene()
        old = getattr(sc, "_kashka_mouse_proxy", None)
        if old is None:
            return
        try:
            old.blockSignals(True)
        except Exception:
            pass
        try:
            old.deleteLater()
        except Exception:
            pass
        try:
            setattr(sc, "_kashka_mouse_proxy", None)
        except Exception:
            pass
    except Exception:
        return
class GraphController:
    """Управляет объектами графика и hover-логикой.

    Контракт:
    - контроллер не знает про конкретные UI-виджеты MainWindow;
    - параметры графика приходят через get_params() -> GraphParams.
    """

    def __init__(
        self,
        plot: pg.PlotWidget,
        *,
        get_params: Callable[[], GraphParams],
        i18n: I18N,
    ):
        self._plot = plot
        self._get_params = get_params
        self._i18n = i18n

        self._curve_fspl = None
        self._curve_fresnel = None
        self._marker = None
        self._vline = None
        self._hline = None
        self._hover = None
        self._proxy = None

        self._last_hover_ts = 0.0
        self._last_hover_x = None
        self._last_hover_y = None

        self._built = False

    @property
    def plot(self):
        return self._plot

    def _apply_axis_labels(self) -> None:
        """Подписи осей держим синхронно с языком UI."""
        try:
            i = self._i18n
            self.plot.setLabel('bottom', i.t('lbl_dist_axis'), units=i.t('u_km'))
            self.plot.setLabel('left', i.t('lbl_height'), units=i.t('u_m'))
        except Exception:
            return

    def set_i18n(self, i18n: I18N) -> None:
        """Обновляет ссылки на I18N (MainWindow меняет объект при переключении языка)."""
        self._i18n = i18n
        self._apply_axis_labels()
        # Hover использует self._i18n при каждом движении мыши,
        # поэтому достаточно скрыть текущий tooltip.
        self.hide_hover()

    def build(self) -> None:
        p = self.plot
        # Убираем потенциальные остатки hover/crosshair от предыдущих контроллеров
        _scrub_plot_items(p)
        # И удаляем потенциальный "подвисший" SignalProxy (иначе hover может дублироваться)
        _scrub_scene_proxy(p)
        # Защита от дублей: build() может быть вызван повторно при реинициализации UI.
        if self._built:
            self._apply_axis_labels()
            return

        p.showGrid(x=True, y=True, alpha=0.2)
        self._apply_axis_labels()

        self._curve_fspl = p.plot([], [], pen=pg.mkPen(width=2))
        self._curve_fresnel = p.plot([], [], pen=pg.mkPen(width=2, style=QtCore.Qt.DashLine))
        self._marker = p.plot([], [], symbol="o", symbolSize=9)
        try:
            self._marker.setZValue(1000)
        except Exception:
            pass

        self._vline = pg.InfiniteLine(angle=90, movable=False)
        self._hline = pg.InfiniteLine(angle=0, movable=False)
        try:
            self._vline.setData(0, _TAG_VLINE)
            self._hline.setData(0, _TAG_HLINE)
        except Exception:
            pass
        p.addItem(self._vline, ignoreBounds=True)
        p.addItem(self._hline, ignoreBounds=True)
        self._vline.setVisible(False)
        self._hline.setVisible(False)
        self._vline.setZValue(9000)
        self._hline.setZValue(9000)

        self._hover = pg.TextItem("", anchor=(0, 1))
        try:
            self._hover.setData(0, _TAG_HOVER)
        except Exception:
            pass
        self._hover.setZValue(10000)
        self._hover.setVisible(False)
        p.addItem(self._hover, ignoreBounds=True)

        # Mouse hover (keep only one active proxy per scene)
        self._proxy = pg.SignalProxy(p.scene().sigMouseMoved, rateLimit=60, slot=self._on_mouse_moved)
        try:
            setattr(p.scene(), "_kashka_mouse_proxy", self._proxy)
        except Exception:
            pass

        self._built = True

    def hide_hover(self) -> None:
        self._last_hover_x = None
        self._last_hover_y = None
        if self._hover is not None:
            self._hover.setVisible(False)
        if self._vline is not None:
            self._vline.setVisible(False)
        if self._hline is not None:
            self._hline.setVisible(False)

    def set_marker(self, x_km: float, h_m: float) -> None:
        if self._marker is None:
            return
        self._marker.setData([x_km], [h_m])

    def rebuild_curves(self) -> float:
        p = self._get_params()

        f = float(p.freq_mhz)
        h_tx = float(p.h_tx_m)
        pt = float(p.pt_dbm)
        gt = float(p.gt_dbi)
        gr = float(p.gr_dbi)
        pr_req = float(p.pr_req_dbm)
        fade = float(p.fade_db)
        losses = float(p.losses_db)

        k = float(p.fresnel_k)
        hmax = float(p.hmax_m)
        hstep = float(p.hstep_m)
        xmax = float(p.xmax_km)

        fspl_max = fspl_max_db(pt, gt, gr, losses, fade, pr_req)

        curves = build_fspl_and_fresnel_curves(
            freq_mhz=f,
            h_tx_m=h_tx,
            fspl_max_db=fspl_max,
            fresnel_k=k,
            hmax_m=hmax,
            hstep_m=hstep,
            xmax_km=xmax,
        )

        if self._curve_fspl is not None:
            self._curve_fspl.setData(curves.fspl_xs_km, curves.fspl_hs_m)
        if self._curve_fresnel is not None:
            self._curve_fresnel.setData(curves.fresnel_xs_km, curves.fresnel_hs_m)

        try:
            self.plot.setXRange(0.0, xmax, padding=0.02)
            self.plot.setYRange(0.0, hmax, padding=0.02)
        except Exception:
            pass


        # Подписи осей могут зависеть от языка UI
        self._apply_axis_labels()

        return fspl_max

    def _on_mouse_moved(self, evt) -> None:
        try:
            pos = evt[0]
        except Exception:
            return

        vb = self.plot.getViewBox()
        if not vb.sceneBoundingRect().contains(pos):
            self.hide_hover()
            return

        mp = vb.mapSceneToView(pos)
        x0 = float(mp.x())
        y0 = float(mp.y())
        if not (math.isfinite(x0) and math.isfinite(y0)):
            self.hide_hover()
            return

        # positional debounce: не дёргаем hover, если курсор почти не сдвинулся
        try:
            lx = self._last_hover_x
            ly = self._last_hover_y
            if lx is not None and ly is not None:
                if abs(x0 - float(lx)) < 1e-4 and abs(y0 - float(ly)) < 1e-2:
                    return
        except Exception:
            pass
        self._last_hover_x = x0
        self._last_hover_y = y0

        now = time.time()
        if (now - self._last_hover_ts) < 0.015:
            return
        self._last_hover_ts = now

        if self._vline is not None:
            self._vline.setPos(x0)
            self._vline.setVisible(True)
        if self._hline is not None:
            self._hline.setPos(y0)
            self._hline.setVisible(True)

        p = self._get_params()
        f = float(p.freq_mhz)
        h_tx = float(p.h_tx_m)

        slant_km = math.hypot(max(0.0, x0), abs(float(y0) - h_tx) / 1000.0)
        slant_km = max(1e-6, slant_km)
        fspl = fspl_db(f, slant_km)

        i = self._i18n
        html = (
            "<div style='background-color:rgba(20,20,20,180);color:white;padding:6px;'>"
            f"<b>{i.t('hover_distance')}</b> = {x0:.3f} {i.t('u_km')}<br/>"
            f"<b>{i.t('hover_height')}</b> = {y0:.1f} {i.t('u_m')}<br/>"
            f"<b>{i.t('hover_txrx')}</b> = {slant_km:.3f} {i.t('u_km')}<br/>"
            f"<b>{i.t('hover_fspl')}</b> = {fspl:.2f} {i.t('u_db')}<br/>"
            "</div>"
        )

        if self._hover is None:
            return

        self._hover.setHtml(html)

        vr = vb.viewRect()
        if vr is None:
            self._hover.setPos(x0, y0)
            self._hover.setVisible(True)
            return

        anchor = _pick_anchor(vr, x0, y0)
        self._hover.setAnchor(anchor)

        x1, x2, y1, y2 = _rect_bounds(vr)
        w = max(1e-9, x2 - x1)
        h = max(1e-9, y2 - y1)

        # margin/offset: в доле текущего масштаба, с нижними границами
        mx = max(w * 0.02, 1e-6)
        my = max(h * 0.04, 1e-3)
        dx = max(w * 0.02, 1e-6)
        dy = max(h * 0.04, 1e-3)

        # Offset direction: if anchor is centered, push away from the center.
        cx = (x1 + x2) / 2.0
        cy = (y1 + y2) / 2.0
        if anchor[0] == 0.0:
            ox = +dx
        elif anchor[0] == 1.0:
            ox = -dx
        else:
            ox = +dx if x0 <= cx else -dx

        if anchor[1] == 0.0:
            oy = +dy
        elif anchor[1] == 1.0:
            oy = -dy
        else:
            oy = +dy if y0 <= cy else -dy

        px, py = _clamp_to_view(vr, x0 + ox, y0 + oy, mx, my)
        self._hover.setPos(px, py)
        self._hover.setVisible(True)

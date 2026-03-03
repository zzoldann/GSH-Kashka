# FIXPACK Sprint2.20.49_fix5 LEFTPANEL_V6
import os
from pathlib import Path

def _log(line: str):
    try:
        d = os.environ.get("KASHKA_FIXPACK_LOGS_DIR") or r"C:\PROJECTS\Kashka\_logs"
        Path(d).mkdir(parents=True, exist_ok=True)
        p = Path(d) / "fixpack_ui_leftpanel_latest.log"
        prev = p.read_text(encoding="utf-8", errors="ignore") if p.exists() else ""
        p.write_text(prev + line + "\n", encoding="utf-8")
    except Exception:
        pass

def _mw():
    from PySide6 import QtWidgets
    app = QtWidgets.QApplication.instance()
    if not app:
        return None
    wins = [w for w in app.topLevelWidgets() if isinstance(w, QtWidgets.QMainWindow)]
    return wins[0] if wins else None

def _find_nav():
    from PySide6 import QtWidgets
    app = QtWidgets.QApplication.instance()
    if not app:
        return None
    want = ["пресеты", "трасса", "радиолиния", "порог", "запас"]
    # QToolBox
    for tb in app.allWidgets():
        if isinstance(tb, QtWidgets.QToolBox):
            hits = sum(1 for i in range(tb.count()) for k in want if k in (tb.itemText(i) or "").lower())
            if hits >= 2:
                return tb
    # QTabWidget
    for tw in app.allWidgets():
        if isinstance(tw, QtWidgets.QTabWidget):
            hits = sum(1 for i in range(tw.count()) for k in want if k in (tw.tabText(i) or "").lower())
            if hits >= 2:
                return tw
    return None

def _disable_hscroll(rootw):
    from PySide6 import QtWidgets, QtCore
    for sa in rootw.findChildren(QtWidgets.QScrollArea):
        sa.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        sa.setWidgetResizable(True)
        _log("[LEFT] ScrollArea horizontal OFF")

def _clamp_inputs(rootw, maxw: int):
    from PySide6 import QtWidgets
    for cls in (QtWidgets.QLineEdit, QtWidgets.QComboBox, QtWidgets.QSpinBox, QtWidgets.QDoubleSpinBox):
        for w in rootw.findChildren(cls):
            try:
                w.setMaximumWidth(maxw)
                sp = w.sizePolicy()
                sp.setHorizontalPolicy(QtWidgets.QSizePolicy.Policy.Expanding)
                w.setSizePolicy(sp)
            except Exception:
                pass
    for lb in rootw.findChildren(QtWidgets.QLabel):
        try:
            lb.setWordWrap(True)
        except Exception:
            pass

def _apply():
    nav = _find_nav()
    mw = _mw()
    if mw is None:
        _log("[LEFT] mainwindow not found")
        return
    if nav is None:
        _log("[LEFT] nav (QToolBox/QTabWidget) not found")
        return

    mw_w = max(600, mw.width())
    target = int(mw_w * 0.26)   # ~ -25% against previous wide default
    target = max(260, min(420, target))

    nav.setMinimumWidth(max(220, int(target * 0.85)))
    nav.setMaximumWidth(target)
    nav.updateGeometry()

    _disable_hscroll(nav)
    _clamp_inputs(nav, maxw=max(180, target - 60))

    _log(f"[LEFT] applied nav min={nav.minimumWidth()} max={nav.maximumWidth()} target={target} mw={mw_w}")

def install():
    from PySide6 import QtCore
    start = QtCore.QElapsedTimer(); start.start()
    t = QtCore.QTimer(); t.setInterval(400)
    def tick():
        _apply()
        if start.elapsed() > 25000:
            t.stop()
    t.timeout.connect(tick)
    t.start()
    _apply()

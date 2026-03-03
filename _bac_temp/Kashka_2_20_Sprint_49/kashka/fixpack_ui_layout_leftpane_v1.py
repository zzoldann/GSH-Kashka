# FIXPACK Sprint2.20.49_fix1 LEFTPANE_MODULE
import os
from pathlib import Path

def _log(msg: str):
    try:
        logs_dir = os.environ.get("KASHKA_FIXPACK_LOGS_DIR") or r"C:\PROJECTS\Kashka\_logs"
        Path(logs_dir).mkdir(parents=True, exist_ok=True)
        fp = Path(logs_dir) / "fixpack_ui_leftpane_latest.log"
        prev = fp.read_text(encoding="utf-8", errors="ignore") if fp.exists() else ""
        fp.write_text(prev + msg + "\n", encoding="utf-8")
    except Exception:
        pass

def _tune_splitter_once():
    try:
        from PySide6 import QtWidgets, QtCore
        app = QtWidgets.QApplication.instance()
        if app is None:
            return
        splitters = [w for w in app.allWidgets() if isinstance(w, QtWidgets.QSplitter)]
        best = None
        best_sum = 0
        for sp in splitters:
            if sp.orientation() != QtCore.Qt.Orientation.Horizontal:
                continue
            sizes = sp.sizes()
            if len(sizes) < 2:
                continue
            s = sum(sizes)
            if s > best_sum and min(sizes[:2]) > 0:
                best = sp
                best_sum = s
        if best is None:
            _log("[LEFTPANE] no suitable splitter found")
            return
        sizes = best.sizes()
        left, right = sizes[0], sizes[1]
        new_left = max(50, int(left * 0.75))
        delta = left - new_left
        sizes[0] = new_left
        sizes[1] = right + max(0, delta)
        best.setSizes(sizes)
        _log(f"[LEFTPANE] tuned splitter: left {left}->{sizes[0]}, right {right}->{sizes[1]}")
    except Exception as e:
        _log("[LEFTPANE] error: " + repr(e))

def install():
    """Schedule left pane shrink by 25% (idempotent)."""
    try:
        from PySide6 import QtCore
        QtCore.QTimer.singleShot(0, _tune_splitter_once)
        QtCore.QTimer.singleShot(200, _tune_splitter_once)
        QtCore.QTimer.singleShot(800, _tune_splitter_once)
    except Exception:
        pass

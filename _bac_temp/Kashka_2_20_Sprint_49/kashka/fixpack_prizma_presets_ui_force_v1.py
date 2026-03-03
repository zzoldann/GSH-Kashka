# FIXPACK Sprint2.20.49_fix2 PRIZMA_PRESETS_UI_FORCE_MODULE
import os
from pathlib import Path

_PRESETS = [
  "PRIZMA_1G1_default_300_GFSK",
  "PRIZMA_1G1_10ch_300_GFSK",
]

def _log(msg: str):
    try:
        logs_dir = os.environ.get("KASHKA_FIXPACK_LOGS_DIR") or r"C:\PROJECTS\Kashka\_logs"
        Path(logs_dir).mkdir(parents=True, exist_ok=True)
        fp = Path(logs_dir) / "fixpack_prizma_presets_ui_force_latest.log"
        prev = fp.read_text(encoding="utf-8", errors="ignore") if fp.exists() else ""
        fp.write_text(prev + msg + "\n", encoding="utf-8")
    except Exception:
        pass

def _looks_like_preset_name(s: str) -> bool:
    if not s:
        return False
    ss = str(s)
    # Typical: uppercase with underscores and digits OR contains "default"
    if "default" in ss.lower():
        return True
    if sum(c.isupper() for c in ss) >= 4 and "_" in ss and any(c.isdigit() for c in ss):
        return True
    return False

def _inject_once():
    try:
        from PySide6 import QtWidgets
        app = QtWidgets.QApplication.instance()
        if app is None:
            _log("[PRESETS] no QApplication")
            return
        combos = [w for w in app.allWidgets() if isinstance(w, QtWidgets.QComboBox)]
        touched = 0
        added_total = 0
        for cb in combos:
            try:
                n = cb.count()
                if n <= 0:
                    continue
                # Decide whether this combo is a preset combo:
                sample = [cb.itemText(i) for i in range(min(n, 25))]
                if not any(_looks_like_preset_name(x) for x in sample):
                    # also accept by objectName/accessibility
                    on = (cb.objectName() or "").lower()
                    an = (cb.accessibleName() or "").lower()
                    tt = (cb.toolTip() or "").lower()
                    if not ("preset" in on or "пресет" in on or "preset" in an or "пресет" in an or "preset" in tt or "пресет" in tt):
                        continue
                existing = set(sample + [cb.itemText(i) for i in range(n)])
                add_here = 0
                for p in _PRESETS:
                    if p not in existing:
                        cb.addItem(p)
                        add_here += 1
                if add_here:
                    touched += 1
                    added_total += add_here
            except Exception:
                continue
        _log(f"[PRESETS] combos={len(combos)} touched={touched} added_total={added_total}")
    except Exception as e:
        _log("[PRESETS] error: " + repr(e))

def install():
    try:
        from PySide6 import QtCore
        QtCore.QTimer.singleShot(0, _inject_once)
        QtCore.QTimer.singleShot(250, _inject_once)
        QtCore.QTimer.singleShot(900, _inject_once)
        QtCore.QTimer.singleShot(2000, _inject_once)
    except Exception:
        pass

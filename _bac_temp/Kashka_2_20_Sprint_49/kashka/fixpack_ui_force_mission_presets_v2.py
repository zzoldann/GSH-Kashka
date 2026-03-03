# FIXPACK Sprint2.20.49_fix5 PRESETS_FORCE_V2
import os
from pathlib import Path

PRESETS = [
    ("PRIZMA_1G1_default_300_GFSK", {"product":"GSH PRIZMA 1.G1","freq":300,"mod":"GFSK (PRIZMA)"}),
    ("PRIZMA_1G1_10ch_300_GFSK",    {"product":"GSH PRIZMA 1.G1","freq":300,"mod":"GFSK (PRIZMA)"}),
]

def _log(line: str):
    try:
        d = os.environ.get("KASHKA_FIXPACK_LOGS_DIR") or r"C:\PROJECTS\Kashka\_logs"
        Path(d).mkdir(parents=True, exist_ok=True)
        p = Path(d) / "fixpack_ui_presets_latest.log"
        prev = p.read_text(encoding="utf-8", errors="ignore") if p.exists() else ""
        p.write_text(prev + line + "\n", encoding="utf-8")
    except Exception:
        pass

def _find_mission_page():
    from PySide6 import QtWidgets
    app = QtWidgets.QApplication.instance()
    if not app:
        return None
    # Prefer QToolBox item "Пресеты миссии"
    for tb in app.allWidgets():
        if isinstance(tb, QtWidgets.QToolBox):
            for i in range(tb.count()):
                if "пресеты миссии" in (tb.itemText(i) or "").lower():
                    return tb.widget(i)
    # Fallback: any page containing label "Пресеты миссии"
    for w in app.allWidgets():
        if isinstance(w, QtWidgets.QWidget):
            for lb in w.findChildren(QtWidgets.QLabel):
                if "пресеты миссии" in (lb.text() or "").lower():
                    return w
    return None

def _find_layout(w):
    from PySide6 import QtWidgets
    if w is None:
        return None, None
    if isinstance(w.layout(), QtWidgets.QFormLayout):
        return "form", w.layout()
    for ch in w.findChildren(QtWidgets.QWidget):
        lay = ch.layout()
        if isinstance(lay, QtWidgets.QFormLayout):
            return "form", lay
    # Any layout fallback
    if w.layout() is not None:
        return "any", w.layout()
    for ch in w.findChildren(QtWidgets.QWidget):
        if ch.layout() is not None:
            return "any", ch.layout()
    return None, None

def _apply_setting(st: dict):
    from PySide6 import QtWidgets
    app = QtWidgets.QApplication.instance()
    if not app:
        return
    prod = st.get("product"); freq = st.get("freq"); mod = st.get("mod")
    combos = [w for w in app.allWidgets() if isinstance(w, QtWidgets.QComboBox)]
    if prod:
        for cb in combos:
            try:
                if cb.findText(prod) >= 0:
                    cb.setCurrentText(prod)
                    _log("[PRESET] product="+prod)
                    break
            except Exception:
                pass
    if mod:
        for cb in combos:
            try:
                if cb.findText(mod) >= 0:
                    cb.setCurrentText(mod)
                    _log("[PRESET] mod="+mod)
                    break
            except Exception:
                pass
    spins = [w for w in app.allWidgets() if isinstance(w, (QtWidgets.QSpinBox, QtWidgets.QDoubleSpinBox))]
    if freq is not None:
        for sp in spins:
            try:
                if float(sp.minimum()) <= float(freq) <= float(sp.maximum()):
                    sp.setValue(float(freq))
                    _log("[PRESET] freq="+str(freq))
                    break
            except Exception:
                pass
        for cb in combos:
            try:
                if cb.findText(str(freq)) >= 0:
                    cb.setCurrentText(str(freq))
                    _log("[PRESET] freq(combo)="+str(freq))
                    break
            except Exception:
                pass

def _ensure():
    from PySide6 import QtWidgets
    page = _find_mission_page()
    if page is None:
        _log("[PRESET] mission page not found")
        return
    kind, lay = _find_layout(page)
    if lay is None:
        _log("[PRESET] layout not found in mission page")
        return

    # find existing combobox by objectName or label
    cb = None
    for w in page.findChildren(QtWidgets.QComboBox):
        if "preset" in (w.objectName() or "").lower() or "пресет" in (w.objectName() or "").lower():
            cb = w; break

    if cb is None:
        cb = QtWidgets.QComboBox()
        cb.setObjectName("fixpack_preset_combo")
        if kind == "form":
            lay.addRow(QtWidgets.QLabel("Пресет"), cb)
        else:
            row = QtWidgets.QWidget()
            hl = QtWidgets.QHBoxLayout(row); hl.setContentsMargins(0,0,0,0)
            hl.addWidget(QtWidgets.QLabel("Пресет"))
            hl.addWidget(cb, 1)
            try:
                lay.addWidget(row)
            except Exception:
                pass
        _log("[PRESET] created combobox 'Пресет'")

    exist = set(cb.itemText(i) for i in range(cb.count()))
    added = 0
    for name,_ in PRESETS:
        if name not in exist:
            cb.addItem(name); added += 1
    _log(f"[PRESET] ensured PRIZMA presets added={added}")

    if cb.property("fixpack_connected") is not True:
        def on_change(txt):
            for n, st in PRESETS:
                if txt == n:
                    _apply_setting(st)
                    return
        cb.currentTextChanged.connect(on_change)
        cb.setProperty("fixpack_connected", True)
        _log("[PRESET] handler connected")

def install():
    from PySide6 import QtCore
    start = QtCore.QElapsedTimer(); start.start()
    t = QtCore.QTimer(); t.setInterval(400)
    def tick():
        _ensure()
        if start.elapsed() > 25000:
            t.stop()
    t.timeout.connect(tick)
    t.start()
    _ensure()

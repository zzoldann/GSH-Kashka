# FIXPACK Sprint2.20.48_fix10 PRIZMA_UI_FORCE_V2
# Purpose: Best-effort injection of PRIZMA into UI selectors without breaking app startup.

from __future__ import annotations
import re
import datetime
from pathlib import Path

try:
    from PySide6 import QtCore, QtWidgets
except Exception:
    QtCore = None
    QtWidgets = None

PRIZMA_PRODUCT_ID = "gsh_prizma_1_g1"
PRIZMA_PRODUCT_NAME = "GSH PRIZMA 1.G1"
PRIZMA_MODULATION = "GFSK (PRIZMA)"
PRIZMA_FREQ_MHZ = 300

def _utc_stamp():
    return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z")

def _logs_dir_from_sprint(sprint_dir: Path) -> Path:
    base = sprint_dir.parent
    return base / "_logs"

def _append_log(line: str, logs_dir: Path) -> None:
    logs_dir.mkdir(parents=True, exist_ok=True)
    fp = logs_dir / ("fixpack_prizma_ui_probe_" + datetime.datetime.now().strftime("%Y%m%d_%H%M%S") + ".log")
    with fp.open("a", encoding="utf-8") as f:
        f.write(line.rstrip() + "
")

def _texts(cb):
    try:
        return [cb.itemText(i) for i in range(cb.count())]
    except Exception:
        return []

def _is_freq_combo(texts):
    if not texts:
        return False
    hits = 0
    for t in texts[:50]:
        s = (t or "").strip()
        if not s:
            continue
        if re.fullmatch(r"\d{2,5}", s):
            hits += 1
        if "mhz" in s.lower():
            hits += 1
    return hits >= 3

def _is_mod_combo(texts):
    key = ("gfsk","fsk","lora","bpsk","qpsk","ofdm","dsss","fhss")
    return any(any(k in (t or "").lower() for k in key) for t in texts[:80])

def _is_product_combo(texts):
    key = ("gsh","taisync","xk","lc","reaper","prizma")
    return any(any(k in (t or "").lower() for k in key) for t in texts[:120])

def _try_add(cb, text, user_data=None):
    texts = _texts(cb)
    if any((t or "").strip() == text for t in texts):
        return False
    try:
        if user_data is None:
            cb.addItem(text)
        else:
            cb.addItem(text, user_data)
        return True
    except Exception:
        return False

def _inject_once(sprint_dir: Path, logs_dir: Path) -> None:
    if QtWidgets is None:
        return
    try:
        widgets = list(QtWidgets.QApplication.allWidgets())
    except Exception:
        widgets = []
    prod_added = mod_added = freq_added = 0
    for w in widgets:
        if type(w).__name__ != "QComboBox":
            continue
        cb = w
        texts = _texts(cb)

        if _is_freq_combo(texts):
            if _try_add(cb, str(PRIZMA_FREQ_MHZ), PRIZMA_FREQ_MHZ): freq_added += 1
            if _try_add(cb, f"{PRIZMA_FREQ_MHZ} MHz", PRIZMA_FREQ_MHZ): freq_added += 1
            continue

        if _is_mod_combo(texts):
            if _try_add(cb, PRIZMA_MODULATION, PRIZMA_MODULATION): mod_added += 1
            continue

        if _is_product_combo(texts):
            if _try_add(cb, PRIZMA_PRODUCT_NAME, PRIZMA_PRODUCT_ID): prod_added += 1
            # some combos use ids as display
            if _try_add(cb, PRIZMA_PRODUCT_ID, PRIZMA_PRODUCT_ID): prod_added += 1
            continue

    _append_log(f"[{_utc_stamp()}] inject_once: prod_added={prod_added} mod_added={mod_added} freq_added={freq_added} widgets={len(widgets)}", logs_dir)

def install(app=None) -> None:
    if QtCore is None or QtWidgets is None:
        return
    try:
        sprint_dir = Path(__file__).resolve().parents[1]
    except Exception:
        return
    logs_dir = _logs_dir_from_sprint(sprint_dir)
    for d in [0, 250, 800, 2000, 4000]:
        QtCore.QTimer.singleShot(d, lambda sd=sprint_dir, ld=logs_dir: _inject_once(sd, ld))

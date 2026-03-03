# FIXPACK Sprint2.20.48_fix16 PRIZMA_UI_FORCE_V5
from __future__ import annotations
import os, time
from pathlib import Path
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QComboBox

def _logs_dir() -> Path:
    p = os.environ.get("KASHKA_FIXPACK_LOGS_DIR") or r"C:\PROJECTS\Kashka\_logs"
    return Path(p)

def _log(msg: str) -> None:
    try:
        d = _logs_dir()
        d.mkdir(parents=True, exist_ok=True)
        latest = d / "fixpack_prizma_ui_probe_latest.log"
        with latest.open("a", encoding="utf-8") as h:
            h.write(msg.rstrip() + "\n")
    except Exception:
        pass

def _inject_once() -> None:
    target_prod = "GSH PRIZMA 1.G1"
    target_mod  = "GFSK (PRIZMA)"
    app = QApplication.instance()
    if app is None:
        return
    prod_added = mod_added = freq_added = 0
    widgets = 0
    for w in app.allWidgets():
        if isinstance(w, QComboBox):
            widgets += 1
            name = (w.objectName() or "").lower()
            items = [w.itemText(i) for i in range(w.count())]
            joined = " ".join(items).lower()
            is_prod = ("prod" in name) or ("издел" in name) or ("product" in joined) or ("xk_" in joined)
            is_mod  = ("mod" in name) or ("модул" in name) or ("gfsk" in joined) or ("lora" in joined)
            is_freq = ("freq" in name) or ("част" in name) or ("mhz" in joined) or any(x.strip().isdigit() for x in items[:10])
            if is_prod and target_prod not in items:
                w.addItem(target_prod); prod_added += 1
            if is_mod and target_mod not in items:
                w.addItem(target_mod); mod_added += 1
            if is_freq:
                if "300" not in items: w.addItem("300"); freq_added += 1
                if "300 MHz" not in items: w.addItem("300 MHz")
    _log(f"[UI] widgets={widgets} prod_added={prod_added} mod_added={mod_added} freq_added={freq_added}")

def install() -> None:
    for ms in (0, 120, 300, 800, 1600, 2500):
        QTimer.singleShot(ms, _inject_once)

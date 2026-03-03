\
    # FIXPACK Sprint2.20.48_fix15 PRIZMA_UI_FORCE_V4
    # Best-effort: introspect Qt widgets/models and try to inject PRIZMA entries.
    from __future__ import annotations
    import datetime
    import os
    import re
    from pathlib import Path

    def _logs_dir() -> Path:
        env = os.environ.get("KASHKA_FIXPACK_LOGS_DIR")
        if env:
            return Path(env)
        p = Path(__file__).resolve()
        # .../Kashka_2_20_Sprint_48/kashka/this.py -> root is .../C:\PROJECTS\Kashka
        root = p.parents[2].parent  # kashka -> sprint -> root
        return root / "_logs"

    def _log_path(prefix: str) -> Path:
        ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d_%H%M%S")
        return _logs_dir() / f"{prefix}_{ts}.log"

    def _writeln(fp: Path, s: str) -> None:
        fp.parent.mkdir(parents=True, exist_ok=True)
        with fp.open("a", encoding="utf-8") as f:
            f.write(s.rstrip() + "\n")

    def _safe_str(x) -> str:
        try:
            return str(x)
        except Exception:
            return "<str-error>"

    def _is_freq_text(t: str) -> bool:
        t2 = t.strip().lower().replace(" ", "")
        return bool(re.fullmatch(r"\d{2,4}(mhz)?", t2)) or ("mhz" in t2)

    def _is_mod_text(t: str) -> bool:
        t2 = t.upper()
        keys = ["FSK", "GFSK", "LORA", "QPSK", "BPSK", "OFDM", "FHSS", "DSSS", "GMSK"]
        return any(k in t2 for k in keys)

    def _looks_like_product_list(items: list[str]) -> bool:
        blob = " | ".join(items).upper()
        tokens = ["XK", "TAISYNC", "GSH", "LC10", "REAPER", "PRIZMA"]
        if any(tok in blob for tok in tokens) and ("MHZ" not in blob) and not any(k in blob for k in ["GFSK", "LORA", "QPSK"]):
            return True
        return False

    def _inject_combobox(cb, want_text: str, user_data=None) -> bool:
        try:
            existing = [cb.itemText(i) for i in range(cb.count())]
            if any(want_text == x for x in existing):
                return False
            cb.addItem(want_text, user_data)
            return True
        except Exception:
            return False

    def _probe_models(fp: Path, widgets) -> None:
        try:
            from PySide6.QtCore import Qt
            from PySide6.QtWidgets import QAbstractItemView
        except Exception:
            return
        for w in widgets:
            if not isinstance(w, QAbstractItemView):
                continue
            try:
                m = w.model()
                if m is None:
                    continue
                rc = m.rowCount()
                cc = m.columnCount() if hasattr(m, "columnCount") else 1
                name = w.objectName() or ""
                _writeln(fp, f"[VIEW] {w.__class__.__name__} name='{name}' rows={rc} cols={cc} model={m.__class__.__name__}")
                for r in range(min(rc, 20)):
                    row = []
                    for c in range(min(cc, 3)):
                        idx = m.index(r, c)
                        val = m.data(idx, Qt.DisplayRole)
                        row.append(_safe_str(val))
                    _writeln(fp, "  " + " | ".join(row))
            except Exception as e:
                _writeln(fp, f"[VIEW_ERR] {w.__class__.__name__}: {e}")

    def _try_inject_models(fp: Path, widgets) -> tuple[int,int,int]:
        prod_added = mod_added = freq_added = 0
        try:
            from PySide6.QtCore import Qt
            from PySide6.QtGui import QStandardItem, QStandardItemModel
            from PySide6.QtWidgets import QAbstractItemView
        except Exception:
            return (0,0,0)

        for w in widgets:
            if not isinstance(w, QAbstractItemView):
                continue
            m = w.model()
            if m is None:
                continue
            try:
                rc = m.rowCount()
                cc = m.columnCount() if hasattr(m, "columnCount") else 1
                texts = []
                for r in range(min(rc, 50)):
                    idx = m.index(r, 0)
                    val = m.data(idx, Qt.DisplayRole)
                    if val is not None:
                        texts.append(_safe_str(val))
                blob = " | ".join(texts).upper()
                if "GSH PRIZMA 1.G1".upper() in blob:
                    continue

                if ("MHZ" in blob) or any(_is_freq_text(t) for t in texts):
                    target = "300"
                    kind = "freq"
                elif any(_is_mod_text(t) for t in texts):
                    target = "GFSK (PRIZMA)"
                    kind = "mod"
                elif any(tok in blob for tok in ["XK", "TAISYNC", "GSH", "LC10"]):
                    target = "GSH PRIZMA 1.G1"
                    kind = "prod"
                else:
                    continue

                if isinstance(m, QStandardItemModel):
                    items = [QStandardItem(target)] + [QStandardItem("") for _ in range(max(0, cc-1))]
                    m.appendRow(items)
                else:
                    if not m.insertRow(rc):
                        continue
                    idx = m.index(rc, 0)
                    m.setData(idx, target, Qt.EditRole)

                if kind == "prod": prod_added += 1
                if kind == "mod": mod_added += 1
                if kind == "freq": freq_added += 1
                _writeln(fp, f"[INJECT_MODEL] {w.__class__.__name__} -> {kind}='{target}'")
            except Exception as e:
                _writeln(fp, f"[INJECT_MODEL_ERR] {w.__class__.__name__}: {e}")
        return (prod_added, mod_added, freq_added)

    def _tick(fp: Path) -> None:
        try:
            from PySide6.QtWidgets import QApplication
        except Exception:
            return
        app = QApplication.instance()
        if app is None:
            return
        widgets = list(app.allWidgets())
        prod_add = mod_add = freq_add = 0
        _writeln(fp, f"[TICK] widgets={len(widgets)}")

        for w in widgets:
            if w.__class__.__name__ != "QComboBox":
                continue
            cb = w
            try:
                name = cb.objectName() or ""
                items = [cb.itemText(i) for i in range(cb.count())]
                sample = " | ".join(items[:12])
                _writeln(fp, f"[CB] name='{name}' count={cb.count()} sample={sample}")
                if cb.count() == 0:
                    continue
                if _looks_like_product_list(items):
                    if _inject_combobox(cb, "GSH PRIZMA 1.G1", {"id":"gsh_prizma_1_g1"}):
                        prod_add += 1
                elif any(_is_mod_text(t) for t in items):
                    if _inject_combobox(cb, "GFSK (PRIZMA)"):
                        mod_add += 1
                elif any(_is_freq_text(t) for t in items):
                    fmt = "300 MHz" if any(("MHz" in t) for t in items) else "300"
                    if _inject_combobox(cb, fmt):
                        freq_add += 1
            except Exception as e:
                _writeln(fp, f"[CB_ERR] {w}: {e}")

        _probe_models(fp, widgets)
        p2,m2,f2 = _try_inject_models(fp, widgets)
        prod_add += p2; mod_add += m2; freq_add += f2
        _writeln(fp, f"[TICK_SUM] prod_added={prod_add} mod_added={mod_add} freq_added={freq_add}")

    def install() -> None:
        try:
            from PySide6.QtCore import QTimer
        except Exception:
            return
        fp = _log_path("fixpack_prizma_ui_probe")
        _writeln(fp, "[INSTALL] fix15 ui_force_v4")
        for d in (0, 200, 500, 1000, 2000, 4000, 7000):
            QTimer.singleShot(d, lambda fp=fp: _tick(fp))

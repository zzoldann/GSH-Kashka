# tools/patch_ux_docs_2710.py
import argparse, os, re, json, shutil, datetime, pathlib

KEYS = ["Дальность","Порог и запас","Чувствительность","Прямая видимость","Расстояние между точками"]

UX_BEGIN = "# --- UX_PATCHKIT_BEGIN Sprint2.7.10 ---"
UX_END   = "# --- UX_PATCHKIT_END Sprint2.7.10 ---"
CALL_MARK= "# UX_PATCHKIT_APPLY_CALL Sprint2.7.10"

UX_BLOCK = r'''
# --- UX_PATCHKIT_BEGIN Sprint2.7.10 ---
def _ux_patchkit_apply(mw):
    try:
        from PySide6.QtWidgets import (
            QGroupBox, QLabel, QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox,
            QFrame, QFormLayout, QGridLayout
        )
    except Exception:
        return

    import math

    def norm(s): 
        return (s or "").strip().lower()

    def is_trace(t):
        t = norm(t)
        return t.startswith("трасс") or t == "trace"

    def is_rl(t):
        t = norm(t)
        return t.startswith("радиол") or ("radio" in t and "link" in t)

    def is_thr(t):
        t = norm(t)
        return t.startswith("порог") or ("threshold" in t) or ("margin" in t)

    def widen(container, factor=1.5):
        for w in container.findChildren((QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox)):
            try:
                mw0 = int(w.minimumWidth() or 0)
                if mw0 <= 0:
                    mw0 = int(w.sizeHint().width())
                w.setMinimumWidth(max(mw0, int(mw0 * factor)))
                sp = w.sizePolicy()
                sp.setHorizontalPolicy(sp.Policy.Expanding)
                w.setSizePolicy(sp)
            except Exception:
                pass

    def relabel(gb_trace, gb_rl):
        if gb_trace:
            for lab in gb_trace.findChildren(QLabel):
                t = norm(lab.text())
                if t.startswith("частот") or t.startswith("frequency"):
                    lab.setText("Частота, МГц")
                elif t.startswith("высота tx") or ("tx" in t and "height" in t):
                    lab.setText("Высота Tx, м")
                elif t.startswith("высота rx") or ("rx" in t and "height" in t):
                    lab.setText("Высота Rx, м")
                elif ("дальн" in t) or ("distance" in t):
                    lab.setText("Расстояние между точками")

        if gb_rl:
            for lab in gb_rl.findChildren(QLabel):
                t = norm(lab.text())
                if ("мощ" in t or "power" in t) and ("tx" in t or "передат" in t):
                    lab.setText("Мощность передатчика Tx, дБм:")
                elif ("усилен" in t or "gain" in t) and ("антенн" in t or "antenna" in t) and ("tx" in t or "передат" in t):
                    lab.setText("Усиление антенны Tx, дБм:")
                elif ("амп" in t or "ampl" in t) and ("tx" in t or "передат" in t):
                    lab.setText("Усиление амплифаера Tx, дБм:")
                elif ("чувств" in t or "sensitivity" in t) and ("rx" in t or "при" in t):
                    lab.setText("Чувствительность приёмника Rx, дБм:")
                elif ("усилен" in t or "gain" in t) and ("антенн" in t or "antenna" in t) and ("rx" in t or "при" in t):
                    lab.setText("Усиление антенны Rx, дБм:")

    def ensure_los(gb_trace):
        if not gb_trace:
            return
        if gb_trace.findChild(QLineEdit, "ux_patchkit_los"):
            return

        lay = gb_trace.layout()
        if lay is None:
            return

        los = QLineEdit()
        los.setObjectName("ux_patchkit_los")
        los.setReadOnly(True)
        los.setPlaceholderText("—")
        try:
            los.setToolTip("Прямая видимость (радиогоризонт): 3.57*(sqrt(hTx)+sqrt(hRx)) км, k=4/3")
        except Exception:
            pass

        inserted = False
        try:
            if isinstance(lay, QFormLayout):
                lay.addRow(QLabel("Прямая видимость"), los)
                inserted = True
            elif isinstance(lay, QGridLayout):
                r = lay.rowCount()
                lay.addWidget(QLabel("Прямая видимость"), r, 0)
                lay.addWidget(los, r, 1)
                inserted = True
        except Exception:
            pass
        if not inserted:
            try:
                lay.addWidget(QLabel("Прямая видимость"))
                lay.addWidget(los)
            except Exception:
                return

        def _val(prefixes):
            for lab in gb_trace.findChildren(QLabel):
                t = norm(lab.text())
                if any(p in t for p in prefixes):
                    parent = lab.parent()
                    if parent:
                        for w in parent.findChildren((QSpinBox, QDoubleSpinBox, QLineEdit)):
                            try:
                                if hasattr(w, "value"):
                                    return float(w.value())
                                if isinstance(w, QLineEdit):
                                    return float(w.text().replace(",", "."))
                            except Exception:
                                continue
            return None

        def _upd():
            htx = _val(["высота tx", "tx"])
            hrx = _val(["высота rx", "rx"])
            if htx is None or hrx is None:
                los.setText("—")
                return
            d = 3.57 * (math.sqrt(max(0.0, htx)) + math.sqrt(max(0.0, hrx)))
            los.setText("{:.2f}".format(d))

        for w in gb_trace.findChildren((QSpinBox, QDoubleSpinBox, QLineEdit)):
            try:
                if hasattr(w, "valueChanged"):
                    w.valueChanged.connect(lambda *_: _upd())
                elif isinstance(w, QLineEdit):
                    w.textChanged.connect(lambda *_: _upd())
            except Exception:
                pass
        _upd()

    def ensure_sep(gb_rl):
        if not gb_rl:
            return
        if gb_rl.findChild(QFrame, "ux_patchkit_sep_rl"):
            return
        lay = gb_rl.layout()
        if lay is None:
            return
        sep = QFrame()
        sep.setObjectName("ux_patchkit_sep_rl")
        try:
            sep.setFrameShape(QFrame.Shape.HLine)
            sep.setFrameShadow(QFrame.Shadow.Sunken)
        except Exception:
            pass
        try:
            if hasattr(lay, "addRow"):
                lay.addRow(sep)
            else:
                lay.addWidget(sep)
        except Exception:
            pass

    def move_sens(gb_rl):
        if not gb_rl:
            return

        thr = None
        for gb in mw.findChildren(QGroupBox):
            if is_thr(gb.title()):
                thr = gb
                break
        if thr is None:
            return

        lay = thr.layout()
        if lay is None:
            return
        if not isinstance(lay, QFormLayout):
            return

        sens_lab = None
        sens_fld = None
        row = None

        for i in range(lay.rowCount()):
            li = lay.itemAt(i, QFormLayout.ItemRole.LabelRole)
            fi = lay.itemAt(i, QFormLayout.ItemRole.FieldRole)
            lw = li.widget() if li else None
            fw = fi.widget() if fi else None
            if isinstance(lw, QLabel) and ("чувств" in norm(lw.text()) or "sensitivity" in norm(lw.text())):
                sens_lab = lw
                sens_fld = fw
                row = i
                break

        if sens_fld is None:
            return

        try:
            lay.removeRow(row)
        except Exception:
            try:
                sens_lab.hide()
                sens_fld.hide()
            except Exception:
                pass

        ensure_sep(gb_rl)
        try:
            sens_lab.setText("Чувствительность приёмника Rx, дБм:")
        except Exception:
            pass

        rl = gb_rl.layout()
        if rl is None:
            return
        try:
            if hasattr(rl, "addRow"):
                rl.addRow(sens_lab, sens_fld)
            else:
                rl.addWidget(sens_lab)
                rl.addWidget(sens_fld)
        except Exception:
            pass

    gb_trace = None
    gb_rl = None

    for gb in mw.findChildren(QGroupBox):
        if gb_trace is None and is_trace(gb.title()):
            gb_trace = gb
        if gb_rl is None and is_rl(gb.title()):
            gb_rl = gb

    if gb_trace:
        widen(gb_trace, 1.5)
    if gb_rl:
        widen(gb_rl, 1.5)

    relabel(gb_trace, gb_rl)
    ensure_los(gb_trace)
    move_sens(gb_rl)
    relabel(gb_trace, gb_rl)

# --- UX_PATCHKIT_END Sprint2.7.10 ---
'''.lstrip("\n")

def detect_entry(sprint: pathlib.Path) -> pathlib.Path:
    run = sprint / "run.ps1"
    if run.exists():
        s = run.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r"(radio_link_calc[^\s\"']+\.py)", s, re.I)
        if m:
            p = sprint / m.group(1)
            if p.exists():
                return p
    cands = sorted(sprint.glob("radio_link_calc*.py"), key=lambda p: p.stat().st_mtime)
    if cands:
        return cands[-1]
    # fallback: any file with class MainWindow
    for p in sorted(sprint.glob("*.py"), key=lambda p: p.stat().st_mtime, reverse=True):
        t = p.read_text(encoding="utf-8", errors="ignore")
        if "class MainWindow" in t:
            return p
    raise SystemExit("entry py not found")

def backup_files(sprint: pathlib.Path, files):
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    bk = sprint / ".patch_backups" / f"ux_docs_2710_{ts}"
    bk.mkdir(parents=True, exist_ok=True)
    manifest = {"timestamp": ts, "files": []}
    for f in files:
        if f.exists():
            rel = f.relative_to(sprint)
            dst = bk / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(str(f), str(dst))
            manifest["files"].append({"path": str(rel).replace("\\","/")})
    (bk / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return bk

def inject(entry: pathlib.Path):
    text = entry.read_text(encoding="utf-8", errors="ignore")
    changed = False

    if UX_BEGIN not in text:
        ins_at = text.find("if __name__")
        if ins_at > 0:
            text = text[:ins_at] + "\n\n" + UX_BLOCK + "\n\n" + text[ins_at:]
        else:
            text = text + "\n\n" + UX_BLOCK + "\n"
        changed = True

    if CALL_MARK not in text:
        # locate class MainWindow block
        mcls = re.search(r"(?m)^class\s+MainWindow\b.*:\s*$", text)
        if not mcls:
            raise SystemExit("class MainWindow not found")
        cls_start = mcls.end()
        # find __init__ inside that class (same indent + 4)
        cls_indent = re.match(r"(?m)^(?P<i>\s*)class\s+MainWindow", text[mcls.start():]).group("i")
        init_re = re.compile(r"(?m)^" + re.escape(cls_indent) + r"\s{4}def\s+__init__\s*\(\s*self[^\)]*\)\s*:\s*$")
        mi = init_re.search(text, pos=cls_start)
        if not mi:
            raise SystemExit("MainWindow.__init__ not found")
        # inject call at end of __init__ block (before next def at same level)
        init_indent = cls_indent + "    "
        body_indent = init_indent + "    "
        after_init = mi.end()
        next_def = re.search(r"(?m)^" + re.escape(init_indent) + r"(def\s+|@)", text[after_init:])
        end_init = after_init + (next_def.start() if next_def else len(text) - after_init)

        call = (
            f"\n{body_indent}{CALL_MARK}\n"
            f"{body_indent}try:\n"
            f"{body_indent}    _ux_patchkit_apply(self)\n"
            f"{body_indent}except Exception as _e:\n"
            f"{body_indent}    print('[UX_PATCHKIT] apply failed: {{}}'.format(_e))\n"
        )
        text = text[:end_init] + call + text[end_init:]
        changed = True

    if changed:
        entry.write_text(text, encoding="utf-8")
    return changed

def write_docs(sprint: pathlib.Path):
    docs = sprint / "docs"
    docs.mkdir(parents=True, exist_ok=True)

    ui = (
        "# Левая панель — актуальное описание (Sprint2.7.10)\n\n"
        "## Группа «Трасса»\n"
        "- Частота, МГц\n"
        "- Высота Tx, м\n"
        "- Высота Rx, м\n"
        "- Прямая видимость — рассчитывается автоматически (оценка радиогоризонта)\n"
        "- Расстояние между точками — ввод пользователем (бывшая «Дальность», используется в расчётах)\n\n"
        "## Группа «Радиолиния»\n"
        "- Мощность передатчика Tx, дБм:\n"
        "- Усиление антенны Tx, дБм:\n"
        "- Усиление амплифаера Tx, дБм:\n"
        "- --------------------------------\n"
        "- Чувствительность приёмника Rx, дБм: (перенос из «Порог и запас», там не нужен)\n"
        "- Усиление антенны Rx, дБм:\n"
    )
    (docs / "UI_LEFT_PANEL.md").write_text(ui, encoding="utf-8")

    # audit
    doc_files = list(docs.rglob("*.md")) + list(docs.rglob("*.txt"))
    hits = []
    for p in doc_files:
        s = p.read_text(encoding="utf-8", errors="ignore")
        for k in KEYS:
            if k in s:
                for i, line in enumerate(s.splitlines(), 1):
                    if k in line:
                        hits.append((str(p.relative_to(sprint)), i, line.strip()))
                        if len(hits) > 200:
                            break
    rep = []
    rep.append("# DOCS audit report (Sprint2.7.10)")
    rep.append("")
    rep.append(f"- Timestamp: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    rep.append(f"- Keys: {', '.join(KEYS)}")
    rep.append("")
    rep.append("## /docs — найденные вхождения")
    if not hits:
        rep.append("- (не найдено)")
    else:
        last = None
        for path, ln, line in hits:
            if path != last:
                rep.append(f"- {path}")
                last = path
            rep.append(f"  - L{ln}: {line}")
    (docs / "DOCS_AUDIT_REPORT.md").write_text("\n".join(rep) + "\n", encoding="utf-8")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sprint-path", required=True)
    args = ap.parse_args()

    sprint = pathlib.Path(args.sprint_path).resolve()
    if not sprint.exists():
        raise SystemExit(f"no sprint path: {sprint}")

    entry = detect_entry(sprint)
    docs_files = [sprint/"docs"/"UI_LEFT_PANEL.md", sprint/"docs"/"DOCS_AUDIT_REPORT.md"]
    bk = backup_files(sprint, [entry] + docs_files)

    changed = inject(entry)
    write_docs(sprint)

    print("[OK] entry:", entry.name, "(patched)" if changed else "(already patched)")
    print("[OK] docs:", str((sprint/'docs'/'UI_LEFT_PANEL.md').relative_to(sprint)))
    print("[OK] docs:", str((sprint/'docs'/'DOCS_AUDIT_REPORT.md').relative_to(sprint)))
    print("[OK] backup:", str(bk.relative_to(sprint)))

if __name__ == "__main__":
    main()

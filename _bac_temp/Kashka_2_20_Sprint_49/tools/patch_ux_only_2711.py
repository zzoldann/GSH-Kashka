#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kashka UX-only patcher for Sprint2.7.11

GOAL (by spec):
- Touch ONLY the listed UI fields in the left panel.
- Widen x1.5 only: label (QLabel) + its field widget (QSpinBox/QDoubleSpinBox/QLineEdit)
- Rename labels to include "unit after comma + colon" where units exist.
- Trace group:
  * Frequency -> "Частота, МГц:"
  * Tx height -> "Высота Tx, м:"
  * Rx height -> "Высота Rx, м:"
  * Distance -> "Расстояние между точками, км:" (user input)
  * Add LOS (auto, read-only) -> "Прямая видимость, км:"
- Radiolink group:
  * Tx power -> "Мощность передатчика Tx, дБм:"
  * Tx ant gain -> "Усиление антенны Tx, дБм:"
  * Tx amplifier gain -> "Усиление амплифаера Tx, дБм:"
  * Add separator (QFrame HLine)
  * Move Rx sensitivity from "Порог и запас" to Radiolink if found and not already there:
    -> "Чувствительность приёмника Rx, дБм:"
  * Rx ant gain -> "Усиление антенны Rx, дБм:"

DOCS:
- Update docs/UI_LEFT_PANEL.md
- Conservative cleanup in docs/Help (if exists) for old mentions "Дальность" and "Порог и запас" in sensitivity context
- Generate docs/DOCS_AUDIT_REPORT.md for remaining mentions

SAFETY:
- Creates rollback backup under .patch_backups/ux_only_2711_<timestamp>/manifest.json
- Idempotent: safe to run multiple times (no duplicates).
- All UI-related "magic strings" + heuristics must be commented in injected UI code.
"""
import argparse
import datetime
import json
import pathlib
import re
import shutil
from typing import List

UX_BEGIN = "# --- UX_PATCHKIT_BEGIN Sprint2.7.11 UX-ONLY ---"
UX_END   = "# --- UX_PATCHKIT_END Sprint2.7.11 UX-ONLY ---"
CALL_MARK= "# UX_PATCHKIT_APPLY_CALL Sprint2.7.11 UX-ONLY"

def detect_entry(sprint: pathlib.Path) -> pathlib.Path:
    """Detect the actual entry .py that run.ps1 launches (best effort)."""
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

    for p in sorted(sprint.glob("*.py"), key=lambda p: p.stat().st_mtime, reverse=True):
        t = p.read_text(encoding="utf-8", errors="ignore")
        if "class MainWindow" in t:
            return p

    raise SystemExit("entry py not found (no radio_link_calc*.py / no MainWindow)")

def backup_files(sprint: pathlib.Path, files: List[pathlib.Path]) -> pathlib.Path:
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    bk = sprint / ".patch_backups" / f"ux_only_2711_{ts}"
    bk.mkdir(parents=True, exist_ok=True)

    manifest = {"timestamp": ts, "files": []}
    for f in files:
        if f.exists():
            rel = f.relative_to(sprint)
            dst = bk / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(str(f), str(dst))
            manifest["files"].append({"path": str(rel).replace("\\", "/")})

    (bk / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return bk

# NOTE: In injected UI block below:
# - each UI manipulation is commented
# - each heuristic / magic string is commented
# - each signal->slot is commented
UX_BLOCK = r
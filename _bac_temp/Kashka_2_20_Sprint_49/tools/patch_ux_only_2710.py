#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kashka UX-only patcher for Sprint2.7.10
- Widen (x1.5) ONLY the label + input widgets for specific fields in:
  * Group 'Трасса': Frequency, Tx height, Rx height, Distance->(Distance between points) + add LOS (auto) field
  * Group 'Радиолиния': Tx power, Tx antenna gain, Tx amplifier gain, separator, Rx sensitivity (moved), Rx antenna gain
- Creates rollback backup under .patch_backups/ux_only_2710_<timestamp>/manifest.json
Idempotent: safe to run multiple times.
"""
import argparse
import datetime
import json
import pathlib
import re
import shutil
from typing import Optional

UX_BEGIN = "# --- UX_PATCHKIT_BEGIN Sprint2.7.10 UX-ONLY ---"
UX_END   = "# --- UX_PATCHKIT_END Sprint2.7.10 UX-ONLY ---"
CALL_MARK= "# UX_PATCHKIT_APPLY_CALL Sprint2.7.10 UX-ONLY"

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
    for p in sorted(sprint.glob("*.py"), key=lambda p: p.stat().st_mtime, reverse=True):
        t = p.read_text(encoding="utf-8", errors="ignore")
        if "class MainWindow" in t:
            return p
    raise SystemExit("entry py not found")

def backup_files(sprint: pathlib.Path, files):
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    bk = sprint / ".patch_backups" / f"ux_only_2710_{ts}"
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

UX_BLOCK = r
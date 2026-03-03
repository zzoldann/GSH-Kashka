# -*- coding: utf-8 -*-
r"""Normalize Kashka JSON profiles to the stable schema shape.

Usage (from sprint folder):
  python .\tools\normalize_profiles.py --profiles-dir .\sample_profiles_P1812 --sprint Sprint2.8.23

Policy:
- rewrites input profiles in-place
- skips _expected/ fixtures
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict


def _as_dict(v: Any) -> Dict[str, Any]:
    return v if isinstance(v, dict) else {}


def normalize_one(path: Path, *, sprint: str, app_name: str) -> None:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("profile must be a JSON object")

    name = str(raw.get("name", path.stem))

    inputs = _as_dict(raw.get("inputs")) or {}
    losses = _as_dict(raw.get("losses")) or {}
    plot = _as_dict(raw.get("plot")) or {}

    # Back-compat: allow flat keys (top-level).
    if not inputs:
        for k in (
            "freq_mhz",
            "distance_km",
            "tx_h_m",
            "rx_h_m",
            "pt_dbm",
            "tx_amp_db",
            "gt_dbi",
            "gr_dbi",
            "pr_req_dbm",
            "fade_db",
            "fade_scenario",
            "modulation",
        ):
            if k in raw:
                inputs[k] = raw[k]

    if not losses:
        for k in ("mode", "total_db", "cable", "cable_key", "cable_len_m", "conn_n", "extra_db"):
            if k in raw:
                losses[k] = raw[k]
    if "cable_key" in losses and "cable" not in losses:
        losses["cable"] = losses.pop("cable_key")

    if not plot:
        for k in ("fresnel_mode", "fresnel_k", "hmax_m", "hstep_m", "xmax_km"):
            if k in raw:
                plot[k] = raw[k]

    ts = datetime.now().strftime("%Y-%m-%dT%H:%M:%S") + "+01:00"  # Europe/Berlin winter

    out = {
        "app": str(raw.get("app", app_name)),
        "sprint": sprint,
        "schema": int(raw.get("schema", 2) or 2),
        "timestamp": str(raw.get("timestamp", ts)),
        "name": name,
        "inputs": inputs,
        "losses": losses,
        "plot": plot,
    }
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--profiles-dir", type=str, default="sample_profiles_P1812")
    ap.add_argument("--sprint", type=str, required=True)
    ap.add_argument("--app", type=str, default="SuperHronuS Kashka")
    a = ap.parse_args(argv)

    pdir = Path(a.profiles_dir)
    if not pdir.exists():
        print(f"[FAIL] profiles-dir not found: {pdir}")
        return 2

    files = sorted([p for p in pdir.rglob("*.json") if p.is_file() and ("_expected" not in p.parts)])
    if not files:
        print(f"[FAIL] no profiles in: {pdir}")
        return 3

    for fp in files:
        normalize_one(fp, sprint=a.sprint, app_name=a.app)
        print(f"[OK] normalized: {fp.name}")

    print(f"Done. Profiles normalized: {len(files)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

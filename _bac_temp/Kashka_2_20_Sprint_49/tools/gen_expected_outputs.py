# -*- coding: utf-8 -*-
r"""Generate golden expected outputs for regression.

Usage (from sprint folder):
  python .\tools\gen_expected_outputs.py --profiles-dir .\sample_profiles_P1812

Writes:
  <profiles-dir>\_expected\<profile>.json

Notes:
- expected outputs are based on current math; regenerate only on intentional math changes.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

# Keep import path simple: allow running from sprint root.
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from kashka.app import _calc_from_profile  # pylint: disable=protected-access


_METRICS_KEEP = [
    "Frequency",
    "Distance (x)",
    "Slant distance",
    "Losses (Σ)",
    "Pr (calc)",
    "FSPL",
    "FSPL max",
    "Margin",
    "Fresnel R1 mid",
    "Fade margin",
]


def _rows_to_map(rows):
    out = {}
    for m, v, u in rows:
        try:
            out[m] = float(v)
        except Exception:
            continue
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--profiles-dir", type=str, default="sample_profiles_P1812")
    ap.add_argument("--overwrite", action="store_true")
    a = ap.parse_args(argv)

    pdir = Path(a.profiles_dir)
    if not pdir.exists():
        print(f"[FAIL] profiles-dir not found: {pdir}")
        return 2

    exp_dir = pdir / "_expected"
    exp_dir.mkdir(exist_ok=True)

    files = sorted([p for p in pdir.rglob("*.json") if p.is_file() and ("_expected" not in p.parts)])
    if not files:
        print(f"[FAIL] no input profiles in: {pdir}")
        return 3

    ts = datetime.now().strftime("%Y-%m-%dT%H:%M:%S") + "+01:00"  # Europe/Berlin winter
    ok_n = 0

    for pf in files:
        out_path = exp_dir / f"{pf.stem}.json"
        if out_path.exists() and (not a.overwrite):
            print(f"[SKIP] exists: {out_path.name}")
            continue

        rows = _calc_from_profile(pf)
        m = _rows_to_map(rows)
        data = {
            "name": pf.stem,
            "timestamp": ts,
            "metrics": {k: m.get(k) for k in _METRICS_KEEP if k in m},
        }
        out_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[OK] expected: {out_path.name}")
        ok_n += 1

    print(f"Done. Expected outputs written: {ok_n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

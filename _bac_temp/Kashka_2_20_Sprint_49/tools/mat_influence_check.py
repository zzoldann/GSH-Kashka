#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tools.mat_influence_check

Stage C guard: verify that key UI/Core parameters actually influence the math.

Why:
- Users reported "dead" fields (changing a value does not change results).
- This script is deterministic, headless, and does not import Qt.

Exit codes:
  0: OK
  2: influence check failed
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

# Ensure repo root is on sys.path when running as ./tools/script.py
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


from kashka.core.calc_link import LinkInputs, calc_link
from kashka.core.propagation_models import PropagationModel


EPS = 1e-6


def _is_close(a: float, b: float, tol: float = 1e-3) -> bool:
    try:
        return abs(float(a) - float(b)) <= float(tol)
    except Exception:
        return False


def _need_change(name: str, a: float, b: float, min_delta: float) -> list[str]:
    try:
        da = float(a)
        db = float(b)
    except Exception:
        return [f"{name}: non-numeric ({a!r}, {b!r})"]
    if abs(db - da) < float(min_delta):
        return [f"{name}: expected change >= {min_delta}, got {db - da:+.6f} (a={da:.6f}, b={db:.6f})"]
    return []


def _need_equal(name: str, a: float, b: float, tol: float = 1e-6) -> list[str]:
    try:
        da = float(a)
        db = float(b)
    except Exception:
        return [f"{name}: non-numeric ({a!r}, {b!r})"]
    if abs(db - da) > float(tol):
        return [f"{name}: expected NO change (<= {tol}), got {db - da:+.6f} (a={da:.6f}, b={db:.6f})"]
    return []


def _base_inputs() -> LinkInputs:
    # Pick a case where models differ noticeably (Hata vs FSPL):
    # - f=900 MHz, d=10 km, heights in Hata validity-ish range.
    return LinkInputs(
        freq_mhz=900.0,
        x_km=10.0,
        h_tx_m=50.0,
        h_rx_m=2.0,
        pt_dbm=30.0,
        tx_amp_db=0.0,
        rx_lna_db=0.0,
        gt_dbi=16.0,
        gr_dbi=2.5,
        losses_db=2.0,
        pr_req_dbm=-95.0,
        fade_db=15.0,
        propagation_model=PropagationModel.FREE_SPACE,
        earth_k_factor=1.0,
        fresnel_mode="adaptive",
        fresnel_k=0.60,
        scenario="all",
        product_id="all",
    )


def main() -> int:
    errs: list[str] = []

    base = _base_inputs()
    o0 = calc_link(base)

    # 1) propagation model MUST influence path loss (and thus Pr/Margin).
    o_hata = calc_link(LinkInputs(**{**base.__dict__, "propagation_model": PropagationModel.HATA_URBAN}))
    errs += _need_change("Lpath (fspl_db) on model change", o0.fspl_db, o_hata.fspl_db, min_delta=1.0)
    errs += _need_change("Pr on model change", o0.pr_dbm, o_hata.pr_dbm, min_delta=1.0)
    errs += _need_change("Margin on model change", o0.margin_db, o_hata.margin_db, min_delta=1.0)

    # 2) pr_req_dbm (sensitivity) MUST influence FSPLmax and Margin, but NOT Pr.
    o_pr_req = calc_link(LinkInputs(**{**base.__dict__, "pr_req_dbm": -85.0}))
    errs += _need_equal("Pr unchanged when Pr_req changes", o0.pr_dbm, o_pr_req.pr_dbm, tol=1e-3)
    errs += _need_change("FSPLmax on Pr_req change", o0.fspl_max_db, o_pr_req.fspl_max_db, min_delta=9.9)
    errs += _need_change("Margin on Pr_req change", o0.margin_db, o_pr_req.margin_db, min_delta=9.9)

    # 3) Rx LNA MUST influence FSPLmax and Margin (effective sensitivity improves), but NOT Pr.
    o_lna = calc_link(LinkInputs(**{**base.__dict__, "rx_lna_db": 10.0}))
    errs += _need_equal("Pr unchanged when RxLNA changes", o0.pr_dbm, o_lna.pr_dbm, tol=1e-3)
    errs += _need_change("FSPLmax on RxLNA change", o0.fspl_max_db, o_lna.fspl_max_db, min_delta=9.9)
    errs += _need_change("Margin on RxLNA change", o0.margin_db, o_lna.margin_db, min_delta=9.9)

    # 4) Scenario/product_id are trace-only: MUST NOT affect core outputs.
    o_meta = calc_link(LinkInputs(**{**base.__dict__, "scenario": "a2g", "product_id": "ten4"}))
    errs += _need_equal("Lpath unchanged when scenario/product changes", o0.fspl_db, o_meta.fspl_db, tol=1e-6)
    errs += _need_equal("Pr unchanged when scenario/product changes", o0.pr_dbm, o_meta.pr_dbm, tol=1e-6)
    errs += _need_equal("Margin unchanged when scenario/product changes", o0.margin_db, o_meta.margin_db, tol=1e-6)

    if errs:
        print("[FAIL] MAT influence check failed:")
        for e in errs[:40]:
            print("  - " + e)
        if len(errs) > 40:
            print(f"  ... and {len(errs) - 40} more")
        return 2

    print("[OK] MAT influence check: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

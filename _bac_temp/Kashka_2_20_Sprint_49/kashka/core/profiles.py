# -*- coding: utf-8 -*-
"""kashka.core.profiles

Regression runner for headless calculation.

Policy:
- Input profiles live in a directory (default: sample_profiles_P1812) and are JSON.
- Golden expected outputs live in <profiles_dir>/_expected/<profile>.json
- Regression compares a small set of key metrics with tolerances.

Why:
- Catch accidental math drift (FSPL, losses, margin, etc.) without pulling GUI libs.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

from ..io.profile_io import load_profile_json
from .losses import total_losses_db
from .calc_link import LinkInputs, calc_link
from .report_rows import build_basic_rows

__all__ = ["run_regression"]

# Metrics we compare (metric name in rows -> abs tolerance)
_METRIC_TOL: Dict[str, float] = {
    "Frequency": 1e-9,
    "Distance (x)": 1e-9,
    "Slant distance": 1e-6,
    "Losses (Σ)": 1e-6,
    "Pr (calc)": 1e-6,
    "FSPL": 1e-6,
    "FSPL max": 1e-6,
    "Margin": 1e-6,
    "Fresnel R1 mid": 1e-6,
    "Fade margin": 1e-9,
}


def _rows_to_map(rows) -> Dict[str, float]:
    out: Dict[str, float] = {}
    for m, v, u in rows:
        try:
            out[m] = float(v)
        except Exception:
            continue
    return out


def _calc_rows_from_profile(profile_path: Path):
    prof = load_profile_json(profile_path)
    inputs = prof.get("inputs", {}) if isinstance(prof, dict) else {}
    losses = prof.get("losses", {}) if isinstance(prof, dict) else {}

    freq_mhz = float(inputs.get("freq_mhz", 1400.0))
    x_km = float(inputs.get("distance_km", 10.0))
    h_tx_m = float(inputs.get("tx_h_m", 10.0))
    h_rx_m = float(inputs.get("rx_h_m", 150.0))

    pt_dbm = float(inputs.get("pt_dbm", 30.0))
    tx_amp_db = float(inputs.get("tx_amp_db", 0.0))
    rx_lna_db = float(inputs.get("rx_lna_db", 0.0) or 0.0)
    gt_dbi = float(inputs.get("gt_dbi", 16.0))
    gr_dbi = float(inputs.get("gr_dbi", 2.5))

    pr_req_dbm = float(inputs.get("pr_req_dbm", -95.0))

    # Fade margin scenario (10/15/20/custom). Profile may omit fade_db and rely on fade_scenario.
    fade_scenario = str(inputs.get("fade_scenario", "")).strip()
    _fd = inputs.get("fade_db", None)
    if _fd is None:
        try:
            fade_db = float(fade_scenario)
        except Exception:
            fsl = fade_scenario.upper()
            if fsl in ("M10", "10", "10.0"):
                fade_db = 10.0
            elif fsl in ("M20", "20", "20.0"):
                fade_db = 20.0
            elif fsl in ("M15", "15", "15.0"):
                fade_db = 15.0
            else:
                fade_db = 15.0
    else:
        fade_db = float(_fd)


    # Mission/product metadata for passport contract & export traceability
    scenario = str(inputs.get("scenario", "all") or "all")
    product_id = str(inputs.get("product_id", inputs.get("product", "all")) or "all")
    l_mode = str(losses.get("mode", "simple"))
    l_total_db = float(losses.get("total_db", 0.0))
    l_cable = str(losses.get("cable", "RG-213"))
    l_cable_len = float(losses.get("cable_len_m", 0.0))
    l_conn_n = int(losses.get("conn_n", 0) or 0)
    l_extra = float(losses.get("extra_db", 0.0))
    l_vswr = float(losses.get("vswr", 1.0) or 1.0)

    losses_db = total_losses_db(
        l_mode,
        total_db=l_total_db,
        freq_mhz=freq_mhz,
        cable_key=l_cable,
        cable_len_m=l_cable_len,
        conn_n=l_conn_n,
        extra_db=l_extra,
        vswr=l_vswr,
    )

    plot = prof.get("plot", {}) if isinstance(prof, dict) else {}
    plot = plot if isinstance(plot, dict) else {}
    fresnel_mode = str(plot.get("fresnel_mode", "adaptive"))
    fresnel_k = float(plot.get("fresnel_k", 0.6))
    # In adaptive mode, k follows fade margin scenario (UI parity).
    if fresnel_mode == "adaptive":
        from .rf import adaptive_fresnel_k_from_fade
        fresnel_k = adaptive_fresnel_k_from_fade(fade_db)

    inp = LinkInputs(
        freq_mhz=freq_mhz,
        x_km=x_km,
        h_tx_m=h_tx_m,
        h_rx_m=h_rx_m,
        pt_dbm=pt_dbm,
        tx_amp_db=tx_amp_db,
        rx_lna_db=rx_lna_db,
        gt_dbi=gt_dbi,
        gr_dbi=gr_dbi,
        losses_db=losses_db,
        losses_mode=l_mode,
        losses_total_db=l_total_db,
        losses_cable_key=l_cable,
        losses_cable_len_m=l_cable_len,
        losses_conn_n=l_conn_n,
        losses_extra_db=l_extra,
        pr_req_dbm=pr_req_dbm,
        fade_db=fade_db,
        propagation_model=str(inputs.get("propagation_model", "FREE_SPACE")),
        hata_city=str(inputs.get("hata_city", "SMALL_MEDIUM")),
        cost231_cm_db=float(inputs.get("cost231_cm_db", 0.0) or 0.0),
        p1812_obstacles=list(inputs.get("p1812_obstacles", []) or []),
        itm_excess_loss_db=float(inputs.get("itm_excess_loss_db", 0.0) or 0.0),
        fresnel_mode=fresnel_mode,
        fresnel_k=fresnel_k,
        scenario=scenario,
        product_id=product_id,
        earth_k_factor=float(inputs.get("earth_k_factor", 1.0) or 1.0),
    )
    out = calc_link(inp)
    return build_basic_rows(inp, out)


def run_regression(profiles_dir: Path) -> Tuple[bool, List[str]]:
    msgs: List[str] = []
    if not profiles_dir.exists():
        return False, [f"[FAIL] profiles_dir not found: {profiles_dir}"]

    expected_dir = profiles_dir / "_expected"
    if not expected_dir.exists():
        return False, [f"[FAIL] expected outputs dir not found: {expected_dir} (generate first)"]

    files = sorted([
        p for p in profiles_dir.rglob("*.json")
        if p.is_file()
        and ("_expected" not in p.parts)
        and (not p.name.startswith("."))
    ])
    if not files:
        return False, [f"[FAIL] no input profiles (*.json) in: {profiles_dir}"]

    ok = True
    for fp in files:
        exp_fp = expected_dir / f"{fp.stem}.json"
        if not exp_fp.exists():
            ok = False
            msgs.append(f"[FAIL] {fp.name}: missing expected {exp_fp.name}")
            continue

        try:
            rows = _calc_rows_from_profile(fp)
            got = _rows_to_map(rows)

            exp = json.loads(exp_fp.read_text(encoding="utf-8"))
            expm = exp.get("metrics", {}) if isinstance(exp, dict) else {}
            if not isinstance(expm, dict):
                expm = {}

            # Compare only metrics that exist in expected file.
            any_fail = False
            for k, tol in _METRIC_TOL.items():
                if k not in expm:
                    continue
                if k not in got:
                    ok = False
                    any_fail = True
                    msgs.append(f"[FAIL] {fp.stem}: metric missing: {k}")
                    continue
                try:
                    ev = float(expm[k])
                    gv = float(got[k])
                    diff = abs(gv - ev)
                    if diff > tol:
                        ok = False
                        any_fail = True
                        msgs.append(f"[FAIL] {fp.stem}: {k} {gv:.9f} != {ev:.9f} (diff={diff:.2e}, tol={tol:.1e})")
                except Exception:
                    ok = False
                    any_fail = True
                    msgs.append(f"[FAIL] {fp.stem}: metric parse error: {k}")

            if not any_fail:
                # Short OK line with the key operational metric.
                margin = got.get("Margin", None)
                if margin is None:
                    msgs.append(f"[OK]   {fp.stem}")
                else:
                    msgs.append(f"[OK]   {fp.stem}: Margin {margin:.6f} dB")
        except Exception as e:
            ok = False
            msgs.append(f"[FAIL] {fp.stem}: {e!r}")

    msgs.append(f"Regression summary: ok={sum(1 for m in msgs if m.startswith('[OK]'))}/{len(files)}")
    return ok, msgs


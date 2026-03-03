# -*- coding: utf-8 -*-
"""tools.max_range_table

Generate a comparative "maximum practical range" table for selected products/scenarios.

This tool is deterministic and headless (no Qt). It uses the same core calc_link()
that the UI/CLI uses.

Definition used here (gate):
  - margin_eff_db >= 0  (Fade + Fresnel knife-edge penalty already included)
  - clear_ratio_min >= 0.60  (>= 60% Fresnel clearance along the path)

Default assumptions (can be overridden by CLI flags):
  - propagation model: FREE_SPACE (FSPL)
  - Fade: 15 dB
  - Fresnel k: 0.60 (k_req)
  - Earth k-factor: 1.333 (4/3)
  - Losses (simple): 2.0 dB

Output:
  - JSON to stdout by default
  - optional: write CSV and/or JSON files
"""

from __future__ import annotations

# Ensure repo root is on sys.path when running as a script.
import os
import sys

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import argparse
import csv
import json
import math
from dataclasses import asdict
from typing import Any, Dict, List, Tuple

from kashka.core.calc_link import LinkInputs, calc_link
from kashka.core.propagation_models import PropagationModel
from kashka.core.rf import pr_req_dbm_from_bw_nf_snr
from kashka.core.product_radio_profiles import pr_req_dbm_est


ALT_LIST = [20, 50, 80, 100, 150, 300]

def _load_passports() -> Dict[str, Any]:
    # Load product passports (headless).
    try:
        p = os.path.join(_ROOT, 'kashka', 'data', 'product_passports.json')
        with open(p, 'r', encoding='utf-8') as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def _passport_bw_mhz(passports: Dict[str, Any], pid: str, fallback: float) -> float:
    try:
        it = passports.get(str(pid), {})
        bw = it.get('channel_bw_mhz', None)
        if bw is None:
            bw = it.get('bw_mhz', None)
        if bw is None:
            bw = it.get('bw_mhz_default', None)
        if bw is None:
            return float(fallback)
        return float(bw)
    except Exception:
        return float(fallback)


def _passport_rx_sens(passports: Dict[str, Any], pid: str, fallback: float) -> float:
    try:
        it = passports.get(str(pid), {})
        v = it.get('rx_sens_dbm', None)
        if v is None:
            v = it.get('min_pr_req_dbm', None)
        if v is None:
            return float(fallback)
        return float(v)
    except Exception:
        return float(fallback)




def _scale_dbm_by_bw(dbm_ref: float, bw_ref_mhz: float, bw_mhz: float) -> float:
    """Noise-limited scaling: Pr(BW)=Pr_ref+10log10(BW/BW_ref)."""
    try:
        pr = float(dbm_ref)
        br = float(bw_ref_mhz)
        bw = float(bw_mhz)
    except Exception:
        return float(dbm_ref)
    if br <= 0.0 or bw <= 0.0:
        return float(dbm_ref)
    return float(pr + 10.0 * math.log10(bw / br))


def _passport_prreq_manual(passports: Dict[str, Any], pid: str, bw_mhz: float, fallback: float) -> Tuple[float, str]:
    """Resolve manual-mode Pr_req from passport, with optional BW scaling."""
    it = passports.get(str(pid), {}) if isinstance(passports, dict) else {}
    try:
        # Base sensitivity
        pr0 = it.get('rx_sens_dbm', None)
        if pr0 is None:
            pr0 = it.get('min_pr_req_dbm', None)
        if pr0 is None:
            pr0 = float(fallback)
        pr0 = float(pr0)

        # Optional scaling if ref BW is provided
        ref_bw = it.get('rx_sens_ref_bw_mhz', None)
        ref_pr = it.get('rx_sens_ref_dbm', None)
        scaling = str(it.get('rx_sens_bw_scaling', '') or '').strip().lower()
        if ref_bw is not None and (ref_pr is not None) and scaling in ('noise_bw', 'noise-limited', 'bw_noise'):
            pr = _scale_dbm_by_bw(float(ref_pr), float(ref_bw), float(bw_mhz))
            return float(pr), 'passport_rx_sens_scaled'

        return float(pr0), 'passport_rx_sens'
    except Exception:
        return float(fallback), 'passport_rx_sens'

def _ok(r: Any, *, clearance_req: float = 0.60) -> bool:
    try:
        return (float(r.margin_eff_db) >= -1e-9) and (float(r.clear_ratio_min) >= float(clearance_req) - 1e-9)
    except Exception:
        return False


def _calc_ok(
    *,
    x_km: float,
    h_tx_m: float,
    h_rx_m: float,
    freq_mhz: float,
    pt_dbm: float,
    gt_dbi: float,
    gr_dbi: float,
    losses_db: float,
    pr_req_dbm: float,
    fade_db: float,
    fresnel_k: float,
    earth_k: float,
    clearance_req: float,
    model: PropagationModel,
    scenario: str,
    product_id: str,
) -> Tuple[bool, Any]:
    inp = LinkInputs(
        freq_mhz=float(freq_mhz),
        x_km=float(x_km),
        h_tx_m=float(h_tx_m),
        h_rx_m=float(h_rx_m),
        pt_dbm=float(pt_dbm),
        gt_dbi=float(gt_dbi),
        gr_dbi=float(gr_dbi),
        losses_db=float(losses_db),
        pr_req_dbm=float(pr_req_dbm),
        fade_db=float(fade_db),
        fresnel_k=float(fresnel_k),
        earth_k_factor=float(earth_k),
        propagation_model=model,
        scenario=str(scenario),
        product_id=str(product_id),
    )
    r = calc_link(inp)
    return _ok(r, clearance_req=clearance_req), r


def find_max_x(
    *,
    x_hi: float,
    **kw: Any,
) -> Tuple[float, Any]:
    # Guard low end
    ok, r0 = _calc_ok(x_km=0.1, **kw)
    if not ok:
        return 0.0, r0

    # If still OK at hi -> return hi
    ok_hi, r_hi = _calc_ok(x_km=float(x_hi), **kw)
    if ok_hi:
        return float(x_hi), r_hi

    lo = 0.1
    hi = float(x_hi)
    r_last = r0
    for _ in range(70):
        mid = (lo + hi) / 2.0
        ok_mid, r_mid = _calc_ok(x_km=mid, **kw)
        if ok_mid:
            lo = mid
            r_last = r_mid
        else:
            hi = mid

    return float(lo), r_last


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-json", default="", help="write JSON to this file")
    ap.add_argument("--out-csv", default="", help="write CSV to this file")
    ap.add_argument("--x-hi", type=float, default=500.0)
    ap.add_argument("--fade-db", type=float, default=15.0)
    ap.add_argument("--losses-db", type=float, default=2.0)
    ap.add_argument("--prreq-mode", default="manual", choices=["manual", "auto"], help="Prreq source: manual (passport/MCS) or auto (BW+NF+SNRreq)")
    ap.add_argument("--bw-mhz", type=float, default=0.0, help="Channel BW in MHz (0=use passport default)")
    ap.add_argument("--nf-db", type=float, default=6.0, help="Noise figure for AUTO Prreq")
    ap.add_argument("--snrreq-db", type=float, default=10.0, help="SNR requirement for AUTO Prreq")
    ap.add_argument("--fresnel-k", type=float, default=0.60)
    ap.add_argument("--earth-k", type=float, default=1.333)
    ap.add_argument("--clearance-req", type=float, default=0.60)
    ap.add_argument("--taisync-mcs", default="bpsk_1_2", help="TAISYNC MCS id for Pr_req estimate (bpsk_1_2/qpsk_1_2/16qam_1_2)")
    ap.add_argument("--xk-mcs", default="bpsk_1_2", help="XK-F35x MCS id for Pr_req estimate (ref profile; e.g. bpsk_1_2/qpsk_1_2/16qam_1_2/64qam_3_4/256qam_3_4)")
    ap.add_argument("--model", default="FREE_SPACE", choices=[m.name for m in PropagationModel])
    args = ap.parse_args()

    passports = _load_passports()

    # Product baselines. Prreq is resolved below according to --prreq-mode.
    products: Dict[str, Dict[str, float]] = {
        "taisync": {"freq_mhz": 1437.0, "pt_dbm": 40.0, "bw_mhz": _passport_bw_mhz(passports, "taisync", 10.0), "rx_sens_dbm": _passport_rx_sens(passports, "taisync", -95.0)},
        "ten4_gen4": {"freq_mhz": 300.0, "pt_dbm": 36.0, "bw_mhz": _passport_bw_mhz(passports, "ten4_gen4", 6.0), "rx_sens_dbm": _passport_rx_sens(passports, "ten4_gen4", -115.0)},
        "xk_f35x": {"freq_mhz": 1430.0, "pt_dbm": 37.0, "bw_mhz": _passport_bw_mhz(passports, "xk_f35x", 5.0), "rx_sens_dbm": _passport_rx_sens(passports, "xk_f35x", -103.0)},
    }

    model = getattr(PropagationModel, str(args.model))

    def sc_params(sc: str, alt: int) -> Tuple[float, float, float, float]:
        if sc == "g2g":
            return 10.0, 10.0, 16.0, 16.0
        if sc == "a2g":
            return float(alt), 10.0, 2.5, 16.0
        return float(alt), float(alt), 2.5, 2.5

    rows: List[Dict[str, Any]] = []

    prreq_mode = str(args.prreq_mode or "manual").strip().lower()
    bw_override = float(args.bw_mhz)
    nf_db = float(args.nf_db)
    snrreq_db = float(args.snrreq_db)
    for pid, pd in products.items():
        for sc in ("g2g", "a2g", "a2a"):
            alts = [10] if sc == "g2g" else ALT_LIST
            for alt in alts:
                h_tx, h_rx, gt, gr = sc_params(sc, int(alt))
                # Resolve BW + Prreq according to mode.
                bw_mhz = float(pd.get('bw_mhz', 0.0) or 0.0)
                if bw_override > 0.0:
                    bw_mhz = float(bw_override)
                if bw_mhz <= 0.0:
                    bw_mhz = 10.0

                pr_req_src = 'manual'
                if prreq_mode == 'auto':
                    pr_req_dbm = pr_req_dbm_from_bw_nf_snr(float(bw_mhz) * 1e6, float(nf_db), float(snrreq_db))
                    pr_req_src = 'auto_noise'
                else:
                    if pid == 'taisync':
                        pr_req_dbm = pr_req_dbm_est('taisync', str(args.taisync_mcs), fallback=float(pd.get('rx_sens_dbm', -95.0)))
                        pr_req_src = f"mcs_est:{str(args.taisync_mcs)}"
                    elif pid == 'xk_f35x':
                        # XK-F35x MCS profile is a reference (802.11 SNR mapping with NF-fit).
                        pr_req_dbm = pr_req_dbm_est('xk_f35x', str(args.xk_mcs), fallback=float(pd.get('rx_sens_dbm', -103.0)))
                        pr_req_src = f"mcs_ref:{str(args.xk_mcs)}"
                    else:
                        pr_req_dbm, pr_req_src = _passport_prreq_manual(passports, pid, bw_mhz, fallback=float(pd.get('rx_sens_dbm', -100.0)))

                x, r = find_max_x(
                    x_hi=float(args.x_hi),
                    h_tx_m=h_tx,
                    h_rx_m=h_rx,
                    freq_mhz=float(pd["freq_mhz"]),
                    pt_dbm=float(pd["pt_dbm"]),
                    gt_dbi=float(gt),
                    gr_dbi=float(gr),
                    losses_db=float(args.losses_db),
                    pr_req_dbm=float(pr_req_dbm),
                    fade_db=float(args.fade_db),
                    fresnel_k=float(args.fresnel_k),
                    earth_k=float(args.earth_k),
                    clearance_req=float(args.clearance_req),
                    model=model,
                    scenario=sc,
                    product_id=pid,
                )

                x_floor = math.floor(float(x) * 10.0) / 10.0
                rows.append(
                    {
                        "product": pid,
                        "scenario": sc,
                        "alt_m": ("" if sc == "g2g" else int(alt)),
                        "freq_mhz": float(pd["freq_mhz"]),
                        "pt_dbm": float(pd["pt_dbm"]),
                        "gt_dbi": float(gt),
                        "gr_dbi": float(gr),
                        "pr_req_dbm": float(pr_req_dbm),
                        "prreq_mode": prreq_mode,
                        "bw_mhz": float(bw_mhz),
                        "nf_db": float(nf_db),
                        "snrreq_db": float(snrreq_db),
                        "pr_req_src": str(pr_req_src),
                        "fade_db": float(args.fade_db),
                        "losses_db": float(args.losses_db),
                        "earth_k": float(args.earth_k),
                        "fresnel_k": float(args.fresnel_k),
                        "clearance_req": float(args.clearance_req),
                        "model": str(args.model),
                        "xmax_km": float(x_floor),
                        "trace": {
                            "margin_eff_db": float(getattr(r, "margin_eff_db", float("nan"))),
                            "clear_ratio_min": float(getattr(r, "clear_ratio_min", float("nan"))),
                            "clear_status": str(getattr(r, "clear_status", "")),
                            "fresnel_penalty_db": float(getattr(r, "fresnel_penalty_db", float("nan"))),
                        },
                    }
                )

    # Print JSON to stdout (default)
    print(json.dumps(rows, ensure_ascii=False, indent=2))

    if args.out_json:
        with open(args.out_json, "w", encoding="utf-8") as f:
            json.dump(rows, f, ensure_ascii=False, indent=2)

    if args.out_csv:
        # flatten trace keys
        fieldnames = [
            "product",
            "scenario",
            "alt_m",
            "freq_mhz",
            "pt_dbm",
            "gt_dbi",
            "gr_dbi",
            "pr_req_dbm",
            "prreq_mode",
            "bw_mhz",
            "nf_db",
            "snrreq_db",
            "pr_req_src",
            "fade_db",
            "losses_db",
            "earth_k",
            "fresnel_k",
            "clearance_req",
            "model",
            "xmax_km",
            "margin_eff_db",
            "clear_ratio_min",
            "clear_status",
            "fresnel_penalty_db",
        ]
        with open(args.out_csv, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames)
            w.writeheader()
            for r in rows:
                tr = dict(r.get("trace") or {})
                row = dict(r)
                row.pop("trace", None)
                row.update({
                    "margin_eff_db": tr.get("margin_eff_db"),
                    "clear_ratio_min": tr.get("clear_ratio_min"),
                    "clear_status": tr.get("clear_status"),
                    "fresnel_penalty_db": tr.get("fresnel_penalty_db"),
                })
                w.writerow(row)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
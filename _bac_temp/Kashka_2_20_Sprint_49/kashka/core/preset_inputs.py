# -*- coding: utf-8 -*-
"""kashka.core.preset_inputs

Helper: convert UI/mission preset dict -> core.LinkInputs.

Policy:
- No Qt dependencies.
- Best-effort defaults; presets are convenience, not ground truth.
"""

from __future__ import annotations

from typing import Dict, Any

from .calc_link import LinkInputs
from .losses import total_losses_db


def _f(v: Any, default: float) -> float:
    try:
        x = float(v)
        return x
    except Exception:
        return float(default)


def _i(v: Any, default: int) -> int:
    try:
        return int(v)
    except Exception:
        return int(default)


def _s(v: Any, default: str) -> str:
    try:
        s = str(v)
        return s
    except Exception:
        return str(default)


def inputs_from_preset_values(values: Dict[str, object]) -> LinkInputs:
    """Build LinkInputs from a preset values dict."""
    values = values or {}

    freq_mhz = _f(values.get("freq_mhz", 1400.0), 1400.0)
    x_km = _f(values.get("x_km", 10.0), 10.0)
    h_tx_m = _f(values.get("h_tx_m", 10.0), 10.0)
    h_rx_m = _f(values.get("h_rx_m", 150.0), 150.0)

    pt_dbm = _f(values.get("pt_dbm", 30.0), 30.0)
    use_ptx_pa = bool(values.get("use_ptx_pa", False))
    if use_ptx_pa:
        pt_dbm = _f(values.get("ptx_pa_dbm", pt_dbm), pt_dbm)
        tx_amp_db = 0.0
    else:
        tx_amp_db = _f(values.get("tx_amp_db", 0.0), 0.0)

    gt_dbi = _f(values.get("gt_dbi", 0.0), 0.0)
    gr_dbi = _f(values.get("gr_dbi", 0.0), 0.0)

    pr_req_dbm = _f(values.get("pr_req_dbm", -95.0), -95.0)

    fade_scenario = _s(values.get("fade_scenario", "15.0"), "15.0").strip()
    if fade_scenario in ("10.0", "15.0", "20.0"):
        fade_db = _f(values.get("fade_db", fade_scenario), float(fade_scenario))
    else:
        fade_db = _f(values.get("fade_db", 15.0), 15.0)

    losses_mode = _s(values.get("losses_mode", "simple"), "simple").strip().lower()
    losses_total_db = _f(values.get("losses_total_db", 0.0), 0.0)

    cable_key = _s(values.get("cable", "RG-213"), "RG-213")
    cable_len_m = _f(values.get("cable_len_m", 0.0), 0.0)
    conn_n = _i(values.get("conn_n", 0), 0)
    conn_loss_db_each = _f(values.get("conn_loss_db_each", 0.1), 0.1)
    vswr = _f(values.get("vswr", 1.0), 1.0)
    extra_db = _f(values.get("extra_db", 0.0), 0.0)

    losses_db = float(
        total_losses_db(
            mode=losses_mode,
            total_db=losses_total_db,
            freq_mhz=freq_mhz,
            cable_key=cable_key,
            cable_len_m=cable_len_m,
            conn_n=conn_n,
            extra_db=extra_db,
            vswr=vswr,
            conn_loss_db_each=conn_loss_db_each,
        )
    )

    fresnel_mode = _s(values.get("fresnel_mode", "adaptive"), "adaptive")
    fresnel_k = _f(values.get("fresnel_k", 0.60), 0.60)

    return LinkInputs(
        freq_mhz=freq_mhz,
        x_km=x_km,
        h_tx_m=h_tx_m,
        h_rx_m=h_rx_m,
        pt_dbm=pt_dbm,
        tx_amp_db=tx_amp_db,
        gt_dbi=gt_dbi,
        gr_dbi=gr_dbi,
        losses_db=losses_db,
        pr_req_dbm=pr_req_dbm,
        fade_db=fade_db,
        losses_mode=losses_mode,
        losses_total_db=losses_total_db,
        losses_cable_key=cable_key,
        losses_cable_len_m=cable_len_m,
        losses_conn_n=conn_n,
        losses_conn_loss_db_each=conn_loss_db_each,
        losses_vswr=vswr,
        losses_extra_db=extra_db,
        fresnel_mode=fresnel_mode,
        fresnel_k=fresnel_k,
    )

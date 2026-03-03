# -*- coding: utf-8 -*-
"""Profile load/save + minimal schema normalization.

Goal: keep JSON parsing/compatibility out of the UI layer.
UI still decides how to apply values to widgets.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Optional

__all__ = [
    "ProfileIOError",
    "load_profile_json",
    "save_profile_json",
    "normalize_profile_dict",
]


class ProfileIOError(ValueError):
    """Raised on invalid profile files."""


def _as_dict(v: Any) -> Dict[str, Any]:
    return v if isinstance(v, dict) else {}


def _to_float(v: Any) -> Optional[float]:
    try:
        if v is None:
            return None
        return float(v)
    except Exception:
        return None


def _to_int(v: Any) -> Optional[int]:
    try:
        if v is None:
            return None
        return int(v)
    except Exception:
        return None


def normalize_profile_dict(raw: Dict[str, Any], *, name_default: str = "profile") -> Dict[str, Any]:
    """Normalize profile dict to a stable shape.

    Backward compatibility:
    - old profiles may keep keys on top-level (no "inputs"/"losses"/"plot").
    """
    if not isinstance(raw, dict):
        raise ProfileIOError("Profile JSON must be an object")

    inputs = _as_dict(raw.get("inputs")) or raw
    losses = _as_dict(raw.get("losses")) or raw
    plot = _as_dict(raw.get("plot")) or raw

    out: Dict[str, Any] = {
        "app": str(raw.get("app", "SuperHronuS Kashka")),
        "sprint": str(raw.get("sprint", "")),
        "schema": int(_to_int(raw.get("schema")) or 1),
        "timestamp": str(raw.get("timestamp", "")),
        "name": str(raw.get("name", name_default)),
        "inputs": {},
        "losses": {},
        "plot": {},
    }

    # inputs
    for k in (
        "freq_mhz",
        "distance_km",
        "tx_h_m",
        "rx_h_m",
        "pt_dbm",
        "tx_amp_db",
        "rx_lna_db",
        "gt_dbi",
        "gr_dbi",
        "pr_req_dbm",
        "fade_db",
    ):
        fv = _to_float(inputs.get(k))
        if fv is not None:
            out["inputs"][k] = fv

    # string-ish
    if "scenario" in inputs:
        out["inputs"]["scenario"] = str(inputs.get("scenario"))
    # Product passport id (optional; used by passport contract in exports/compare)
    if "product_id" in inputs:
        out["inputs"]["product_id"] = str(inputs.get("product_id"))
    elif "product" in inputs:
        # legacy alias
        out["inputs"]["product_id"] = str(inputs.get("product"))

    if "modulation" in inputs:
        out["inputs"]["modulation"] = str(inputs.get("modulation"))
    if "fade_scenario" in inputs:
        out["inputs"]["fade_scenario"] = str(inputs.get("fade_scenario"))

    # Propagation model (Core contract).
    # Always persist a usable value (bundle_check relies on it).
    # Accept both new and legacy keys.
    pm = inputs.get("propagation_model", None)
    if pm is None:
        pm = inputs.get("prop_model", None)
    if pm is None:
        pm = inputs.get("model", None)

    pm_s = str(pm).strip() if pm is not None else ""
    if not pm_s:
        pm_s = "FREE_SPACE"
    # Legacy mapping: old profiles used plain "HATA".
    if pm_s.upper() == "HATA":
        pm_s = "HATA_URBAN"
    out["inputs"]["propagation_model"] = pm_s
    # Earth k-factor (bulge/Fresnel geometry). Accept new and legacy keys.
    kf = inputs.get("earth_k_factor", None)
    if kf is None:
        kf = inputs.get("kfactor", None)
    if kf is None:
        kf = inputs.get("k_factor", None)
    if kf is None and isinstance(plot, dict):
        kf = plot.get("kfactor", None)

    # Deterministic default: 1.0 (effective Earth radius model).
    # Keep it in profile snapshot even if operator didn't touch the control,
    # so exports/meta are reproducible and "no None" policy holds.
    fv = _to_float(kf)
    if fv is None:
        fv = 1.0
    # sanity clamp (engineering): do not let absurd values leak into Fresnel/bulge
    if fv < 0.5:
        fv = 0.5
    if fv > 5.0:
        fv = 5.0
    out["inputs"]["earth_k_factor"] = float(fv)

    # Optional propagation params (2.13+): keep them in profile dict so Core can consume.
    # Hata / COST-231
    if "hata_city" in inputs:
        out["inputs"]["hata_city"] = str(inputs.get("hata_city"))
    fv = _to_float(inputs.get("cost231_cm_db"))
    if fv is not None:
        out["inputs"]["cost231_cm_db"] = fv

    # ITM (architectural stub): optional excess loss for deterministic regression
    fv = _to_float(inputs.get("itm_excess_loss_db"))
    if fv is not None:
        out["inputs"]["itm_excess_loss_db"] = fv

    # ITU-R P.1812 minimal (synthetic obstacles)
    obs_raw = inputs.get("p1812_obstacles", None)
    if isinstance(obs_raw, list):
        obs_norm = []
        for it in obs_raw:
            if not isinstance(it, dict):
                continue
            xfv = _to_float(it.get("x_km"))
            hfv = _to_float(it.get("h_m"))
            if xfv is None or hfv is None:
                continue
            obs_norm.append({"x_km": float(xfv), "h_m": float(hfv)})
        if obs_norm:
            out["inputs"]["p1812_obstacles"] = obs_norm

    # losses
    if losses.get("mode") in ("simple", "detailed"):
        out["losses"]["mode"] = str(losses.get("mode"))
    for k in ("total_db", "cable_len_m", "extra_db"):
        fv = _to_float(losses.get(k))
        if fv is not None:
            out["losses"][k] = fv
    iv = _to_int(losses.get("conn_n"))
    if iv is not None:
        out["losses"]["conn_n"] = iv
    if "cable" in losses:
        out["losses"]["cable"] = losses.get("cable")
    elif "cable_key" in losses:
        out["losses"]["cable"] = losses.get("cable_key")

    # plot
    if plot.get("fresnel_mode") in ("adaptive", "manual"):
        out["plot"]["fresnel_mode"] = str(plot.get("fresnel_mode"))
    for k in ("fresnel_k", "hmax_m", "hstep_m", "xmax_km"):
        fv = _to_float(plot.get(k))
        if fv is not None:
            out["plot"][k] = fv

    return out


def load_profile_json(path: Path) -> Dict[str, Any]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ProfileIOError(f"Profile must be a JSON object: {path}")
    return normalize_profile_dict(raw, name_default=path.stem)


def save_profile_json(path: Path, profile: Dict[str, Any]) -> None:
    path.write_text(json.dumps(profile, ensure_ascii=False, indent=2), encoding="utf-8")

# -*- coding: utf-8 -*-
"""
Core RF helpers used by Kashka.

Goal: be deterministic, side-effect free, and unit-testable.
"""
from __future__ import annotations

import math

__all__ = [
    "fspl_db",
    "inv_fspl_km",
    "lambda_m",
    "fresnel_r1_mid_m",
    "slant_km_from_xy",
    "adaptive_fresnel_k_from_fade",
]

def fspl_db(freq_mhz: float, dist_km: float) -> float:
    """Free-space path loss (dB). freq in MHz, dist in km."""
    if dist_km <= 0.0 or freq_mhz <= 0.0:
        return float("nan")
    return 32.44 + 20.0 * math.log10(freq_mhz) + 20.0 * math.log10(dist_km)


def inv_fspl_km(freq_mhz: float, fspl_db_max: float) -> float:
    """Invert FSPL formula: return dist_km given FSPL (dB) and freq (MHz)."""
    if freq_mhz <= 0.0 or not math.isfinite(fspl_db_max):
        return float("nan")
    exp = (fspl_db_max - 32.44 - 20.0 * math.log10(freq_mhz)) / 20.0
    return 10.0 ** exp


def lambda_m(freq_mhz: float) -> float:
    """Wavelength in meters for freq in MHz (lambda = 300 / f_MHz)."""
    if freq_mhz <= 0.0:
        return float("nan")
    return 300.0 / freq_mhz


def fresnel_r1_mid_m(freq_mhz: float, slant_km: float) -> float:
    """Radius of 1st Fresnel zone at mid-point (meters) for symmetric case."""
    lam = lambda_m(freq_mhz)
    if not math.isfinite(lam) or slant_km <= 0:
        return float("nan")
    d_m = slant_km * 1000.0
    return 0.5 * math.sqrt(lam * d_m)


def adaptive_fresnel_k_from_fade(fade_db: float) -> float:
    """Heuristic for Fresnel clearance factor k based on Fade margin scenario.

    This matches UI behavior:
      - M >= 20 dB -> k=0.80
      - M >= 15 dB -> k=0.70
      - else       -> k=0.60

    Returns a sane default (0.60) on invalid inputs.
    """
    try:
        v = float(fade_db)
    except Exception:
        return 0.60
    if not math.isfinite(v):
        return 0.60
    if v >= 19.9:
        return 0.80
    if v >= 14.9:
        return 0.70
    return 0.60


def slant_km_from_xy(x_km: float, h_tx_m: float, h_rx_m: float) -> float:
    dv_km = abs(h_rx_m - h_tx_m) / 1000.0
    if x_km < 0.0:
        return float("nan")
    return math.hypot(x_km, dv_km)


# --- Rx sensitivity / required power helpers (Sprint2.20.22) ---

_DEF_N0_DBM_HZ = -174.0  # thermal noise density at 290K


def noise_floor_dbm(bw_hz: float, nf_db: float = 0.0) -> float:
    """Noise floor in dBm for given noise bandwidth and receiver noise figure.

    N = -174 dBm/Hz + 10*log10(BW_Hz) + NF
    """
    try:
        bw = float(bw_hz)
        nf = float(nf_db)
    except Exception:
        return 0.0
    if bw <= 0.0:
        return 0.0
    return float(_DEF_N0_DBM_HZ + 10.0 * math.log10(bw) + nf)


def pr_req_dbm_from_bw_nf_snr(
    bw_hz: float,
    nf_db: float,
    snrreq_db: float,
    *,
    impl_margin_db: float = 0.0,
) -> float:
    """Estimate required receive power (Pr_req) in dBm.

    Pr_req = Nfloor(BW, NF) + SNRreq + ImplementationMargin

    NOTE: This is an engineering estimate. It is NOT a measured sensitivity.
    """
    try:
        nf = float(nf_db)
        snr = float(snrreq_db)
        imp = float(impl_margin_db)
    except Exception:
        nf, snr, imp = 0.0, 0.0, 0.0
    n = noise_floor_dbm(float(bw_hz), float(nf))
    return float(n + float(snr) + float(imp))

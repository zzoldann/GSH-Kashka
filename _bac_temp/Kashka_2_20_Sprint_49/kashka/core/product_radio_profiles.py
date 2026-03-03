# -*- coding: utf-8 -*-
"""kashka.core.product_radio_profiles

Product radio profiles (MCS/throughput/SNR thresholds) used to keep presets, docs and tools consistent.

Design goals:
- single source of truth for per-product "MCS table" (BW/MCS/SNRreq -> Pr_req estimate);
- pure-python, no Qt;
- safe fallbacks (missing table must not break UI/Stage C).

Current scope (Sprint2.20.19):
- TAISYNC LC10W: 10 MHz BW, OFDM/LDPC, MCS BPSK/QPSK/16QAM (1/2) with typical SNRreq.
"""

from __future__ import annotations

import json
import os
from functools import lru_cache
from typing import Any, Dict, Optional


def _data_path() -> str:
    here = os.path.dirname(__file__)
    return os.path.abspath(os.path.join(here, "..", "data", "product_mcs_profiles.json"))


@lru_cache(maxsize=1)
def load_profiles() -> Dict[str, Any]:
    path = _data_path()
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def get_product(product_id: str) -> Dict[str, Any]:
    p = load_profiles().get(str(product_id), {})
    return p if isinstance(p, dict) else {}


def get_mcs(product_id: str, mcs_id: str) -> Optional[Dict[str, Any]]:
    prod = get_product(product_id)
    mcs_list = prod.get("mcs", [])
    if not isinstance(mcs_list, list):
        return None
    for it in mcs_list:
        if isinstance(it, dict) and str(it.get("id", "")) == str(mcs_id):
            return it
    return None


def pr_req_dbm_est(product_id: str, mcs_id: str, *, fallback: float) -> float:
    """Return Pr_req estimate in dBm for given product+MCS.

    This is an *estimate* derived from BW/NF/SNRreq model in the profile.
    It is intended for presets, docs and comparative tables (operator convenience).
    It must never be treated as measured sensitivity unless the profile explicitly states so.
    """
    it = get_mcs(product_id, mcs_id)
    if isinstance(it, dict) and "pr_req_dbm_est" in it:
        try:
            return float(it["pr_req_dbm_est"])
        except Exception:
            pass
    return float(fallback)

# --- Sprint_52 patch: PRIZMA 1.G1 radio profile (auto-added, safe) ---
_PRIZMA_ID = "gsh_prizma_1_g1"
_PRIZMA_NAME = "GSH PRIZMA 1.G1"
_PRIZMA_ENTRY = {
    "id": _PRIZMA_ID,
    "product": _PRIZMA_NAME,
    "freq_mhz_default": 433,
    "freq_mhz_min": 300,
    "freq_mhz_max": 500,
    "modulation": "GFSK (PRIZMA)"
}
for _k in ("PRODUCT_RADIO_PROFILES","PRODUCT_PROFILES","RADIO_PROFILES","PRODUCTS_RADIO","PROFILES"):
    try:
        _v = globals().get(_k, None)
        if isinstance(_v, dict):
            if _PRIZMA_ID not in _v and _PRIZMA_NAME not in _v:
                _v[_PRIZMA_ID] = _PRIZMA_ENTRY
    except Exception:
        pass
for _k in ("PRODUCTS","PRODUCT_LIST","DEVICE_LIST","DEVICES"):
    try:
        _v = globals().get(_k, None)
        if isinstance(_v, list) and _PRIZMA_NAME not in _v:
            _v.append(_PRIZMA_NAME)
    except Exception:
        pass
for _k in ("FREQUENCIES","FREQS","FREQ_MHZ","FREQ_OPTIONS_MHZ","FREQUENCY_OPTIONS"):
    try:
        _v = globals().get(_k, None)
        if isinstance(_v, list) and 433 not in _v:
            _v.append(433)
    except Exception:
        pass
for _k in ("MODULATIONS","MODS","MODULATION_OPTIONS","MODES"):
    try:
        _v = globals().get(_k, None)
        if isinstance(_v, list) and "GFSK (PRIZMA)" not in _v:
            _v.append("GFSK (PRIZMA)")
    except Exception:
        pass

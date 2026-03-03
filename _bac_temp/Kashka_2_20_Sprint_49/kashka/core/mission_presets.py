# -*- coding: utf-8 -*-
from __future__ import annotations

import json
"""kashka.core.mission_presets

Mission/link presets (UI convenience only).

Goal:
- Provide deterministic, testable preset data (no Qt here).
- UI applies these values into widgets; calc formulae are unchanged.

Notes:
- Presets are not "truth"; they are just starting points.
- Values are optional: UI applies only keys present in preset dict.
"""
from typing import Dict, List, Optional, TypedDict

from .product_radio_profiles import pr_req_dbm_est


class Preset(TypedDict, total=False):
    id: str
    scenario: str  # "g2g" | "a2g" | "a2a"
    name_ru: str
    name_en: str
    product: str  # "generic" | "taisync" | ...
    values: Dict[str, object]

class Product(TypedDict, total=False):
    id: str
    name_ru: str
    name_en: str
    enabled: bool  # UI only


# Minimal product registry (UI filter only; no math here).
_PRODUCTS: List[Product] = [
    {"id": "all", "name_ru": "Все изделия", "name_en": "All products", "enabled": True},
    {"id": "generic", "name_ru": "Generic (без изделия)", "name_en": "Generic (no product)", "enabled": True},
    {"id": "taisync", "name_ru": "TAISYNC LC10W", "name_en": "TAISYNC LC10W", "enabled": True},
    {"id": "ten4_gen4", "name_ru": "Тень-4.x Gen4", "name_en": "Ten-4.x Gen4", "enabled": True},
    {"id": "xk_f35x", "name_ru": "Xingkaitech XK-F35x", "name_en": "Xingkaitech XK-F35x", "enabled": True},
]


def list_products() -> List[Product]:
    """Products available for preset filtering (UI only)."""
    # Keep stable ordering from _PRODUCTS; add any new product tags found in presets.
    known = {p.get("id") for p in _PRODUCTS}
    extra = sorted({str(p.get("product", "generic")) for p in _PRESETS if str(p.get("product", "")).strip() and str(p.get("product")) not in known})
    out = list(_PRODUCTS)
    for pid in extra:
        out.append({"id": pid, "name_ru": pid, "name_en": pid, "enabled": True})
    return out


def _ensure_product_tags() -> None:
    """Backfill product tag for presets that don't have it."""
    for p in _PRESETS:
        if "product" in p and str(p.get("product", "")).strip():
            continue
        pid = str(p.get("id", "")).strip().lower()
        name_ru = str(p.get("name_ru", ""))
        if pid.startswith("taisync_") or "TAISYNC" in name_ru.upper():
            p["product"] = "taisync"
        elif pid.startswith("ten4_") or "ТЕНЬ" in name_ru.upper():
            p["product"] = "ten4_gen4"
        elif pid.startswith("xk_") or "XK-" in name_ru.upper() or "XINGKAI" in name_ru.upper():
            p["product"] = "xk_f35x"
        else:
            p["product"] = "generic"




# Keys supported in values (best-effort):
# freq_mhz, x_km, h_tx_m, h_rx_m
# pt_dbm, use_ptx_pa, ptx_pa_dbm, tx_amp_db
# gt_dbi, gr_dbi, pr_req_dbm
# fade_scenario ("10.0"/"15.0"/"20.0"/"custom"), fade_db
# modulation (cmb_mod data key)
# losses_mode ("simple"/"detailed"), losses_total_db
# cable (cmb_cable data), cable_len_m, conn_n, vswr, extra_db
# nf_db, snrreq_db, kfactor
# fresnel_mode ("adaptive"/"manual"), fresnel_k
# hmax_m, hstep_m, xmax_km


_PRESETS: List[Preset] = [
    {
        "id": "uav_a2g_2p4_mid",
        "scenario": "a2g",
        "name_ru": "Земля↔БВС: 2.4 ГГц, средняя дальность",
        "name_en": "GND↔UAV: 2.4 GHz, mid-range",
        "values": {
            "freq_mhz": 2400.0,
            "x_km": 30.0,
            "h_tx_m": 500.0,
            "h_rx_m": 10.0,
            "pt_dbm": 36.0,
            "gt_dbi": 16.0,
            "gr_dbi": 2.5,
            "pr_req_dbm": -95.0,
            "fade_scenario": "15.0",
            "modulation": "other",
            "losses_mode": "detailed",
            "cable": "RG-213",
            "cable_len_m": 10.0,
            "conn_n": 2,
            "vswr": 1.20,
            "extra_db": 0.5,
            "nf_db": 3.0,
            "snrreq_db": 10.0,
            "kfactor": 1.0,
            "fresnel_mode": "adaptive",
            "fresnel_k": 0.60,
            "hmax_m": 1500.0,
            "hstep_m": 100.0,
            "xmax_km": 120.0,
        },
    },
    {
        "id": "uav_a2g_1p4_long",
        "scenario": "a2g",
        "name_ru": "Земля↔БВС: 1.4 ГГц, дальнобой",
        "name_en": "GND↔UAV: 1.4 GHz, long-range",
        "values": {
            "freq_mhz": 1400.0,
            "x_km": 120.0,
            "h_tx_m": 1200.0,
            "h_rx_m": 10.0,
            "pt_dbm": 40.0,
            "gt_dbi": 16.0,
            "gr_dbi": 2.5,
            "pr_req_dbm": -97.0,
            "fade_scenario": "20.0",
            "modulation": "other",
            "losses_mode": "detailed",
            "cable": "RG-213",
            "cable_len_m": 8.0,
            "conn_n": 2,
            "vswr": 1.20,
            "extra_db": 0.8,
            "nf_db": 3.0,
            "snrreq_db": 10.0,
            "kfactor": 1.0,
            "fresnel_mode": "adaptive",
            "fresnel_k": 0.60,
            "hmax_m": 3000.0,
            "hstep_m": 200.0,
            "xmax_km": 200.0,
        },
    },
    {
        "id": "ten4_a2g_915_baseline",
        "scenario": "a2g",
        "name_ru": "Тень-4: Земля↔БВС, 300 МГц (паспорт 21.01.26)",
        "name_en": "Ten-4: GND↔UAV, 300 MHz (passport 2026-01-21)",
        "product": "ten4_gen4",
        "values": {
            "freq_mhz": 300.0,
            "x_km": 40.0,
            "h_tx_m": 10.0,
            "h_rx_m": 120.0,
            "pt_dbm": 36.0,
            "gt_dbi": 12.0,
            "gr_dbi": 2.0,
            "pr_req_dbm": -115.0,
            "prreq_mode": "manual",
            "bw_mhz": 6.0,
            "fade_scenario": "15.0",
            "fade_db": 15.0
        }
    },
    {
        "id": "ten4_g2g_915_baseline",
        "scenario": "g2g",
        "name_ru": "Тень-4: Земля↔Земля, 300 МГц (паспорт 21.01.26)",
        "name_en": "Ten-4: GND↔GND, 300 MHz (passport 2026-01-21)",
        "product": "ten4_gen4",
        "values": {
            "freq_mhz": 300.0,
            "x_km": 20.0,
            "h_tx_m": 10.0,
            "h_rx_m": 10.0,
            "pt_dbm": 36.0,
            "gt_dbi": 12.0,
            "gr_dbi": 12.0,
            "pr_req_dbm": -115.0,
            "prreq_mode": "manual",
            "bw_mhz": 6.0,
            "fade_scenario": "15.0",
            "fade_db": 15.0
        }
    },

    {
        "id": "xk_f35x_g2g_lband_baseline",
        "scenario": "g2g",
        "name_ru": "Xingkaitech XK-F35x: Земля↔Земля, L-band 1430 МГц (паспортный старт)",
        "name_en": "Xingkaitech XK-F35x: GND↔GND, L-band 1430 MHz (passport start)",
        "product": "xk_f35x",
        "values": {
            "freq_mhz": 1430.0,
            "x_km": 20.0,
            "h_tx_m": 10.0,
            "h_rx_m": 10.0,
            "pt_dbm": 37.0,
            "gt_dbi": 2.0,
            "gr_dbi": 2.0,
            "pr_req_dbm": -103.0,
            "prreq_mode": "manual",
            "bw_mhz": 5.0,
            "fade_scenario": "15.0",
            "fade_db": 15.0,
            "kfactor": 1.333,
            "modulation": "ofdm_qpsk_1_2",
            "losses_mode": "detailed",
            "cable": "RG-213",
            "cable_len_m": 10.0,
            "conn_n": 2,
            "vswr": 1.50,
            "extra_db": 1.0,
            "fresnel_mode": "adaptive",
            "fresnel_k": 0.60,
            "hmax_m": 600.0,
            "hstep_m": 50.0,
            "xmax_km": 100.0,
        }
    },
    {
        "id": "xk_f35x_a2g_lband_baseline",
        "scenario": "a2g",
        "name_ru": "Xingkaitech XK-F35x: Земля↔БВС, L-band 1430 МГц (паспортный старт)",
        "name_en": "Xingkaitech XK-F35x: GND↔UAV, L-band 1430 MHz (passport start)",
        "product": "xk_f35x",
        "values": {
            "freq_mhz": 1430.0,
            "x_km": 80.0,
            "h_tx_m": 150.0,
            "h_rx_m": 10.0,
            "pt_dbm": 37.0,
            "gt_dbi": 2.0,
            "gr_dbi": 2.0,
            "pr_req_dbm": -103.0,
            "prreq_mode": "manual",
            "bw_mhz": 5.0,
            "fade_scenario": "15.0",
            "fade_db": 15.0,
            "kfactor": 1.333,
            "modulation": "ofdm_qpsk_1_2",
            "losses_mode": "detailed",
            "cable": "RG-213",
            "cable_len_m": 10.0,
            "conn_n": 2,
            "vswr": 1.50,
            "extra_db": 1.0,
            "fresnel_mode": "adaptive",
            "fresnel_k": 0.60,
            "hmax_m": 3000.0,
            "hstep_m": 200.0,
            "xmax_km": 200.0,
        }
    },
    {
        "id": "xk_f35x_a2a_lband_baseline",
        "scenario": "a2a",
        "name_ru": "Xingkaitech XK-F35x: БВС↔БВС, L-band 1430 МГц (паспортный старт)",
        "name_en": "Xingkaitech XK-F35x: UAV↔UAV, L-band 1430 MHz (passport start)",
        "product": "xk_f35x",
        "values": {
            "freq_mhz": 1430.0,
            "x_km": 150.0,
            "h_tx_m": 150.0,
            "h_rx_m": 150.0,
            "pt_dbm": 37.0,
            "gt_dbi": 2.0,
            "gr_dbi": 2.0,
            "pr_req_dbm": -103.0,
            "prreq_mode": "manual",
            "bw_mhz": 5.0,
            "fade_scenario": "15.0",
            "fade_db": 15.0,
            "kfactor": 1.333,
            "modulation": "ofdm_qpsk_1_2",
            "losses_mode": "detailed",
            "cable": "RG-213",
            "cable_len_m": 10.0,
            "conn_n": 2,
            "vswr": 1.50,
            "extra_db": 1.0,
            "fresnel_mode": "adaptive",
            "fresnel_k": 0.60,
            "hmax_m": 3000.0,
            "hstep_m": 200.0,
            "xmax_km": 250.0,
        }
    },

    {
        "id": "taisync_a2g_lc10w_1437_36km_m15",
        "scenario": "a2g",
        "name_ru": "TAISYNC LC10W 1437 МГц / 36 км h80↔h10 M15",
        "name_en": "TAISYNC LC10W 1437 MHz / 36 km h80↔h10 M15",
        "values": {
            "freq_mhz": 1437.0,
            "x_km": 36.0,
            "h_tx_m": 80.0,
            "h_rx_m": 10.0,
            "pt_dbm": 40.0,
            "tx_amp_db": 0.0,
            "gt_dbi": 2.5,
            "gr_dbi": 16.0,
            "pr_req_dbm": -95.0,
            "prreq_mode": "manual",
            "bw_mhz": 10.0,
            "fade_scenario": "15.0",
            "fade_db": 15.0,
            "nf_db": 3.0,
            "snrreq_db": 10.0,
            "vswr": 1.50,
            "kfactor": 1.333,
            "modulation": "ofdm_qpsk_1_2",
            "losses_mode": "detailed",
            "cable": "RG-213",
            "cable_len_m": 10.0,
            "conn_n": 4,
            "extra_db": 1.0,
            "fresnel_mode": "adaptive",
            "fresnel_k": 0.60,
            "hmax_m": 3000.0,
            "hstep_m": 200.0,
            "xmax_km": 200.0,
        },
    },
    {
        "id": "taisync_a2g_lc10w_1437_15km_m15_prreq86",
        "scenario": "a2g",
        "name_ru": "TAISYNC LC10W 1437 МГц / 15 км h80↔h10 M15 Prreq=-86",
        "name_en": "TAISYNC LC10W 1437 MHz / 15 km h80↔h10 M15 Prreq=-86",
        "values": {
            "freq_mhz": 1437.0,
            "x_km": 15.0,
            "h_tx_m": 80.0,
            "h_rx_m": 10.0,
            "pt_dbm": 40.0,
            "tx_amp_db": 0.0,
            "gt_dbi": 2.5,
            "gr_dbi": 16.0,
            "pr_req_dbm": -86.0,
            "prreq_mode": "manual",
            "bw_mhz": 10.0,
            "fade_scenario": "15.0",
            "fade_db": 15.0,
            "nf_db": 3.0,
            "snrreq_db": 10.0,
            "vswr": 1.50,
            "kfactor": 1.333,
            "modulation": "ofdm_qpsk_1_2",
            "losses_mode": "detailed",
            "cable": "RG-213",
            "cable_len_m": 10.0,
            "conn_n": 4,
            "extra_db": 1.0,
            "fresnel_mode": "adaptive",
            "fresnel_k": 0.60,
            "hmax_m": 3000.0,
            "hstep_m": 200.0,
            "xmax_km": 200.0,
        },
    },
    {
        "id": "uav_a2a_2p4_mesh",
        "scenario": "a2a",
        "name_ru": "БВС↔БВС: 2.4 ГГц, типовой",
        "name_en": "UAV↔UAV: 2.4 GHz, typical",
        "values": {
            "freq_mhz": 2400.0,
            "x_km": 50.0,
            "h_tx_m": 300.0,
            "h_rx_m": 300.0,
            "pt_dbm": 36.0,
            "gt_dbi": 2.5,
            "gr_dbi": 2.5,
            "pr_req_dbm": -95.0,
            "fade_scenario": "15.0",
            "modulation": "other",
            "losses_mode": "simple",
            "losses_total_db": 1.0,
            "nf_db": 3.0,
            "snrreq_db": 10.0,
            "kfactor": 1.0,
            "fresnel_mode": "adaptive",
            "fresnel_k": 0.60,
            "hmax_m": 1000.0,
            "hstep_m": 50.0,
            "xmax_km": 150.0,
        },
    },
    {
        "id": "g2g_433_short",
        "scenario": "g2g",
        "name_ru": "Земля↔Земля: 433 МГц, ближняя/средняя",
        "name_en": "GND↔GND: 433 MHz, short/medium",
        "values": {
            "freq_mhz": 433.0,
            "x_km": 10.0,
            "h_tx_m": 5.0,
            "h_rx_m": 5.0,
            "pt_dbm": 30.0,
            "gt_dbi": 2.0,
            "gr_dbi": 2.0,
            "pr_req_dbm": -110.0,
            "fade_scenario": "15.0",
            "modulation": "lora",
            "losses_mode": "simple",
            "losses_total_db": 2.0,
            "nf_db": 3.0,
            "snrreq_db": 10.0,
            "kfactor": 1.0,
            "fresnel_mode": "adaptive",
            "fresnel_k": 0.60,
            "hmax_m": 50.0,
            "hstep_m": 5.0,
            "xmax_km": 30.0,
        },
    },
    {
        "id": "g2g_5800_point",
        "scenario": "g2g",
        "name_ru": "Земля↔Земля: 5.8 ГГц, направленные",
        "name_en": "GND↔GND: 5.8 GHz, directional",
        "values": {
            "freq_mhz": 5800.0,
            "x_km": 15.0,
            "h_tx_m": 20.0,
            "h_rx_m": 20.0,
            "pt_dbm": 30.0,
            "gt_dbi": 18.0,
            "gr_dbi": 18.0,
            "pr_req_dbm": -90.0,
            "fade_scenario": "15.0",
            "modulation": "ofdm_qpsk_1_2",
            "losses_mode": "detailed",
            "cable": "RG-58",
            "cable_len_m": 5.0,
            "conn_n": 4,
            "vswr": 1.30,
            "extra_db": 1.0,
            "nf_db": 4.0,
            "snrreq_db": 10.0,
            "kfactor": 1.0,
            "fresnel_mode": "adaptive",
            "fresnel_k": 0.60,
            "hmax_m": 200.0,
            "hstep_m": 10.0,
            "xmax_km": 40.0,
        },
    },

    # --- Practical/QA-aligned ground↔ground presets (simple, deterministic) ---
    {
        "id": "g2g_fspl_2400_1km_test",
        "scenario": "g2g",
        "name_ru": "Земля↔Земля: 2.4 ГГц, 1 км, FSPL тест",
        "name_en": "GND↔GND: 2.4 GHz, 1 km, FSPL test",
        "values": {
            "freq_mhz": 2400.0,
            "x_km": 1.0,
            "h_tx_m": 3.0,
            "h_rx_m": 3.0,
            "pt_dbm": 20.0,
            "gt_dbi": 2.0,
            "gr_dbi": 2.0,
            "pr_req_dbm": -95.0,
            "fade_scenario": "10.0",
            "modulation": "other",
            "losses_mode": "simple",
            "losses_total_db": 1.0,
            "nf_db": 3.0,
            "snrreq_db": 10.0,
            "kfactor": 1.0,
            "fresnel_mode": "adaptive",
            "fresnel_k": 0.60,
            "hmax_m": 50.0,
            "hstep_m": 5.0,
            "xmax_km": 5.0,
        },
    },
    {
        "id": "g2g_fspl_915_5km_test",
        "scenario": "g2g",
        "name_ru": "Земля↔Земля: 915 МГц, 5 км, FSPL тест",
        "name_en": "GND↔GND: 915 MHz, 5 km, FSPL test",
        "values": {
            "freq_mhz": 915.0,
            "x_km": 5.0,
            "h_tx_m": 3.0,
            "h_rx_m": 3.0,
            "pt_dbm": 20.0,
            "gt_dbi": 2.0,
            "gr_dbi": 2.0,
            "pr_req_dbm": -105.0,
            "fade_scenario": "15.0",
            "modulation": "lora",
            "losses_mode": "simple",
            "losses_total_db": 2.0,
            "nf_db": 3.0,
            "snrreq_db": 10.0,
            "kfactor": 1.0,
            "fresnel_mode": "adaptive",
            "fresnel_k": 0.60,
            "hmax_m": 50.0,
            "hstep_m": 5.0,
            "xmax_km": 20.0,
        },
    },
    {
        "id": "g2g_fspl_1400_10km_test",
        "scenario": "g2g",
        "name_ru": "Земля↔Земля: 1.4 ГГц, 10 км, FSPL тест",
        "name_en": "GND↔GND: 1.4 GHz, 10 km, FSPL test",
        "values": {
            "freq_mhz": 1400.0,
            "x_km": 10.0,
            "h_tx_m": 10.0,
            "h_rx_m": 10.0,
            "pt_dbm": 30.0,
            "gt_dbi": 2.0,
            "gr_dbi": 2.0,
            "pr_req_dbm": -95.0,
            "fade_scenario": "15.0",
            "modulation": "other",
            "losses_mode": "simple",
            "losses_total_db": 1.0,
            "nf_db": 3.0,
            "snrreq_db": 10.0,
            "kfactor": 1.0,
            "fresnel_mode": "adaptive",
            "fresnel_k": 0.60,
            "hmax_m": 200.0,
            "hstep_m": 10.0,
            "xmax_km": 30.0,
        },
    },

    # --- More UAV↔UAV and TAISYNC mission starters ---
    {
        "id": "uav_a2a_1400_relay_80km",
        "scenario": "a2a",
        "name_ru": "БВС↔БВС: 1.4 ГГц, релейный 80 км",
        "name_en": "UAV↔UAV: 1.4 GHz, relay 80 km",
        "values": {
            "freq_mhz": 1400.0,
            "x_km": 80.0,
            "h_tx_m": 800.0,
            "h_rx_m": 800.0,
            "pt_dbm": 36.0,
            "gt_dbi": 2.5,
            "gr_dbi": 2.5,
            "pr_req_dbm": -95.0,
            "fade_scenario": "15.0",
            "modulation": "other",
            "losses_mode": "simple",
            "losses_total_db": 1.0,
            "nf_db": 3.0,
            "snrreq_db": 10.0,
            "kfactor": 1.0,
            "fresnel_mode": "adaptive",
            "fresnel_k": 0.60,
            "hmax_m": 3000.0,
            "hstep_m": 200.0,
            "xmax_km": 200.0,
        },
    },
    {
        "id": "uav_a2a_5800_fpv_15km",
        "scenario": "a2a",
        "name_ru": "БВС↔БВС: 5.8 ГГц, FPV 15 км",
        "name_en": "UAV↔UAV: 5.8 GHz, FPV 15 km",
        "values": {
            "freq_mhz": 5800.0,
            "x_km": 15.0,
            "h_tx_m": 150.0,
            "h_rx_m": 150.0,
            "pt_dbm": 30.0,
            "gt_dbi": 2.5,
            "gr_dbi": 2.5,
            "pr_req_dbm": -90.0,
            "fade_scenario": "10.0",
            "modulation": "ofdm_qpsk_1_2",
            "losses_mode": "simple",
            "losses_total_db": 1.0,
            "nf_db": 4.0,
            "snrreq_db": 10.0,
            "kfactor": 1.0,
            "fresnel_mode": "adaptive",
            "fresnel_k": 0.60,
            "hmax_m": 1000.0,
            "hstep_m": 50.0,
            "xmax_km": 60.0,
        },
    },
    {
        "id": "taisync_a2g_lc10w_1437_50km_m20",
        "scenario": "a2g",
        "name_ru": "TAISYNC LC10W 1437 МГц / 50 км h300↔h10 M20",
        "name_en": "TAISYNC LC10W 1437 MHz / 50 km h300↔h10 M20",
        "values": {
            "freq_mhz": 1437.0,
            "x_km": 50.0,
            "h_tx_m": 300.0,
            "h_rx_m": 10.0,
            "pt_dbm": 40.0,
            "tx_amp_db": 0.0,
            "gt_dbi": 2.5,
            "gr_dbi": 16.0,
            "pr_req_dbm": -95.0,
            "prreq_mode": "manual",
            "bw_mhz": 10.0,
            "fade_scenario": "20.0",
            "fade_db": 20.0,
            "nf_db": 3.0,
            "snrreq_db": 10.0,
            "vswr": 1.50,
            "kfactor": 1.333,
            "modulation": "ofdm_qpsk_1_2",
            "losses_mode": "detailed",
            "cable": "RG-213",
            "cable_len_m": 10.0,
            "conn_n": 4,
            "extra_db": 1.0,
            "fresnel_mode": "adaptive",
            "fresnel_k": 0.60,
            "hmax_m": 3000.0,
            "hstep_m": 200.0,
            "xmax_km": 200.0,
        },
    },
]


# --- MAX RANGE preset pack (deterministic, FSPL + Fresnel(>=60%) + Fade(M15)) ---
#
# Purpose:
#   - operator-ready comparative presets for "maximum practical range" runs;
#   - single source of truth for the reference matrix used in docs.
#
# Assumptions (fixed for this pack):
#   - Propagation model: FREE_SPACE (FSPL)
#   - Fade margin: 15 dB
#   - Fresnel clearance: >= 60% (k_req=0.60)
#   - Earth k-factor: 4/3 (1.333)
#   - Losses (simple): 2.0 dB
#
# Values are computed offline once (binary search by core.calc_link using margin_eff + Fresnel gate)
# and then floored to 0.1 km to avoid false "max" due to rounding.

_MAX_RANGE_MATRIX_KM = {
    "taisync": {
        "g2g": {10: 4.9},
        "a2g": {20: 9.0, 50: 18.3, 80: 25.4, 100: 29.6, 150: 38.5, 300: 58.9},
        "a2a": {20: 14.9, 50: 16.6, 80: 16.6, 100: 16.6, 150: 16.6, 300: 16.6},
    },
    "ten4_gen4": {
        "g2g": {10: 1.1},
        "a2g": {20: 2.2, 50: 5.3, 80: 8.4, 100: 10.4, 150: 15.2, 300: 28.3},
        "a2a": {20: 4.3, 50: 21.0, 80: 38.1, 100: 48.1, 150: 69.4, 300: 115.9},

    },
    "xk_f35x": {
        "g2g": {10: 4.9},
        "a2g": {20: 8.9, 50: 18.2, 80: 25.4, 100: 29.5, 150: 38.4, 300: 58.8},
        "a2a": {20: 14.8, 50: 39.3, 80: 41.9, 100: 41.9, 150: 41.9, 300: 41.9},
    },
}


def _build_max_range_presets() -> List[Preset]:
    alt_list = [20, 50, 80, 100, 150, 300]

    products = {
        "taisync": {
            "freq_mhz": 1437.0,
            "bw_mhz": 10.0,
            "pt_dbm": 40.0,
            "mcs_id": "bpsk_1_2",
            "pr_req_dbm": pr_req_dbm_est("taisync", "bpsk_1_2", fallback=-95.0),
            "name_ru": "TAISYNC LC10W",
            "name_en": "TAISYNC LC10W",
            "mod": "ofdm_bpsk_1_2",
        },
        "ten4_gen4": {
            "freq_mhz": 300.0,
            "bw_mhz": 6.0,
            "pt_dbm": 36.0,
            "pr_req_dbm": -115.0,
            "name_ru": "Тень-4.x Gen4",
            "name_en": "Ten-4.x Gen4",
            "mod": "other",
        },
        "xk_f35x": {
            "freq_mhz": 1430.0,
            "bw_mhz": 5.0,
            "pt_dbm": 37.0,
            "pr_req_dbm": -103.0,
            "name_ru": "Xingkaitech XK-F35x",
            "name_en": "Xingkaitech XK-F35x",
            "mod": "ofdm_qpsk_1_2",
        },
    }

    # Common fixed assumptions for the pack
    fade_db = 15.0
    losses_total_db = 2.0
    fresnel_k = 0.60
    earth_k = 1.333
    nf_db = 6.0
    snrreq_db = 10.0

    def _xmax(x: float) -> float:
        # plotting headroom (operator sees both PASS and FAIL regions)
        return max(10.0, min(500.0, (float(x) * 1.6) + 5.0))

    out: List[Preset] = []
    for pid, pd in products.items():
        # --- G2G ---
        x = float(_MAX_RANGE_MATRIX_KM.get(pid, {}).get("g2g", {}).get(10, 0.0))
        if x > 0.0:
            out.append({
                "id": f"{pid}_max_g2g_h10",
                "scenario": "g2g",
                "product": pid,
                "name_ru": f"MAX дальность: {pd['name_ru']} — Земля↔Земля h10↔h10, X≈{x:.1f} км",
                "name_en": f"MAX range: {pd['name_en']} — GND↔GND h10↔h10, X≈{x:.1f} km",
                "values": {
                    "freq_mhz": float(pd["freq_mhz"]),
                    "x_km": float(x),
                    "h_tx_m": 10.0,
                    "h_rx_m": 10.0,
                    "pt_dbm": float(pd["pt_dbm"]),
                    "gt_dbi": 16.0,
                    "gr_dbi": 16.0,
                    "pr_req_dbm": float(pd["pr_req_dbm"]),
                    "prreq_mode": "manual",
                    "bw_mhz": float(pd.get("bw_mhz", 0.0) or 0.0),
                    "fade_scenario": "15.0",
                    "fade_db": float(fade_db),
                    "losses_mode": "simple",
                    "losses_total_db": float(losses_total_db),
                    "nf_db": float(nf_db),
                    "snrreq_db": float(snrreq_db),
                    "kfactor": float(earth_k),
                    "modulation": str(pd["mod"]),
                    "fresnel_mode": "adaptive",
                    "fresnel_k": float(fresnel_k),
                    "hmax_m": 50.0,
                    "hstep_m": 5.0,
                    "xmax_km": float(_xmax(x)),
                },
            })

        # --- A2G + A2A ---
        for sc in ("a2g", "a2a"):
            for alt in alt_list:
                x = float(_MAX_RANGE_MATRIX_KM.get(pid, {}).get(sc, {}).get(int(alt), 0.0))
                if x <= 0.0:
                    continue

                if sc == "a2g":
                    h_tx, h_rx = float(alt), 10.0
                    gt, gr = 2.5, 16.0
                    ru_sc = f"Земля↔БВС h{alt}↔h10"
                    en_sc = f"GND↔UAV h{alt}↔h10"
                else:
                    h_tx, h_rx = float(alt), float(alt)
                    gt, gr = 2.5, 2.5
                    ru_sc = f"БВС↔БВС h{alt}↔h{alt}"
                    en_sc = f"UAV↔UAV h{alt}↔h{alt}"

                out.append({
                    "id": f"{pid}_max_{sc}_h{alt}",
                    "scenario": sc,
                    "product": pid,
                    "name_ru": f"MAX дальность: {pd['name_ru']} — {ru_sc}, X≈{x:.1f} км",
                    "name_en": f"MAX range: {pd['name_en']} — {en_sc}, X≈{x:.1f} km",
                    "values": {
                        "freq_mhz": float(pd["freq_mhz"]),
                        "x_km": float(x),
                        "h_tx_m": float(h_tx),
                        "h_rx_m": float(h_rx),
                        "pt_dbm": float(pd["pt_dbm"]),
                        "gt_dbi": float(gt),
                        "gr_dbi": float(gr),
                        "pr_req_dbm": float(pd["pr_req_dbm"]),
                    "prreq_mode": "manual",
                    "bw_mhz": float(pd.get("bw_mhz", 0.0) or 0.0),
                        "fade_scenario": "15.0",
                        "fade_db": float(fade_db),
                        "losses_mode": "simple",
                        "losses_total_db": float(losses_total_db),
                        "nf_db": float(nf_db),
                        "snrreq_db": float(snrreq_db),
                        "kfactor": float(earth_k),
                        "modulation": str(pd["mod"]),
                        "fresnel_mode": "adaptive",
                        "fresnel_k": float(fresnel_k),
                        "hmax_m": float(max(300.0, float(alt))),
                        "hstep_m": 10.0,
                        "xmax_km": float(_xmax(x)),
                    },
                })

    return out


# Append MAX RANGE pack at the end to keep legacy preset order stable.
_PRESETS.extend(_build_max_range_presets())


def list_presets(scenario: Optional[str] = None, product: Optional[str] = None) -> List[Preset]:
    """List presets.

    scenario:
      - None / "all": return all presets
      - "g2g" | "a2g" | "a2a": filter by scenario

    product:
      - None / "all": no product filter
      - "generic" | "taisync" | ...: filter by preset["product"]
    """
    _ensure_product_tags()

    out = list(_PRESETS)

    # scenario filter
    if scenario is not None:
        sc = str(scenario).strip().lower()
        if sc not in ("", "all", "__all__"):
            out = [p for p in out if str(p.get("scenario", "")).lower() == sc]

    # product filter
    if product is not None:
        pr = str(product).strip().lower()
        if pr not in ("", "all", "__all__"):
            out = [p for p in out if str(p.get("product", "generic")).lower() == pr]

    return out


def get_preset(preset_id: str) -> Optional[Preset]:
    for p in _PRESETS:
        if p.get("id") == preset_id:
            return p
    return None

# --- Product helpers (UI contract, deterministic) ---
# Default preset per product (fallback to first matching by scenario).
_DEFAULT_PRESET_BY_PRODUCT = {
    # Engineering baseline: TAISYNC LC10W A2G 36 km, M15.
    "taisync": "taisync_a2g_lc10w_1437_36km_m15",
    "ten4_gen4": "ten4_a2g_915_baseline",
    "xk_f35x": "xk_f35x_a2g_lband_baseline",
}


def get_default_preset_id(product: str, scenario: str | None = None) -> str | None:
    """Return deterministic default preset id for a given product.

    Rules:
    - If product is empty/"all"/"generic": None (no forced defaults).
    - Prefer an explicit mapping from _DEFAULT_PRESET_BY_PRODUCT if it matches filters.
    - Otherwise return the first preset after applying filters.

    This function is UI-only (operator convenience). It must NOT affect any math.
    """
    try:
        pr = str(product or "").strip().lower()
    except Exception:
        pr = ""
    if pr in ("", "all", "__all__", "generic"):
        return None

    try:
        sc = None if scenario is None else str(scenario).strip().lower()
    except Exception:
        sc = None

    # prefer explicit mapping
    preferred = _DEFAULT_PRESET_BY_PRODUCT.get(pr)
    if preferred:
        p = get_preset(preferred)
        if p is not None:
            if sc in (None, "", "all", "__all__"):
                return preferred
            if str(p.get("scenario", "")).strip().lower() == sc:
                return preferred

    # fallback: first by filters
    lst = list_presets(scenario=sc, product=pr)
    if lst:
        try:
            return str(lst[0].get("id"))
        except Exception:
            return None
    return None


def get_product_facts(product: str, scenario: str | None = None) -> dict[str, object]:
    """Return derived facts from available presets.

    Output keys are stable and language-neutral; UI may format them.
    """
    try:
        pr = str(product or "").strip().lower()
    except Exception:
        pr = ""
    if pr in ("", "all", "__all__"):
        pr = "all"

    try:
        sc = None if scenario is None else str(scenario).strip().lower()
    except Exception:
        sc = None

    presets = list_presets(scenario=sc, product=None if pr == "all" else pr)

    freqs = []
    ptxs = []
    prreqs = []
    for p in presets:
        v = dict(p.get("values") or {})
        if "freq_mhz" in v:
            try:
                freqs.append(float(v["freq_mhz"]))
            except Exception:
                pass
        if "pt_dbm" in v:
            try:
                ptxs.append(float(v["pt_dbm"]))
            except Exception:
                pass
        if "pr_req_dbm" in v:
            try:
                prreqs.append(float(v["pr_req_dbm"]))
            except Exception:
                pass

    out: dict[str, object] = {
        "product": pr,
        "scenario": sc or "all",
        "presets_n": len(presets),
        "freq_min_mhz": min(freqs) if freqs else None,
        "freq_max_mhz": max(freqs) if freqs else None,
        "ptx_min_dbm": min(ptxs) if ptxs else None,
        "ptx_max_dbm": max(ptxs) if ptxs else None,
        "prreq_min_dbm": min(prreqs) if prreqs else None,
        "prreq_max_dbm": max(prreqs) if prreqs else None,
    }

    default_id = get_default_preset_id(pr, sc)
    out["default_preset_id"] = default_id
    if default_id:
        dp = get_preset(default_id)
        if dp:
            out["default_preset_name_ru"] = dp.get("name_ru")
            out["default_preset_name_en"] = dp.get("name_en")
            out["default_preset_scenario"] = dp.get("scenario")

    return out


# --- Sprint_52 patch: PRIZMA 1.G1 preset (auto-added) ---
try:
    MISSION_PRESETS
except NameError:
    MISSION_PRESETS = {}
if "PRIZMA_1G1_default_433_GFSK" not in MISSION_PRESETS:
    MISSION_PRESETS["PRIZMA_1G1_default_433_GFSK"] = {
        "product": "GSH PRIZMA 1.G1",
        "freq_mhz": 433,
        "modulation": "GFSK (PRIZMA)",
        "channels_n": 1
    }


# FIXPACK Sprint2.20.49_fix1 PRIZMA_PRESETS
def _fixpack_inject_prizma_presets():
    """Best-effort: merge PRIZMA presets into whatever preset registry this module uses."""
    try:
        g = globals()
        target = None
        for k, v in g.items():
            if isinstance(v, list) and v and isinstance(v[0], dict):
                keys = set(v[0].keys())
                if ("name" in keys) or ("preset" in keys) or ("title" in keys):
                    target = v
                    break
        if target is None:
            target = g.setdefault("MISSION_PRESETS", [])
        tpl = target[0].copy() if target and isinstance(target[0], dict) else {}

        def mk(name, n_channels=None):
            d = tpl.copy()
            # name/id
            for key in ("name","preset","title","id","key"):
                if key in d:
                    d[key] = name
            if not any(k in d for k in ("name","preset","title","id","key")):
                d["name"] = name
            # product
            for key in ("product","product_name","device","equipment","radio"):
                if key in d:
                    d[key] = "GSH PRIZMA 1.G1"
            if not any(k in d for k in ("product","product_name","device","equipment","radio")):
                d["product"] = "GSH PRIZMA 1.G1"
            for key in ("product_id","productId","device_id","equipment_id","radio_id"):
                if key in d:
                    d[key] = "gsh_prizma_1_g1"
            # freq
            for key in ("freq_mhz","mhz","freq","frequency_mhz","center_mhz"):
                if key in d:
                    d[key] = 300
            if not any(k in d for k in ("freq_mhz","mhz","freq","frequency_mhz","center_mhz")):
                d["freq_mhz"] = 300
            # modulation
            for key in ("modulation","mcs","waveform","mode"):
                if key in d:
                    d[key] = "GFSK (PRIZMA)"
            if not any(k in d for k in ("modulation","mcs","waveform","mode")):
                d["modulation"] = "GFSK (PRIZMA)"
            # channels
            if n_channels is not None:
                for key in ("n_channels","channels","N","nCh"):
                    if key in d:
                        d[key] = int(n_channels)
                if not any(k in d for k in ("n_channels","channels","N","nCh")):
                    d["n_channels"] = int(n_channels)
            return d

        wanted = [
            ("PRIZMA_1G1_default_300_GFSK", 1),
            ("PRIZMA_1G1_10ch_300_GFSK", 10),
        ]
        blob = json.dumps(target, ensure_ascii=False)
        for nm, nch in wanted:
            if nm not in blob:
                target.append(mk(nm, nch))
        return True
    except Exception:
        return False

_fixpack_inject_prizma_presets()


# FIXPACK Sprint2.20.49_fix3 PRIZMA_PRESETS_DATA
def _fixpack_inject_prizma_presets_data():
    try:
        g=globals()
        target=None
        for k,v in g.items():
            if isinstance(v,list) and v and isinstance(v[0],dict):
                if ("name" in v[0]) or ("preset" in v[0]) or ("title" in v[0]):
                    target=v; break
        if target is None:
            target=g.setdefault("MISSION_PRESETS", [])
        tpl = target[0].copy() if target and isinstance(target[0],dict) else {}
        def mk(name, nch=None):
            d=tpl.copy()
            d["name"]=name
            d.setdefault("product","GSH PRIZMA 1.G1")
            d.setdefault("product_id","gsh_prizma_1_g1")
            d.setdefault("freq_mhz",300)
            d.setdefault("modulation","GFSK (PRIZMA)")
            if nch is not None:
                d.setdefault("n_channels", int(nch))
            return d
        blob=str(target)
        if "PRIZMA_1G1_default_300_GFSK" not in blob:
            target.append(mk("PRIZMA_1G1_default_300_GFSK", 1))
        if "PRIZMA_1G1_10ch_300_GFSK" not in blob:
            target.append(mk("PRIZMA_1G1_10ch_300_GFSK", 10))
    except Exception:
        pass
_fixpack_inject_prizma_presets_data()


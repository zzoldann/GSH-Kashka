# -*- coding: utf-8 -*-
"""kashka.core.calc_link

Единое место для расчётов линк-бюджета.

Цель:
- убрать формулы из UI (main_window/graph), чтобы правки были локальными;
- иметь детерминированный и тестируемый API.

Контракт:
- никаких зависимостей от Qt/GUI;
- никаких побочных эффектов.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import math

from .rf import fresnel_r1_mid_m, lambda_m, slant_km_from_xy
from .propagation_models import PropagationModel, compute_path_loss, knife_edge_loss_db


@dataclass(frozen=True)
class LinkInputs:
    freq_mhz: float
    x_km: float
    h_tx_m: float
    h_rx_m: float
    pt_dbm: float
    # Tx chain gain/attenuation (dB). Keyword-only to keep positional API stable.
    tx_amp_db: float = field(default=0.0, kw_only=True)
    rx_lna_db: float = field(default=0.0, kw_only=True)
    gt_dbi: float
    gr_dbi: float
    losses_db: float
    pr_req_dbm: float
    fade_db: float

    # Optional metadata (used for export/traceability; does not affect calc_link)
    losses_mode: str = "simple"  # simple/detailed
    losses_total_db: float = 0.0
    losses_cable_key: str = "RG-213"
    losses_cable_len_m: float = 0.0
    losses_conn_n: int = 0
    losses_conn_loss_db_each: float = 0.1
    losses_vswr: float = 1.0
    losses_extra_db: float = 0.0
    fresnel_mode: str = "adaptive"
    fresnel_k: float = 0.6
    earth_k_factor: float = field(default=1.0, kw_only=True)

    # Propagation model (Core contract). Kept kw-only to preserve positional API.
    propagation_model: PropagationModel = field(default=PropagationModel.FREE_SPACE, kw_only=True)

    # Okumura–Hata optional parameterization (kept out of UI for now).
    # Allowed values: SMALL_MEDIUM (default), LARGE.
    hata_city: str = field(default="SMALL_MEDIUM", kw_only=True)

    # COST-231 Hata optional parameterization.
    # C_m is 3 dB for metropolitan areas, 0 dB otherwise.
    cost231_cm_db: float = field(default=0.0, kw_only=True)

    # ITU-R P.1812 minimal integration (profile-driven synthetic obstacles)
    p1812_obstacles: list = field(default_factory=list, kw_only=True)
    itm_excess_loss_db: float = field(default=0.0, kw_only=True)

    # Product/mission metadata (does not affect calc_link; used by passports/exports)
    scenario: str = field(default="all", kw_only=True)
    product_id: str = field(default="all", kw_only=True)


@dataclass(frozen=True)
class LinkResult:
    slant_km: float
    fspl_db: float
    pr_dbm: float
    fspl_max_db: float
    margin_db: float
    margin_eff_db: float
    fresnel_penalty_db: float
    r1_mid_m: float
    clear_need_m: float
    clear_line_m: float
    bulge_mid_m: float
    clear_avail_m: float
    clear_margin_m: float

    # D-блок (Френель): инженерный контроль очистки 1-й зоны Френеля
    clear_ratio_min: float
    clear_ratio_req: float
    clear_status: str
    clear_worst_x_km: float
    clear_worst_r1_m: float
    clear_worst_need_m: float
    clear_worst_avail_m: float
    clear_worst_margin_m: float

    # Per-k traceability
    earth_k_factor: float

    # Heuristic operator metric: deficit vs required clearance (0..100%)
    clear_overlap_pct: float

    # Traceability (does not affect legacy exports): which propagation model was used.
    propagation_model: str = ""


def _fresnel_clearance_min(
    *,
    freq_mhz: float,
    x_km: float,
    h_tx_m: float,
    h_rx_m: float,
    k_req: float,
    earth_k_factor: float = 1.0,
    samples: int = 101,
) -> tuple[float, float, float, float, float, float]:
    """Return worst-case Fresnel clearance along the path.

    Geometry assumptions:
      - Flat ground (no terrain); only Earth bulge with configurable k-factor (default 1.0).
      - Line-of-sight is a straight line between Tx/Rx heights.

    Returns:
      (ratio_min, worst_x_km, r1_worst_m, need_worst_m, avail_worst_m, margin_worst_m)

    ratio = avail / r1, where r1 is the 1st Fresnel radius at the point.
    """
    f = float(freq_mhz)
    d_h_m = max(0.0, float(x_km)) * 1000.0
    if d_h_m <= 0.0 or f <= 0.0:
        return (float('nan'), float('nan'), float('nan'), float('nan'), float('nan'), float('nan'))

    lam = lambda_m(f)
    if not math.isfinite(lam) or lam <= 0:
        return (float('nan'), float('nan'), float('nan'), float('nan'), float('nan'), float('nan'))

    # Effective Earth radius factor (k-factor), default 1.0.
    R_earth_m = 6371000.0
    k_factor = float(earth_k_factor) if earth_k_factor else 1.0
    if not math.isfinite(k_factor) or k_factor <= 0.0:
        k_factor = 1.0
    R_eff_m = k_factor * R_earth_m

    # Slant distance along the LOS line.
    dv_m = abs(float(h_rx_m) - float(h_tx_m))
    d_slant_m = math.hypot(d_h_m, dv_m)
    if d_slant_m <= 0:
        return (float('nan'), float('nan'), float('nan'), float('nan'), float('nan'), float('nan'))

    n = int(samples)
    if n < 11:
        n = 11

    ratio_min = float('inf')
    worst_x_m = d_h_m * 0.5
    worst_r1 = float('nan')
    worst_need = float('nan')
    worst_avail = float('nan')
    worst_margin = float('nan')

    # Skip endpoints because r1 -> 0.
    for i in range(1, n - 1):
        frac = i / float(n - 1)
        x_m = frac * d_h_m

        # Earth bulge at x.
        bulge = (x_m * (d_h_m - x_m)) / (2.0 * R_eff_m) if R_eff_m > 0 else float('nan')

        # Height of LOS line at x.
        h_line = float(h_tx_m) + frac * (float(h_rx_m) - float(h_tx_m))
        avail = h_line - bulge

        # Fresnel radius at x (use slant distances along LOS).
        d1 = frac * d_slant_m
        d2 = (1.0 - frac) * d_slant_m
        denom = d1 + d2
        if denom <= 0.0:
            continue
        r1 = math.sqrt(max(0.0, lam * d1 * d2 / denom))
        if not math.isfinite(r1) or r1 <= 1e-12:
            continue

        ratio = avail / r1
        if ratio < ratio_min:
            ratio_min = ratio
            worst_x_m = x_m
            worst_r1 = r1
            worst_need = float(k_req) * r1
            worst_avail = avail
            worst_margin = avail - worst_need

    return (
        float(ratio_min),
        float(worst_x_m / 1000.0),
        float(worst_r1),
        float(worst_need),
        float(worst_avail),
        float(worst_margin),
    )


def fspl_max_db(
    pt_dbm: float,
    gt_dbi: float,
    gr_dbi: float,
    losses_db: float,
    fade_db: float,
    pr_req_dbm: float,
) -> float:
    """Максимально допустимые потери в канале (FSPL max) для заданного сценария."""
    return (pt_dbm + gt_dbi + gr_dbi) - losses_db - fade_db - pr_req_dbm


def calc_link(inp: LinkInputs) -> LinkResult:
    """Рассчитать ключевые метрики линк-бюджета.

    Формулы:
    - slant = hypot(x, |h_rx-h_tx|)
    - FSPL (dB) = 32.44 + 20log10(f_MHz) + 20log10(d_km)
    - Pr = Pt + Gt + Gr - Losses - FSPL
    - FSPLmax = Pt + Gt + Gr - Losses - Fade - Pr_req
    - Margin = FSPLmax - FSPL
    """
    slant_km = slant_km_from_xy(float(inp.x_km), float(inp.h_tx_m), float(inp.h_rx_m))

    # Core: path loss is selected by the propagation model.
    # 2.13.05 baseline: FREE_SPACE (FSPL).
    env = {
        "x_km": float(inp.x_km),
        "slant_km": float(slant_km),
        "h_tx_m": float(inp.h_tx_m),
        "h_rx_m": float(inp.h_rx_m),
        "hata_city": str(getattr(inp, "hata_city", "SMALL_MEDIUM")),
        "cost231_cm_db": float(getattr(inp, "cost231_cm_db", 0.0)),
        "p1812_obstacles": list(getattr(inp, "p1812_obstacles", []) or []),
        "itm_excess_loss_db": float(getattr(inp, "itm_excess_loss_db", 0.0) or 0.0),
    }
    path_loss_db = compute_path_loss(
        getattr(inp, "propagation_model", PropagationModel.FREE_SPACE),
        float(inp.freq_mhz),
        float(slant_km),
        env=env,
    )

    pt_eff = float(inp.pt_dbm) + float(getattr(inp, 'tx_amp_db', 0.0) or 0.0)

    # Rx LNA: does NOT increase power at the antenna; it improves effective required power (sensitivity).
    rx_lna_db = float(getattr(inp, 'rx_lna_db', 0.0) or 0.0)
    pr_req_eff = float(inp.pr_req_dbm) - float(rx_lna_db)

    pr = (pt_eff + float(inp.gt_dbi) + float(inp.gr_dbi)) - float(inp.losses_db) - float(path_loss_db)

    fspl_max = fspl_max_db(
        float(pt_eff), float(inp.gt_dbi), float(inp.gr_dbi), float(inp.losses_db), float(inp.fade_db), float(pr_req_eff)
    )
    # Margin is computed against effective required power (Pr_req_eff), then Fresnel penalty applied below.
    margin = float(pr) - float(pr_req_eff) - float(inp.fade_db)

    r1 = fresnel_r1_mid_m(float(inp.freq_mhz), float(slant_km))
    k_ui = float(inp.fresnel_k) if math.isfinite(float(inp.fresnel_k)) else 0.6
    # Contract: engineer check is never below 60% clearance.
    k_req = max(0.60, float(k_ui))
    clear_need = k_req * float(r1) if math.isfinite(float(r1)) else float("nan")
    clear_line = (float(inp.h_tx_m) + float(inp.h_rx_m)) / 2.0

    # Earth bulge at mid-path ("выпуклость Земли") with configurable k-factor (default 1.0).
    # Use horizontal distance (x_km) for clearance geometry.
    R_earth_m = 6371000.0
    k_earth = float(getattr(inp, "earth_k_factor", 1.0) or (1.0))
    if not math.isfinite(k_earth) or k_earth <= 0.0:
        k_earth = 1.0
    R_eff_m = k_earth * R_earth_m
    d_m = max(0.0, float(inp.x_km)) * 1000.0
    bulge_mid = (d_m * d_m) / (8.0 * R_eff_m) if R_eff_m > 0 else float('nan')
    clear_avail = float(clear_line) - float(bulge_mid)
    clear_margin = float(clear_avail) - float(clear_need)

    # Worst-case Fresnel clearance along path (ratio & status).
    ratio_min, worst_x_km, r1_w, need_w, avail_w, margin_w = _fresnel_clearance_min(
        freq_mhz=float(inp.freq_mhz),
        x_km=float(inp.x_km),
        h_tx_m=float(inp.h_tx_m),
        h_rx_m=float(inp.h_rx_m),
        k_req=float(k_req),

        earth_k_factor=float(k_earth),
        samples=101,
    )

    # Fresnel engineering: estimate overlap % and equivalent penalty to Margin (heuristic).
    #
    # Policy: deterministic and monotonic (more obstruction -> bigger penalty).
    # This is NOT a full diffraction model; it is a pragmatic operator metric.
    overlap_pct = 0.0
    penalty_db = 0.0
    try:
        need = float(need_w)
        avail = float(avail_w)
        if need > 1e-9 and avail < need:
            overlap_pct = max(0.0, min(100.0, 100.0 * (need - avail) / need))
        # Use clearance deficit (need-avail) to build a knife-edge v parameter.
        deficit = max(0.0, float(need_w) - float(avail_w))
        if deficit > 1e-9:
            d_total_m = max(0.0, float(inp.x_km)) * 1000.0
            d1 = max(0.0, float(worst_x_km)) * 1000.0
            d2 = max(0.0, d_total_m - d1)
            lam = 300.0 / max(float(inp.freq_mhz), 0.001)
            if d1 > 0.0 and d2 > 0.0 and lam > 0.0:
                v = deficit * math.sqrt(2.0 * (d1 + d2) / (lam * d1 * d2))
                penalty_db = float(knife_edge_loss_db(v))
    except Exception:
        overlap_pct = 0.0
        penalty_db = 0.0

    margin_eff = float(margin) - float(penalty_db)

    # Operator status:
    #   OK   : ratio >= k_req
    #   WARN : ratio >= 0.60 but < k_req
    #   FAIL : ratio < 0.60
    if math.isfinite(ratio_min):
        if ratio_min >= float(k_req) - 1e-9:
            status = "OK"
        elif ratio_min >= 0.60 - 1e-9:
            status = "WARN"
        else:
            status = "FAIL"
    else:
        status = "FAIL"

    # Keep legacy field name fspl_db for now (historically it was FSPL).
    # When non-FSPL models land, report_rows/export will become model-aware.
    return LinkResult(
        slant_km=float(slant_km),
        fspl_db=float(path_loss_db),
        pr_dbm=float(pr),
        fspl_max_db=float(fspl_max),
        margin_db=float(margin),
        margin_eff_db=float(margin_eff),
        fresnel_penalty_db=float(penalty_db),
        r1_mid_m=float(r1),
        clear_need_m=float(clear_need),
        clear_line_m=float(clear_line),
        bulge_mid_m=float(bulge_mid),
        clear_avail_m=float(clear_avail),
        clear_margin_m=float(clear_margin),

        clear_ratio_min=float(ratio_min),
        clear_ratio_req=float(k_req),
        clear_status=str(status),
        clear_worst_x_km=float(worst_x_km),
        clear_worst_r1_m=float(r1_w),
        clear_worst_need_m=float(need_w),
        clear_worst_avail_m=float(avail_w),
        clear_worst_margin_m=float(margin_w),

        clear_overlap_pct=float(overlap_pct),

        earth_k_factor=float(k_earth),
        propagation_model=str(getattr(inp, "propagation_model", PropagationModel.FREE_SPACE).value
                              if isinstance(getattr(inp, "propagation_model", None), PropagationModel)
                              else str(getattr(inp, "propagation_model", ""))),
    )


# Backward compatibility (older modules may import LinkOutputs).
LinkOutputs = LinkResult

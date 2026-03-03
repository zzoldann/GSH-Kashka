# -*- coding: utf-8 -*-
"""kashka.core.propagation_models

Слой 1 (Core): модели потерь распространения.

Policy (2.13):
- чистый Python (без Qt);
- единый интерфейс compute_path_loss() для всех моделей;
- в 2.13.05 фиксируем PropagationModel enum и эталон Free-space (FSPL).

Примечание по совместимости:
- допускаем вход и enum, и строка ("FSPL", "FREE_SPACE").
"""

from __future__ import annotations

from enum import Enum
from math import log10, sqrt
from typing import Any, Dict


class PropagationModel(str, Enum):
    """Сменяемые модели потерь распространения (Core контракт)."""

    FREE_SPACE = "FREE_SPACE"  # alias: FSPL
    FSPL = "FSPL"
    LOG_DISTANCE = "LOG_DISTANCE"  # simplified log-distance (n, d0)
    TWO_RAY = "TWO_RAY"  # two-ray ground reflection (piecewise vs crossover)
    EGLI = "EGLI"
    HATA_URBAN = "HATA_URBAN"
    HATA_SUBURBAN = "HATA_SUBURBAN"
    HATA_RURAL = "HATA_RURAL"
    COST231_URBAN = "COST231_URBAN"
    P1812_MIN = "P1812_MIN"  # minimal ITU-R P.1812 integration (simplified diffraction)
    ITM_MIN = "ITM_MIN"  # Longley-Rice / ITM (architectural stub)


def _as_model(x: Any) -> PropagationModel:
    if isinstance(x, PropagationModel):
        return x
    s = str(x or "").strip().upper()
    if s in ("FSPL", "FREE_SPACE"):
        # Canon: FREE_SPACE
        return PropagationModel.FREE_SPACE
    if s in ("LOG_DISTANCE", "LOG-DISTANCE", "LOGDIST", "LOGDISTANCE"):
        return PropagationModel.LOG_DISTANCE
    if s in ("TWO_RAY", "TWO-RAY", "2RAY", "TWO_RAY_GROUND", "TWO_RAY_GROUND_REFLECTION"):
        return PropagationModel.TWO_RAY
    if s in ("EGLI",):
        return PropagationModel.EGLI
    if s in ("HATA", "HATA_URBAN", "OKUMURA_HATA", "OKUMURA_HATA_URBAN"):
        return PropagationModel.HATA_URBAN
    if s in ("HATA_SUBURBAN", "OKUMURA_HATA_SUBURBAN"):
        return PropagationModel.HATA_SUBURBAN
    if s in ("HATA_RURAL", "OKUMURA_HATA_RURAL", "HATA_OPEN", "OPEN_AREA", "RURAL"):
        return PropagationModel.HATA_RURAL
    if s in ("COST231", "COST-231", "COST231_URBAN", "COST231_HATA_URBAN"):
        return PropagationModel.COST231_URBAN
    if s in ("P1812", "ITU_P1812", "ITU-R P.1812", "P1812_MIN", "P_1812_MIN"):
        return PropagationModel.P1812_MIN

    if s in ("ITM", "ITM_MIN", "LONGLEY_RICE", "LONGLEY-RICE", "LR", "IRREGULAR_TERRAIN"):
        return PropagationModel.ITM_MIN
    # Future-proof: fall back to FREE_SPACE (stable baseline)
    return PropagationModel.FREE_SPACE


def fspl_db(f_mhz: float, d_km: float) -> float:
    """Free-space path loss (FSPL), dB.

    FSPL = 32.44 + 20 log10(f_MHz) + 20 log10(d_km)
    """
    if d_km <= 0.0 or f_mhz <= 0.0:
        return 0.0
    return 32.44 + 20.0 * log10(float(f_mhz)) + 20.0 * log10(float(d_km))


def log_distance_db(
    f_mhz: float,
    d_km: float,
    *,
    n: float = 3.0,
    d0_km: float = 1.0,
) -> float:
    """Simplified log-distance path loss model, dB.

    Baseline at d0 is FSPL(d0), then:
        L(d) = L(d0) + 10*n*log10(d/d0)

    Notes:
    - This is deliberately minimal and deterministic (Sprint2.13.26).
    - For d < d0, we fall back to FSPL(d) (keeps the near-field baseline sane).
    """
    if d_km <= 0.0 or f_mhz <= 0.0:
        return 0.0
    dd0 = max(float(d0_km), 0.001)
    d = float(d_km)
    if d <= dd0:
        return fspl_db(float(f_mhz), float(d))
    n_eff = float(n) if (n == n and n > 0.1) else 3.0
    return fspl_db(float(f_mhz), float(dd0)) + 10.0 * n_eff * log10(d / dd0)


def two_ray_db(f_mhz: float, d_km: float, h_tx_m: float, h_rx_m: float) -> float:
    """Two-ray ground reflection model (piecewise), dB.

    Implementation:
    - Compute crossover distance d_c = 4*pi*h_t*h_r / lambda.
    - If d <= d_c: use FSPL over horizontal distance.
    - Else: far-field two-ray loss: 40*log10(d) - 20*log10(h_t) - 20*log10(h_r)

    Units:
    - d in meters, h in meters, lambda in meters.
    """
    if d_km <= 0.0 or f_mhz <= 0.0:
        return 0.0
    d_m = float(d_km) * 1000.0
    ht = max(float(h_tx_m), 0.01)
    hr = max(float(h_rx_m), 0.01)
    lam = 300.0 / max(float(f_mhz), 0.001)
    # crossover distance
    dc = 4.0 * 3.141592653589793 * ht * hr / max(lam, 1e-6)
    if d_m <= dc:
        return fspl_db(float(f_mhz), float(d_km))
    return 40.0 * log10(max(d_m, 0.1)) - 20.0 * log10(ht) - 20.0 * log10(hr)


def _knife_edge_loss_db(v: float) -> float:
    """Single knife-edge diffraction loss (ITU-R P.526 approximation), dB.

    v is the Fresnel-Kirchhoff diffraction parameter.
    For v <= -0.7, loss is ~0 dB (clear LOS).
    """
    try:
        vv = float(v)
    except Exception:
        return 0.0
    if not (vv == vv):  # NaN
        return 0.0
    if vv <= -0.7:
        return 0.0
    # Standard approximation used in many engineering references.
    return 6.9 + 20.0 * log10(sqrt((vv - 0.1) * (vv - 0.1) + 1.0) + vv - 0.1)


def knife_edge_loss_db(v: float) -> float:
    """Public wrapper for single knife-edge diffraction loss, dB.

    Used outside this module (e.g., Fresnel engineering heuristics) without importing
    a private underscore function.
    """
    return _knife_edge_loss_db(v)


def p1812_min_db(f_mhz: float, d_km: float, env: Dict[str, Any]) -> float:
    """Minimal ITU-R P.1812 integration for 2.13.13, dB.

    IMPORTANT (честно):
    - Это НЕ полный расчёт P.1812.
    - Цель спринта: интеграция в архитектуру + детерминированный результат для regression.
    - Реализовано: FSPL (по slant) + опциональные потери дифракции как "single knife-edge"
      по синтетическим препятствиям из профиля.

    env keys (optional):
      - slant_km: float
      - x_km: float (горизонтальная дальность)
      - p1812_obstacles: list[{"x_km": float, "h_m": float}] где h_m — высота препятствия над линией визирования (м).
    """
    e = env if isinstance(env, dict) else {}
    slant_km = float(e.get("slant_km", d_km))
    base = fspl_db(float(f_mhz), float(slant_km))

    # No obstacles -> LOS-like baseline.
    obs = e.get("p1812_obstacles", [])
    if not isinstance(obs, list) or len(obs) == 0:
        return float(base)

    x_km = float(e.get("x_km", slant_km))
    d_total_m = max(0.0, float(x_km)) * 1000.0
    if d_total_m <= 0.0 or float(f_mhz) <= 0.0:
        return float(base)

    # Wavelength in meters (c ~ 3e8 m/s; f_MHz -> Hz).
    lam = 300.0 / float(f_mhz)
    if lam <= 0.0:
        return float(base)

    worst_ld = 0.0
    for it in obs:
        if not isinstance(it, dict):
            continue
        try:
            x_m = float(it.get("x_km", 0.0)) * 1000.0
            h_m = float(it.get("h_m", 0.0))
        except Exception:
            continue
        if x_m <= 0.0 or x_m >= d_total_m:
            continue
        d1 = x_m
        d2 = d_total_m - x_m
        if d1 <= 0.0 or d2 <= 0.0:
            continue

        # v parameter for knife-edge diffraction (P.526 style).
        v = h_m * sqrt(2.0 * (d1 + d2) / (lam * d1 * d2))
        ld = _knife_edge_loss_db(v)
        if ld > worst_ld:
            worst_ld = ld

    return float(base + worst_ld)



def itm_min_db(f_mhz: float, d_km: float, env: dict | None = None) -> float:
    """Longley-Rice / ITM (minimal stub) path loss.

    Sprint2.13.14 focus: architectural integration only.

    - Full ITM (terrain/climate/variability) is NOT implemented here.
    - Interface is fixed so a real ITM engine can be plugged later without touching UI/exports.

    Current deterministic behavior:
    - baseline: FSPL over slant distance
    - optional extra loss: `itm_excess_loss_db` from env (>=0)

    This keeps regression explicit and prevents silent drift.
    """
    env = env or {}
    slant_km = float(env.get("slant_km", d_km))
    base = fspl_db(float(f_mhz), float(slant_km))
    try:
        ex = float(env.get("itm_excess_loss_db", 0.0) or 0.0)
    except Exception:
        ex = 0.0
    if ex < 0.0:
        ex = 0.0
    return base + ex


def compute_path_loss(model: Any, f_mhz: float, d_km: float, env: Any = None) -> float:
    """Вернуть потери распространения (dB) для выбранной модели.

    В 2.13.05 реализовано:
    - FREE_SPACE / FSPL (эталон).

    env зарезервирован под модели, которым нужны доп. параметры (например высоты антенн).
    """
    m = _as_model(model)
    if m in (PropagationModel.FREE_SPACE, PropagationModel.FSPL):
        return fspl_db(float(f_mhz), float(d_km))

    if m == PropagationModel.LOG_DISTANCE:
        e: Dict[str, Any] = env if isinstance(env, dict) else {}
        x_km = float(e.get("x_km", d_km))
        n = float(e.get("log_distance_n", 3.0))
        d0_km = float(e.get("log_distance_d0_km", 1.0))
        return log_distance_db(float(f_mhz), float(x_km), n=n, d0_km=d0_km)

    if m == PropagationModel.TWO_RAY:
        e: Dict[str, Any] = env if isinstance(env, dict) else {}
        x_km = float(e.get("x_km", d_km))
        h_tx_m = float(e.get("h_tx_m", 1.0))
        h_rx_m = float(e.get("h_rx_m", 1.0))
        return two_ray_db(float(f_mhz), float(x_km), h_tx_m, h_rx_m)

    if m == PropagationModel.EGLI:
        e: Dict[str, Any] = env if isinstance(env, dict) else {}
        # Policy: use horizontal distance if provided; otherwise fall back to d_km.
        x_km = float(e.get("x_km", d_km))
        h_tx_m = float(e.get("h_tx_m", 1.0))
        h_rx_m = float(e.get("h_rx_m", 1.0))
        return egli_db(float(f_mhz), x_km, h_tx_m, h_rx_m)

    if m in (PropagationModel.HATA_URBAN, PropagationModel.HATA_SUBURBAN, PropagationModel.HATA_RURAL):
        e: Dict[str, Any] = env if isinstance(env, dict) else {}
        x_km = float(e.get("x_km", d_km))
        h_bs_m = float(e.get("h_tx_m", 30.0))
        h_ms_m = float(e.get("h_rx_m", 1.5))
        city = str(e.get("hata_city", "SMALL_MEDIUM")).strip().upper() or "SMALL_MEDIUM"
        l_urban = hata_urban_db(float(f_mhz), x_km, h_bs_m, h_ms_m, city=city)
        if m == PropagationModel.HATA_SUBURBAN:
            return hata_suburban_db(float(f_mhz), x_km, h_bs_m, h_ms_m, city=city, l_urban_db=l_urban)
        if m == PropagationModel.HATA_RURAL:
            return hata_rural_db(float(f_mhz), x_km, h_bs_m, h_ms_m, city=city, l_urban_db=l_urban)
        return l_urban

    if m == PropagationModel.COST231_URBAN:
        e: Dict[str, Any] = env if isinstance(env, dict) else {}
        # COST-231 uses horizontal distance and Hata-like heights.
        x_km = float(e.get("x_km", d_km))
        h_bs_m = float(e.get("h_tx_m", 30.0))
        h_ms_m = float(e.get("h_rx_m", 1.5))
        city = str(e.get("hata_city", "SMALL_MEDIUM")).strip().upper() or "SMALL_MEDIUM"
        cm_db = float(e.get("cost231_cm_db", 0.0))
        return cost231_urban_db(float(f_mhz), x_km, h_bs_m, h_ms_m, city=city, cm_db=cm_db)

    if m == PropagationModel.P1812_MIN:
        e: Dict[str, Any] = env if isinstance(env, dict) else {}
        # Minimal P.1812 integration (2.13.13):
        # - baseline FSPL over slant distance
        # - optional single-knife-edge diffraction losses from synthetic obstacles (profile-driven)
        return p1812_min_db(float(f_mhz), float(d_km), e)



    if m == PropagationModel.ITM_MIN:
        e: Dict[str, Any] = env if isinstance(env, dict) else {}
        # Minimal stub: FSPL over slant + optional env[itm_excess_loss_db].
        return itm_min_db(float(f_mhz), float(d_km), e)
    return fspl_db(float(f_mhz), float(d_km))


def egli_db(f_mhz: float, d_km: float, h_tx_m: float, h_rx_m: float) -> float:
    """Egli model (упрощённо), dB.

    Метрика (согласована с классическим видом 117 + 40log(d_miles) + 20log(f_MHz) - 20log(h_ft) - 20log(h_ft)
    после пересчёта единиц).

    L[dB] = 87.96 + 40·log10(d_km) + 20·log10(f_MHz) − 20·log10(h_tx_m · h_rx_m)

    Валидация:
    - d_km > 0
    - f_mhz > 0
    - h_tx_m, h_rx_m > 0
    """

    if d_km <= 0.0 or f_mhz <= 0.0:
        return 0.0
    ht = max(float(h_tx_m), 0.01)
    hr = max(float(h_rx_m), 0.01)
    f = max(float(f_mhz), 0.001)
    d = float(d_km)
    return 87.96 + 40.0 * log10(d) + 20.0 * log10(f) - 20.0 * log10(ht * hr)


def _hata_a_hm_db(f_mhz: float, h_ms_m: float, *, city: str = "SMALL_MEDIUM") -> float:
    """Hata correction factor a(hm), dB.

    city:
      - SMALL_MEDIUM (default)
      - LARGE
    """
    f = max(float(f_mhz), 0.001)
    hm = max(float(h_ms_m), 0.01)
    c = (city or "SMALL_MEDIUM").strip().upper()
    if c == "LARGE":
        # Classic two-branch formula for large cities.
        if f <= 300.0:
            return 8.29 * (log10(1.54 * hm) ** 2) - 1.1
        return 3.2 * (log10(11.75 * hm) ** 2) - 4.97

    # Small/medium cities (canonical default).
    return (1.1 * log10(f) - 0.7) * hm - (1.56 * log10(f) - 0.8)


def hata_urban_db(f_mhz: float, d_km: float, h_bs_m: float, h_ms_m: float, *, city: str = "SMALL_MEDIUM") -> float:
    """Okumura–Hata model (urban), dB.

    L_urban = 69.55 + 26.16 log10(f_MHz) - 13.82 log10(h_bs)
              - a(h_ms) + (44.9 - 6.55 log10(h_bs)) log10(d_km)

    Validity (classical): f=150–1500 MHz, d=1–20 km, h_bs=30–200 m, h_ms=1–10 m.
    We keep it numerically stable outside the range (clamp to >0) but do not "promise" accuracy.
    """
    if d_km <= 0.0 or f_mhz <= 0.0:
        return 0.0

    f = max(float(f_mhz), 0.001)
    d = max(float(d_km), 1e-6)
    hb = max(float(h_bs_m), 0.01)
    hm = max(float(h_ms_m), 0.01)
    a_hm = _hata_a_hm_db(f, hm, city=city)
    return 69.55 + 26.16 * log10(f) - 13.82 * log10(hb) - a_hm + (44.9 - 6.55 * log10(hb)) * log10(d)


def hata_suburban_db(
    f_mhz: float,
    d_km: float,
    h_bs_m: float,
    h_ms_m: float,
    *,
    city: str = "SMALL_MEDIUM",
    l_urban_db: float | None = None,
) -> float:
    """Okumura–Hata model (suburban), dB.

    L_suburban = L_urban - 2 (log10(f/28))^2 - 5.4
    """
    f = max(float(f_mhz), 0.001)
    l_u = float(l_urban_db) if l_urban_db is not None else hata_urban_db(f, d_km, h_bs_m, h_ms_m, city=city)
    return l_u - 2.0 * (log10(f / 28.0) ** 2) - 5.4


def hata_rural_db(
    f_mhz: float,
    d_km: float,
    h_bs_m: float,
    h_ms_m: float,
    *,
    city: str = "SMALL_MEDIUM",
    l_urban_db: float | None = None,
) -> float:
    """Okumura–Hata model (rural / open area), dB.

    Classical correction (open area):
      L_open = L_urban - 4.78*(log10(f))^2 + 18.33*log10(f) - 40.94

    Notes:
    - Deterministic engineering approximation (Sprint2.13.33).
    - We reuse the same L_urban baseline and apply the canonical correction.
    """
    f = max(float(f_mhz), 0.001)
    l_u = float(l_urban_db) if l_urban_db is not None else hata_urban_db(f, d_km, h_bs_m, h_ms_m, city=city)
    lf = log10(f)
    return l_u - 4.78 * (lf ** 2) + 18.33 * lf - 40.94


def cost231_urban_db(
    f_mhz: float,
    d_km: float,
    h_bs_m: float,
    h_ms_m: float,
    *,
    city: str = "SMALL_MEDIUM",
    cm_db: float = 0.0,
) -> float:
    """COST-231 Hata model (urban), dB.

    L_cost231 = 46.3 + 33.9·log10(f_MHz) − 13.82·log10(h_bs)
                − a(h_ms) + (44.9 − 6.55·log10(h_bs))·log10(d_km) + C_m

    where:
      - a(h_ms) is the same correction as in Hata (small/medium vs large city)
      - C_m is 3 dB for metropolitan areas, 0 dB otherwise (profile/env controlled)

    Validity (classical): f=1500–2000 MHz, d=1–20 km, h_bs=30–200 m, h_ms=1–10 m.
    We keep it numerically stable outside the range (clamp to >0) but do not promise accuracy.
    """
    if d_km <= 0.0 or f_mhz <= 0.0:
        return 0.0

    f = max(float(f_mhz), 0.001)
    d = max(float(d_km), 1e-6)
    hb = max(float(h_bs_m), 0.01)
    hm = max(float(h_ms_m), 0.01)

    a_hm = _hata_a_hm_db(f, hm, city=city)
    c_m = float(cm_db)

    return 46.3 + 33.9 * log10(f) - 13.82 * log10(hb) - a_hm + (44.9 - 6.55 * log10(hb)) * log10(d) + c_m

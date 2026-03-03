# -*- coding: utf-8 -*-
"""kashka.core.passport_contract

Паспортные ограничения изделий (инженерный контракт).

Зачем:
- правила в одном месте (UI/Export/Compare не должны расходиться);
- проверка deterministic и без запуска расчёта линк-бюджета.

Политика:
- никаких побочных эффектов на импорте;
- schema backward-compatible: поддерживаем legacy ключи
  (freq_min_mhz/freq_max_mhz/min_pr_req_dbm) и расширенный формат (bands[], rx_sens_dbm).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Tuple


@dataclass(frozen=True)
class PassportCheckResult:
    status: str  # "-"|"OK"|"WARN"|"FAIL"
    reasons: str
    details: Dict[str, Any]


def _f(x: Any, default: float = 0.0) -> float:
    try:
        return float(x)
    except Exception:
        return float(default)


def _s(x: Any, default: str = "") -> str:
    try:
        return str(x)
    except Exception:
        return str(default)


def _norm_pid(product_id: str) -> str:
    return (product_id or "").strip().lower()


def _bands_from_passport(pp: Dict[str, Any]) -> List[Tuple[float, float]]:
    """Return list of (fmin, fmax) MHz."""
    bands: List[Tuple[float, float]] = []

    raw = pp.get("bands")
    if isinstance(raw, list) and raw:
        for b in raw:
            if not isinstance(b, dict):
                continue
            fmin = _f(b.get("freq_min_mhz"), 0.0)
            fmax = _f(b.get("freq_max_mhz"), 0.0)
            if fmin > 0.0 and fmax > 0.0:
                if fmax < fmin:
                    fmin, fmax = fmax, fmin
                bands.append((fmin, fmax))

    # Legacy fallback
    if not bands:
        fmin = _f(pp.get("freq_min_mhz"), 0.0)
        fmax = _f(pp.get("freq_max_mhz"), 0.0)
        if fmin > 0.0 and fmax > 0.0:
            if fmax < fmin:
                fmin, fmax = fmax, fmin
            bands.append((fmin, fmax))

    return bands


def check_passport(
    pp: Dict[str, Any] | None,
    *,
    product_id: str,
    scenario: str,
    inp: Any,
) -> PassportCheckResult:
    """Validate LinkInputs against passport constraints.

    The function is intentionally UI-agnostic:
    - product_id/scenario are plain strings
    - inp is LinkInputs-like (duck-typed)
    """

    pid = _norm_pid(product_id)
    if pid in ("", "all", "generic"):
        return PassportCheckResult(status="-", reasons="", details={"pid": pid})

    if not isinstance(pp, dict):
        # If product is selected but no passport record exists, do NOT pretend OK.
        return PassportCheckResult(
            status="WARN",
            reasons="[PP] паспорт изделия не найден",
            details={"pid": pid, "missing": True},
        )

    fails: List[str] = []
    warns: List[str] = []

    # ---- Frequency bands ----
    try:
        f = _f(getattr(inp, "freq_mhz", 0.0), 0.0)
        bands = _bands_from_passport(pp)
        if f > 0.0 and bands:
            ok = any((fmin - 1e-6) <= f <= (fmax + 1e-6) for (fmin, fmax) in bands)
            if not ok:
                rng = ", ".join([f"{a:.0f}..{b:.0f}" for (a, b) in bands])
                fails.append(f"[FREQ] {f:.1f} MHz вне диапазона({rng})")
    except Exception:
        pass

    # ---- Power ----
    # Contract: compare *effective* Tx power (Pt + TxAmp) against passport.
    try:
        pt = _f(getattr(inp, "pt_dbm", 0.0), 0.0)
        tx_amp = _f(getattr(inp, "tx_amp_db", 0.0), 0.0)
        pt_eff = pt + tx_amp
        ptmax = _f(pp.get("max_pt_dbm"), 0.0)
        if pt_eff > 0.0 and ptmax > 0.0 and pt_eff > ptmax + 1e-6:
            fails.append(f"[PT] Pt_eff {pt_eff:.1f} dBm > max {ptmax:.1f} dBm")
    except Exception:
        pass

    # ---- Sensitivity / required Pr ----
    # pr_req_dbm: required Rx power (more negative = better).
    # Passport spec is the worst allowed/guaranteed (less negative). If user sets better than spec -> FAIL.
    try:
        pr_req = _f(getattr(inp, "pr_req_dbm", 0.0), 0.0)
        pr_min = _f(pp.get("rx_sens_dbm", pp.get("min_pr_req_dbm", 0.0)), 0.0)
        is_est = bool(pp.get('rx_sens_is_estimate', False) or pp.get('pr_req_is_estimate', False))
        if pr_req != 0.0 and pr_min != 0.0 and pr_req < pr_min - 1e-6:
            msg = f"[RX] Pr_req {pr_req:.1f} dBm лучше паспорта {pr_min:.1f} dBm"
            (warns if is_est else fails).append(msg)
    except Exception:
        pass

    # ---- Scenario / environment ----
    try:
        sc = _s(scenario, "").strip().lower()
        allowed = pp.get("scenarios", [])
        if sc and isinstance(allowed, list) and allowed:
            allowed_norm = [str(x).strip().lower() for x in allowed]
            if sc not in allowed_norm:
                strict = bool(pp.get("scenarios_strict", False))
                msg = f"[SC] scenario {sc} не в паспорте"
                (fails if strict else warns).append(msg)
    except Exception:
        pass

    # ---- Passport completeness ----
    try:
        if bool(pp.get("incomplete", False)):
            warns.append("[PP] паспорт помечен как incomplete (TBD)")
    except Exception:
        pass

    # ---- Compose ----
    if fails:
        reasons = "; ".join(fails + warns)
        return PassportCheckResult(status="FAIL", reasons=reasons, details={"pid": pid})
    if warns:
        reasons = "; ".join(warns)
        return PassportCheckResult(status="WARN", reasons=reasons, details={"pid": pid})
    return PassportCheckResult(status="OK", reasons="", details={"pid": pid})
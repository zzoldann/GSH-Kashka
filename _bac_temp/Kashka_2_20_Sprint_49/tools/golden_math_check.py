#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tools.golden_math_check

Stage C guard: validate core RF/link-budget formulas against golden cases.

Why:
- Formula drift (constants/units/signs) is hard to see in UI and breaks engineering trust.
- This check is deterministic, headless, and does not import Qt.

What it checks:
- FSPL constant/units (MHz, km) and inverse FSPL.
- calc_link contract: Margin == FSPLmax - PathLoss (for any model).
- Propagation model selection must influence PathLoss/Pr (sanity delta).

Exit codes:
  0: OK
  3: golden math check failed
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from kashka.core import rf
from kashka.core.calc_link import LinkInputs, calc_link
from kashka.core.propagation_models import PropagationModel


def _fail(msg: str) -> None:
    print("[FAIL] " + msg)


def _ok(msg: str) -> None:
    print("[OK] " + msg)


def _as_float(x) -> float:
    try:
        return float(x)
    except Exception:
        return float('nan')


def _isfinite(x) -> bool:
    try:
        return math.isfinite(float(x))
    except Exception:
        return False


def _close(a: float, b: float, tol: float) -> bool:
    if not (_isfinite(a) and _isfinite(b)):
        return False
    return abs(float(a) - float(b)) <= float(tol)


def _eval_expr(expr: str, ctx: dict) -> float:
    """Evaluate a safe arithmetic expression used in golden asserts.

    Allowed:
      - numbers
      - variable names from ctx
      - + - * / ( )
    """
    allowed = set("0123456789.+-*/() _")
    for ch in expr:
        if ch.isalpha():
            continue
        if ch not in allowed:
            raise ValueError(f"unsafe char in expr: {ch!r}")

    # Replace known variables by values.
    e = expr
    # Longest names first to avoid partial replacements.
    for k in sorted(ctx.keys(), key=len, reverse=True):
        v = ctx[k]
        e = e.replace(k, str(float(v)))
    return float(eval(e, {"__builtins__": {}}, {}))


def _load_cases(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def _parse_model(s: str) -> PropagationModel:
    try:
        return PropagationModel(str(s).strip().upper())
    except Exception:
        # Allow common aliases.
        ss = str(s or "").strip().upper()
        if ss in ("FSPL", "FREE_SPACE"):
            return PropagationModel.FREE_SPACE
        if ss == "HATA":
            return PropagationModel.HATA_URBAN
        return PropagationModel.FREE_SPACE


def _case_fspl(case: dict) -> list[str]:
    errs: list[str] = []
    f = float(case["freq_mhz"])
    d = float(case["dist_km"])
    exp = float(case["expect_db"])
    tol = float(case.get("tol_db", 1e-3))
    got = float(rf.fspl_db(f, d))
    if not _close(got, exp, tol):
        errs.append(f"{case['id']}: FSPL got={got:.12f}, exp={exp:.12f}, tol={tol}")
    return errs


def _case_inv_fspl(case: dict) -> list[str]:
    errs: list[str] = []
    f = float(case["freq_mhz"])
    ldb = float(case["fspl_db"])
    exp = float(case["expect_km"])
    tol = float(case.get("tol_km", 1e-6))
    got = float(rf.inv_fspl_km(f, ldb))
    if not _close(got, exp, tol):
        errs.append(f"{case['id']}: inv_fspl got={got:.12f} km, exp={exp:.12f} km, tol={tol}")
    return errs


def _case_calc_link(case: dict) -> list[str]:
    errs: list[str] = []
    inp = dict(case["inputs"])
    # Map propagation model
    inp["propagation_model"] = _parse_model(inp.get("propagation_model", "FREE_SPACE"))

    li = LinkInputs(**inp)
    out = calc_link(li)

    exp = case.get("expect", {})
    tol = case.get("tol", {})

    # Compare explicit expected fields
    for k, v in exp.items():
        got = getattr(out, k)
        t = float(tol.get(k, 1e-6))
        if not _close(got, v, t):
            errs.append(f"{case['id']}: {k} got={float(got):.12f}, exp={float(v):.12f}, tol={t}")

    # Evaluate asserts
    ctx = {
        "slant_km": out.slant_km,
        "fspl_db": out.fspl_db,
        "pr_dbm": out.pr_dbm,
        "fspl_max_db": out.fspl_max_db,
        "margin_db": out.margin_db,
        "margin_eff_db": out.margin_eff_db,
    }

    for a in case.get("asserts", []) or []:
        op = str(a.get("op", "")).lower()
        if op == "eq":
            left = str(a.get("left"))
            right_expr = str(a.get("right_expr"))
            t = float(a.get("tol", 1e-6))
            lv = float(getattr(out, left)) if hasattr(out, left) else float(_eval_expr(left, ctx))
            rv = float(_eval_expr(right_expr, ctx))
            if not _close(lv, rv, t):
                errs.append(f"{case['id']}: assert eq failed: {left}={lv:.12f}, expr={right_expr}={rv:.12f}, tol={t}")
        else:
            errs.append(f"{case['id']}: unsupported assert op: {op}")

    return errs


def _case_calc_link_assert(case: dict) -> list[str]:
    errs: list[str] = []
    base = dict(case["base_inputs"])
    outs: dict[str, object] = {}

    for v in case.get("variants", []) or []:
        name = str(v["name"])
        inp = dict(base)
        inp.update({k: v[k] for k in v.keys() if k != "name"})
        inp["propagation_model"] = _parse_model(inp.get("propagation_model", "FREE_SPACE"))
        li = LinkInputs(**inp)
        outs[name] = calc_link(li)

    def _get(path: str) -> float:
        # path like "hata.fspl_db"
        if "." not in path:
            raise KeyError(path)
        nm, field = path.split(".", 1)
        o = outs[nm]
        return float(getattr(o, field))

    for a in case.get("asserts", []) or []:
        op = str(a.get("op", "")).lower()
        left = str(a.get("left"))
        right = str(a.get("right"))
        min_delta = float(a.get("min_delta", 0.0))

        lv = _get(left)
        rv = _get(right)
        if op == "gt":
            if not (lv > rv + min_delta - 1e-12):
                errs.append(f"{case['id']}: assert gt failed: {left}={lv:.6f} not > {right}={rv:.6f} by {min_delta}")
        elif op == "lt":
            if not (lv < rv - min_delta + 1e-12):
                errs.append(f"{case['id']}: assert lt failed: {left}={lv:.6f} not < {right}={rv:.6f} by {min_delta}")
        else:
            errs.append(f"{case['id']}: unsupported op: {op}")

    return errs


def main() -> int:
    cases_path = ROOT / "tests" / "golden" / "golden_math_cases.json"
    if not cases_path.exists():
        _fail(f"golden cases file missing: {cases_path}")
        return 3

    data = _load_cases(cases_path)
    cases = data.get("cases", [])
    if not isinstance(cases, list) or not cases:
        _fail("golden cases: empty")
        return 3

    errs: list[str] = []
    for case in cases:
        ctype = str(case.get("type", "")).strip().lower()
        if ctype == "fspl":
            errs += _case_fspl(case)
        elif ctype == "inv_fspl":
            errs += _case_inv_fspl(case)
        elif ctype == "calc_link":
            errs += _case_calc_link(case)
        elif ctype == "calc_link_assert":
            errs += _case_calc_link_assert(case)
        else:
            errs.append(f"{case.get('id','<noid>')}: unknown type: {ctype}")

    # Extra internal consistency check: margin == fspl_max - fspl (numerical) for a random-ish case.
    try:
        li = LinkInputs(
            freq_mhz=1400.0,
            x_km=33.0,
            h_tx_m=120.0,
            h_rx_m=10.0,
            pt_dbm=36.0,
            tx_amp_db=0.0,
            rx_lna_db=5.0,
            gt_dbi=10.0,
            gr_dbi=2.5,
            losses_db=3.0,
            pr_req_dbm=-95.0,
            fade_db=15.0,
            propagation_model=PropagationModel.TWO_RAY,
            earth_k_factor=1.0,
            fresnel_mode="adaptive",
            fresnel_k=0.60,
            scenario="all",
            product_id="all",
        )
        o = calc_link(li)
        if not _close(float(o.margin_db), float(o.fspl_max_db - o.fspl_db), 1e-6):
            errs.append("internal: margin != fspl_max - fspl")
    except Exception as e:
        errs.append(f"internal: consistency check crashed: {e.__class__.__name__}: {e}")

    if errs:
        _fail("Golden math check failed:")
        for e in errs[:60]:
            print("  - " + e)
        if len(errs) > 60:
            print(f"  ... and {len(errs)-60} more")
        return 3

    _ok(f"Golden math check: OK ({len(cases)} cases)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

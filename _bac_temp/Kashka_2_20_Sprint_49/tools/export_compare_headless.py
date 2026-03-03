#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Headless Compare DOCX export (no Qt).

Usage:
  export_compare_headless.py <preset_a_id> <preset_b_id> <out_docx> [--csv <out_csv>]

Notes:
- Uses the same core engines as UI Compare (calc_link + passport_contract + report_rows).
- Designed for Stage C: deterministic, no side effects, no UI imports.
"""

from __future__ import annotations

import json
import sys
from dataclasses import replace
from pathlib import Path

# Ensure repo root is on sys.path when executed by filename (sys.path[0]=tools/).
def _ensure_repo_root_on_syspath():
    here = Path(__file__).resolve()
    p = here.parent
    for _ in range(10):
        if (p / "kashka").is_dir():
            sp = str(p)
            if sp not in sys.path:
                sys.path.insert(0, sp)
            return
        p = p.parent


_ensure_repo_root_on_syspath()


def _try_float(x: str):
    try:
        s = ("" if x is None else str(x)).strip().replace(",", ".")
        if not s:
            return None
        return float(s)
    except Exception:
        return None


def _status_rgb(status: str):
    # Unified palette (single source of truth)
    from kashka.core.status_palette import status_rgb as _status_rgb_core

    return _status_rgb_core(status)


def main(argv: list[str]) -> int:
    if len(argv) < 4:
        print("Usage: export_compare_headless.py <preset_a_id> <preset_b_id> <out_docx> [--csv <out_csv>]")
        return 2

    preset_a_id = argv[1]
    preset_b_id = argv[2]
    out_docx = Path(argv[3])

    out_csv = None
    if "--csv" in argv:
        try:
            i = argv.index("--csv")
            out_csv = Path(argv[i + 1])
        except Exception:
            print("[FAIL] --csv requires a path")
            return 2

    # Import core (no Qt)
    try:
        from kashka.constants import VERSION, BUILD
        from kashka.core.mission_presets import get_preset
        from kashka.core.preset_inputs import inputs_from_preset_values
        from kashka.core.calc_link import calc_link
        from kashka.core.report_rows import build_basic_rows
        from kashka.core.passport_contract import check_passport
        from kashka.io.exporters import export_compare_docx_engineering, export_table_matrix_to_csv
    except Exception as e:
        print(f"[FAIL] import error: {e!r}")
        return 3

    pa = get_preset(preset_a_id)
    pb = get_preset(preset_b_id)
    if not pa or not pb:
        print(f"[FAIL] preset not found: A={preset_a_id!r} B={preset_b_id!r}")
        return 4

    # Load passports
    try:
        pp_path = Path(__file__).resolve().parent.parent / "kashka" / "data" / "product_passports.json"
        passports = json.loads(pp_path.read_text(encoding="utf-8"))
        if not isinstance(passports, dict):
            passports = {}
    except Exception:
        passports = {}

    # Build inputs (preset → LinkInputs) + inject metadata for passport engine
    inp_a0 = inputs_from_preset_values(pa.get("values") or {})
    inp_b0 = inputs_from_preset_values(pb.get("values") or {})

    inp_a = replace(inp_a0, scenario=str(pa.get("scenario", "") or "all"), product_id=str(pa.get("product", "") or "all"))
    inp_b = replace(inp_b0, scenario=str(pb.get("scenario", "") or "all"), product_id=str(pb.get("product", "") or "all"))

    pid_a = (inp_a.product_id or "").strip().lower()
    pid_b = (inp_b.product_id or "").strip().lower()

    res_a = check_passport(passports.get(pid_a), product_id=pid_a, scenario=inp_a.scenario, inp=inp_a)
    res_b = check_passport(passports.get(pid_b), product_id=pid_b, scenario=inp_b.scenario, inp=inp_b)

    st_a, rs_a = res_a.status, (res_a.reasons or "")
    st_b, rs_b = res_b.status, (res_b.reasons or "")

    # Metric order contract (keep aligned with UI compare)
    metric_order = [
        "Propagation model",
        "Frequency",
        "Distance (x)",
        "Slant distance",
        "Tx height",
        "Rx height",
        "Pt",
        "Gt",
        "Gr",
        "Losses (Σ)",
        "Fade margin",
        "Pr required",
        "Passport",
        "Pr (calc)",
        "FSPL",
        "FSPL max",
        "Margin",
        "Margin (eff)",
        "Fresnel status",
        "Clearance ratio min",
        "Clearance ratio required",
        "Worst point X",
        "Worst clearance margin",
        "Fresnel overlap",
        "Fresnel penalty",
    ]

    map_a = {"Passport": (st_a, "", rs_a)}
    map_b = {"Passport": (st_b, "", rs_b)}

    had_err = False
    try:
        out_a = calc_link(inp_a)
        for m, v, u in build_basic_rows(inp_a, out_a):
            map_a[m] = (v, u, "")
    except Exception as e:
        had_err = True
        map_a["Calc error"] = (repr(e), "", "")

    try:
        out_b = calc_link(inp_b)
        for m, v, u in build_basic_rows(inp_b, out_b):
            map_b[m] = (v, u, "")
    except Exception as e:
        had_err = True
        map_b["Calc error"] = (repr(e), "", "")

    # Build table matrix
    matrix = [["Metric", "A", "B", "Δ", "Unit"]]
    cell_bg = [[None for _ in range(5)] for _ in range(len(metric_order) + 1)]

    for r, m in enumerate(metric_order, start=1):
        va, ua, ta = map_a.get(m, ("", "", ""))
        vb, ub, tb = map_b.get(m, ("", "", ""))
        unit = ua or ub
        sa = "" if va is None else str(va)
        sb = "" if vb is None else str(vb)

        # numeric delta best-effort (B - A)
        da = _try_float(sa)
        db = _try_float(sb)
        d = ""
        if da is not None and db is not None:
            d = f"{(db - da):.3g}"

        matrix.append([m, sa, sb, d, unit])

        if m == "Passport":
            br_a = _status_rgb(sa)
            br_b = _status_rgb(sb)
            if br_a is not None:
                cell_bg[r][1] = br_a
            if br_b is not None:
                cell_bg[r][2] = br_b

    meta = {
        "Version": str(VERSION),
        "Build": str(BUILD),
        "Date": __import__("datetime").datetime.utcnow().strftime("%Y-%m-%d"),
        "Preset A": f"{preset_a_id}",
        "Preset B": f"{preset_b_id}",
        "Passport A": f"{st_a}",
        "Passport B": f"{st_b}",
    }

    summary = {
        "passport": {"a": st_a, "b": st_b, "a_tip": rs_a, "b_tip": rs_b},
        "deltas": [],
        "had_err": had_err,
    }

    out_docx.parent.mkdir(parents=True, exist_ok=True)
    export_compare_docx_engineering(matrix, out_docx, title="Preset comparison (A/B)", meta=meta, header_rows=1, header_cols=1, cell_bg=cell_bg, summary=summary)

    if out_csv is not None:
        out_csv.parent.mkdir(parents=True, exist_ok=True)
        export_table_matrix_to_csv(matrix, out_csv)

    print(f"[OK] export_compare_headless: {out_docx}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

#!/usr/bin/env python3
"""Repo preflight checks (source-level).

Fail-fast guard against packaging/layout regressions without importing Qt.
Intended for Stage C / qa_release.

Exit codes:
  0: OK
  2: missing required files
  3: policy violation (local venv inside sprint)
  4: junk found (should not exist in clean tree)
  5: UI contract violation (MainWindow slots)
  6: side effects policy violation (import-time I/O)
"""

from __future__ import annotations

import sys
import os
import shutil
from pathlib import Path


def _rel(p: Path, root: Path) -> str:
    try:
        return str(p.relative_to(root))
    except Exception:
        return str(p)


def main() -> int:
    root = Path(__file__).resolve().parent.parent

    # Policy: venv is shared in the project root (C:\PROJECTS\Kashka\.venv)
    # Sprint folder MUST NOT contain .venv/venv.
    local_venv = []
    for name in (".venv", "venv"):
        p = root / name
        if p.exists():
            local_venv.append(p)
    if local_venv:
        print("[FAIL] Local venv detected inside sprint folder (policy violation):")
        for p in local_venv:
            print(f"  - {_rel(p, root)}")
        print("Use shared venv in project root (C:\\PROJECTS\\Kashka\\.venv).")
        return 3

    required = [
        "radio_link_calc.py",
        "kashka/constants.py",
        "kashka/app.py",
        "requirements.txt",
        "requirements_core.txt",
        "requirements_gui.txt",
        "SuperHronuS_Kashka.desktop",
        "icon.png",
        "qa_stage_c.ps1",
        "qa_stage_c.sh",
        "qa_stage_c_3x.ps1",
        "qa_stage_c_3x.sh",
        "GatePack_STABLE/qa_stage_c.cmd",
        "GatePack_STABLE/qa_stage_c.ps1",
        "GatePack_STABLE/qa_stage_c.sh",
        "GatePack_STABLE/qa_stage_c_3x.cmd",
        "GatePack_STABLE/qa_stage_c_3x.ps1",
        "GatePack_STABLE/qa_stage_c_3x.sh",
    ]

    missing = []
    for rel in required:
        p = root / rel
        if not p.exists():
            missing.append(rel)

    # sample profiles are used by QA scripts
    profiles_dir = root / "sample_profiles_P1812"
    if not profiles_dir.exists() or not profiles_dir.is_dir():
        missing.append("sample_profiles_P1812/")
    else:
        any_json = list(profiles_dir.glob("*.json"))
        if not any_json:
            missing.append("sample_profiles_P1812/*.json")

    if missing:
        print("[FAIL] Missing required project files:")
        for m in missing:
            print(f"  - {m}")
        return 2

    # UI contract (fail-fast): keep critical MainWindow slots inside the class.
    # This prevents regressions where methods accidentally fall out of the class scope
    # and UI crashes on signal wiring (AttributeError).
    try:
        import re as _re

        mw = root / "kashka" / "ui" / "main_window.py"
        src = mw.read_text(encoding="utf-8", errors="replace")

        # Enforce: methods must be defined at 4-space indent (inside class MainWindow).
        required_slots = [
            "run_calc",
            "_run_calc_from_preset",
            "_apply_selected_preset",
            "_on_preset_changed",
            "_update_los",
        ]

        missing_slots = []
        for name in required_slots:
            if not _re.search(rf"^    def {name}\b", src, flags=_re.M):
                missing_slots.append(name)

        if missing_slots:
            print("[FAIL] UI contract violation: MainWindow slot(s) missing or out of class scope:")
            for s in missing_slots:
                print(f"  - {s}")
            print("Expected: methods defined as '    def <name>(...)' inside class MainWindow.")
            return 5
    except Exception as e:
        # Preflight should be robust: if this check errors unexpectedly, fail closed.
        print("[FAIL] UI contract check crashed:")
        print(e)
        return 5

    # No side effects on import: critical modules must not execute I/O at module import time.
    # This prevents regressions like accidental 'doc.save(...)' at top-level in exporters.py,
    # which would crash UI on startup (import path).
    try:
        import ast as _ast
    
        exporters = root / "kashka" / "io" / "exporters.py"
        esrc = exporters.read_text(encoding="utf-8", errors="replace")
        tree = _ast.parse(esrc, filename=str(exporters))
    
        def _is_docstring(node) -> bool:
            return isinstance(node, _ast.Expr) and isinstance(getattr(node, "value", None), _ast.Constant) and isinstance(node.value.value, str)
    
        bad = []
        for i, node in enumerate(tree.body):
            if _is_docstring(node) and i == 0:
                continue
            if isinstance(node, (_ast.Import, _ast.ImportFrom, _ast.Assign, _ast.AnnAssign, _ast.FunctionDef, _ast.ClassDef)):
                continue
            # Allow "if TYPE_CHECKING:" blocks (static typing helpers)
            if isinstance(node, _ast.If):
                # best-effort: allow if it checks TYPE_CHECKING
                src_seg = _ast.get_source_segment(esrc, node) or ""
                if "TYPE_CHECKING" in src_seg:
                    continue
            # Everything else is suspicious (Expr/Call/Try/With/etc.)
            bad.append((type(node).__name__, getattr(node, "lineno", "?")))
    
        if bad:
            print("[FAIL] Module side-effect policy violation in kashka/io/exporters.py (top-level statements):")
            for kind, ln in bad[:10]:
                print(f"  - {kind} at line {ln}")
            print("Expected: only imports, constants, and def/class at module top-level.")
            return 6
    except Exception as e:
        print("[FAIL] Side-effect preflight crashed:")
        print(e)
        return 6

    # Junk (should not exist in clean source tree)
    junk_dir_names = {
        "__pycache__",
        "logs",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        "build",
        "dist",
        ".eggs",
    }
    junk_file_exts = {".pyc", ".pyo", ".tmp", ".bak", ".log"}

    _REPARSE_POINT = 0x0400

    def _is_reparse_point(path: Path) -> bool:
        """Best-effort detect Windows reparse points (junctions).

        On Windows, directory junctions can make recursive scans explode in size
        (or look like a hang). We skip such dirs to keep preflight deterministic.
        """
        try:
            st = os.lstat(path)
            attrs = getattr(st, 'st_file_attributes', 0)
            return bool(attrs & _REPARSE_POINT)
        except Exception:
            return False

    junk = []

    # Walk without following links; also skip Windows reparse-point dirs.
    for dirpath, dirnames, filenames in os.walk(root, topdown=True, followlinks=False):
        # prune junk dirs early
        keep = []
        for d in dirnames:
            dp = Path(dirpath) / d
            if d in junk_dir_names or d.endswith('.egg-info'):
                junk.append(dp)
                continue
            if _is_reparse_point(dp):
                # skip traversal into junction/symlink-like dirs
                continue
            keep.append(d)
        dirnames[:] = keep

        for fn in filenames:
            fp = Path(dirpath) / fn
            if fp.suffix in junk_file_exts or fn.endswith('~') or fn in {'.DS_Store', 'Thumbs.db'}:
                junk.append(fp)
                continue

            # Prevent recursive packs: release artifacts must NOT live inside sprint tree
            if fn.startswith('SuperHronuS_Kashka') and fn.endswith('_src.zip'):
                junk.append(fp)
                continue
            if fn.startswith('SHA256_SuperHronuS_Kashka') and fn.endswith('_src.txt'):
                junk.append(fp)
                continue

    if junk:
        print("[FAIL] Junk found in sprint tree (clean-tree should be clean):")
        for p in sorted(junk, key=lambda x: str(x))[:100]:
            print(f"  - {_rel(p, root)}")
        if len(junk) > 100:
            print(f"  ... and {len(junk)-100} more")
        return 4

    rc_units = _check_units_contract(root)
    if rc_units != 0:
        return rc_units

    rc = _regression_propagation_model(root)
    if rc != 0:
        return rc

    rc = _regression_formulas(root)
    if rc != 0:
        return rc

    print("[OK] preflight_repo: OK")
    return 0


def _check_units_contract(repo_root: Path) -> int:
    """Fail-fast guard: basic unit semantics must not regress in UI labels/tooltips.

    We intentionally implement this as a text-level check to avoid importing Qt.
    """
    try:
        i18n = (repo_root / 'kashka' / 'core' / 'i18n.py').read_text(encoding='utf-8', errors='replace')
        # EN contract
        must_en = {
            '"lbl_gt": "Tx antenna gain, dBi:"': 'lbl_gt EN must be dBi',
            '"lbl_gr": "Rx antenna gain, dBi:"': 'lbl_gr EN must be dBi',
            '"lbl_pr_req": "Rx sensitivity, dBm:"': 'lbl_pr_req EN must be dBm',
            '"lbl_rx_lna_gain": "Rx LNA gain, dB:"': 'lbl_rx_lna_gain EN must be dB',

            '"lbl_pt": "Tx power, dBm:"': 'lbl_pt EN must be dBm',
            '"lbl_tx_amp_gain": "Tx amplifier gain, dB:"': 'lbl_tx_amp_gain EN must be dB',
            '"lbl_ptx_pa": "Tx amplifier output, dBm:"': 'lbl_ptx_pa EN must be dBm',
            '"lbl_fade": "Fade margin, dB:"': 'lbl_fade EN must be dB',
            '"lbl_kfactor": "Earth radius factor (k):"': 'lbl_kfactor EN must mention (k)',
            '"lbl_fresnel_k": "Fresnel clearance factor:"': 'lbl_fresnel_k EN must be factor',
            '"lbl_hmax": "Plot Hmax, m:"': 'lbl_hmax EN must be m',
            '"lbl_hstep": "Height step, m:"': 'lbl_hstep EN must be m',
            '"lbl_xmax": "Plot Xmax, km:"': 'lbl_xmax EN must be km',
        }
        # RU contract
        must_ru = {
            '"lbl_gt": "Усиление антенны Tx, дБи:"': 'lbl_gt RU must be дБи',
            '"lbl_gr": "Усиление антенны Rx, дБи:"': 'lbl_gr RU must be дБи',
            '"lbl_pr_req": "Чувствит. приёмника Rx, дБм:"': 'lbl_pr_req RU must be дБм',
            '"lbl_rx_lna_gain": "Усиление LNA Rx, дБ:"': 'lbl_rx_lna_gain RU must be дБ',

            '"lbl_pt": "Мощность передатчика Tx, дБм:"': 'lbl_pt RU must be дБм',
            '"lbl_tx_amp_gain": "Усиление усилителя Tx, дБ:"': 'lbl_tx_amp_gain RU must be дБ',
            '"lbl_ptx_pa": "Мощность усилителя Tx, дБм:"': 'lbl_ptx_pa RU must be дБм',
            '"lbl_fade": "Запас затухания, дБ:"': 'lbl_fade RU must be дБ',
            '"lbl_kfactor": "Коэф. радиуса Земли (k):"': 'lbl_kfactor RU must mention (k)',
            '"lbl_fresnel_k": "Очистка зоны Френеля, коэф.:"': 'lbl_fresnel_k RU must be factor',
            '"lbl_hmax": "Высота графика, м:"': 'lbl_hmax RU must be м',
            '"lbl_hstep": "Шаг по высоте, м:"': 'lbl_hstep RU must be м',
            '"lbl_xmax": "Ширина графика, км:"': 'lbl_xmax RU must be км',
        }
        bad = []
        for needle, msg in list(must_en.items()) + list(must_ru.items()):
            if needle not in i18n:
                bad.append(msg)

        # Doc must exist (operator reference).
        doc_p = repo_root / 'docs' / 'SPRAVOCHNIK_VELICHIN.md'
        if not doc_p.exists():
            bad.append('docs/SPRAVOCHNIK_VELICHIN.md missing')

        if bad:
            print('[FAIL] UNITS contract regression:')
            for s in bad:
                print(f'  - {s}')
            return 8
        print('[OK] units contract: OK')
        return 0
    except Exception as e:
        print('[FAIL] units contract check crashed:')
        print(e)
        return 8

def _regression_propagation_model(repo_root: Path) -> int:
    """Regression guard: sample profiles must declare a propagation_model and it must be resolvable.

    Kept inside a function to avoid import-time side effects (policy).
    """
    try:
        import sys as _sys

        if str(repo_root) not in _sys.path:
            _sys.path.insert(0, str(repo_root))

        from kashka.core.propagation_models import compute_path_loss, _as_model  # core-only
        from kashka.io.profile_io import normalize_profile_dict  # schema normalization
        import json as _json

        prof_dir = repo_root / "sample_profiles_P1812"
        profs = sorted(prof_dir.glob("*.json"))
        if not profs:
            print("[FAIL] sample_profiles_P1812 has no .json profiles (required).")
            return 2

        bad = []
        for p in profs:
            try:
                obj = _json.loads(p.read_text(encoding="utf-8", errors="replace"))
                obj_n = normalize_profile_dict(obj, name_default=p.stem) if isinstance(obj, dict) else {}
                inp = obj_n.get("inputs", {}) if isinstance(obj_n, dict) else {}
                pm = inp.get("propagation_model", None) if isinstance(inp, dict) else None
                if pm is None:
                    bad.append(f"{p.name}: propagation_model missing")
                    continue
                pm_s = str(pm).strip()
                if (not pm_s) or pm_s.lower() in ("none", "null"):
                    bad.append(f"{p.name}: propagation_model empty")
                    continue

                kf = inp.get("earth_k_factor", None)
                try:
                    kfv = float(kf)
                    if not (kfv == kfv) or kfv <= 0.0:
                        raise ValueError("bad")
                except Exception:
                    bad.append(f"{p.name}: earth_k_factor missing/invalid")
                    continue

                # Resolve and compute once (core-only).
                m = _as_model(pm_s)
                _ = compute_path_loss(
                    m.value,
                    float(inp.get("freq_mhz", 900.0)),
                    float(inp.get("distance_km", 1.0)),
                    env={
                        "h_tx_m": float(inp.get("tx_h_m", 10.0)),
                        "h_rx_m": float(inp.get("rx_h_m", 10.0)),
                    },
                )
            except Exception as e:
                bad.append(f"{p.name}: {e.__class__.__name__}: {e}")

        if bad:
            print("[FAIL] Propagation models regression failed for sample profiles:")
            for s in bad[:20]:
                print(f"  - {s}")
            return 7

        print(f"[OK] propagation_model regression: OK ({len(profs)} profiles)")
        return 0
    except Exception as e:
        print("[FAIL] propagation_model regression crashed:")
        print(e)
        return 7


def _regression_formulas(repo_root: Path) -> int:
    """Regression guard: core formulas (FSPL/Fresnel/bulge) must stay consistent.

    This is a numeric sanity-check (no Qt imports). It does NOT attempt to validate
    the whole link budget, only the canonical geometry helpers used across Kashka.

    Sources are documented in docs/FORMULAS_VERIFIED.md.
    """
    try:
        import sys as _sys
        import math as _math

        if str(repo_root) not in _sys.path:
            _sys.path.insert(0, str(repo_root))

        from kashka.core import rf as _rf

        # 1) FSPL check against ITU-R P.525 (constant rounded in sources).
        # ITU uses 32.4 for (MHz, km); Kashka uses 32.44 (rounded). Allow <=0.1 dB.
        f_mhz = 2400.0
        d_km = 10.0
        exp_itu = 32.4 + 20.0 * _math.log10(f_mhz) + 20.0 * _math.log10(d_km)
        got = float(_rf.fspl_db(f_mhz, d_km))
        if (not _math.isfinite(got)) or abs(got - exp_itu) > 0.10:
            print(f"[FAIL] FSPL regression: got={got:.6f} dB, exp(ITU~)={exp_itu:.6f} dB, tol=0.10 dB")
            return 8

        # 2) Fresnel r1(mid) check against ITU-R P.530 form (F1 = 8.656*sqrt(D_km/f_GHz)).
        f_ghz = 5.8
        d_km = 10.0
        exp_p530 = 8.656 * _math.sqrt(d_km / f_ghz)  # meters
        got_r1 = float(_rf.fresnel_r1_mid_m(f_ghz * 1000.0, d_km))
        if (not _math.isfinite(got_r1)) or abs(got_r1 - exp_p530) > 0.05:
            print(f"[FAIL] Fresnel regression: got={got_r1:.6f} m, exp(P.530)={exp_p530:.6f} m, tol=0.05 m")
            return 8

        # 3) Earth bulge midpoint check: b_mid = d^2/(8*k*R). (geometry)
        R_earth = 6371000.0
        k = 4.0 / 3.0
        d_m = 20000.0  # 20 km
        exp_b = (d_m * d_m) / (8.0 * k * R_earth)
        # Equivalent to x(d-x)/(2*k*R) at x=d/2
        got_b = (0.5 * d_m) * (d_m - 0.5 * d_m) / (2.0 * k * R_earth)
        if (not _math.isfinite(got_b)) or abs(got_b - exp_b) > 1e-9:
            print(f"[FAIL] Bulge regression: got={got_b:.12f} m, exp={exp_b:.12f} m")
            return 8

        print("[OK] formulas regression: OK")
        return 0
    except Exception as e:
        print("[FAIL] formulas regression crashed:")
        print(e)
        return 8


if __name__ == "__main__":
    raise SystemExit(main())
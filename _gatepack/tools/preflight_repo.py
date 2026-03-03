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

    print("[OK] preflight_repo: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

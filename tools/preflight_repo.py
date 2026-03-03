#!/usr/bin/env python3
"""Repo preflight checks (source-level).

Fail-fast guard against packaging/layout regressions without importing Qt.
Intended for Stage C / qa_release.

Exit codes:
  0: OK
  2: missing required files
  3: policy violation (local venv inside sprint)
  4: junk found (should not exist in clean tree)
"""

from __future__ import annotations

import sys
import os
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

    # Junk (should not exist in clean source tree)
    junk_dir_names = {
        "__pycache__",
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

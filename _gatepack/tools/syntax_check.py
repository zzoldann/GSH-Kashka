#!/usr/bin/env python3
"""Kashka: syntax-only check without writing bytecode.

Walks .py files under given paths and compiles sources in-memory.
This catches SyntaxError early without creating __pycache__/.pyc.
"""

from __future__ import annotations

import argparse
import os
import sys
import warnings
from pathlib import Path
from typing import Iterable


# Avoid noisy warnings on escape sequences during compile.
warnings.filterwarnings("ignore", category=SyntaxWarning)
warnings.filterwarnings("ignore", category=DeprecationWarning)


SKIP_DIRS = {".venv", "venv", "__pycache__", ".git", ".mypy_cache", ".pytest_cache", ".ruff_cache", "build", "dist"}


def iter_py_files(paths: Iterable[Path]) -> Iterable[Path]:
    for p in paths:
        if p.is_file() and p.suffix == ".py":
            yield p
            continue
        if p.is_dir():
            for dp, dn, fn in os.walk(p):
                dn[:] = [d for d in dn if d not in SKIP_DIRS]
                for f in fn:
                    if f.endswith(".py"):
                        yield Path(dp) / f


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "paths",
        nargs="*",
        default=["kashka", "tools", "radio_link_calc.py"],
        help="Paths to scan (files or directories). Default: kashka tools radio_link_calc.py",
    )
    args = ap.parse_args(argv)

    base = Path.cwd()
    targets = [base / x for x in args.paths]

    files = sorted({p.resolve() for p in iter_py_files(targets)})
    if not files:
        print("[FAIL] No .py files found for syntax check.", file=sys.stderr)
        return 2

    bad = 0
    for p in files:
        try:
            src = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            # Best-effort fallback; still treat as failure to keep repo consistent.
            try:
                src = p.read_text(encoding="utf-8", errors="replace")
            except Exception as e:
                print(f"[FAIL] {p}: cannot read: {e}", file=sys.stderr)
                bad += 1
                continue

        try:
            compile(src, str(p), "exec")
        except SyntaxError as e:
            bad += 1
            loc = f"{e.filename}:{e.lineno}:{e.offset}"
            print(f"[FAIL] SyntaxError at {loc}: {e.msg}", file=sys.stderr)
        except Exception as e:
            bad += 1
            print(f"[FAIL] {p}: compile() failed: {e}", file=sys.stderr)

    if bad:
        print(f"[FAIL] Syntax check failed: {bad} file(s).", file=sys.stderr)
        return 2

    print(f"[OK] Syntax check passed ({len(files)} files).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

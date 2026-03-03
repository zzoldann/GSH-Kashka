# -*- coding: utf-8 -*-
"""Lightweight preflight checks.

Purpose: catch obvious refactor regressions (missing methods/attrs) without deep recursion
or introspection over Qt object graphs.

This is intentionally simple and fast.
"""
from __future__ import annotations

from typing import List

__all__ = ["check_mainwindow_contract"]

_REQUIRED_CALLABLES = [
    "run_calc",
    "export_csv",
    "export_docx",
    "export_plot_png",
    "copy_plot_image",
]

_REQUIRED_ATTRS = [
    "_plot",
    "_table",
    "_rows",
]

def check_mainwindow_contract(w) -> List[str]:
    errs: List[str] = []

    for name in _REQUIRED_CALLABLES:
        if not hasattr(w, name):
            errs.append(f"Missing method: {name}")
            continue
        fn = getattr(w, name)
        if not callable(fn):
            errs.append(f"Not callable: {name}")

    for name in _REQUIRED_ATTRS:
        if not hasattr(w, name):
            errs.append(f"Missing attribute: {name}")

    # Slot-error channel (optional but preferred)
    if not hasattr(w, "_slot_errors"):
        errs.append("Missing attribute: _slot_errors (slot exception collector)")

    return errs

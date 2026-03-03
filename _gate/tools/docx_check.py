#!/usr/bin/env python3
"""Minimal sanity check for Kashka DOCX export.

Exit codes:
  0  OK
  2  Bad args / file missing
  3  Parse error / invalid docx
  4  Content check failed

Rules are intentionally conservative: we verify structure (title + table),
headers (EN or RU), and that a key metric (Margin/Запас) exists.
"""

from __future__ import annotations

import sys
from pathlib import Path


def _norm(s: str) -> str:
    return " ".join((s or "").strip().lower().split())


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: docx_check.py <report.docx>")
        return 2

    p = Path(argv[1])
    if not p.exists() or not p.is_file():
        print(f"[FAIL] docx missing: {p}")
        return 2

    try:
        from docx import Document
    except Exception as e:
        print(f"[FAIL] python-docx not installed: {e!r}")
        return 3

    try:
        doc = Document(str(p))
    except Exception as e:
        print(f"[FAIL] cannot open docx: {e!r}")
        return 3

    # Basic: any non-empty paragraph text
    paras = [ _norm(x.text) for x in doc.paragraphs if _norm(x.text) ]
    if not paras:
        print("[FAIL] no paragraphs in doc")
        return 4

    if not doc.tables:
        print("[FAIL] no tables in doc")
        return 4

    def _is_results_table(t) -> bool:
        try:
            if len(t.rows) < 2:
                return False
            hdr = [_norm(c.text) for c in t.rows[0].cells]
            if len(hdr) < 3:
                return False
            metric_ok = hdr[0] in {"metric", "параметр", "показатель"}
            value_ok = hdr[1] in {"value", "значение"}
            unit_ok = hdr[2] in {"unit", "ед.", "ед", "единица", "ед.изм", "ед. изм"}
            return bool(metric_ok and value_ok and unit_ok)
        except Exception:
            return False

    t = None
    for cand in doc.tables:
        if _is_results_table(cand):
            t = cand
            break

    if t is None:
        # help debugging: show first table header if any
        try:
            h0 = [_norm(c.text) for c in doc.tables[0].rows[0].cells][:4]
        except Exception:
            h0 = []
        print(f"[FAIL] results table not found (first header={h0})")
        return 4

    # Meta table must exist: Field/Value (or Поле/Значение)
    def _is_meta_table(t) -> bool:
        try:
            if len(t.rows) < 2:
                return False
            if len(t.rows[0].cells) < 2:
                return False
            h = [_norm(c.text) for c in t.rows[0].cells][:2]
            return (h[0] in {"field", "поле"}) and (h[1] in {"value", "значение"})
        except Exception:
            return False

    meta_t = None
    for cand in doc.tables:
        if _is_meta_table(cand):
            meta_t = cand
            break

    if meta_t is None:
        print("[FAIL] meta table (Field/Value) not found")
        return 4

    # Meta must contain Build/Sprint
    meta_kv = { _norm(r.cells[0].text): _norm(r.cells[1].text) for r in meta_t.rows[1:] if len(r.cells) >= 2 }
    bval = meta_kv.get("build") or meta_kv.get("сборка") or ""
    if "sprint2." not in bval:
        print("[FAIL] meta table missing Build=Sprint2.x")
        return 4

    # Require Margin/Запас somewhere in metric column (results table)
    metrics = [_norm(r.cells[0].text) for r in t.rows[1:]]
    has_margin = any(m in {"margin", "запас", "запас (db)", "запас (дб)", "m"} or m.startswith("margin") or m.startswith("запас") for m in metrics)
    if not has_margin:
        print("[FAIL] missing Margin/Запас row")
        return 4

    # Require a visible 'Results/Результаты' section title somewhere in paragraphs
    txt = "\n".join(paras)
    if ("results" not in txt) and ("результаты" not in txt):
        print("[FAIL] missing Results/Результаты heading")
        return 4

    print("[OK] docx_check PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

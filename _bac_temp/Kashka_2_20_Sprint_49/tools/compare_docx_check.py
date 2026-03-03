#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Minimal sanity check for Compare DOCX export.

Exit codes:
  0 OK
  2 Bad args / file missing
  3 Parse error / invalid docx
  4 Content check failed

Rules are conservative:
- docx opens, has tables
- meta table (Field/Value) contains Build with "Sprint2."
- contains "Conclusion/Заключение" section
- contains "Passport A:" and "Passport B:" lines
- if Passport A/B is WARN/FAIL then reasons must be present in the same line
"""

from __future__ import annotations

import re
import sys
from pathlib import Path


def _norm(s: str) -> str:
    return " ".join((s or "").strip().lower().split())


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: compare_docx_check.py <compare.docx>")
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

    if not doc.tables:
        print("[FAIL] no tables in doc")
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

    meta_kv = {_norm(r.cells[0].text): _norm(r.cells[1].text) for r in meta_t.rows[1:] if len(r.cells) >= 2}
    bval = meta_kv.get("build") or meta_kv.get("сборка") or ""
    if "sprint2." not in bval:
        print("[FAIL] meta table missing Build=Sprint2.x")
        return 4

    vval = meta_kv.get("version") or meta_kv.get("версия") or ""
    if not vval or not re.search(r"\b\d+\.\d+\b", vval):
        print("[FAIL] meta table missing Version=2.x")
        return 4
    dval = meta_kv.get("date") or meta_kv.get("дата") or ""
    if not dval or not re.search(r"\b\d{4}-\d{2}-\d{2}\b", dval):
        print("[FAIL] meta table missing Date=YYYY-MM-DD")
        return 4


    # Text scan for Conclusion + Passport lines
    paras = [x.text.strip() for x in doc.paragraphs if x.text and x.text.strip()]
    txt = "\n".join(paras)

    tnorm = _norm(txt)
    if ("conclusion" not in tnorm) and ("заключение" not in tnorm):
        print("[FAIL] missing Conclusion/Заключение heading")
        return 4

    # Find passport lines (keep original, not normalized, to preserve dash)
    pa_line = None
    pb_line = None
    for line in paras:
        if "Паспорт A:" in line or "Passport A:" in line:
            pa_line = line
        if "Паспорт B:" in line or "Passport B:" in line:
            pb_line = line

    if not pa_line or not pb_line:
        print(f"[FAIL] missing Passport A/B lines (A={bool(pa_line)} B={bool(pb_line)})")
        return 4

    def _needs_reason(line: str) -> bool:
        return bool(re.search(r"\b(WARN|FAIL)\b", line, flags=re.IGNORECASE))

    def _has_reason(line: str) -> bool:
        # Expect "— <reason>" or "- <reason>" after status
        if "—" in line:
            tail = line.split("—", 1)[1].strip()
            return len(tail) >= 5
        if " - " in line:
            tail = line.split(" - ", 1)[1].strip()
            return len(tail) >= 5
        # Bracket tags also count as reason
        return bool(re.search(r"\[[A-Z]{2,5}\]", line))

    for tag, line in (("A", pa_line), ("B", pb_line)):
        if _needs_reason(line) and not _has_reason(line):
            print(f"[FAIL] Passport {tag} is WARN/FAIL but reasons are missing in line: {line!r}")
            return 4

    print("[OK] compare_docx_check PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

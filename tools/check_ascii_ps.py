#!/usr/bin/env python3
"""Check that PowerShell/Batch scripts are ASCII-only.

Reason: PS consoles in the field are often cp866/cp1251; non-ASCII in scripts
is a recurrent source of mojibake and broken parsing.

Scope:
- *.ps1
- *.cmd
- *.bat

Exit codes:
  0: OK
  2: non-ASCII found
"""

from __future__ import annotations

import sys
from pathlib import Path


def is_ascii_bytes(data: bytes) -> bool:
    return all(b < 128 for b in data)


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    exts = {".ps1", ".cmd", ".bat"}
    bad: list[Path] = []

    for p in root.rglob("*"):
        if not p.is_file():
            continue
        if p.suffix.lower() not in exts:
            continue
        try:
            data = p.read_bytes()
        except Exception:
            bad.append(p)
            continue
        if not is_ascii_bytes(data):
            bad.append(p)

    if bad:
        print("[FAIL] Non-ASCII detected in PS/Batch scripts (must be ASCII-only):")
        for p in sorted(bad, key=lambda x: str(x)):
            rel = p
            try:
                rel = p.relative_to(root)
            except Exception:
                pass
            print(f"  - {rel}")
        return 2

    print("[OK] check_ascii_ps: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

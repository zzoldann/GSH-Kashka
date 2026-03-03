# -*- coding: utf-8 -*-
"""Unified status palette (single source of truth).

Contract:
- Tokens are operational statuses used across UI/exports/compare.
- Normalization is conservative and deterministic.
- No Qt imports here (core-safe, headless-safe).

Tokens:
  OK | WARN | FAIL

Notes:
- UI historically used both WARN and WARNING. We normalize WARNING -> WARN.
- Some call-sites use ERR/ERROR for FAIL. We normalize those to FAIL.
"""

from __future__ import annotations

from typing import Iterable


# Palette aligned with Compare dock (subtle, non-toxic).
OK_RGB: tuple[int, int, int] = (210, 255, 210)
WARN_RGB: tuple[int, int, int] = (255, 245, 200)
FAIL_RGB: tuple[int, int, int] = (255, 210, 210)

STATUS_RGB: dict[str, tuple[int, int, int]] = {
    "OK": OK_RGB,
    "WARN": WARN_RGB,
    "FAIL": FAIL_RGB,
}


def normalize_status_token(token: str | None) -> str:
    """Normalize a status-like token to {OK,WARN,FAIL} or "".

    Deterministic:
      - strips whitespace
      - uppercases
      - WARNING -> WARN
      - ERR/ERROR -> FAIL
    """
    s = ("" if token is None else str(token)).strip().upper()
    if not s:
        return ""
    if s in ("WARNING",):
        return "WARN"
    if s in ("ERR", "ERROR"):
        return "FAIL"
    if s in ("OK", "WARN", "FAIL"):
        return s
    return ""


def status_rgb(token: str | None) -> tuple[int, int, int] | None:
    """Return RGB tuple for token (after normalization), else None."""
    s = normalize_status_token(token)
    return STATUS_RGB.get(s)


def iter_legend(is_ru: bool = False) -> Iterable[tuple[str, str, tuple[int, int, int]]]:
    """Legend rows: (token, label, rgb)."""
    if is_ru:
        return (
            ("OK", "Норма", OK_RGB),
            ("WARN", "Предупреждение", WARN_RGB),
            ("FAIL", "Критично", FAIL_RGB),
        )
    return (
        ("OK", "OK", OK_RGB),
        ("WARN", "Warning", WARN_RGB),
        ("FAIL", "Fail", FAIL_RGB),
    )

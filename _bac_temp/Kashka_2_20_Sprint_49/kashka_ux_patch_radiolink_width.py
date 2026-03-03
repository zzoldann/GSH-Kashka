"""Kashka UX patch: widen the three numeric fields in the left panel group 'Радиолиния'.

Design goals:
- Zero coupling to internal widget variable names.
- Safe no-op if the target group isn't found.
- Runs after UI is shown so we can scale from real widths.

Usage:
- Import and call apply_radiolink_width_patch(QApplication.instance())
  OR use sitecustomize.py from this pack (recommended, no code changes).
"""

from __future__ import annotations

from typing import Iterable, Optional


def _normalize_title(s: str) -> str:
    return (s or "").strip().lower().replace("–", "-")


def _is_target_title(title: str) -> bool:
    t = _normalize_title(title)
    return t in {
        "радиолиния",
        "radio link",
        "radio-link",
        "radiolink",
        "radio line",
    }


def _pick_three_numeric_lineedits(group_box) -> list:
    # Numeric QLineEdit обычно имеют validator (QIntValidator/QDoubleValidator).
    # Если валидатора нет, берём первые 3 как fallback.
    from PySide6 import QtWidgets

    edits = group_box.findChildren(QtWidgets.QLineEdit)
    numeric = [e for e in edits if e.validator() is not None]
    if len(numeric) >= 3:
        return numeric[:3]
    return edits[:3]


def _widen_edit(edit, factor: float = 2.0) -> None:
    from PySide6 import QtWidgets

    if edit is None:
        return

    # Берём фактическую ширину, но если ещё 0 — используем sizeHint.
    cur_w = int(edit.width() or 0)
    hint_w = int(edit.sizeHint().width() or 0)
    base = max(cur_w, hint_w, int(edit.minimumWidth() or 0))
    if base <= 0:
        base = 120  # разумный дефолт

    new_w = int(base * factor)

    sp = edit.sizePolicy()
    sp.setHorizontalPolicy(QtWidgets.QSizePolicy.Expanding)
    edit.setSizePolicy(sp)
    edit.setMinimumWidth(max(edit.minimumWidth(), new_w))


def apply_radiolink_width_patch(app_or_root_widget, factor: float = 2.0) -> bool:
    """Apply patch.

    Returns True if at least one target group was found and patched.
    """

    try:
        from PySide6 import QtWidgets
    except Exception:
        return False

    # Determine top-level widgets to scan.
    top_levels: Iterable
    if isinstance(app_or_root_widget, QtWidgets.QApplication):
        top_levels = list(app_or_root_widget.topLevelWidgets())
    else:
        # Root widget provided
        top_levels = [app_or_root_widget]

    patched_any = False

    for tlw in top_levels:
        if tlw is None:
            continue

        group_boxes = []
        if hasattr(tlw, "findChildren"):
            group_boxes = tlw.findChildren(QtWidgets.QGroupBox)
            # иногда сам tlw тоже groupbox
            if isinstance(tlw, QtWidgets.QGroupBox):
                group_boxes = [tlw] + group_boxes

        for gb in group_boxes:
            try:
                title = gb.title()
            except Exception:
                title = ""

            if not _is_target_title(title):
                continue

            edits = _pick_three_numeric_lineedits(gb)
            if len(edits) < 3:
                # Нечего патчить — но сам факт нахождения группы уже важен.
                patched_any = True
                continue

            for e in edits[:3]:
                _widen_edit(e, factor=factor)

            patched_any = True

    return patched_any

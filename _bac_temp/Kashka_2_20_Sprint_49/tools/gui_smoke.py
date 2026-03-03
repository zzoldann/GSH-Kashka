# -*- coding: utf-8 -*-
"""GUI smoke test.

Purpose:
  Catch early UI init crashes (missing methods, bad signal wiring) that a pure
  syntax check will not detect.

Rules:
  - If PySide6 is missing: exit 0 (SKIP) to avoid breaking headless setups.
  - Otherwise: create QApplication + MainWindow, show, and exit after a short delay.

Usage:
  python tools/gui_smoke.py
"""

from __future__ import annotations

import sys
import traceback


def main() -> int:
    try:
        from PySide6 import QtCore, QtWidgets  # type: ignore
    except Exception as e:
        print(f"[SKIP] PySide6 not available: {e}")
        return 0

    try:
        app = QtWidgets.QApplication.instance()
        if app is None:
            app = QtWidgets.QApplication(sys.argv)

        # Import after QApplication init.
        from kashka.ui.main_window import MainWindow

        w = MainWindow()
        w.show()

        # Auto-close quickly.
        QtCore.QTimer.singleShot(350, w.close)
        QtCore.QTimer.singleShot(450, app.quit)

        _ = app.exec()
        print("[OK] GUI smoke: window created and closed.")
        return 0
    except Exception:
        print("[FAIL] GUI smoke test crashed.")
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

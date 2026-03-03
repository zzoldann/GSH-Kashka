# -*- coding: utf-8 -*-
"""dBm -> W converter dialog (Reference menu).

Keep it simple:
- input: dBm (float)
- outputs: W and mW (read-only)
- copy buttons for quick field work
"""

from __future__ import annotations

import math

from PySide6 import QtCore, QtWidgets


class DbmToWDialog(QtWidgets.QDialog):
    def __init__(self, parent=None, i18n=None):
        super().__init__(parent)
        self._i18n = i18n

        title = (i18n.t("dbm_title") if i18n else "dBm → W")
        self.setWindowTitle(title)
        self.setModal(True)

        self._spin_dbm = QtWidgets.QDoubleSpinBox(self)
        self._spin_dbm.setRange(-200.0, 200.0)
        self._spin_dbm.setDecimals(3)
        self._spin_dbm.setSingleStep(0.5)
        self._spin_dbm.setValue(20.0)

        self._edit_w = QtWidgets.QLineEdit(self)
        self._edit_w.setReadOnly(True)
        self._edit_w.setPlaceholderText("0")

        self._edit_mw = QtWidgets.QLineEdit(self)
        self._edit_mw.setReadOnly(True)
        self._edit_mw.setPlaceholderText("0")

        form = QtWidgets.QFormLayout()
        form.addRow(self._t("dbm_lbl_dbm", "dBm:"), self._spin_dbm)
        form.addRow(self._t("dbm_lbl_w", "W:"), self._edit_w)
        form.addRow(self._t("dbm_lbl_mw", "mW:"), self._edit_mw)

        self._txt = QtWidgets.QTextEdit(self)
        self._txt.setReadOnly(True)
        self._txt.setMinimumHeight(170)
        self._txt.setPlainText(self._build_help_text())

        btn_copy_w = QtWidgets.QPushButton(self._t("dbm_btn_copy_w", "Copy W"), self)
        btn_copy_mw = QtWidgets.QPushButton(self._t("dbm_btn_copy_mw", "Copy mW"), self)
        btn_close = QtWidgets.QPushButton(self._t("dbm_btn_close", "Close"), self)
        btn_close.clicked.connect(self.accept)
        btn_copy_w.clicked.connect(lambda: self._copy_text(self._edit_w.text()))
        btn_copy_mw.clicked.connect(lambda: self._copy_text(self._edit_mw.text()))

        btns = QtWidgets.QHBoxLayout()
        btns.addStretch(1)
        btns.addWidget(btn_copy_w)
        btns.addWidget(btn_copy_mw)
        btns.addWidget(btn_close)

        root = QtWidgets.QVBoxLayout(self)
        root.addLayout(form)
        root.addWidget(self._txt)
        root.addLayout(btns)
        self.setLayout(root)

        self._spin_dbm.valueChanged.connect(self._recalc)
        QtCore.QTimer.singleShot(0, self._recalc)

    def _t(self, key: str, fallback: str) -> str:
        try:
            if self._i18n:
                return self._i18n.t(key)
        except Exception:
            pass
        return fallback

    def _build_help_text(self) -> str:
        # Keep the text deterministic and copy-paste friendly.
        return self._t(
            "dbm_help_text",
            (
                "Формула:\n"
                "Power (Watts) = 10^(dBm/10) / 1000\n\n"
                "Пояснение:\n"
                "• dBm/10 — переход от логарифмической шкалы к линейной.\n"
                "• 10^(...) — обратное логарифмическое преобразование.\n"
                "• /1000 — перевод мВт в Вт.\n\n"
                "Пример: 20 dBm → W\n"
                "1) 20/10 = 2\n"
                "2) 10^2 = 100\n"
                "3) 100 мВт\n"
                "4) 100/1000 = 0.1 Вт\n"
            ),
        )

    def _copy_text(self, text: str) -> None:
        try:
            QtWidgets.QApplication.clipboard().setText(text)
        except Exception:
            pass

    def _recalc(self) -> None:
        dbm = float(self._spin_dbm.value())
        # Power(W) = 10^(dBm/10) / 1000
        mw = math.pow(10.0, dbm / 10.0)
        w = mw / 1000.0

        # Field-friendly formatting: avoid scientific notation for usual ranges.
        def fmt(x: float) -> str:
            if not math.isfinite(x):
                return "NaN"
            if x == 0.0:
                return "0"
            if 1e-6 <= abs(x) < 1e6:
                return f"{x:.12g}"
            return f"{x:.6e}"

        self._edit_mw.setText(fmt(mw))
        self._edit_w.setText(fmt(w))

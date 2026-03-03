# -*- coding: utf-8 -*-
"""Help / reference dialog (UI).

Moved out of main_window.py to keep MainWindow smaller and reduce patch surface.

Contract:
- Parent is expected to expose: `_i18n` and `_tooltips_index()`.
- Optional: `_glossary_text()` returning a plain-text glossary.
"""
from __future__ import annotations

from typing import List

from PySide6 import QtGui, QtWidgets


class HelpCenter(QtWidgets.QDialog):
    """Multi-tab help dialog (hotkeys, tooltips, guides, glossary)."""

    def __init__(self, parent):
        super().__init__(parent)
        self._outer = parent

        self.resize(900, 700)
        self._tabs = QtWidgets.QTabWidget()

        self._tab_hotkeys = QtWidgets.QPlainTextEdit(); self._tab_hotkeys.setReadOnly(True)
        self._tab_tooltips = QtWidgets.QPlainTextEdit(); self._tab_tooltips.setReadOnly(True)
        self._tab_guides = QtWidgets.QPlainTextEdit(); self._tab_guides.setReadOnly(True)
        self._tab_glossary = QtWidgets.QPlainTextEdit(); self._tab_glossary.setReadOnly(True)

        self._tabs.addTab(self._tab_hotkeys, parent._i18n.t("help_hotkeys"))
        self._tabs.addTab(self._tab_tooltips, parent._i18n.t("help_tooltips"))
        self._tabs.addTab(self._tab_glossary, parent._i18n.t("help_glossary"))
        self._tabs.addTab(self._tab_guides, parent._i18n.t("help_guides"))

        # Quick search (Ctrl+F / F3 / Shift+F3).
        # Sprint2.20.13: Glossary. Sprint2.20.14: Tooltips too.
        self._search_wrap = QtWidgets.QWidget()
        self._search_lay = QtWidgets.QHBoxLayout(self._search_wrap)
        self._search_lay.setContentsMargins(0, 0, 0, 0)

        self._search_lbl = QtWidgets.QLabel()
        self._search_edit = QtWidgets.QLineEdit()
        self._search_btn_prev = QtWidgets.QPushButton()
        self._search_btn_next = QtWidgets.QPushButton()
        self._search_btn_clear = QtWidgets.QPushButton()

        self._search_lay.addWidget(self._search_lbl)
        self._search_lay.addWidget(self._search_edit, 1)
        self._search_lay.addWidget(self._search_btn_prev)
        self._search_lay.addWidget(self._search_btn_next)
        self._search_lay.addWidget(self._search_btn_clear)

        self._search_wrap.setVisible(False)

        self._search_edit.textChanged.connect(self._on_search_changed)
        self._search_edit.returnPressed.connect(self._on_find_next)
        self._search_btn_next.clicked.connect(self._on_find_next)
        self._search_btn_prev.clicked.connect(self._on_find_prev)
        self._search_btn_clear.clicked.connect(self._on_search_clear)

        self._tabs.currentChanged.connect(lambda _idx: self._sync_search_visibility())

        # Mini legend for units (dB/dBm/dBi).
        self._legend_box = QtWidgets.QGroupBox()
        self._legend_text = QtWidgets.QLabel()
        self._legend_text.setWordWrap(True)
        leg_lay = QtWidgets.QVBoxLayout(self._legend_box)
        leg_lay.addWidget(self._legend_text)

        # Shortcuts (dialog-scoped).
        QtGui.QShortcut(QtGui.QKeySequence.Find, self, activated=self._focus_search)
        QtGui.QShortcut(QtGui.QKeySequence.FindNext, self, activated=self._on_find_next)
        QtGui.QShortcut(QtGui.QKeySequence.FindPrevious, self, activated=self._on_find_prev)

        lay = QtWidgets.QVBoxLayout(self)
        lay.addWidget(self._search_wrap)
        lay.addWidget(self._tabs)
        lay.addWidget(self._legend_box)

        self.refresh()

    def _active_search_editor(self):
        """Return the currently searchable editor (Glossary or Tooltips)."""
        try:
            w = self._tabs.currentWidget()
            if w is self._tab_glossary:
                return self._tab_glossary
            if w is self._tab_tooltips:
                return self._tab_tooltips
        except Exception:
            return None
        return None

    def refresh(self) -> None:
        i = self._outer._i18n
        self.setWindowTitle(i.t("help_title"))

        # Tab titles (RU/EN)
        self._tabs.setTabText(0, i.t("help_hotkeys"))
        self._tabs.setTabText(1, i.t("help_tooltips"))
        self._tabs.setTabText(2, i.t("help_glossary"))
        self._tabs.setTabText(3, i.t("help_guides"))

        # Search UI (RU/EN)
        self._search_lbl.setText(i.t("help_search"))
        self._search_edit.setPlaceholderText(i.t("help_search_hint"))
        self._search_btn_next.setText(i.t("help_search_next"))
        self._search_btn_prev.setText(i.t("help_search_prev"))
        self._search_btn_clear.setText(i.t("help_search_clear"))

        # Legend (RU/EN)
        self._legend_box.setTitle(i.t("help_units_legend"))
        self._legend_text.setText(i.t("help_units_legend_text"))

        self._tab_hotkeys.setPlainText(i.t("help_hotkeys_text"))
        self._tab_guides.setPlainText(i.t("help_guide_text"))

        # Glossary (optional on parent, fallback to i18n key if present)
        try:
            if hasattr(self._outer, "_glossary_text"):
                self._tab_glossary.setPlainText(self._outer._glossary_text())
            else:
                self._tab_glossary.setPlainText(i.t("help_glossary_text"))
        except Exception:
            self._tab_glossary.setPlainText("")

        lines: List[str] = []
        for title, tip in self._outer._tooltips_index():
            if title:
                lines.append(f"{title}:\n{tip}\n")
        self._tab_tooltips.setPlainText("\n".join(lines))

        self._sync_search_visibility()

    def _sync_search_visibility(self) -> None:
        """Show search only on searchable tabs (Glossary, Tooltips)."""
        try:
            w = self._tabs.currentWidget()
            is_searchable = (w is self._tab_glossary) or (w is self._tab_tooltips)
            self._search_wrap.setVisible(bool(is_searchable))
        except Exception:
            self._search_wrap.setVisible(False)

    def _focus_search(self) -> None:
        """Focus the search input. If current tab is not searchable, jump to Glossary."""
        try:
            if self._active_search_editor() is None:
                self._tabs.setCurrentWidget(self._tab_glossary)
            self._sync_search_visibility()
            self._search_edit.setFocus()
            self._search_edit.selectAll()
        except Exception:
            pass

    def _on_search_changed(self, _text: str) -> None:
        try:
            needle = self._search_edit.text().strip()
            if not needle:
                return
            # Deterministic: always search from top on edit.
            ed = self._active_search_editor()
            if ed is None:
                return
            ed.moveCursor(QtGui.QTextCursor.Start)
            ed.find(needle)
            ed.centerCursor()
        except Exception:
            pass

    def _on_find_next(self) -> None:
        try:
            needle = self._search_edit.text().strip()
            if not needle:
                return
            ed = self._active_search_editor()
            if ed is None:
                return
            if not ed.find(needle):
                # Wrap to top.
                ed.moveCursor(QtGui.QTextCursor.Start)
                ed.find(needle)
            ed.centerCursor()
        except Exception:
            pass

    def _on_find_prev(self) -> None:
        try:
            needle = self._search_edit.text().strip()
            if not needle:
                return
            ed = self._active_search_editor()
            if ed is None:
                return
            flags = QtGui.QTextDocument.FindBackward
            if not ed.find(needle, flags):
                # Wrap to bottom.
                ed.moveCursor(QtGui.QTextCursor.End)
                ed.find(needle, flags)
            ed.centerCursor()
        except Exception:
            pass

    def _on_search_clear(self) -> None:
        try:
            self._search_edit.setText("")
            ed = self._active_search_editor()
            if ed is not None:
                ed.moveCursor(QtGui.QTextCursor.Start)
        except Exception:
            pass

    def focus_glossary(self, needle: str) -> None:
        """Switch to Glossary tab and try to highlight the first match."""
        try:
            self._tabs.setCurrentWidget(self._tab_glossary)
            self._sync_search_visibility()

            if needle:
                self._search_edit.setText(needle)
                self._tab_glossary.moveCursor(QtGui.QTextCursor.Start)
                self._tab_glossary.find(needle)
                self._tab_glossary.centerCursor()
            else:
                self._tab_glossary.moveCursor(QtGui.QTextCursor.Start)
        except Exception:
            pass

# -*- coding: utf-8 -*-
"""Menu/actions wiring for MainWindow.

Goal: isolate Qt action boilerplate from main_window.py.

Contract:
- `w` must provide slots: _open_profile, _save_profile, export_csv, export_docx,
  _export_bundle, export_plot_png, copy_plot_image, close, _reset_layout,
  _reset_view, _set_lang, _toggle_dock, _dock_preset, _toggle_transpose,
  _on_help, _on_about, run_calc, _open_dbm_to_w.
- `w` must have attributes: _transpose.
"""
from __future__ import annotations

from PySide6 import QtGui

from ..core.i18n import I18N


def build_menus_and_actions(w) -> None:
    def _resolve_slot(primary: str, *fallbacks: str):
        """Resolve a callable slot on instance/class, with fallbacks.

        Why: wiring menu actions must never crash the whole app.
        Some environments may momentarily not expose expected attributes.
        """
        for name in (primary,) + tuple(fallbacks):
            try:
                fn = getattr(w, name, None)
                if callable(fn):
                    return fn
            except Exception:
                fn = None
            try:
                cls_fn = getattr(type(w), name, None)
                if callable(cls_fn):
                    def _wrap(*_, __fn=cls_fn, __w=w):
                        return __fn(__w)
                    return _wrap
            except Exception:
                pass

        def _missing(*_):
            try:
                w.statusBar().showMessage(f"Missing slot: {primary}", 8000)
            except Exception:
                pass

        return _missing

    mb = w.menuBar()
    # Order is strict by регламент: File + Reference + View + Table + Help
    w._m_file = mb.addMenu("")
    w._m_ref = mb.addMenu("")
    w._m_view = mb.addMenu("")
    w._m_table = mb.addMenu("")
    w._m_help = mb.addMenu("")

    # File
    w._act_open = w._m_file.addAction("")
    w._act_open.triggered.connect(_resolve_slot("_open_profile", "open_profile"))

    w._act_save = w._m_file.addAction("")
    w._act_save.triggered.connect(_resolve_slot("_save_profile", "save_profile"))

    w._act_export_csv = w._m_file.addAction("")
    w._act_export_csv.triggered.connect(_resolve_slot("export_csv"))
    w._act_export_csv.setShortcut(QtGui.QKeySequence("Ctrl+E"))

    w._act_export_docx = w._m_file.addAction("")
    w._act_export_docx.triggered.connect(_resolve_slot("export_docx"))
    w._act_export_docx.setShortcut(QtGui.QKeySequence("Ctrl+D"))

    w._m_file.addSeparator()

    w._act_bundle = w._m_file.addAction("")
    w._act_bundle.triggered.connect(_resolve_slot("_export_bundle", "export_bundle"))

    w._act_plot_png = w._m_file.addAction("")
    w._act_plot_png.triggered.connect(_resolve_slot("export_plot_png"))

    w._act_plot_copy = w._m_file.addAction("")
    w._act_plot_copy.triggered.connect(_resolve_slot("copy_plot_image"))

    w._m_file.addSeparator()

    w._act_exit = w._m_file.addAction("")
    w._act_exit.triggered.connect(w.close)

    # Reference (Справочник)
    w._act_dbm_to_w = w._m_ref.addAction("")
    w._act_dbm_to_w.triggered.connect(_resolve_slot("_open_dbm_to_w", "open_dbm_to_w"))

    # View
    w._act_reset_layout = w._m_view.addAction("")
    w._act_reset_layout.triggered.connect(_resolve_slot("_reset_layout", "reset_layout"))

    w._act_reset_view = w._m_view.addAction("")
    w._act_reset_view.triggered.connect(_resolve_slot("_reset_view", "reset_view"))

    w._m_view.addSeparator()

    # Plot submenu (moved from left panel)
    w._m_plot = w._m_view.addMenu("")
    w._act_view_hmax = w._m_plot.addAction("")
    w._act_view_hmax.triggered.connect(_resolve_slot("_view_set_plot_hmax", "view_set_plot_hmax"))
    w._act_view_hstep = w._m_plot.addAction("")
    w._act_view_hstep.triggered.connect(_resolve_slot("_view_set_plot_hstep", "view_set_plot_hstep"))
    w._act_view_xmax = w._m_plot.addAction("")
    w._act_view_xmax.triggered.connect(_resolve_slot("_view_set_plot_xmax", "view_set_plot_xmax"))

    w._m_view.addSeparator()

    w._m_lang = w._m_view.addMenu("")

    w._act_ru = w._m_lang.addAction("")
    w._act_ru.setCheckable(True)

    w._act_en = w._m_lang.addAction("")
    w._act_en.setCheckable(True)

    grp = QtGui.QActionGroup(w)
    grp.setExclusive(True)
    grp.addAction(w._act_ru)
    grp.addAction(w._act_en)

    w._act_ru.triggered.connect(lambda: _resolve_slot("_set_lang", "set_lang")(I18N.RU))
    w._act_en.triggered.connect(lambda: _resolve_slot("_set_lang", "set_lang")(I18N.EN))

    # Table
    w._act_toggle_dock = w._m_table.addAction("")
    w._act_toggle_dock.setCheckable(True)
    w._act_toggle_dock.setChecked(True)
    w._act_toggle_dock.triggered.connect(_resolve_slot("_toggle_dock", "toggle_dock"))

    w._m_table.addSeparator()

    w._m_dock = w._m_table.addMenu("")
    w._act_dock_right = w._m_dock.addAction("")
    w._act_dock_right.triggered.connect(lambda: _resolve_slot("_dock_preset", "dock_preset")("right"))

    w._act_dock_bottom = w._m_dock.addAction("")
    w._act_dock_bottom.triggered.connect(lambda: _resolve_slot("_dock_preset", "dock_preset")("bottom"))

    w._act_dock_left = w._m_dock.addAction("")
    w._act_dock_left.triggered.connect(lambda: _resolve_slot("_dock_preset", "dock_preset")("left"))

    w._act_dock_top = w._m_dock.addAction("")
    w._act_dock_top.triggered.connect(lambda: _resolve_slot("_dock_preset", "dock_preset")("top"))

    w._m_dock.addSeparator()

    w._act_transpose = w._m_dock.addAction("")
    w._act_transpose.setCheckable(True)
    w._act_transpose.setChecked(bool(getattr(w, "_transpose", False)))
    w._act_transpose.triggered.connect(_resolve_slot("_toggle_transpose", "toggle_transpose"))

    # Help
    w._act_help = w._m_help.addAction("")
    w._act_help.triggered.connect(_resolve_slot("_on_help", "on_help"))

    w._act_about = w._m_help.addAction("")
    w._act_about.triggered.connect(_resolve_slot("_on_about", "on_about"))

    # Hotkeys
    QtGui.QShortcut(QtGui.QKeySequence("Ctrl+Q"), w, activated=w.close)
    # Ctrl+R must never crash startup: resolve slot safely (instance/class fallback).
    QtGui.QShortcut(QtGui.QKeySequence("Ctrl+R"), w, activated=_resolve_slot("run_calc"))
    QtGui.QShortcut(QtGui.QKeySequence("Ctrl+E"), w, activated=_resolve_slot("export_csv"))
    QtGui.QShortcut(QtGui.QKeySequence("Ctrl+D"), w, activated=_resolve_slot("export_docx"))
    QtGui.QShortcut(QtGui.QKeySequence("Ctrl+P"), w, activated=_resolve_slot("_export_bundle", "export_bundle"))
    QtGui.QShortcut(QtGui.QKeySequence("Ctrl+G"), w, activated=_resolve_slot("export_plot_png"))
    QtGui.QShortcut(QtGui.QKeySequence("Ctrl+Shift+C"), w, activated=_resolve_slot("copy_plot_image"))
    QtGui.QShortcut(QtGui.QKeySequence("Ctrl+0"), w, activated=_resolve_slot("_reset_view", "reset_view"))
    QtGui.QShortcut(QtGui.QKeySequence("Ctrl+T"), w, activated=lambda: w._act_toggle_dock.trigger())
    QtGui.QShortcut(QtGui.QKeySequence("Ctrl+W"), w, activated=lambda: w._act_transpose.trigger())
    QtGui.QShortcut(QtGui.QKeySequence("Ctrl+O"), w, activated=_resolve_slot("_open_profile", "open_profile"))
    QtGui.QShortcut(QtGui.QKeySequence("Ctrl+S"), w, activated=_resolve_slot("_save_profile", "save_profile"))
    QtGui.QShortcut(QtGui.QKeySequence("Ctrl+Shift+0"), w, activated=_resolve_slot("_reset_layout", "reset_layout"))
    QtGui.QShortcut(QtGui.QKeySequence("Ctrl+1"), w, activated=lambda: _resolve_slot("_set_lang", "set_lang")(I18N.RU))
    QtGui.QShortcut(QtGui.QKeySequence("Ctrl+2"), w, activated=lambda: _resolve_slot("_set_lang", "set_lang")(I18N.EN))

# FIXPACK Sprint2.20.49_fix6 VIEW_MENU_V1
import os
from pathlib import Path

def _log(line: str):
    try:
        d = os.environ.get("KASHKA_FIXPACK_LOGS_DIR") or r"C:\PROJECTS\Kashka\_logs"
        Path(d).mkdir(parents=True, exist_ok=True)
        p = Path(d) / "fixpack_ui_view_menu_latest.log"
        prev = p.read_text(encoding="utf-8", errors="ignore") if p.exists() else ""
        p.write_text(prev + line + "\n", encoding="utf-8")
    except Exception:
        pass

def _mw():
    from PySide6 import QtWidgets
    app = QtWidgets.QApplication.instance()
    if not app:
        return None
    wins = [w for w in app.topLevelWidgets() if isinstance(w, QtWidgets.QMainWindow)]
    return wins[0] if wins else None

def _find_nav():
    from PySide6 import QtWidgets
    app = QtWidgets.QApplication.instance()
    if not app:
        return None
    want = ["пресеты", "трасса", "радиолиния", "порог", "запас"]
    for tb in app.allWidgets():
        if isinstance(tb, QtWidgets.QToolBox):
            hits = sum(1 for i in range(tb.count()) for k in want if k in (tb.itemText(i) or "").lower())
            if hits >= 2:
                return tb
    for tw in app.allWidgets():
        if isinstance(tw, QtWidgets.QTabWidget):
            hits = sum(1 for i in range(tw.count()) for k in want if k in (tw.tabText(i) or "").lower())
            if hits >= 2:
                return tw
    return None

def _disable_hscroll(rootw):
    from PySide6 import QtWidgets, QtCore
    if rootw is None:
        return
    for sa in rootw.findChildren(QtWidgets.QScrollArea):
        sa.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        sa.setWidgetResizable(True)

def _clamp_inputs(rootw, maxw: int):
    from PySide6 import QtWidgets
    if rootw is None:
        return
    for cls in (QtWidgets.QLineEdit, QtWidgets.QComboBox, QtWidgets.QSpinBox, QtWidgets.QDoubleSpinBox):
        for w in rootw.findChildren(cls):
            try:
                w.setMaximumWidth(maxw)
                sp = w.sizePolicy()
                sp.setHorizontalPolicy(QtWidgets.QSizePolicy.Policy.Expanding)
                w.setSizePolicy(sp)
            except Exception:
                pass
    for lb in rootw.findChildren(QtWidgets.QLabel):
        try:
            lb.setWordWrap(True)
        except Exception:
            pass

def _apply_leftpanel_ratio(ratio: float):
    try:
        mw = _mw()
        nav = _find_nav()
        if mw is None or nav is None:
            _log("[LEFT] mw/nav not found")
            return
        mw_w = max(600, mw.width())
        target = int(mw_w * float(ratio))
        target = max(220, min(520, target))
        nav.setMinimumWidth(max(200, int(target * 0.85)))
        nav.setMaximumWidth(target)
        nav.updateGeometry()
        _disable_hscroll(nav)
        _clamp_inputs(nav, maxw=max(160, target - 60))
        _log(f"[LEFT] applied ratio={ratio} min={nav.minimumWidth()} max={nav.maximumWidth()} target={target} mw={mw_w}")
    except Exception as e:
        _log("[LEFT] error: " + repr(e))

def _toggle_leftpanel():
    try:
        nav = _find_nav()
        if nav is None:
            _log("[LEFT] nav not found")
            return
        nav.setVisible(not nav.isVisible())
        _log("[LEFT] visible=" + str(nav.isVisible()))
    except Exception as e:
        _log("[LEFT] toggle error: " + repr(e))

def _reset_panels():
    try:
        nav = _find_nav()
        if nav is not None:
            nav.setMaximumWidth(16777215)
            nav.setMinimumWidth(0)
            nav.updateGeometry()
        _apply_leftpanel_ratio(0.26)
        _log("[RESET] done")
    except Exception as e:
        _log("[RESET] error: " + repr(e))

def _dump_panels():
    try:
        from PySide6 import QtWidgets
        mw = _mw()
        nav = _find_nav()
        _log("[DUMP] mainwindow=" + (mw.__class__.__name__ if mw else "None"))
        _log("[DUMP] nav=" + (nav.__class__.__name__ if nav else "None"))
        if nav:
            _log(f"[DUMP] nav visible={nav.isVisible()} min={nav.minimumWidth()} max={nav.maximumWidth()} w={nav.width()} h={nav.height()}")
            sas = nav.findChildren(QtWidgets.QScrollArea)
            _log(f"[DUMP] nav ScrollArea count={len(sas)}")
    except Exception as e:
        _log("[DUMP] error: " + repr(e))

def _ensure_menu():
    try:
        mw = _mw()
        if mw is None:
            return
        mb = mw.menuBar()
        if mb is None:
            return

        view_menu = None
        for a in mb.actions():
            try:
                if (a.text() or "").strip().lower() == "вид":
                    view_menu = a.menu()
                    break
            except Exception:
                pass
        if view_menu is None:
            view_menu = mb.addMenu("Вид")
            _log("[MENU] created 'Вид'")

        if view_menu.property("fixpack_view_menu_installed") is True:
            return

        def add_action(text, fn):
            act = view_menu.addAction(text)
            act.triggered.connect(fn)
            return act

        view_menu.addSeparator()
        add_action("Показать/скрыть левую панель", _toggle_leftpanel)
        add_action("Сжать левую панель (-25%)", lambda: _apply_leftpanel_ratio(0.26))
        add_action("Расширить левую панель (+25%)", lambda: _apply_leftpanel_ratio(0.34))
        add_action("Сбросить ширины панелей", _reset_panels)
        view_menu.addSeparator()
        add_action("Отключить горизонтальный скролл (левая панель)", lambda: _disable_hscroll(_find_nav()))
        add_action("Ограничить ширину полей ввода (левая панель)", lambda: _clamp_inputs(_find_nav(), 240))
        view_menu.addSeparator()
        add_action("Диагностика: Дамп панелей (лог)", _dump_panels)

        view_menu.setProperty("fixpack_view_menu_installed", True)
        _log("[MENU] installed actions in 'Вид'")
    except Exception as e:
        _log("[MENU] error: " + repr(e))

def install():
    try:
        from PySide6 import QtCore
        for ms in (0, 300, 1200, 3000):
            QtCore.QTimer.singleShot(ms, _ensure_menu)
    except Exception:
        pass

# FIXPACK Sprint2.20.49_fix11 VIEW_MENU_V2
import os
from pathlib import Path
def _log(s):
    try:
        d=os.environ.get('KASHKA_FIXPACK_LOGS_DIR') or r'C:\PROJECTS\Kashka\_logs'
        Path(d).mkdir(parents=True, exist_ok=True)
        p=Path(d)/'fixpack_ui_view_menu_latest.log'
        prev=p.read_text(encoding='utf-8', errors='ignore') if p.exists() else ''
        p.write_text(prev+s+'\n', encoding='utf-8')
    except Exception:
        pass
def _mw():
    from PySide6 import QtWidgets
    app=QtWidgets.QApplication.instance()
    wins=[w for w in app.topLevelWidgets() if isinstance(w, QtWidgets.QMainWindow)] if app else []
    return wins[0] if wins else None
def _split():
    from PySide6 import QtWidgets
    mw=_mw()
    if not mw: return None
    cw=mw.centralWidget()
    if cw:
        for sp in cw.findChildren(QtWidgets.QSplitter):
            try:
                if sp.orientation()==QtWidgets.Qt.Orientation.Horizontal and sp.count()>=2:
                    return sp
            except Exception:
                pass
    return None
def _set(r):
    sp=_split()
    if not sp: _log('[SPLIT] not found'); return
    total=max(600, sp.width())
    lw=int(max(200, min(total-200, total*float(r))))
    sp.setSizes([lw, max(200,total-lw)])
    _log(f'[SPLIT] ratio={r} sizes={sp.sizes()}')
def _toggle():
    sp=_split()
    if not sp: return
    w=sp.widget(0)
    w.setVisible(not w.isVisible())
    _log('[SPLIT] left visible=' + str(w.isVisible()))
def _dump():
    sp=_split()
    if not sp: _log('[DUMP] splitter none'); return
    _log('[DUMP] sizes=' + str(sp.sizes()) + ' w=' + str(sp.width()))
def _ensure_menu():
    mw=_mw()
    if not mw: return
    mb=mw.menuBar()
    view=None
    for a in mb.actions():
        if (a.text() or '').strip().lower()=='вид':
            view=a.menu(); break
    if view is None:
        view=mb.addMenu('Вид'); _log('[MENU] created')
    if view.property('fixpack_view_menu_v2') is True: return
    def add(t, fn):
        act=view.addAction(t); act.triggered.connect(fn); return act
    add('Показать/скрыть левую панель', _toggle)
    add('Левая панель: узко (25%)', lambda: _set(0.25))
    add('Левая панель: нормально (32%)', lambda: _set(0.32))
    add('Левая панель: широко (40%)', lambda: _set(0.40))
    add('Диагностика: Дамп Splitter (лог)', _dump)
    view.setProperty('fixpack_view_menu_v2', True)
    _set(0.25)
def install():
    try:
        from PySide6 import QtCore
        for ms in (0,250,800,2000):
            QtCore.QTimer.singleShot(ms, _ensure_menu)
    except Exception:
        pass

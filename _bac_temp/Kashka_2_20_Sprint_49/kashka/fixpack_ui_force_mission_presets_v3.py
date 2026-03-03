# FIXPACK Sprint2.20.49_fix11 PRESETS_FORCE_V3
import os
from pathlib import Path
PRESETS=['PRIZMA_1G1_default_300_GFSK','PRIZMA_1G1_10ch_300_GFSK']
def _log(s):
    try:
        d=os.environ.get('KASHKA_FIXPACK_LOGS_DIR') or r'C:\PROJECTS\Kashka\_logs'
        Path(d).mkdir(parents=True, exist_ok=True)
        p=Path(d)/'fixpack_ui_presets_latest.log'
        prev=p.read_text(encoding='utf-8', errors='ignore') if p.exists() else ''
        p.write_text(prev+s+'\n', encoding='utf-8')
    except Exception:
        pass
def _page():
    from PySide6 import QtWidgets
    app=QtWidgets.QApplication.instance()
    if not app: return None
    for tb in app.allWidgets():
        if isinstance(tb, QtWidgets.QToolBox):
            for i in range(tb.count()):
                if 'пресеты миссии' in (tb.itemText(i) or '').lower():
                    return tb.widget(i)
    return None
def _ensure():
    from PySide6 import QtWidgets
    page=_page()
    if not page: _log('[PRESET] page not found'); return
    cb=None
    for w in page.findChildren(QtWidgets.QComboBox):
        if (w.objectName() or '')=='fixpack_preset_combo':
            cb=w; break
    if cb is None:
        cb=QtWidgets.QComboBox(); cb.setObjectName('fixpack_preset_combo')
        lay=page.layout()
        if lay:
            lay.addWidget(QtWidgets.QLabel('Пресет'))
            lay.addWidget(cb)
        _log('[PRESET] created combobox')
    exist=set(cb.itemText(i) for i in range(cb.count()))
    add=0
    for n in PRESETS:
        if n not in exist: cb.addItem(n); add+=1
    _log('[PRESET] added=' + str(add))
def install():
    try:
        from PySide6 import QtCore
        for ms in (0,300,900,2000):
            QtCore.QTimer.singleShot(ms, _ensure)
    except Exception:
        pass

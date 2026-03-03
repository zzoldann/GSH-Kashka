# FIXPACK Sprint2.20.49_fix4 UI_PROBE_V1
import os
from pathlib import Path
def _log(line):
    try:
        d=os.environ.get('KASHKA_FIXPACK_LOGS_DIR') or r'C:\PROJECTS\Kashka\_logs'
        Path(d).mkdir(parents=True, exist_ok=True)
        p=Path(d)/'fixpack_ui_probe_latest.log'
        prev=p.read_text(encoding='utf-8', errors='ignore') if p.exists() else ''
        p.write_text(prev+line+'\n', encoding='utf-8')
    except Exception: pass
def _dump(tag='BOOT'):
    try:
        from PySide6 import QtWidgets
        app=QtWidgets.QApplication.instance()
        if not app: _log(f'[{tag}] no QApplication'); return
        wins=[w for w in app.topLevelWidgets() if isinstance(w, QtWidgets.QMainWindow)]
        mw=wins[0] if wins else None
        _log(f'[{tag}] mainwindow={mw.__class__.__name__ if mw else None}')
        btns=[w for w in app.allWidgets() if isinstance(w, QtWidgets.QPushButton)]
        _log(f'[{tag}] QPushButton count={len(btns)}')
        for b in btns[:120]:
            try: _log(f"[{tag}] BTN text='{(b.text() or '').strip()}' obj='{b.objectName()}' enabled={b.isEnabled()}")
            except Exception: pass
        acts=[]
        for w in app.allWidgets():
            try: acts.extend(list(w.actions()))
            except Exception: pass
        _log(f'[{tag}] QAction count={len(acts)}')
        for a in acts[:180]:
            try: _log(f"[{tag}] ACT text='{(a.text() or '').strip()}' enabled={a.isEnabled()}")
            except Exception: pass
    except Exception as e:
        _log(f'[{tag}] probe error: {repr(e)}')
def install():
    try:
        from PySide6 import QtCore
        for ms,tag in [(300,'T300'),(1200,'T1200'),(3000,'T3000'),(7000,'T7000')]:
            QtCore.QTimer.singleShot(ms, lambda t=tag: _dump(t))
    except Exception: pass

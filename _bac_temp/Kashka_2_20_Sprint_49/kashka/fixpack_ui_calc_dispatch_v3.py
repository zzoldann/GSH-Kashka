# FIXPACK Sprint2.20.49_fix4 CALC_DISPATCH_V3
import os
from pathlib import Path
def _log(msg):
    try:
        d=os.environ.get('KASHKA_FIXPACK_LOGS_DIR') or r'C:\PROJECTS\Kashka\_logs'
        Path(d).mkdir(parents=True, exist_ok=True)
        p=Path(d)/'fixpack_ui_hooks_latest.log'
        prev=p.read_text(encoding='utf-8', errors='ignore') if p.exists() else ''
        p.write_text(prev+msg+'\n', encoding='utf-8')
    except Exception: pass
def _match(s):
    s=(s or '').strip().lower()
    return ('СЂР°СЃС‡РµС‚' in s) or ('СЂР°СЃС‡С‘С‚' in s) or ('calculate' in s) or (s=='calc')
def _bind():
    try:
        from PySide6 import QtWidgets
        app=QtWidgets.QApplication.instance()
        if not app: return
        acts=[]
        for w in app.allWidgets():
            try: acts.extend(list(w.actions()))
            except Exception: pass
        calc_actions=[a for a in acts if _match(getattr(a,'text',lambda:'' )())]
        btns=[w for w in app.allWidgets() if isinstance(w, QtWidgets.QPushButton)]
        targets=[b for b in btns if _match(b.text())]
        bound=0
        for b in targets:
            if b.property('fixpack_calc_bound') is True: continue
            def handler():
                for a in calc_actions:
                    try: a.trigger(); _log('[CALC] QAction.trigger() executed'); return
                    except Exception: pass
                win=b.window()
                for nm in ('on_calc_clicked','on_calculate','calculate','do_calc','do_calculate','run_calc','run_calculation','compute','recalc','recalculate'):
                    try:
                        if hasattr(win,nm) and callable(getattr(win,nm)):
                            getattr(win,nm)(); _log('[CALC] called window.'+nm); return
                    except Exception: pass
                _log('[CALC] no action/method matched')
            try:
                b.clicked.connect(handler)
                b.setProperty('fixpack_calc_bound', True)
                bound += 1
            except Exception as e:
                _log('[CALC] bind error: '+repr(e))
        _log(f'[CALC] buttons_found={len(targets)} bound_now={bound} actions_matched={len(calc_actions)}')
    except Exception as e:
        _log('[CALC] outer error: '+repr(e))
def install():
    try:
        from PySide6 import QtCore
        start=QtCore.QElapsedTimer(); start.start()
        t=QtCore.QTimer(); t.setInterval(500)
        def tick():
            _bind()
            if start.elapsed()>20000: t.stop()
        t.timeout.connect(tick); t.start(); _bind()
    except Exception: pass

# FIXPACK Sprint2.20.49_fix3 UI_HOOKS_V2
import os
from pathlib import Path

def _log(msg):
    try:
        d=os.environ.get("KASHKA_FIXPACK_LOGS_DIR") or r"C:\PROJECTS\Kashka\_logs"
        Path(d).mkdir(parents=True, exist_ok=True)
        p=Path(d)/"fixpack_ui_hooks_latest.log"
        p.write_text((p.read_text(encoding="utf-8", errors="ignore") if p.exists() else "") + msg + "\n", encoding="utf-8")
    except Exception:
        pass

def _bind_once():
    try:
        from PySide6 import QtWidgets
        app=QtWidgets.QApplication.instance()
        if not app:
            _log("[CALC] no QApplication"); return
        # Actions pool
        actions=[]
        for w in app.allWidgets():
            try: actions.extend(list(w.actions()))
            except Exception: pass
        def am(a):
            try:
                t=(a.text() or "").lower()
                return ("расчет" in t) or ("расчёт" in t) or ("calculate" in t) or (t.strip()=="calc")
            except Exception: return False
        calc_actions=[a for a in actions if am(a)]

        # Buttons pool
        btns=[w for w in app.allWidgets() if isinstance(w, QtWidgets.QPushButton)]
        targets=[]
        for b in btns:
            try:
                t=(b.text() or "").strip().lower()
                if ("расчет" in t) or ("расч" in t) or ("calculate" in t) or (t=="calc"):
                    targets.append(b)
            except Exception: pass

        bound=0
        for b in targets:
            try:
                if b.property("fixpack_calc_bound") is True:
                    continue
                def handler():
                    try:
                        for a in calc_actions:
                            try:
                                a.trigger()
                                _log("[CALC] QAction.trigger() executed")
                                return
                            except Exception:
                                pass
                        win=b.window()
                        cand=("on_calc_clicked","on_calculate","calculate","do_calc","do_calculate","run_calc","run_calculation","compute","recalc","recalculate")
                        for nm in cand:
                            if hasattr(win,nm) and callable(getattr(win,nm)):
                                getattr(win,nm)()
                                _log("[CALC] called window."+nm)
                                return
                        _log("[CALC] no action/method matched")
                    except Exception as e:
                        _log("[CALC] handler error: "+repr(e))
                b.clicked.connect(handler)
                b.setProperty("fixpack_calc_bound", True)
                bound+=1
            except Exception as e:
                _log("[CALC] bind error: "+repr(e))
        _log(f"[CALC] buttons_found={len(targets)} bound_now={bound} actions_matched={len(calc_actions)}")
    except Exception as e:
        _log("[CALC] outer error: "+repr(e))

def install():
    try:
        from PySide6 import QtCore
        for ms in (0,250,900,2000):
            QtCore.QTimer.singleShot(ms,_bind_once)
    except Exception:
        pass

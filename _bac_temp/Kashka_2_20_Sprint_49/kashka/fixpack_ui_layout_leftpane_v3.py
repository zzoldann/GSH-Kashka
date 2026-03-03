# FIXPACK Sprint2.20.49_fix3 LEFTPANE_V3
import os
from pathlib import Path

def _log(msg):
    try:
        d=os.environ.get("KASHKA_FIXPACK_LOGS_DIR") or r"C:\PROJECTS\Kashka\_logs"
        Path(d).mkdir(parents=True, exist_ok=True)
        p=Path(d)/"fixpack_ui_leftpane_latest.log"
        p.write_text((p.read_text(encoding="utf-8", errors="ignore") if p.exists() else "") + msg + "\n", encoding="utf-8")
    except Exception:
        pass

def _count_inputs(w):
    try:
        from PySide6 import QtWidgets
        cnt=0
        for cls in (QtWidgets.QLineEdit,QtWidgets.QComboBox,QtWidgets.QSpinBox,QtWidgets.QDoubleSpinBox,QtWidgets.QCheckBox):
            cnt += len(w.findChildren(cls))
        return cnt
    except Exception:
        return 0

def _tune_splitter():
    try:
        from PySide6 import QtWidgets, QtCore
        app=QtWidgets.QApplication.instance()
        if not app: return False
        wins=[w for w in app.topLevelWidgets() if isinstance(w, QtWidgets.QMainWindow)]
        root=wins[0] if wins else None
        splitters=[]
        if root and root.centralWidget():
            splitters=root.centralWidget().findChildren(QtWidgets.QSplitter)
        if not splitters:
            splitters=[w for w in app.allWidgets() if isinstance(w, QtWidgets.QSplitter)]
        best=None; best_score=-1; best_idx=0
        for sp in splitters:
            try:
                if sp.orientation()!=QtCore.Qt.Orientation.Horizontal: continue
                sizes=sp.sizes()
                if len(sizes)<2 or sum(sizes)<=0: continue
                w0,w1=sp.widget(0),sp.widget(1)
                if not w0 or not w1: continue
                c0,c1=_count_inputs(w0),_count_inputs(w1)
                score=(c0+c1)*1000+sum(sizes)
                if score>best_score:
                    best_score=score; best=sp; best_idx=0 if c0>=c1 else 1
            except Exception:
                continue
        if not best:
            _log("[LEFTPANE] splitter: none"); return False
        sizes=best.sizes(); i=best_idx; j=1-i
        oi,oj=sizes[i],sizes[j]
        ni=max(50,int(oi*0.75)); delta=oi-ni
        sizes[i]=ni; sizes[j]=oj+max(0,delta)
        best.setSizes(sizes)
        _log(f"[LEFTPANE] splitter tuned idx={i} {oi}->{sizes[i]} other {oj}->{sizes[j]}")
        return True
    except Exception as e:
        _log("[LEFTPANE] splitter error: "+repr(e))
        return False

def _tune_dock():
    try:
        from PySide6 import QtWidgets, QtCore
        app=QtWidgets.QApplication.instance()
        if not app: return False
        wins=[w for w in app.topLevelWidgets() if isinstance(w, QtWidgets.QMainWindow)]
        mw=wins[0] if wins else None
        if mw is None:
            return False
        docks=mw.findChildren(QtWidgets.QDockWidget)
        if not docks:
            _log("[LEFTPANE] dock: none"); return False
        # pick dock with max inputs in its widget
        best=None; best_cnt=-1
        for d in docks:
            w=d.widget()
            if w is None: continue
            c=_count_inputs(w)
            if c>best_cnt:
                best_cnt=c; best=d
        if best is None:
            return False
        # try resizeDocks if available
        try:
            old = best.width()
            new = max(120, int(old*0.75))
            mw.resizeDocks([best],[new], QtCore.Qt.Orientation.Horizontal)
            _log(f"[LEFTPANE] dock tuned {old}->{new} inputs={best_cnt}")
            return True
        except Exception:
            return False
    except Exception as e:
        _log("[LEFTPANE] dock error: "+repr(e))
        return False

def _tune():
    ok1=_tune_splitter()
    ok2=_tune_dock()
    if not ok1 and not ok2:
        _log("[LEFTPANE] no tune applied")

def install():
    try:
        from PySide6 import QtCore
        for ms in (0,200,800,2000):
            QtCore.QTimer.singleShot(ms,_tune)
    except Exception:
        pass

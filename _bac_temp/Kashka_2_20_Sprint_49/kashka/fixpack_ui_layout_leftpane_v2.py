# FIXPACK Sprint2.20.49_fix3 LEFTPANE_V2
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
def _tune():
    try:
        from PySide6 import QtWidgets, QtCore
        app=QtWidgets.QApplication.instance()
        if not app: return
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
            _log("[LEFTPANE] no suitable splitter"); return
        sizes=best.sizes(); i=best_idx; j=1-i
        oi,oj=sizes[i],sizes[j]
        ni=max(50,int(oi*0.75)); delta=oi-ni
        sizes[i]=ni; sizes[j]=oj+max(0,delta)
        best.setSizes(sizes)
        _log(f"[LEFTPANE] tuned idx={i} {oi}->{sizes[i]} other {oj}->{sizes[j]}")
    except Exception as e:
        _log("[LEFTPANE] error: "+repr(e))
def install():
    try:
        from PySide6 import QtCore
        for ms in (0,200,800,2000):
            QtCore.QTimer.singleShot(ms,_tune)
    except Exception:
        pass

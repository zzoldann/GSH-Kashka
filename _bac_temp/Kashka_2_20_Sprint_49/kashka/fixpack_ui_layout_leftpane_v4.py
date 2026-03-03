# FIXPACK Sprint2.20.49_fix4 LEFTPANE_V4
import os
from pathlib import Path
def _log(msg):
    try:
        d=os.environ.get('KASHKA_FIXPACK_LOGS_DIR') or r'C:\PROJECTS\Kashka\_logs'
        Path(d).mkdir(parents=True, exist_ok=True)
        p=Path(d)/'fixpack_ui_leftpane_latest.log'
        prev=p.read_text(encoding='utf-8', errors='ignore') if p.exists() else ''
        p.write_text(prev+msg+'\n', encoding='utf-8')
    except Exception: pass
def _count_inputs(w):
    try:
        from PySide6 import QtWidgets
        cnt=0
        for cls in (QtWidgets.QLineEdit,QtWidgets.QComboBox,QtWidgets.QSpinBox,QtWidgets.QDoubleSpinBox,QtWidgets.QCheckBox):
            cnt += len(w.findChildren(cls))
        return cnt
    except Exception: return 0
def _mw():
    try:
        from PySide6 import QtWidgets
        app=QtWidgets.QApplication.instance()
        if not app: return None
        wins=[w for w in app.topLevelWidgets() if isinstance(w, QtWidgets.QMainWindow)]
        return wins[0] if wins else None
    except Exception: return None
def _tune():
    try:
        from PySide6 import QtWidgets, QtCore
        app=QtWidgets.QApplication.instance()
        if not app: return
        mw=_mw()
        # splitter
        splitters=[]
        if mw and mw.centralWidget():
            splitters=mw.centralWidget().findChildren(QtWidgets.QSplitter)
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
            except Exception: continue
        if best:
            sizes=best.sizes(); i=best_idx; j=1-i
            oi,oj=sizes[i],sizes[j]
            ni=max(80,int(oi*0.75)); delta=oi-ni
            sizes[i]=ni; sizes[j]=oj+max(0,delta)
            best.setSizes(sizes)
            _log(f'[LEFTPANE] splitter tuned idx={i} {oi}->{sizes[i]} other {oj}->{sizes[j]}'); return
        # dock
        if mw:
            docks=mw.findChildren(QtWidgets.QDockWidget)
            if docks:
                bd=None; bc=-1
                for d in docks:
                    w=d.widget()
                    if w is None: continue
                    c=_count_inputs(w)
                    if c>bc: bc=c; bd=d
                if bd:
                    old=bd.width(); new=max(120,int(old*0.75))
                    try:
                        mw.resizeDocks([bd],[new], QtCore.Qt.Orientation.Horizontal)
                        _log(f'[LEFTPANE] dock tuned {old}->{new} inputs={bc}'); return
                    except Exception: pass
        # panel maxwidth
        if mw and mw.centralWidget():
            cw=mw.centralWidget()
            cands=[]
            for w in cw.findChildren(QtWidgets.QWidget):
                c=_count_inputs(w)
                if c>=10: cands.append((c,w))
            if cands:
                cands.sort(key=lambda x:-x[0])
                top=cands[:20]
                best=None; bx=10**9; bc=0
                for c,w in top:
                    try:
                        gx=w.mapToGlobal(w.rect().topLeft()).x()
                        if gx<bx: bx=gx; best=w; bc=c
                    except Exception: pass
                if best and best.width()>0:
                    old=best.width(); new=max(120,int(old*0.75))
                    best.setMinimumWidth(0); best.setMaximumWidth(new); best.updateGeometry()
                    _log(f'[LEFTPANE] panel maxWidth tuned {old}->{new} inputs={bc} gx={bx}'); return
        _log('[LEFTPANE] no tune applied')
    except Exception as e:
        _log('[LEFTPANE] error: '+repr(e))
def install():
    try:
        from PySide6 import QtCore
        start=QtCore.QElapsedTimer(); start.start()
        t=QtCore.QTimer(); t.setInterval(500)
        def tick():
            _tune()
            if start.elapsed()>20000: t.stop()
        t.timeout.connect(tick); t.start(); _tune()
    except Exception: pass

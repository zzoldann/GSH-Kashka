#!/usr/bin/env python3
import argparse, os, sys, shutil, datetime, subprocess
from pathlib import Path

def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()+"Z"

def log(msg, fp):
    fp.write(msg+"\n"); fp.flush()

def stamp():
    return datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

def backup(path: Path, backups_dir: Path, fp):
    backups_dir.mkdir(parents=True, exist_ok=True)
    b = backups_dir / (path.name + "." + stamp() + ".bak")
    shutil.copy2(path, b)
    log(f"[BKUP] {path} -> {b}", fp)
    return b

def find_text_hits(sp: Path, needle: str):
    hits=[]
    for p in sp.rglob("*"):
        if not p.is_file():
            continue
        if p.suffix.lower() not in [".pth",".py",".txt",".cfg",".ini",".egg-link"] and p.name not in ["easy-install.pth","sitecustomize.py","usercustomize.py"]:
            continue
        try:
            txt = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        if needle in txt:
            hits.append(p)
    return hits

def sanitize_pth_file(p: Path, sprint: str, backups_dir: Path, fp):
    try:
        lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()
    except Exception:
        return 0
    if not any("Kashka_2_20_Sprint_" in ln for ln in lines):
        return 0
    new=[]
    removed=0
    for ln in lines:
        if "Kashka_2_20_Sprint_" in ln and ln.strip() and ln.strip()!=sprint:
            removed += 1
            continue
        new.append(ln)
    if removed:
        backup(p, backups_dir, fp)
        p.write_text("\n".join(new).rstrip()+"\n", encoding="utf-8")
        log(f"[OK] sanitized {p.name} removed={removed}", fp)
    return removed

def sanitize_egg_link(e: Path, sprint: str, backups_dir: Path, fp):
    try:
        lines = e.read_text(encoding="utf-8", errors="ignore").splitlines()
    except Exception:
        return False
    blob="\n".join(lines)
    if "Kashka_2_20_Sprint_" not in blob:
        return False
    if not lines:
        return False
    if lines[0].strip() != sprint:
        backup(e, backups_dir, fp)
        lines[0]=sprint
        e.write_text("\n".join(lines).rstrip()+"\n", encoding="utf-8")
        log(f"[OK] rewired egg-link {e.name} -> {sprint}", fp)
        return True
    return False

def install_customizers(sp: Path, fp):
    code = """# FIXPACK Sprint2.20.49_fix12 ENFORCE
import os, sys
from pathlib import Path
def _log(line: str):
    try:
        d = os.environ.get("KASHKA_FIXPACK_LOGS_DIR") or r"C:\\PROJECTS\\Kashka\\_logs"
        Path(d).mkdir(parents=True, exist_ok=True)
        p = Path(d) / "fixpack_path_enforce_latest.log"
        prev = p.read_text(encoding="utf-8", errors="ignore") if p.exists() else ""
        p.write_text(prev + line + "\\n", encoding="utf-8")
    except Exception:
        pass
def _norm(p):
    try: return str(Path(p).resolve())
    except Exception: return str(p)
def enforce():
    want = os.environ.get("KASHKA_SPRINT_DIR")
    if not want:
        return
    want_n = _norm(want)
    sys.path[:] = [p for p in sys.path if not ("Kashka_2_20_Sprint_" in _norm(p) and _norm(p) != want_n)]
    sys.path[:] = [p for p in sys.path if _norm(p) != want_n]
    sys.path.insert(0, want_n)
    for k in list(sys.modules.keys()):
        if k == "kashka" or k.startswith("kashka."):
            del sys.modules[k]
    _log("[CUSTOMIZE] enforced sprint=" + want_n)
    _log("[CUSTOMIZE] sys.path[0]=" + _norm(sys.path[0]))
try:
    enforce()
except Exception as e:
    _log("[CUSTOMIZE] error=" + repr(e))
"""
    (sp/"sitecustomize.py").write_text(code, encoding="utf-8")
    (sp/"usercustomize.py").write_text(code, encoding="utf-8")
    log("[OK] wrote sitecustomize.py + usercustomize.py (fix12)", fp)

def move_site_kashka_dir(sp: Path, backups_dir: Path, fp):
    kdir = sp/"kashka"
    if not kdir.exists() or not kdir.is_dir():
        return False
    backups_dir.mkdir(parents=True, exist_ok=True)
    target = backups_dir / ("kashka_dir_" + stamp())
    shutil.move(str(kdir), str(target))
    log(f"[OK] moved site-packages\\kashka -> {target}", fp)
    return True

def write_active_pth(sp: Path, sprint: str, fp):
    (sp/"kashka_active_sprint.pth").write_text(sprint+"\n", encoding="utf-8")
    log("[OK] wrote kashka_active_sprint.pth", fp)

def runtime_probe(python_exe: Path, sprint: str, logs_dir: Path, fp):
    env = os.environ.copy()
    env["KASHKA_SPRINT_DIR"] = sprint
    env["KASHKA_FIXPACK_LOGS_DIR"] = str(logs_dir)
    p = subprocess.run([str(python_exe), "-c", "import kashka; print(kashka.__file__)"], capture_output=True, text=True, env=env)
    log("[PROBE] rc=" + str(p.returncode), fp)
    log("[PROBE] stdout=" + p.stdout.strip(), fp)
    log("[PROBE] stderr=" + p.stderr.strip(), fp)
    return p.stdout.strip()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--sprint-dir", required=True)
    ap.add_argument("--logs-dir", required=True)
    ap.add_argument("--log", required=True)
    a = ap.parse_args()

    root = Path(a.root)
    sprint = str(Path(a.sprint_dir))
    logs_dir = Path(a.logs_dir); logs_dir.mkdir(parents=True, exist_ok=True)
    sp = root/".venv"/"Lib"/"site-packages"
    python_exe = root/".venv"/"Scripts"/"python.exe"
    backups = logs_dir/"_backups"/"Sprint2.20.49_fix12"/"venv"
    audit_log = logs_dir/"fixpack_venv_audit_latest.log"

    with Path(a.log).open("a", encoding="utf-8") as fp, audit_log.open("w", encoding="utf-8") as afp:
        log("[START] "+now(), fp)
        log("[INFO] sprint="+sprint, fp)
        log("[INFO] site-packages="+str(sp), fp)

        if not sp.exists():
            log("[ERR] site-packages missing", fp); return 10

        hits = find_text_hits(sp, "Kashka_2_20_Sprint_48")
        for h in hits:
            afp.write(str(h) + "\n")
        log(f"[AUDIT] files referencing Sprint_48: {len(hits)} (see fixpack_venv_audit_latest.log)", fp)

        removed_total = 0
        for pth in sp.glob("*.pth"):
            removed_total += sanitize_pth_file(pth, sprint, backups, fp)
        ei = sp/"easy-install.pth"
        if ei.exists():
            removed_total += sanitize_pth_file(ei, sprint, backups, fp)

        rewired = 0
        for e in sp.glob("*.egg-link"):
            if sanitize_egg_link(e, sprint, backups, fp):
                rewired += 1

        moved_dir = move_site_kashka_dir(sp, backups, fp)
        install_customizers(sp, fp)
        write_active_pth(sp, sprint, fp)

        log(f"[DONE] removed_pth_lines={removed_total} rewired_egg_link={rewired} moved_site_kashka_dir={moved_dir}", fp)

        imported = runtime_probe(python_exe, sprint, logs_dir, fp)
        if sprint not in imported:
            log("[ERR] still importing not from Sprint_49: " + imported, fp)
            return 31

    return 0

if __name__ == "__main__":
    raise SystemExit(main())

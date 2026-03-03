#!/usr/bin/env python3
import argparse, os, importlib.util, sys
from pathlib import Path

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--sprint-dir", required=True)
    a=ap.parse_args()
    sprint = str(Path(a.sprint_dir))

    os.environ["KASHKA_SPRINT_DIR"] = sprint

    import kashka
    print("[OK] import kashka:", getattr(kashka,"__file__",""))
    spec = importlib.util.find_spec("kashka")
    print("[INFO] spec.origin:", getattr(spec,"origin",None))
    print("[INFO] sys.path[0]:", sys.path[0])

    if sprint not in (getattr(kashka,"__file__","") or ""):
        print("[FAIL] kashka imported not from sprint-dir")
        return 3
    return 0

if __name__=="__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Sanity check for Kashka bundle ZIP export.

Exit codes:
  0  OK
  2  Bad args / file missing
  3  Parse error / invalid zip
  4  Contract/content check failed

Contract (Sprint2.13.34):
  - report.docx (required)
  - results.csv (required)
  - meta.txt (required)
  - profile.json (required)
  - plot.png (optional)

We also run docx_check.py on report.docx.
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile, BadZipFile


def _norm(s: str) -> str:
    return " ".join((s or "").strip().lower().split())


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: bundle_check.py <bundle.zip>")
        return 2

    zpath = Path(argv[1])
    if not zpath.exists() or not zpath.is_file():
        print(f"[FAIL] zip missing: {zpath}")
        return 2

    try:
        with ZipFile(str(zpath), "r") as z:
            names = z.namelist()
    except BadZipFile as e:
        print(f"[FAIL] bad zip: {e!r}")
        return 3
    except Exception as e:
        print(f"[FAIL] cannot open zip: {e!r}")
        return 3

    want = {"report.docx", "results.csv", "meta.txt", "profile.json"}
    have = {Path(n).name for n in names if not n.endswith("/")}

    missing = sorted(want - have)
    if missing:
        print(f"[FAIL] bundle contract missing: {missing}")
        return 4

    with tempfile.TemporaryDirectory(prefix="kashka_bundle_check_") as td:
        td = Path(td)
        try:
            with ZipFile(str(zpath), "r") as z:
                z.extractall(str(td))
        except Exception as e:
            print(f"[FAIL] unzip failed: {e!r}")
            return 3

        # Resolve files (allow nested paths)
        def pick(name: str) -> Path:
            hits = list(td.rglob(name))
            return hits[0] if hits else (td / name)

        report = pick("report.docx")
        csvp = pick("results.csv")
        metap = pick("meta.txt")
        profp = pick("profile.json")

        if not report.exists():
            print("[FAIL] report.docx missing after unzip")
            return 4
        if not csvp.exists():
            print("[FAIL] results.csv missing after unzip")
            return 4
        if not metap.exists():
            print("[FAIL] meta.txt missing after unzip")
            return 4
        if not profp.exists():
            print("[FAIL] profile.json missing after unzip")
            return 4

        # results.csv must be non-empty (header + at least 1 row)
        try:
            lines = csvp.read_text(encoding="utf-8", errors="replace").splitlines()
        except Exception as e:
            print(f"[FAIL] cannot read results.csv: {e!r}")
            return 4
        nonempty = [l for l in lines if l.strip()]
        if len(nonempty) < 2:
            print("[FAIL] results.csv is too small (need header + data)")
            return 4

        # profile.json must parse to dict
        try:
            obj = json.loads(profp.read_text(encoding="utf-8", errors="strict"))
        except Exception as e:
            print(f"[FAIL] profile.json invalid: {e!r}")
            return 4
        if not isinstance(obj, dict):
            print("[FAIL] profile.json must be object/dict")
            return 4

        # Regression: propagation_model must be present and usable (no None / no crash).
        try:
            inp = obj.get("inputs", {}) if isinstance(obj, dict) else {}
            pm = inp.get("propagation_model", None) if isinstance(inp, dict) else None
            if pm is None:
                print("[FAIL] propagation_model must be present in profile.json inputs")
                return 4
            pm_s = str(pm).strip()
            if (not pm_s) or pm_s.lower() in ("none", "null"):
                print("[FAIL] propagation_model must be non-empty (got None/null)")
                return 4

            # Try to resolve + compute path loss once (core-only, no Qt).
            # NOTE: running as 'python tools/bundle_check.py' sets sys.path[0]=tools/,
            # so we must add repo root to PYTHONPATH for 'import kashka' to work.
            _repo_root = Path(__file__).resolve().parent.parent
            if str(_repo_root) not in sys.path:
                sys.path.insert(0, str(_repo_root))

            from kashka.core.propagation_models import compute_path_loss, _as_model

            m = _as_model(pm_s)
            if m is None:
                print(f"[FAIL] propagation_model is unknown: {pm_s!r}")
                return 4

            f_mhz = float(inp.get("freq_mhz", 1400.0))
            d_km = float(inp.get("distance_km", 100.0))
            h_tx = float(inp.get("tx_h_m", 10.0))
            h_rx = float(inp.get("rx_h_m", 10.0))
            env = {"h_tx_m": h_tx, "h_rx_m": h_rx}
            pl = compute_path_loss(m, f_mhz, d_km, env)
            # Must be finite-ish number (NaN fails itself).
            if not isinstance(pl, (int, float)) or (pl != pl):
                print(f"[FAIL] propagation_model compute returned invalid value: {pl!r}")
                return 4
        except Exception as e:
            print(f"[FAIL] propagation_model regression failed: {e!r}")
            return 4

        # meta must contain Version and Build (Sprint2.)
        meta = metap.read_text(encoding="utf-8", errors="replace")
        if "Version:" not in meta or "Build:" not in meta:
            print("[FAIL] meta.txt missing Version/Build")
            return 4
        if "Sprint2." not in meta:
            print("[FAIL] meta.txt missing Sprint2.x build marker")
            return 4

        # docx_check (reuse local tool next to this script)
        dc = Path(__file__).resolve().parent / "docx_check.py"
        if not dc.exists():
            print(f"[FAIL] docx_check.py not found: {dc}")
            return 4

        import subprocess
        r = subprocess.run([sys.executable, str(dc), str(report)], capture_output=True, text=True)
        if r.returncode != 0:
            out = (r.stdout or "") + "\n" + (r.stderr or "")
            print("[FAIL] docx_check failed for report.docx")
            print(out.strip()[:2000])
            return 4

    print("[OK] bundle_check PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

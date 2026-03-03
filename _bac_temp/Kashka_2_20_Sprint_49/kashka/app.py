# -*- coding: utf-8 -*-
"""
Kashka app entrypoint (CLI + GUI).

We keep imports structured so that headless QA/regression can run without GUI libs.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Tuple

from .constants import APP_TITLE
from .core.rf import fspl_db
from .core.profiles import run_regression
from .qa.preflight import check_mainwindow_contract


def _calc_from_profile(profile_path: Path):
    """Headless calculation from a JSON profile.

    Imports are local on purpose: keep default CLI/QA light.
    """
    from .io.profile_io import load_profile_json
    from .core.losses import total_losses_db
    from .core.calc_link import LinkInputs, calc_link
    from .core.report_rows import build_basic_rows

    prof = load_profile_json(profile_path)
    inputs = prof.get("inputs", {}) if isinstance(prof, dict) else {}

    # Mission/product metadata (used by passport contract & export traceability)
    scenario = str(inputs.get("scenario", "all") or "all")
    product_id = str(inputs.get("product_id", inputs.get("product", "all")) or "all")
    losses = prof.get("losses", {}) if isinstance(prof, dict) else {}

    freq_mhz = float(inputs.get("freq_mhz", 1400.0))
    x_km = float(inputs.get("distance_km", 10.0))
    h_tx_m = float(inputs.get("tx_h_m", 10.0))
    h_rx_m = float(inputs.get("rx_h_m", 150.0))

    pt_dbm = float(inputs.get("pt_dbm", 30.0))
    tx_amp_db = float(inputs.get("tx_amp_db", 0.0))
    gt_dbi = float(inputs.get("gt_dbi", 16.0))
    gr_dbi = float(inputs.get("gr_dbi", 2.5))

    pr_req_dbm = float(inputs.get("pr_req_dbm", -95.0))

    # Fade margin scenario (10/15/20/custom). Profile may omit fade_db and rely on fade_scenario.
    fade_scenario = str(inputs.get("fade_scenario", "")).strip()
    _fd = inputs.get("fade_db", None)
    if _fd is None:
        try:
            fs = float(fade_scenario)
            fade_db = float(fs)
        except Exception:
            # allow labels like M10/M15/M20
            fsl = fade_scenario.upper()
            if fsl in ("M10", "10", "10.0"):
                fade_db = 10.0
            elif fsl in ("M20", "20", "20.0"):
                fade_db = 20.0
            elif fsl in ("M15", "15", "15.0"):
                fade_db = 15.0
            else:
                fade_db = 15.0
    else:
        fade_db = float(_fd)

    l_mode = str(losses.get("mode", "simple"))
    l_total_db = float(losses.get("total_db", 0.0))
    l_cable = str(losses.get("cable", "RG-213"))
    l_cable_len = float(losses.get("cable_len_m", 0.0))
    l_conn_n = int(losses.get("conn_n", 0) or 0)
    l_extra = float(losses.get("extra_db", 0.0))
    l_vswr = float(losses.get("vswr", 1.0) or 1.0)
    l_conn_each = float(losses.get("conn_loss_db_each", 0.1) or 0.1)

    losses_db = total_losses_db(
        l_mode,
        total_db=l_total_db,
        freq_mhz=freq_mhz,
        cable_key=l_cable,
        cable_len_m=l_cable_len,
        conn_n=l_conn_n,
        extra_db=l_extra,
        vswr=l_vswr,
        conn_loss_db_each=l_conn_each,
    )


    plot = prof.get("plot", {}) if isinstance(prof, dict) else {}
    plot = plot if isinstance(plot, dict) else {}
    fresnel_mode = str(plot.get("fresnel_mode", "adaptive"))
    fresnel_k = float(plot.get("fresnel_k", 0.6))
    # In adaptive mode, k follows fade margin scenario (UI parity).
    if fresnel_mode == "adaptive":
        from .core.rf import adaptive_fresnel_k_from_fade
        fresnel_k = adaptive_fresnel_k_from_fade(fade_db)
    inp = LinkInputs(
        freq_mhz=freq_mhz,
        x_km=x_km,
        h_tx_m=h_tx_m,
        h_rx_m=h_rx_m,
        pt_dbm=pt_dbm,
        tx_amp_db=tx_amp_db,
        gt_dbi=gt_dbi,
        gr_dbi=gr_dbi,
        losses_db=losses_db,
        losses_mode=l_mode,
        losses_total_db=l_total_db,
        losses_cable_key=l_cable,
        losses_cable_len_m=l_cable_len,
        losses_conn_n=l_conn_n,
        losses_conn_loss_db_each=l_conn_each,
        losses_vswr=l_vswr,
        losses_extra_db=l_extra,
        pr_req_dbm=pr_req_dbm,
        fade_db=fade_db,
        propagation_model=str(inputs.get("propagation_model", "FREE_SPACE")),
        hata_city=str(inputs.get("hata_city", "SMALL_MEDIUM")),
        cost231_cm_db=float(inputs.get("cost231_cm_db", 0.0) or 0.0),
        p1812_obstacles=list(inputs.get("p1812_obstacles", []) or []),
        fresnel_mode=fresnel_mode,
        fresnel_k=fresnel_k,
        scenario=scenario,
        product_id=product_id,
    )
    out = calc_link(inp)
    rows = build_basic_rows(inp, out)
    return rows

def _batch_from_dir(batch_dir: Path, *, export_base: Path | None) -> int:
    """Batch headless run over all *.json profiles in a directory (recursive).

    - Skips regression fixtures under *_expected/*
    - If export_base is not set, exports to OS TEMP (Kashka_batch_export_<timestamp>)
    - If export_base is set, each profile exports to export_base/<relative_stem>/...
    Returns 0 on success, non-zero if any profile failed.
    """

    files = sorted([
        p for p in batch_dir.rglob('*.json')
        if p.is_file()
        and ("_expected" not in p.parts)
        and (not p.name.startswith('.'))
    ])
    if not files:
        print(f"[FAIL] batch-dir: no .json profiles in {batch_dir}")
        return 4

    if export_base is None:
        import tempfile
        from datetime import datetime
        stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        export_base = Path(tempfile.gettempdir()) / f"Kashka_batch_export_{stamp}"
        print(f"[INFO] batch-dir: export-dir not set, using TEMP: {export_base}")

    ok_n = 0
    fail_n = 0

    for pf in files:
        try:
            rows = _calc_from_profile(pf)

            prof = None
            try:
                from .io.profile_io import load_profile_json
                prof = load_profile_json(pf)
            except Exception:
                prof = None

            margin = None
            for m, v, u in rows:
                if m == 'Margin':
                    try:
                        margin = float(v)
                    except Exception:
                        margin = None
                    break

            if margin is None:
                print(f"[OK] {pf.name}")
            else:
                print(f"[OK] {pf.name}: Margin {margin:.3f} dB")

            if export_base is not None:
                from .io.exporters import export_bundle

                rel = pf.relative_to(batch_dir).with_suffix('')
                out_dir = export_base / rel
                export_bundle(
                    rows,
                    out_dir=out_dir,
                    title=APP_TITLE,
                    th_metric='Metric',
                    th_value='Value',
                    th_unit='Unit',
                    plot_widget=None,
                    profile=prof if isinstance(prof, dict) else None,
                )

            ok_n += 1
        except Exception as e:
            print(f"[FAIL] {pf.name}: {e!r}")
            fail_n += 1

    print(f"Batch summary: ok={ok_n}/{len(files)} fail={fail_n}")
    return 0 if fail_n == 0 else 6

def _missing_gui_libs() -> list[str]:
    missing: list[str] = []
    try:
        from PySide6 import QtWidgets  # noqa: F401
    except Exception:
        missing.append("PySide6")
    try:
        import pyqtgraph  # noqa: F401
    except Exception:
        missing.append("pyqtgraph")
    return missing


def _has_gui() -> bool:
    return len(_missing_gui_libs()) == 0


_GUI = _has_gui()

def preflight() -> Tuple[bool, str]:
    # smoke: symbols are importable
    required = ["MainWindow", "fspl_db", "run_regression"]

    for r in required:
        if r == "fspl_db":
            _ = fspl_db(1000.0, 1.0)
            continue

        if r == "run_regression":
            _ = run_regression
            continue

        if r == "MainWindow":
            if not _GUI:
                # headless: GUI not required for preflight to pass
                continue

            try:
                from PySide6 import QtWidgets  # type: ignore
                from .ui.main_window import MainWindow

                app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
                w = MainWindow()

                # 1) lightweight contract check (no deep introspection)
                errs = check_mainwindow_contract(w)
                if errs:
                    return False, "[FAIL] MainWindow contract: " + "; ".join(errs[:8])

                # 2) force one calc pass to catch missing widgets/typos early
                w.run_calc()
                app.processEvents()

                if getattr(w, "_slot_errors", None):
                    return False, "[FAIL] Slot exceptions: " + "; ".join(w._slot_errors[:5])

            except Exception as e:
                return False, f"[FAIL] MainWindow init failed: {e!r}"

            continue

        return False, f"[FAIL] unknown symbol: {r}"

    return True, "Clean bill of health."


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--preflight", action="store_true")
    ap.add_argument("--regression", action="store_true")
    ap.add_argument("--headless", action="store_true")
    ap.add_argument("--calc-profile", type=str, default="")
    ap.add_argument("--batch-dir", type=str, default="")
    ap.add_argument("--export-dir", type=str, default="")
    ap.add_argument("--export-zip", type=str, default="")
    ap.add_argument("--profiles", type=str, default="sample_profiles_P1812")
    ap.add_argument("--version", action="store_true")
    ap.add_argument("--check-gui", action="store_true")
    ap.add_argument("--list-cables", action="store_true")
    a = ap.parse_args(argv)

    if a.version:
        print(APP_TITLE)
        return 0

    if a.check_gui:
        missing = _missing_gui_libs()
        if missing:
            miss_txt = ", ".join(missing)
            print(f"GUI libs missing: {miss_txt}.")
            print("Fix (recommended):")
            print("  .\\setup_venv.ps1")
            print("  .\\run.ps1")
            print("Alternative (install into current Python):")
            print("  python -m pip install -r requirements.txt")
            print("Headless (без GUI):")
            print("  .\\run.ps1 --calc-profile .\\sample_profiles_P1812\\FSPL_915MHz_5km.json")
            print("  .\\run_headless.ps1")
            print("Setup venv без GUI (core only):")
            print("  .\\setup_venv.ps1 -Headless")
        else:
            print("GUI deps OK: PySide6, pyqtgraph")
        # NOTE: always exit 0; GUI deps are optional for headless QA/regression
        return 0

    if a.list_cables:
        from .core.losses import CABLE_PRESETS_DB_M_1GHZ
        print("Cable presets (dB/m @1GHz):")
        for k in sorted(CABLE_PRESETS_DB_M_1GHZ.keys()):
            print(f"  {k}: {CABLE_PRESETS_DB_M_1GHZ[k]:.4f}")
        return 0

    if a.preflight:
        ok, msg = preflight()
        print(msg)
        return 0 if ok else 1

    if a.regression:
        ok, msgs = run_regression(Path(a.profiles))
        for m in msgs:
            print(m)
        return 0 if ok else 3

    if a.batch_dir:
        export_base = Path(a.export_dir) if a.export_dir else None
        return _batch_from_dir(Path(a.batch_dir), export_base=export_base)

    if a.calc_profile:
        try:
            rows = _calc_from_profile(Path(a.calc_profile))
        except Exception as e:
            print(f"[FAIL] calc-profile: {e!r}")
            return 4

        # Minimal meta (traceability) derived from the calc profile.
        meta = None
        try:
            from .io.profile_io import load_profile_json
            prof_for_meta = load_profile_json(Path(a.calc_profile))
            inp = prof_for_meta.get("inputs", {}) if isinstance(prof_for_meta, dict) else {}
            if isinstance(inp, dict):
                pm = inp.get("propagation_model", None)
                kf = inp.get("earth_k_factor", None)
                _m = {}
                if pm is not None and str(pm).strip():
                    _m["Propagation model"] = str(pm).strip()
                if kf is not None and str(kf).strip():
                    _m["Earth k-factor"] = str(kf).strip()
                meta = _m if _m else None
        except Exception:
            meta = None

        # print rows
        for m, v, u in rows:
            u2 = f" {u}" if u else ""
            print(f"{m}: {v}{u2}")

        if a.export_dir:
            try:
                from .io.exporters import export_bundle

                export_bundle(
                    rows,
                    out_dir=a.export_dir,
                    title=APP_TITLE,
                    th_metric="Metric",
                    th_value="Value",
                    th_unit="Unit",
                    plot_widget=None,
                    meta=meta,
                    profile=prof_for_meta if isinstance(prof_for_meta, dict) else None,
                )
                print(f"[OK] Exported bundle: {a.export_dir}")
            except Exception as e:
                print(f"[FAIL] export-dir: {e!r}")
                return 5

        if a.export_zip:
            try:
                from .io.exporters import export_bundle_zip

                from .io.profile_io import load_profile_json
                prof = load_profile_json(Path(a.calc_profile))
                export_bundle_zip(
                    rows,
                    out_zip_path=a.export_zip,
                    title=APP_TITLE,
                    th_metric="Metric",
                    th_value="Value",
                    th_unit="Unit",
                    transpose=False,
                    plot_widget=None,
                    table_matrix=None,
                    profile=prof if isinstance(prof, dict) else None,
                    include_results_json=False,
                    meta=meta,
                )
                print(f"[OK] Exported bundle ZIP: {a.export_zip}")
            except Exception as e:
                print(f"[FAIL] export-zip: {e!r}")
                return 5

        return 0

    if a.headless:
        print("Headless: use --regression or --calc-profile <file.json>")
        return 0

    if not _GUI:
        missing = _missing_gui_libs()
        miss_txt = ", ".join(missing) if missing else "(unknown)"
        print(f"GUI libs missing: {miss_txt}.")
        print("Fix (recommended):")
        print("  .\\setup_venv.ps1")
        print("  .\\run.ps1")
        print("Alternative (install into current Python):")
        print("  python -m pip install -r requirements.txt")
        print("Headless (без GUI):")
        print("  .\\run.ps1 --calc-profile .\\sample_profiles_P1812\\FSPL_915MHz_5km.json")
        print("  .\\run_headless.ps1")
        print("Setup venv без GUI (core only):")
        print("  .\\setup_venv.ps1 -Headless")
        return 2

    from PySide6 import QtCore, QtWidgets
    from .ui.main_window import MainWindow

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)
    w = MainWindow()
    w.show()

    # UX (Windows): if operator reports "UI не вижу" with no errors, typical causes are
    # minimized/behind other windows or off-screen placement after monitor changes.
    # Best-effort: de-minimize, bring to front, and center into primary screen geometry.
    try:
        w.setWindowState((w.windowState() & ~QtCore.Qt.WindowMinimized) | QtCore.Qt.WindowActive)
        w.raise_()
        w.activateWindow()

        scr = app.primaryScreen()
        if scr is not None:
            avail = scr.availableGeometry()
            fg = w.frameGeometry()
            if not avail.intersects(fg):
                fg.moveCenter(avail.center())
                w.move(fg.topLeft())
    except Exception:
        pass
    # FIXPACK Sprint2.20.48_fix10 PRIZMA_UI_FORCE_CALL
    try:
        from kashka.fixpack_prizma_ui_force import install as _fixpack_prizma_install
        _fixpack_prizma_install(app)
    except Exception:
        pass
    # /FIXPACK Sprint2.20.48_fix10 PRIZMA_UI_FORCE_CALL


    # FIXPACK Sprint2.20.48_fix15 PRIZMA_UI_FORCE_CALL
    try:
        from kashka.fixpack_prizma_ui_force_v4 import install as _fix15_install
        _fix15_install()
    except Exception:
        pass
    # FIXPACK Sprint2.20.48_fix16 PRIZMA_UI_FORCE_CALL
    try:
        from kashka.fixpack_prizma_ui_force_v5 import install as _fp_install
        _fp_install()
    except Exception:
        pass

    # FIXPACK Sprint2.20.49_fix1 LEFTPANE_75PCT
    try:
        from kashka.fixpack_ui_layout_leftpane_v1 import install as _fix_lp_install
        _fix_lp_install()
    except Exception:
        pass

    # FIXPACK Sprint2.20.49_fix2 PRIZMA_PRESETS_UI_FORCE
    try:
        from kashka.fixpack_prizma_presets_ui_force_v1 import install as _fix_pz_presets_install
        _fix_pz_presets_install()
    except Exception:
        pass

    # FIXPACK Sprint2.20.49_fix3 UI_HOOKS_INSTALL
    try:
        from kashka.fixpack_ui_layout_leftpane_v2 import install as _lp
        _lp()
    except Exception:
        pass
    try:
        from kashka.fixpack_prizma_presets_ui_force_v1 import install as _pz
        _pz()
    except Exception:
        pass
    try:
        from kashka.fixpack_ui_hooks_v1 import install as _hk
        _hk()
    except Exception:
        pass

    # FIXPACK Sprint2.20.49_fix4 INSTALL_ALL_HOOKS
    try:
        from kashka.fixpack_ui_probe_v1 import install as _fx_probe
        _fx_probe()
    except Exception:
        pass
    try:
        from kashka.fixpack_ui_layout_leftpane_v4 import install as _fx_leftpane
        _fx_leftpane()
    except Exception:
        pass
    try:
        from kashka.fixpack_prizma_presets_ui_force_v1 import install as _fx_presets
        _fx_presets()
    except Exception:
        pass
    try:
        from kashka.fixpack_ui_calc_dispatch_v3 import install as _fx_calc
        _fx_calc()
    except Exception:
        pass

    # FIXPACK Sprint2.20.49_fix5 UI_FORCE_PRESETS_LEFTPANEL
    try:
        from kashka.fixpack_ui_force_mission_presets_v2 import install as _fx_presets
        _fx_presets()
    except Exception:
        pass
    try:
        from kashka.fixpack_ui_leftpanel_layout_v6 import install as _fx_leftpanel
        _fx_leftpanel()
    except Exception:
        pass

    # FIXPACK Sprint2.20.49_fix6 VIEW_MENU_HOOK
    try:
        from kashka.fixpack_ui_view_menu_v1 import install as _fx_view
        _fx_view()
    except Exception:
        pass

    # FIXPACK Sprint2.20.49_fix11 UI_HOOKS_VIEW_MENU_V2_PRESETS_V3
    try:
        from kashka.fixpack_ui_view_menu_v2 import install as _fx_view
        _fx_view()
    except Exception:
        pass
    try:
        from kashka.fixpack_ui_force_mission_presets_v3 import install as _fx_presets
        _fx_presets()
    except Exception:
        pass








    return int(app.exec())
if __name__ == "__main__":
    raise SystemExit(main())

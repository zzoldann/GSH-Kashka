# -*- coding: utf-8 -*-
"""
Sprint_48 runtime patch.
Goals:
1) Fix ModuleNotFoundError for 'kashka' when launching from project root by adding sprint folder to sys.path.
2) Best-effort inject PRIZMA 1.G1 options into common global lists/dicts if they exist.

Safe behavior:
- Never raises on missing modules/attributes.
- Logs to stderr only if KASHKA_PATCH_DEBUG=1.
"""
import os, sys, pathlib, importlib

def _dbg(msg: str):
    if os.environ.get("KASHKA_PATCH_DEBUG", "") == "1":
        try:
            sys.stderr.write(msg + "\n")
        except Exception:
            pass

def _ensure_sprint_path():
    # If current working directory has Kashka_2_20_Sprint_48, add it.
    cwd = pathlib.Path.cwd()
    candidates = [
        cwd / "Kashka_2_20_Sprint_48",
        cwd,  # if running inside sprint folder already
    ]
    for c in candidates:
        if (c / "kashka").is_dir():
            p = str(c)
            if p not in sys.path:
                sys.path.insert(0, p)
                _dbg("[patch] sys.path+ " + p)
            return

def _try_patch_module(modname: str):
    try:
        return importlib.import_module(modname)
    except Exception as e:
        _dbg(f"[patch] import fail {modname}: {e}")
        return None

def _add_unique(lst, item):
    try:
        if item not in lst:
            lst.append(item)
            return True
    except Exception:
        pass
    return False

def _patch_globals(obj):
    changed = 0
    # string lists
    for attr in ("PRODUCTS","PRODUCT_LIST","DEVICE_LIST","DEVICES","ITEMS","MODULATIONS","MODS","MODULATION_OPTIONS","MODES"):
        try:
            v = getattr(obj, attr)
            if isinstance(v, list) and v and isinstance(v[0], str):
                if any(("Taisync" in s or "Xingkai" in s) for s in v):
                    changed += 1 if _add_unique(v, "GSH PRIZMA 1.G1") else 0
                if any(("OFDM" in s or "QPSK" in s or "QAM" in s) for s in v):
                    changed += 1 if _add_unique(v, "GFSK (PRIZMA)") else 0
        except Exception:
            pass

    # numeric lists (frequencies)
    for attr in ("FREQUENCIES","FREQS","FREQ_MHZ","FREQ_OPTIONS_MHZ","FREQUENCY_OPTIONS"):
        try:
            v = getattr(obj, attr)
            if isinstance(v, list) and v and isinstance(v[0], (int,float)):
                if any(int(x) >= 800 for x in v):
                    changed += 1 if _add_unique(v, 433) else 0
        except Exception:
            pass

    # compare rows
    for attr in ("COMPARE_ROWS","COMPARE_TABLE","COMPARE","ROWS"):
        try:
            v = getattr(obj, attr)
            if isinstance(v, list) and v and isinstance(v[0], dict):
                if any(r.get("product") == "GSH PRIZMA 1.G1" for r in v):
                    continue
                if any(("product" in r and "freq" in r) for r in v):
                    v.append({"product":"GSH PRIZMA 1.G1","freq":"433 MHz","mod":"GFSK (PRIZMA)","notes":"Fresnel cap<=0.100 for f<500MHz"})
                    changed += 1
        except Exception:
            pass
    return changed

def _patch():
    _ensure_sprint_path()
    # candidate modules (best guess)
    candidates = [
        "kashka",
        "kashka.core",
        "kashka.core.profiles",
        "kashka.core.presets",
        "kashka.core.config",
        "kashka.services.export",
        "kashka.ui",
        "kashka.ui.models",
        "kashka.ui.data",
    ]
    total = 0
    for m in candidates:
        mod = _try_patch_module(m)
        if mod is None:
            continue
        total += _patch_globals(mod)
    _dbg(f"[patch] total changes={total}")

try:
    _patch()
except Exception as e:
    _dbg(f"[patch] unexpected error: {e}")

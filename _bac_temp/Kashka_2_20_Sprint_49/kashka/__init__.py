# -*- coding: utf-8 -*-
from __future__ import annotations

from .constants import VERSION, BUILD, APP_TITLE

__all__ = ["VERSION", "BUILD", "APP_TITLE"]
# FIXPACK Sprint2.20.48_fix8 PRIZMA_RUNTIME_INJECT
def _fixpack_prizma_runtime_inject():
    """Runtime registry injector for PRIZMA. Best-effort, no disk I/O."""
    import importlib, copy, re
    PRIZMA_ID = 'gsh_prizma_1_g1'
    PRIZMA_NAME = 'GSH PRIZMA 1.G1'
    PRIZMA_MOD = 'GFSK (PRIZMA)'
    PRIZMA_FREQ = 300
    FRESNEL_CAPS = {200: 0.05, 250: 0.07, 300: 0.1, 350: 0.2}

    _id_re = re.compile(r"^[a-z0-9]+(?:_[a-z0-9]+)+$")

    def _is_product_id(s: str) -> bool:
        if not isinstance(s, str): return False
        if len(s) < 5 or len(s) > 64: return False
        if not _id_re.match(s): return False
        return True

    def _clone_dict(d):
        try:
            return copy.deepcopy(d)
        except Exception:
            try:
                return dict(d)
            except Exception:
                return {}

    def _inject_into_list_of_dicts(lst):
        # Find template dict that looks like a mission preset or product record
        tmpl = None
        for x in lst:
            if isinstance(x, dict):
                ks = set(x.keys())
                # mission preset-ish: has product/device + freq + name/preset
                if (("product" in ks) or ("device" in ks) or ("product_name" in ks)) and                    (("freq_mhz" in ks) or ("mhz" in ks) or ("freq" in ks) or ("frequency" in ks)) and                    (("name" in ks) or ("preset" in ks) or ("title" in ks) or ("label" in ks)):
                    tmpl = x
                    break
        if tmpl is None:
            return 0

        def pick(*names):
            for n in names:
                if n in tmpl: return n
            return None

        k_id = pick("id","product_id","device_id","key")
        k_prod = pick("product","product_name","device","device_name","productTitle","product_title")
        k_name = pick("name","preset","title","label")
        k_freq = pick("freq_mhz","mhz","freq","frequency","freqMHz","frequency_mhz")
        k_mod = pick("modulation","mod","mcs","profile","radio_profile","phy","phy_name")

        # already present?
        for x in lst:
            if isinstance(x, dict):
                if (k_id and x.get(k_id) == PRIZMA_ID) or (k_prod and x.get(k_prod) == PRIZMA_NAME):
                    return 0

        # build 2 presets (default + 10ch) if looks like mission presets; else build 1 record
        added = 0
        base = _clone_dict(tmpl)

        def make_entry(preset_name: str):
            e = _clone_dict(base)
            if k_id: e[k_id] = PRIZMA_ID
            if k_prod: e[k_prod] = PRIZMA_NAME
            if k_name: e[k_name] = preset_name
            if k_freq: e[k_freq] = PRIZMA_FREQ
            if k_mod: e[k_mod] = PRIZMA_MOD
            # optional policy bucket if template already has some policy/config dict
            for pk in ("policy","policies","limits","caps","fresnel_caps"):
                if pk in e and isinstance(e[pk], dict):
                    e[pk]["fresnel_caps"] = FRESNEL_CAPS
                    break
            return e

        # Heuristic: if list seems like presets (has many dicts and has "name" and "product")
        presets_like = ("name" in tmpl or "preset" in tmpl) and ("product" in tmpl or "device" in tmpl)
        if presets_like:
            lst.append(make_entry("PRIZMA_1G1_default_300_GFSK")); added += 1
            lst.append(make_entry("PRIZMA_1G1_10ch_300_GFSK")); added += 1
        else:
            lst.append(make_entry(PRIZMA_NAME)); added += 1
        return added

    def _inject_into_dict_map(dct):
        # dict-map: keys might be product ids; values dicts
        if PRIZMA_ID in dct:
            return 0
        # pick template value
        tmpl_key = None
        for k,v in dct.items():
            if _is_product_id(k) and isinstance(v, dict):
                tmpl_key = k
                break
        if tmpl_key is None:
            return 0
        base = _clone_dict(dct[tmpl_key])
        # mutate likely fields
        for kk in ("id","product_id","device_id","key"):
            if kk in base: base[kk] = PRIZMA_ID
        for kk in ("product","product_name","device","device_name","title","label","name"):
            if kk in base: base[kk] = PRIZMA_NAME
        # freq
        for kk in ("freq_mhz","mhz","freq","frequency","freqMHz","frequency_mhz"):
            if kk in base: base[kk] = PRIZMA_FREQ
        # modulation
        for kk in ("modulation","mod","mcs","profile","radio_profile","phy","phy_name"):
            if kk in base: base[kk] = PRIZMA_MOD

        # store
        dct[PRIZMA_ID] = base
        return 1

    def _inject_strings_container(obj):
        # allowlists / modulation names / frequency bins
        added = 0
        if isinstance(obj, list):
            if all(isinstance(x, str) for x in obj):
                if any(_is_product_id(x) for x in obj) and PRIZMA_ID not in obj:
                    obj.append(PRIZMA_ID); added += 1
                if any("GFSK" in x for x in obj) and PRIZMA_MOD not in obj:
                    obj.append(PRIZMA_MOD); added += 1
            if all(isinstance(x, int) for x in obj):
                if (300 not in obj) and any(x in (200,250,350,400,433,470,868,915,1200,2400,5800) for x in obj):
                    obj.append(300); added += 1
        if isinstance(obj, set):
            if all(isinstance(x, str) for x in obj):
                if any(_is_product_id(x) for x in obj):
                    if PRIZMA_ID not in obj: obj.add(PRIZMA_ID); added += 1
                if any("GFSK" in x for x in obj):
                    if PRIZMA_MOD not in obj: obj.add(PRIZMA_MOD); added += 1
        if isinstance(obj, tuple):
            # immutable; can't patch
            pass
        return added

    def _walk_and_patch(root):
        # patch in-place; keep it conservative: only touch obvious containers
        patched = 0
        visited = set()

        def rec(o, depth=0):
            nonlocal patched
            if depth > 6: return
            oid = id(o)
            if oid in visited: return
            visited.add(oid)

            # try string containers
            patched += _inject_strings_container(o)

            if isinstance(o, list):
                patched += _inject_into_list_of_dicts(o)
                for x in o:
                    rec(x, depth+1)
            elif isinstance(o, dict):
                patched += _inject_into_dict_map(o)
                for k,v in list(o.items()):
                    rec(k, depth+1)
                    rec(v, depth+1)

        rec(root, 0)
        return patched

    def _patch_module(modname: str) -> int:
        try:
            m = importlib.import_module(modname)
        except Exception:
            return 0
        return _walk_and_patch(m.__dict__)

    total = 0
    # target modules observed in logs
    for mn in ("kashka.core.mission_presets","kashka.core.product_radio_profiles"):
        total += _patch_module(mn)

    # Also patch already-loaded modules dicts if any
    try:
        import sys as _sys
        for mn, m in list(_sys.modules.items()):
            if not mn or not isinstance(mn, str): continue
            if not mn.startswith("kashka."): continue
            try:
                total += _walk_and_patch(getattr(m, "__dict__", {}))
            except Exception:
                pass
    except Exception:
        pass

    return total

# Execute once at import
try:
    _fixpack_prizma_runtime_inject()
except Exception:
    pass



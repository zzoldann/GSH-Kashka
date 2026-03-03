# -*- coding: utf-8 -*-
"""kashka.ui.input_state

Задача:
- вынести сбор/нормализацию/сохранение входных параметров из MainWindow.run_calc();
- снизить риск "чиню и ломаю" при правках UI;
- подготовить почву под централизованную валидацию (подсветку/диагностику) без глобальных патчей.

Важно:
- модуль относится к UI-слою (может использовать Qt), поэтому импортируется только при наличии GUI.
- здесь нет расчётов линк-бюджета (они в kashka.core.*).
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import List, Optional, TYPE_CHECKING

from ..core.calc_link import LinkInputs
from ..core.rf import fresnel_r1_mid_m, slant_km_from_xy, pr_req_dbm_from_bw_nf_snr
from ..core.propagation_models import PropagationModel

if TYPE_CHECKING:
    from .main_window import MainWindow


@dataclass(frozen=True)
class UIState:
    # Inputs
    freq_mhz: float
    x_km: float
    h_tx_m: float
    h_rx_m: float
    propagation_model: str
    pt_dbm: float
    tx_amp_db: float
    rx_lna_db: float
    use_ptx_pa: bool
    ptx_pa_dbm: float
    gt_dbi: float
    gr_dbi: float
    pr_req_dbm: float
    prreq_mode: str
    bw_mhz: float

    fade_db: float
    losses_db: float

    # Losses (traceability for export/regression; UI owns the widgets)
    losses_mode: str
    losses_total_db: float
    losses_cable_key: str
    losses_cable_len_m: float
    losses_conn_n: int
    losses_conn_loss_db_each: float
    losses_vswr: float
    losses_extra_db: float

    # Optional engineering inputs (UI-visible; can drive Prreq in AUTO mode)
    nf_db: float
    snrreq_db: float
    vswr: float
    kfactor: float

    # Plot
    fresnel_mode: str
    fresnel_k: float
    hmax_m: float
    hstep_m: float
    xmax_km: float

    # Metadata/UI
    modulation_key: str
    modulation_text: str
    fade_scenario: str  # "10.0" / "15.0" / "20.0" / "custom"

    # Mission/product selection (used by passport contract & exports)
    scenario: str  # g2g/a2g/a2a/all
    product_id: str  # id in product_passports.json, or "all"



@dataclass(frozen=True)
class FieldIssue:
    """Issue found while validating UI state.

    field: logical field name (maps to a widget in MainWindow).
    msg_key: i18n key for user-facing text.
    severity: 'error' blocks calc; 'warn' allows calc.
    fmt: format args for msg template.
    """

    field: str
    msg_key: str
    severity: str = 'error'
    fmt: dict = None

    def format(self, i18n) -> str:
        try:
            s = i18n.t(self.msg_key)
        except Exception:
            s = self.msg_key
        try:
            return s.format(**(self.fmt or {}))
        except Exception:
            return s

def _safe_float(v, default: float) -> float:
    try:
        return float(v)
    except Exception:
        return float(default)


def validate_state(s: UIState) -> List[FieldIssue]:
    """Валидация UIState без модалок.

    Правила:
    - severity='error' блокирует расчёт (run_calc прерывается);
    - severity='warn' не блокирует, но показывается в статус-баре и подсветкой поля.

    Сообщения — через i18n (msg_key + format args).
    """
    issues: List[FieldIssue] = []

    if not (s.freq_mhz > 0.0):
        issues.append(FieldIssue(field="freq_mhz", msg_key="val_freq_gt0", severity="error"))
    if not (s.x_km > 0.0):
        issues.append(FieldIssue(field="x_km", msg_key="val_x_gt0", severity="error"))
    if s.h_tx_m < 0.0:
        issues.append(FieldIssue(field="h_tx_m", msg_key="val_h_tx_ge0", severity="error"))
    if s.h_rx_m < 0.0:
        issues.append(FieldIssue(field="h_rx_m", msg_key="val_h_rx_ge0", severity="error"))

    # Optional engineering inputs
    if getattr(s, "bw_mhz", 0.0) <= 0.0:
        issues.append(FieldIssue(field="bw_mhz", msg_key="val_bw_gt0", severity="error"))

    pmode = str(getattr(s, "prreq_mode", "manual") or "manual").strip().lower()
    if pmode not in ("manual", "auto"):
        issues.append(FieldIssue(field="prreq_mode", msg_key="val_prreq_mode", severity="warn"))

    if getattr(s, "nf_db", 0.0) < 0.0:
        issues.append(FieldIssue(field="nf_db", msg_key="val_nf_ge0", severity="error"))

    # Keep ranges permissive; these do not affect calc yet.
    if not (-10.0 <= getattr(s, "snrreq_db", 0.0) <= 40.0):
        issues.append(FieldIssue(field="snrreq_db", msg_key="val_snrreq_range", severity="warn", fmt={"lo": -10.0, "hi": 40.0}))
    # VSWR < 1 физически некорректен; но это UI-инпут, поэтому предупреждаем, не блокируем.
    if getattr(s, "vswr", 1.0) < 1.0:
        issues.append(FieldIssue(field="vswr", msg_key="val_vswr_ge1", severity="warn"))
    if not (0.5 <= getattr(s, "kfactor", 1.0) <= 5.0):
        issues.append(FieldIssue(field="kfactor", msg_key="val_kfactor_range", severity="warn", fmt={"lo": 0.5, "hi": 5.0}))

    if s.hstep_m <= 0.0:
        issues.append(FieldIssue(field="hstep_m", msg_key="val_hstep_gt0", severity="error"))
    if s.hmax_m <= 0.0:
        issues.append(FieldIssue(field="hmax_m", msg_key="val_hmax_gt0", severity="error"))
    if s.xmax_km <= 0.0:
        issues.append(FieldIssue(field="xmax_km", msg_key="val_xmax_gt0", severity="error"))

    if s.fresnel_mode not in ("adaptive", "manual"):
        issues.append(FieldIssue(field="fresnel_mode", msg_key="val_fresnel_mode_invalid", severity="error"))

    # Non-blocking warnings (plot clipping etc.)
    try:
        if s.x_km > 0.0 and s.xmax_km > 0.0 and s.x_km > s.xmax_km:
            issues.append(FieldIssue(field="xmax_km", msg_key="val_x_gt_xmax_warn", severity="warn", fmt={"x": float(s.x_km), "xmax": float(s.xmax_km)}))
    except Exception:
        pass

    try:
        h = max(float(s.h_tx_m), float(s.h_rx_m))
        if s.hmax_m > 0.0 and h > float(s.hmax_m):
            issues.append(FieldIssue(field="hmax_m", msg_key="val_h_gt_hmax_warn", severity="warn", fmt={"h": float(h), "hmax": float(s.hmax_m)}))
    except Exception:
        pass

    try:
        ldb = float(s.losses_db)
        if (not math.isfinite(ldb)):
            issues.append(FieldIssue(field="losses_db", msg_key="val_losses_notfinite_warn", severity="warn"))
        elif ldb < 0.0:
            issues.append(FieldIssue(field="losses_db", msg_key="val_losses_ge0_warn", severity="warn", fmt={"losses": ldb}))
    except Exception:
        pass


    # Clearance warning (mid-path): Earth bulge (k=1.0) + required Fresnel clearance.
    # This is a warning only; calc is still allowed.
    try:
        if s.freq_mhz > 0.0 and s.x_km > 0.0 and s.fresnel_mode in ("adaptive", "manual"):
            slant_km = slant_km_from_xy(float(s.x_km), float(s.h_tx_m), float(s.h_rx_m))
            r1 = fresnel_r1_mid_m(float(s.freq_mhz), float(slant_km))
            clear_need = float(s.fresnel_k) * float(r1)
            clear_line = (float(s.h_tx_m) + float(s.h_rx_m)) / 2.0

            R_earth_m = 6371000.0
            k_factor = float(s.kfactor) if math.isfinite(float(s.kfactor)) else 1.0
            if (not math.isfinite(k_factor)) or k_factor <= 0.0:
                k_factor = 1.0
            R_eff_m = k_factor * R_earth_m
            d_m = float(s.x_km) * 1000.0
            bulge_mid = (d_m * d_m) / (8.0 * R_eff_m) if R_eff_m > 0 else float("nan")
            clear_avail = float(clear_line) - float(bulge_mid)
            margin_m = float(clear_avail) - float(clear_need)
            if margin_m < 0.0:
                issues.append(FieldIssue(field="x_km", msg_key="val_clearance_negative", severity="warn", fmt={"margin_m": float(margin_m)}))
    except Exception:
        pass

    return issues


def read_ui_state(w: "MainWindow") -> UIState:
    """Считать состояние UI в единый снимок (UIState)."""
    # Core inputs
    # Defaults must match UI contract (MainWindow._build_ui) to keep headless/diag code deterministic.
    freq_mhz = _safe_float(w._spin_freq.value(), 300.0)
    x_km = _safe_float(w._spin_dist.value(), 10.0)
    h_tx_m = _safe_float(w._spin_tx_h.value(), 100.0)
    h_rx_m = _safe_float(w._spin_rx_h.value(), 150.0)

    propagation_model = PropagationModel.FREE_SPACE.value
    try:
        if hasattr(w, "_cmb_medium"):
            propagation_model = str(w._cmb_medium.currentData() or PropagationModel.FREE_SPACE.value)
    except Exception:
        propagation_model = PropagationModel.FREE_SPACE.value

    pt_dbm = _safe_float(w._spin_pt.value(), 30.0)

    use_ptx_pa = False
    try:
        use_ptx_pa = bool(getattr(w, "_chk_use_ptx_pa", None).isChecked())
    except Exception:
        use_ptx_pa = False

    if use_ptx_pa:
        ptx_pa_dbm = _safe_float(getattr(w, "_spin_tx_amp", None).value() if getattr(w, "_spin_tx_amp", None) is not None else 0.0, 0.0)
        tx_amp_db = _safe_float(w._settings.value("input/tx_amp_db", 0.0), 0.0)
    else:
        tx_amp_db = _safe_float(getattr(w, "_spin_tx_amp", None).value() if getattr(w, "_spin_tx_amp", None) is not None else 0.0, 0.0)
        ptx_pa_dbm = _safe_float(w._settings.value("input/ptx_pa_dbm", float(w._settings.value("input/pt_dbm", 30.0))), 30.0)

    rx_lna_db = _safe_float(getattr(w, "_spin_rx_lna", None).value() if getattr(w, "_spin_rx_lna", None) is not None else w._settings.value("input/rx_lna_db", 0.0), 0.0)

    gt_dbi = _safe_float(w._spin_gt.value(), 16.0)
    gr_dbi = _safe_float(w._spin_gr.value(), 2.5)

    pr_req_dbm = _safe_float(w._spin_pr_req.value(), -95.0)

    prreq_mode = "manual"
    try:
        if hasattr(w, "_cmb_prreq_mode"):
            prreq_mode = str(w._cmb_prreq_mode.currentData() or "manual")
    except Exception:
        prreq_mode = str(w._settings.value("input/prreq_mode", "manual"))

    bw_mhz = _safe_float(getattr(w, "_spin_bw", None).value() if getattr(w, "_spin_bw", None) is not None else w._settings.value("input/bw_mhz", 10.0), 10.0)

    # AUTO Prreq estimate from BW/NF/SNRreq (receiver sensitivity wiring).
    # Manual mode keeps the explicit Prreq spinbox value.

    fade_db = _safe_float(w._spin_fade.value(), 15.0)

    # Optional engineering inputs (UI only)
    nf_db = _safe_float(getattr(w, "_spin_nf", None).value() if getattr(w, "_spin_nf", None) is not None else 3.0, 3.0)
    snrreq_db = _safe_float(getattr(w, "_spin_snrreq", None).value() if getattr(w, "_spin_snrreq", None) is not None else 10.0, 10.0)
    vswr = _safe_float(getattr(w, "_spin_vswr", None).value() if getattr(w, "_spin_vswr", None) is not None else 1.5, 1.5)
    kfactor = _safe_float(getattr(w, "_spin_kfactor", None).value() if getattr(w, "_spin_kfactor", None) is not None else 1.0, 1.0)

    try:
        if str(prreq_mode).strip().lower() == "auto":
            pr_req_dbm = pr_req_dbm_from_bw_nf_snr(float(bw_mhz) * 1e6, float(nf_db), float(snrreq_db))
    except Exception:
        pass

    # Losses are UI-dependent (simple vs detailed) and вычисляются через существующий метод.
    # Additionally, keep the detailed inputs for export/traceability (LinkInputs.losses_*).
    try:
        losses_mode = str(getattr(w, "_cmb_losses_mode", None).currentData() or "simple")
    except Exception:
        losses_mode = "simple"
    try:
        losses_total_db = _safe_float(getattr(w, "_spin_loss_total", None).value(), 0.0)
    except Exception:
        losses_total_db = 0.0
    try:
        losses_cable_key = str(getattr(w, "_cmb_cable", None).currentData() or getattr(w, "_cmb_cable", None).currentText())
    except Exception:
        losses_cable_key = ""
    try:
        losses_cable_len_m = _safe_float(getattr(w, "_spin_cable_len", None).value(), 0.0)
    except Exception:
        losses_cable_len_m = 0.0
    try:
        losses_conn_n = int(getattr(w, "_spin_conn_n", None).value())
    except Exception:
        losses_conn_n = 0
    try:
        losses_vswr = _safe_float(getattr(w, "_spin_loss_vswr", None).value(), 1.0)
    except Exception:
        losses_vswr = 1.0
    try:
        losses_extra_db = _safe_float(getattr(w, "_spin_loss_extra", None).value(), 0.0)
    except Exception:
        losses_extra_db = 0.0
    # Connector loss per item is a fixed engineering constant for now.
    try:
        losses_conn_loss_db_each = float(getattr(w, "_settings", None).value("losses/conn_loss_db_each", 0.1))
    except Exception:
        losses_conn_loss_db_each = 0.1

    try:
        losses_db = _safe_float(w._losses_total_db(), 0.0)
    except Exception:
        losses_db = 0.0

    # Plot
    fresnel_mode = "adaptive"
    try:
        fresnel_mode = str(w._cmb_fresnel_mode.currentData())
    except Exception:
        pass

    # fresnel_k already reflects mode (adaptive can overwrite spin value in UI)
    fresnel_k = _safe_float(getattr(w, "_spin_fresnel_k", None).value() if hasattr(w, "_spin_fresnel_k") else 0.6, 0.6)

    hmax_m = _safe_float(w._spin_hmax.value(), 1500.0)
    hstep_m = _safe_float(w._spin_hstep.value(), 10.0)
    xmax_km = _safe_float(w._spin_xmax.value(), 300.0)

    # Metadata
    modulation_key = "other"
    modulation_text = ""
    try:
        modulation_key = str(w._cmb_mod.currentData())
        modulation_text = str(w._cmb_mod.currentText())
    except Exception:
        pass

    fade_scenario = "custom"
    try:
        scn = w._cmb_fade.currentData()
        fade_scenario = "custom" if scn is None else str(float(scn))
    except Exception:
        pass


    # Scenario/product (for passport contract & exports)
    scenario = "all"
    try:
        if hasattr(w, "_cmb_scenario"):
            scenario = str(w._cmb_scenario.currentData() or "all")
    except Exception:
        scenario = "all"

    product_id = "all"
    try:
        if hasattr(w, "_cmb_product"):
            product_id = str(w._cmb_product.currentData() or "all")
    except Exception:
        product_id = "all"

    return UIState(
        freq_mhz=freq_mhz,
        x_km=x_km,
        h_tx_m=h_tx_m,
        h_rx_m=h_rx_m,
        propagation_model=propagation_model,
        pt_dbm=pt_dbm,
        tx_amp_db=tx_amp_db,
        rx_lna_db=rx_lna_db,
        use_ptx_pa=bool(use_ptx_pa),
        ptx_pa_dbm=float(ptx_pa_dbm),
        gt_dbi=gt_dbi,
        gr_dbi=gr_dbi,
        pr_req_dbm=pr_req_dbm,
        prreq_mode=str(prreq_mode),
        bw_mhz=float(bw_mhz),
        fade_db=fade_db,
        losses_db=losses_db,
        losses_mode=str(losses_mode),
        losses_total_db=float(losses_total_db),
        losses_cable_key=str(losses_cable_key),
        losses_cable_len_m=float(losses_cable_len_m),
        losses_conn_n=int(losses_conn_n),
        losses_conn_loss_db_each=float(losses_conn_loss_db_each),
        losses_vswr=float(losses_vswr),
        losses_extra_db=float(losses_extra_db),
        nf_db=nf_db,
        snrreq_db=snrreq_db,
        vswr=vswr,
        kfactor=kfactor,
        fresnel_mode=fresnel_mode,
        fresnel_k=fresnel_k,
        hmax_m=hmax_m,
        hstep_m=hstep_m,
        xmax_km=xmax_km,
        modulation_key=modulation_key,
        modulation_text=modulation_text,
        fade_scenario=fade_scenario,
        scenario=scenario,
        product_id=product_id,
    )


def persist_ui_state(w: "MainWindow", s: UIState) -> None:
    """Сохранить состояние в QSettings (без тяжёлой логики)."""
    st = w._settings

    st.setValue("input/freq_mhz", float(s.freq_mhz))
    st.setValue("input/x_km", float(s.x_km))
    st.setValue("input/tx_h_m", float(s.h_tx_m))
    st.setValue("input/rx_h_m", float(s.h_rx_m))

    # Scenario/product selection
    try:
        st.setValue("input/scenario", str(s.scenario))
        st.setValue("input/product_id", str(s.product_id))
    except Exception:
        pass

    try:
        st.setValue("input/propagation_model", str(getattr(s, "propagation_model", PropagationModel.FREE_SPACE.value)))
    except Exception:
        pass

    st.setValue("input/pt_dbm", float(s.pt_dbm))
    st.setValue("input/tx_amp_db", float(getattr(s, "tx_amp_db", 0.0)))
    st.setValue("input/rx_lna_db", float(getattr(s, "rx_lna_db", 0.0)))
    st.setValue("input/use_ptx_pa", 1 if bool(getattr(s, "use_ptx_pa", False)) else 0)
    st.setValue("input/ptx_pa_dbm", float(getattr(s, "ptx_pa_dbm", float(getattr(s, "pt_dbm", 30.0)))))
    st.setValue("input/gt_dbi", float(s.gt_dbi))
    st.setValue("input/gr_dbi", float(s.gr_dbi))

    st.setValue("input/pr_req_dbm", float(s.pr_req_dbm))
    st.setValue("input/fade_db", float(s.fade_db))

    # Losses (simple/detailed) traceability for reproducible exports
    try:
        st.setValue("losses/mode", str(getattr(s, "losses_mode", "simple")))
        st.setValue("losses/total_db", float(getattr(s, "losses_total_db", getattr(s, "losses_db", 0.0))))
        st.setValue("losses/cable", str(getattr(s, "losses_cable_key", "RG-213")))
        st.setValue("losses/cable_len_m", float(getattr(s, "losses_cable_len_m", 0.0)))
        st.setValue("losses/conn_n", int(getattr(s, "losses_conn_n", 0)))
        st.setValue("losses/conn_loss_db_each", float(getattr(s, "losses_conn_loss_db_each", 0.1)))
        st.setValue("losses/vswr", float(getattr(s, "losses_vswr", 1.0)))
        st.setValue("losses/extra_db", float(getattr(s, "losses_extra_db", 0.0)))
    except Exception:
        pass

    # Optional engineering inputs (UI only)
    try:
        st.setValue("input/nf_db", float(getattr(s, "nf_db", 0.0)))
        st.setValue("input/snrreq_db", float(getattr(s, "snrreq_db", 0.0)))
        st.setValue("input/vswr", float(getattr(s, "vswr", 1.0)))
        st.setValue("input/kfactor", float(getattr(s, "kfactor", 1.0)))
    except Exception:
        pass

    # optional metadata
    try:
        st.setValue("input/modulation", str(s.modulation_key))
    except Exception:
        pass

    try:
        st.setValue("plot/fresnel_mode", str(s.fresnel_mode))
    except Exception:
        pass

    st.setValue("plot/fresnel_k", float(s.fresnel_k))
    st.setValue("plot/hmax_m", float(s.hmax_m))
    st.setValue("plot/hstep_m", float(s.hstep_m))
    st.setValue("plot/xmax_km", float(s.xmax_km))


def to_link_inputs(s: UIState) -> LinkInputs:
    """Преобразовать UIState → core.LinkInputs."""
    _use_pa = bool(getattr(s, 'use_ptx_pa', False))
    _pt_dbm = float(getattr(s, 'ptx_pa_dbm', s.pt_dbm)) if _use_pa else float(s.pt_dbm)
    _tx_amp_db = 0.0 if _use_pa else float(getattr(s, 'tx_amp_db', 0.0))

    # Propagation model string should match core enum. Legacy "HATA" maps to HATA_URBAN.
    pm = str(getattr(s, "propagation_model", PropagationModel.FREE_SPACE.value))
    up = pm.upper()
    if up == "HATA" or up == "OKUMURA_HATA":
        pm = PropagationModel.HATA_URBAN.value
    elif "HATA_SUB" in up:
        pm = PropagationModel.HATA_SUBURBAN.value
    elif "HATA_RUR" in up or "OPEN" in up or up == "RURAL":
        pm = PropagationModel.HATA_RURAL.value
    elif "HATA_URB" in up:
        pm = PropagationModel.HATA_URBAN.value
    return LinkInputs(
        freq_mhz=float(s.freq_mhz),
        x_km=float(s.x_km),
        h_tx_m=float(s.h_tx_m),
        h_rx_m=float(s.h_rx_m),
        propagation_model=pm,
        pt_dbm=_pt_dbm,
        tx_amp_db=_tx_amp_db,
        rx_lna_db=float(getattr(s, "rx_lna_db", 0.0)),
        gt_dbi=float(s.gt_dbi),
        gr_dbi=float(s.gr_dbi),
        losses_db=float(s.losses_db),
        losses_mode=str(getattr(s, "losses_mode", "simple")),
        losses_total_db=float(getattr(s, "losses_total_db", getattr(s, "losses_db", 0.0))),
        losses_cable_key=str(getattr(s, "losses_cable_key", "RG-213")),
        losses_cable_len_m=float(getattr(s, "losses_cable_len_m", 0.0)),
        losses_conn_n=int(getattr(s, "losses_conn_n", 0)),
        losses_conn_loss_db_each=float(getattr(s, "losses_conn_loss_db_each", 0.1)),
        losses_vswr=float(getattr(s, "losses_vswr", 1.0)),
        losses_extra_db=float(getattr(s, "losses_extra_db", 0.0)),
        pr_req_dbm=float(s.pr_req_dbm),
        fade_db=float(s.fade_db),
        fresnel_mode=str(s.fresnel_mode),
        fresnel_k=float(s.fresnel_k),
        earth_k_factor=float(s.kfactor),
        scenario=str(getattr(s, "scenario", "all")),
        product_id=str(getattr(s, "product_id", "all")),
    )

# -*- coding: utf-8 -*-
"""kashka.core.report_rows

Небольшой генератор "табличных" метрик для экспорта (CSV/DOCX) в headless-режиме.

Зачем:
- экспорт и CLI не должны тянуть Qt;
- единое место, где определяем набор базовых метрик.

Важно:
- подписи intentionally простые (без i18n) — UI локализует отдельно.
"""

from __future__ import annotations

from typing import List, Tuple

from .calc_link import LinkInputs, LinkResult

Row = Tuple[str, str, str]


def build_basic_rows(inp: LinkInputs, out: LinkResult) -> List[Row]:
    """Собрать базовый набор метрик (для CSV/DOCX экспорта)."""

    rows: List[Row] = []

    # Core contract traceability (2.13): explicitly export which propagation model was used.
    rows.append(("Propagation model", str(getattr(inp, "propagation_model", "FREE_SPACE")), ""))

    def add(metric: str, value: float, unit: str, fmt: str) -> None:
        try:
            v = float(value)
            rows.append((metric, fmt.format(v), unit))
        except Exception:
            rows.append((metric, str(value), unit))

    add("Frequency", inp.freq_mhz, "MHz", "{:.3f}")
    add("Distance (x)", inp.x_km, "km", "{:.6f}")
    add("Slant distance", out.slant_km, "km", "{:.6f}")

    add("Tx height", inp.h_tx_m, "m", "{:.3f}")
    add("Rx height", inp.h_rx_m, "m", "{:.3f}")

    add("Pt", inp.pt_dbm, "dBm", "{:.3f}")

    tx_amp_db = float(getattr(inp, "tx_amp_db", 0.0) or 0.0)
    if tx_amp_db != 0.0:
        add("Tx chain gain", tx_amp_db, "dB", "{:.3f}")
    add("Gt", inp.gt_dbi, "dBi", "{:.3f}")
    add("Gr", inp.gr_dbi, "dBi", "{:.3f}")

    # Regression contracts expect the canonical label exactly as "Losses (Σ)".
    # UI is free to localize/rename, but headless export must stay stable.
    add("Losses (Σ)", inp.losses_db, "dB", "{:.3f}")
    # Optional traceability for losses: mode + components
    mode = getattr(inp, "losses_mode", "")
    if isinstance(mode, str) and mode:
        rows.append(("Losses mode", mode, ""))

        # For detailed mode, export the selected components as well.
        if mode == "detailed":
            try:
                from .losses import losses_breakdown

                bd = losses_breakdown(
                    mode="detailed",
                    total_db=float(getattr(inp, "losses_total_db", 0.0)),
                    freq_mhz=float(inp.freq_mhz),
                    cable_key=str(getattr(inp, "losses_cable_key", "")),
                    cable_len_m=float(getattr(inp, "losses_cable_len_m", 0.0)),
                    conn_n=int(getattr(inp, "losses_conn_n", 0)),
                    extra_db=float(getattr(inp, "losses_extra_db", 0.0)),
                    vswr=float(getattr(inp, "losses_vswr", 1.0)),
                    conn_loss_db_each=float(getattr(inp, "losses_conn_loss_db_each", 0.1)),
                )

                rows.append(("Cable", str(bd.cable_key), ""))
                rows.append(("Cable length", f"{float(bd.cable_len_m):.3f}", "m"))
                if bd.cable_att_1ghz_db_m is not None:
                    rows.append(("Cable preset at 1 GHz", f"{float(bd.cable_att_1ghz_db_m):.3f}", "dB/m"))
                if bd.cable_loss_db is not None:
                    rows.append(("Cable loss", f"{float(bd.cable_loss_db):.3f}", "dB"))

                rows.append(("Connectors", f"{int(bd.conn_n):d}", "pcs"))
                if bd.conn_loss_db_each is not None:
                    rows.append(("Connector loss each", f"{float(bd.conn_loss_db_each):.3f}", "dB"))
                if bd.conn_loss_db is not None:
                    rows.append(("Connectors loss", f"{float(bd.conn_loss_db):.3f}", "dB"))

                if bd.vswr is not None:
                    rows.append(("VSWR", f"{float(bd.vswr):.3f}", ""))
                if bd.mismatch_loss_db is not None:
                    rows.append(("Mismatch loss", f"{float(bd.mismatch_loss_db):.3f}", "dB"))

                if bd.extra_db is not None:
                    rows.append(("Extra losses", f"{float(bd.extra_db):.3f}", "dB"))
            except Exception:
                # Keep export stable even if something is missing.
                pass
    add("Fade margin", inp.fade_db, "dB", "{:.3f}")

    add("Pr (calc)", out.pr_dbm, "dBm", "{:.6f}")
    add("Pr required", inp.pr_req_dbm, "dBm", "{:.3f}")

    rx_lna_db = float(getattr(inp, "rx_lna_db", 0.0) or 0.0)
    if rx_lna_db != 0.0:
        add("Rx LNA gain", rx_lna_db, "dB", "{:.3f}")
        pr_req_eff = float(inp.pr_req_dbm) - float(rx_lna_db)
        add("Pr required (eff)", pr_req_eff, "dBm", "{:.3f}")

    add("FSPL", out.fspl_db, "dB", "{:.6f}")
    add("FSPL max", out.fspl_max_db, "dB", "{:.6f}")
    add("Margin", out.margin_db, "dB", "{:.6f}")
    add("Margin (eff)", getattr(out, "margin_eff_db", out.margin_db), "dB", "{:.6f}")

    add("Fresnel R1 mid", out.r1_mid_m, "m", "{:.6f}")
    add("Fresnel mode", getattr(inp, "fresnel_mode", ""), "", "{}")
    add("Fresnel k", inp.fresnel_k, "", "{:.3f}")
    add("Clearance needed", out.clear_need_m, "m", "{:.6f}")
    add("Clearance line", out.clear_line_m, "m", "{:.6f}")
    add("Earth k-factor", getattr(inp, "earth_k_factor", 1.0), "", "{:.6f}")
    add("Bulge mid", out.bulge_mid_m, "m", "{:.6f}")
    add("Clearance avail mid", out.clear_avail_m, "m", "{:.6f}")
    add("Clearance margin mid", out.clear_margin_m, "m", "{:.6f}")

    # D-блок (Fresnel): engineer status + worst-point info
    rows.append(("Fresnel status", str(getattr(out, "clear_status", "")), ""))
    add("Clearance ratio min", getattr(out, "clear_ratio_min", float('nan')), "", "{:.6f}")
    add("Clearance ratio required", getattr(out, "clear_ratio_req", float('nan')), "", "{:.6f}")
    add("Worst point X", getattr(out, "clear_worst_x_km", float('nan')), "km", "{:.6f}")
    add("Worst r1", getattr(out, "clear_worst_r1_m", float('nan')), "m", "{:.6f}")
    add("Worst clearance need", getattr(out, "clear_worst_need_m", float('nan')), "m", "{:.6f}")
    add("Worst clearance avail", getattr(out, "clear_worst_avail_m", float('nan')), "m", "{:.6f}")
    add("Worst clearance margin", getattr(out, "clear_worst_margin_m", float('nan')), "m", "{:.6f}")
    add("Fresnel overlap", getattr(out, "clear_overlap_pct", 0.0), "%", "{:.3f}")
    add("Fresnel penalty", getattr(out, "fresnel_penalty_db", 0.0), "dB", "{:.3f}")

    return rows

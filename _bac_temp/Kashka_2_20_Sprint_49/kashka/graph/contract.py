# -*- coding: utf-8 -*-
"""kashka.graph.contract

Контракт графика (без Qt/pyqtgraph).

Важно:
- этот модуль не должен импортировать PySide6/pyqtgraph.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class GraphParams:
    """Снимок параметров, необходимых для отрисовки графика."""

    freq_mhz: float
    h_tx_m: float
    h_rx_m: float
    pt_dbm: float
    gt_dbi: float
    gr_dbi: float
    pr_req_dbm: float
    fade_db: float
    losses_db: float
    fresnel_k: float
    hmax_m: float
    hstep_m: float
    xmax_km: float

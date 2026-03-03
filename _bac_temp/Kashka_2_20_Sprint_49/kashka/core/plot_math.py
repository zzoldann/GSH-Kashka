# -*- coding: utf-8 -*-
"""kashka.core.plot_math

Математика для построения графика (X=distance, Y=height) без привязки к UI.

Смысл:
- график (ui/graph.py) отвечает за отображение;
- этот модуль отвечает за формулы и массивы точек.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Tuple

from .rf import inv_fspl_km, lambda_m


@dataclass(frozen=True)
class PlotCurves:
    fspl_xs_km: List[float]
    fspl_hs_m: List[float]
    fresnel_xs_km: List[float]
    fresnel_hs_m: List[float]


def build_fspl_and_fresnel_curves(
    *,
    freq_mhz: float,
    h_tx_m: float,
    fspl_max_db: float,
    fresnel_k: float,
    hmax_m: float,
    hstep_m: float,
    xmax_km: float,
) -> PlotCurves:
    """Построить огибающие кривые:

    1) FSPL-огибающая: для каждой высоты приёмника вычисляем максимальную дальность
       при заданном fspl_max_db.

    2) Fresnel-огибающая (упрощённая): ограничение по расчётной зоне Френеля.

    Возвращаем списки точек X/Y.
    """

    f = float(freq_mhz)
    h_tx = float(h_tx_m)
    k = float(fresnel_k)
    hmax = float(hmax_m)
    hstep = max(1.0, float(hstep_m))
    xmax = float(xmax_km)

    d_slant_max_km = inv_fspl_km(f, float(fspl_max_db))

    xs1: List[float] = []
    hs1: List[float] = []
    xs2: List[float] = []
    hs2: List[float] = []

    lam = lambda_m(f)
    if not math.isfinite(lam) or lam <= 0:
        # fallback near 1.4 GHz
        lam = 0.214

    hmax = max(hstep, hmax)
    hh = 0.0
    while hh <= hmax + 1e-9:
        dv_km = abs(hh - h_tx) / 1000.0

        # FSPL envelope
        if math.isfinite(d_slant_max_km) and d_slant_max_km > dv_km:
            x = math.sqrt(max(0.0, d_slant_max_km ** 2 - dv_km ** 2))
            if x <= xmax:
                xs1.append(x)
                hs1.append(hh)

        # Fresnel envelope (simplified)
        if (h_tx + hh) > 0 and k > 0:
            dmax_m = ((h_tx + hh) / k) ** 2 / lam
            dmax_km = dmax_m / 1000.0
            if dmax_km > dv_km:
                x2 = math.sqrt(max(0.0, dmax_km ** 2 - dv_km ** 2))
                if x2 <= xmax:
                    xs2.append(x2)
                    hs2.append(hh)

        hh += hstep

    return PlotCurves(xs1, hs1, xs2, hs2)

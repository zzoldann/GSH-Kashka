# -*- coding: utf-8 -*-
"""kashka.core.losses

Небольшой модуль для расчёта фидерных/вспомогательных потерь.

Зачем:
- расчёт потерь должен быть тестируемым и не жить внутри UI;
- UI выбирает режим (simple/detailed), а математика остаётся в core.

Модель (простая, инженерная):
- Кабель: затухание задаётся в dB/м при 1 ГГц и масштабируется по частоте как sqrt(f/f0)
  (грубая аппроксимация, но стабильная и предсказуемая).
- Разъёмы: константа dB на каждый разъём.
- Доп. потери: вручную (dB).

Важно:
- это НЕ заменяет паспортные таблицы кабелей; это именно пресетная модель "на глаз".
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, Optional

__all__ = [
    "CABLE_PRESETS_DB_M_1GHZ",
    "cable_loss_db",
    "mismatch_loss_db",
    "LossesBreakdown",
    "losses_breakdown",
    "total_losses_db",
]


# Presets: attenuation in dB/m @ 1 GHz (rough, for engineering estimates)
CABLE_PRESETS_DB_M_1GHZ: Dict[str, float] = {
    "RG-58": 0.64,
    "RG-213": 0.22,
    "LMR-240": 0.41,
    "LMR-400": 0.22,
    "1/2\" Heliax": 0.11,
    # Extra presets (rough @1 GHz, engineering estimate)
    "RG-174": 1.30,
    "RG-316": 0.88,
    "LMR-195": 0.66,
    "LMR-600": 0.14,
    "7/8\" Heliax": 0.06,
}


def cable_loss_db(att_1ghz_db_m: float, freq_mhz: float, length_m: float) -> float:
    """Оценить потери кабеля в dB.

    f0 = 1000 MHz.
    scale = sqrt(f/f0).
    """
    try:
        att = float(att_1ghz_db_m)
        f = float(freq_mhz)
        l = float(length_m)
    except Exception:
        return 0.0

    if not (math.isfinite(att) and math.isfinite(f) and math.isfinite(l)):
        return 0.0

    if f <= 0.0 or l <= 0.0 or att <= 0.0:
        return 0.0

    scale = math.sqrt(max(0.0, f / 1000.0))
    return max(0.0, att * scale * l)


def mismatch_loss_db(vswr: float) -> float:
    """Оценить mismatch loss (dB) по VSWR.

    Γ = (VSWR-1)/(VSWR+1)
    ML = -10*log10(1-|Γ|^2)

    VSWR < 1 физически некорректен -> 0.
    """
    try:
        v = float(vswr)
    except Exception:
        return 0.0

    if not math.isfinite(v):
        return 0.0

    if v <= 1.0:
        return 0.0

    g = (v - 1.0) / (v + 1.0)
    g2 = g * g
    # avoid log(0)
    x = max(1e-12, 1.0 - g2)
    return max(0.0, -10.0 * math.log10(x))


@dataclass(frozen=True)
class LossesBreakdown:
    """Разложение потерь по компонентам.

    Договор:
    - total_db всегда >= 0 и является суммарной величиной, используемой в линк-бюджете.
    - В режиме simple компоненты могут быть None (не применимо).
    """

    mode: str
    total_db: float

    # Detailed components (optional)
    cable_key: str = ""
    cable_len_m: float = 0.0
    cable_att_1ghz_db_m: Optional[float] = None
    cable_loss_db: Optional[float] = None

    conn_n: int = 0
    conn_loss_db_each: Optional[float] = None
    conn_loss_db: Optional[float] = None

    vswr: Optional[float] = None
    mismatch_loss_db: Optional[float] = None

    extra_db: Optional[float] = None


def losses_breakdown(
    mode: str,
    total_db: float,
    freq_mhz: float,
    cable_key: str,
    cable_len_m: float,
    conn_n: int,
    extra_db: float,
    vswr: float = 1.0,
    conn_loss_db_each: float = 0.1,
) -> LossesBreakdown:
    """Единый расчёт потерь и разложения.

    Это "один источник истины" для Σ потерь: UI/таблица/экспорт должны опираться на него.
    """

    m = str(mode or "simple")

    if m != "detailed":
        try:
            t = max(0.0, float(total_db))
        except Exception:
            t = 0.0
        return LossesBreakdown(mode="simple", total_db=float(t))

    # detailed
    ck = str(cable_key or "")
    att = float(CABLE_PRESETS_DB_M_1GHZ.get(ck, 0.0))
    cl = cable_loss_db(att, float(freq_mhz), float(cable_len_m))

    try:
        n = int(conn_n)
    except Exception:
        n = 0
    if n < 0:
        n = 0

    try:
        conn_each = float(conn_loss_db_each)
    except Exception:
        conn_each = 0.1
    conn_each = max(0.0, float(conn_each))
    conn_loss = conn_each * float(n)

    ml = mismatch_loss_db(vswr)

    try:
        extra = float(extra_db)
    except Exception:
        extra = 0.0
    extra = max(0.0, float(extra))

    total = max(0.0, float(cl) + float(conn_loss) + float(extra) + float(ml))

    return LossesBreakdown(
        mode="detailed",
        total_db=float(total),
        cable_key=ck,
        cable_len_m=float(cable_len_m) if math.isfinite(float(cable_len_m)) else 0.0,
        cable_att_1ghz_db_m=float(att),
        cable_loss_db=float(cl),
        conn_n=int(n),
        conn_loss_db_each=float(conn_each),
        conn_loss_db=float(conn_loss),
        vswr=float(vswr) if math.isfinite(float(vswr)) else 1.0,
        mismatch_loss_db=float(ml),
        extra_db=float(extra),
    )


def total_losses_db(
    mode: str,
    total_db: float,
    freq_mhz: float,
    cable_key: str,
    cable_len_m: float,
    conn_n: int,
    extra_db: float,
    vswr: float = 1.0,
    conn_loss_db_each: float = 0.1,
) -> float:
    """Итоговые потери в dB.

    mode:
      - "simple"   -> используется total_db
      - "detailed" -> cable + connectors + mismatch(VSWR) + extra

    Возвращает >= 0.
    """
    return float(
        losses_breakdown(
            mode=mode,
            total_db=total_db,
            freq_mhz=freq_mhz,
            cable_key=cable_key,
            cable_len_m=cable_len_m,
            conn_n=conn_n,
            extra_db=extra_db,
            vswr=vswr,
            conn_loss_db_each=conn_loss_db_each,
        ).total_db
    )

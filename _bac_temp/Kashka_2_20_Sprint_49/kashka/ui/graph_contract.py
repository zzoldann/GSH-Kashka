# -*- coding: utf-8 -*-
"""kashka.ui.graph_contract (compat wrapper)

Контракт графика переехал в :mod:`kashka.graph.contract` (без Qt/pyqtgraph).

Этот модуль оставлен для обратной совместимости.
"""

from __future__ import annotations

from ..graph.contract import GraphParams  # re-export

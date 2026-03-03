# -*- coding: utf-8 -*-
"""kashka.ui.graph (compat wrapper)

Ранее реализация графика жила здесь. Начиная с Sprint2.5.14 она перенесена в
:kashka.graph.pg_controller: чтобы график был отделён от UI-пакета и его было
проще править/тестировать изолированно.

Этот модуль оставлен для обратной совместимости импорта.
"""

from __future__ import annotations

from ..graph.pg_controller import GraphController, SafeViewBox  # re-export

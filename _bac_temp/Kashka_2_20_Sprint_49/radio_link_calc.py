# === RULE_UI_COMMENTS_BEGIN ===
# RULE_UI_COMMENTS (ALL PROJECTS): any UI logic / magic strings / signal->slot / auto-fields (LOS) / patch-logic must have explicit comments in code.
# Notes:
# - Comment UI variables/widgets/labels/tooltips, signal->slot connections, auto-fields (LOS), and any patch heuristics.
# === RULE_UI_COMMENTS_END ===
# -*- coding: utf-8 -*-
# RULE_UI_COMMENTS (ALL PROJECTS): любая UI-логика/магические строки/signal->slot/авто-поля (LOS)/патч-логика — всегда с явными комментариями в коде.
# NOTE: Project-wide coding rule. Keep UI readable without archaeology.
# RULE_UI_COMMENTS_BEGIN
# RULE_UI_COMMENTS (ALL PROJECTS): any UI logic (variables/windows/widgets/inputs/texts/labels/tooltips),
# any 'magic' strings, any signal->slot wiring, any auto-fields (LOS etc.) and any patch logic
# MUST have explicit comments in code (readable without archaeology).
# RULE_UI_COMMENTS_END


"""SuperHronuS Kashka — Sprint2.9.1 (entrypoint wrapper)

Файл-обёртка намеренно тонкий. Основной код живёт в ./kashka/
"""
from __future__ import annotations

import sys

sys.dont_write_bytecode = True

from kashka.app import main

if __name__ == "__main__":
    raise SystemExit(main())

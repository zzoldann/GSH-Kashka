#!/usr/bin/env bash
set -euo pipefail

SPRINT_ROOT="${1:-}"
if [ -z "$SPRINT_ROOT" ] || [ ! -d "$SPRINT_ROOT" ]; then
  exit 0
fi

# bytecode caches
find "$SPRINT_ROOT" -type d -name '__pycache__' -prune -exec rm -rf {} + 2>/dev/null || true
find "$SPRINT_ROOT" -type f \( -name '*.pyc' -o -name '*.pyo' \) -delete 2>/dev/null || true

# sprint-local logs
if [ -d "$SPRINT_ROOT/_logs" ]; then
  rm -rf "$SPRINT_ROOT/_logs" 2>/dev/null || true
fi

exit 0

#!/usr/bin/env bash
set -euo pipefail

# SuperHronuS Kashka - GUI smoke test (Linux bash)
# Sprint2.9.33

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY="$ROOT/.venv/bin/python"
SMOKE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/tools/gui_smoke.py"

export PYTHONDONTWRITEBYTECODE=1
export PYTHONUTF8=1
export PYTHONIOENCODING=utf-8

if [[ ! -x "$PY" ]]; then
  echo "[FAIL] Shared venv not found at: $ROOT/.venv (expected $PY). Run ./setup_venv.sh in this sprint."
  exit 2
fi

if [[ ! -f "$SMOKE" ]]; then
  echo "[FAIL] Smoke script not found: $SMOKE"
  exit 2
fi

"$PY" "$SMOKE"

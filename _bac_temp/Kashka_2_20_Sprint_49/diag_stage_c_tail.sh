#!/usr/bin/env bash
set -euo pipefail
TAIL="${1:-240}"

LOG_ROOT="${TMPDIR:-/tmp}/Kashka_StageC_logs"
if [ -d "$HOME/.cache" ] && [ -d "$HOME/.cache/Kashka_StageC_logs" ]; then
  LOG_ROOT="$HOME/.cache/Kashka_StageC_logs"
fi

echo "[INFO] Log root: $LOG_ROOT"
if [ ! -d "$LOG_ROOT" ]; then
  echo "[WARN] Not found: $LOG_ROOT"
  exit 1
fi

latest_stage="$(ls -1t "$LOG_ROOT"/stage_c_*.log 2>/dev/null | head -n 1 || true)"
latest_3x="$(ls -1t "$LOG_ROOT"/stage_c_3x_*.log 2>/dev/null | head -n 1 || true)"
latest_errs="$(ls -1t "$LOG_ROOT"/*.err.log 2>/dev/null | head -n 3 || true)"

tail_file () {
  local path="$1"
  local n="$2"
  echo "=== Tail(${n}): ${path} ==="
  if [ -f "$path" ]; then
    tail -n "$n" "$path"
  else
    echo "[WARN] Not found: $path"
  fi
}

[ -n "$latest_stage" ] && tail_file "$latest_stage" "$TAIL" || echo "[WARN] No stage_c_*.log found."
[ -n "$latest_3x" ] && tail_file "$latest_3x" "$TAIL" || echo "[WARN] No stage_c_3x_*.log found."

if [ -n "$latest_errs" ]; then
  while IFS= read -r f; do
    [ -n "$f" ] && tail_file "$f" 120
  done <<< "$latest_errs"
fi

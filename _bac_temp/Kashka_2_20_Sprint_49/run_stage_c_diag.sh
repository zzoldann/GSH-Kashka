#!/usr/bin/env bash

# SuperHronuS Kashka - Stage C + auto DIAG bundle on FAIL
## Sprint2.18.32

clear 2>/dev/null || true

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

export KASHKA_DIAG_SKIP=1
bash "$SCRIPT_DIR/qa_stage_c_3x.sh"
EC=$?

if [ "$EC" -ne 0 ]; then
  echo
  echo "[FAIL] Stage C failed (exit=$EC). Collecting diag logs bundle..."
  if [ -f "$SCRIPT_DIR/diag_collect_logs.sh" ]; then
    bash "$SCRIPT_DIR/diag_collect_logs.sh" || true
  else
    echo "[WARN] diag_collect_logs.sh not found."
  fi
fi

exit "$EC"

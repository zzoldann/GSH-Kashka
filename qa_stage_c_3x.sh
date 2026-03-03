#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="$ROOT/.venv"


# Stage C exit-gate: 3/3 PASS + clean-tree
# Runs qa_stage_c.sh three times and then checks the tree for junk.
# Ignores virtualenv directories (.venv/venv).

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if [[ ! -f "qa_stage_c.sh" ]]; then
  echo "[FAIL] qa_stage_c.sh not found in: $SCRIPT_DIR" >&2
  exit 2
fi

LOG_ROOT="/tmp/Kashka_StageC_logs"
mkdir -p "$LOG_ROOT"
TS="$(date +%Y%m%d_%H%M%S)"
LOG_FILE="$LOG_ROOT/stage_c_3x_${TS}.log"

log() {
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "$LOG_FILE"
}

log "=== Stage C exit-gate: 3x runs (start) ==="
log "Working dir: $SCRIPT_DIR"
log "Log file: $LOG_FILE"

for i in 1 2 3; do
  log "=== Stage C run ${i}/3 ==="
  set +e
  ./qa_stage_c.sh 2>&1 | tee -a "$LOG_FILE"
  code=${PIPESTATUS[0]}
  set -e
  if [[ $code -ne 0 ]]; then
    log "[FAIL] Stage C run ${i}/3 failed with exit code ${code}"
    echo "[FAIL] Stage C run ${i}/3 failed. See log: $LOG_FILE" >&2
    exit "$code"
  fi
  log "[OK] Stage C run ${i}/3 PASS"
done

log "=== Bytecode cleanup (pre clean-tree) ==="
# Python may create __pycache__/.pyc during runs; remove before strict clean-tree.
find "$SCRIPT_DIR" \
  \( -path "$SCRIPT_DIR/.venv" -o -path "$SCRIPT_DIR/.venv/*" -o -path "$SCRIPT_DIR/venv" -o -path "$SCRIPT_DIR/venv/*" \) -prune -o \
  -type d -name '__pycache__' -print0 | xargs -0 -r rm -rf
find "$SCRIPT_DIR" \
  \( -path "$SCRIPT_DIR/.venv" -o -path "$SCRIPT_DIR/.venv/*" -o -path "$SCRIPT_DIR/venv" -o -path "$SCRIPT_DIR/venv/*" \) -prune -o \
  -type f \( -name '*.pyc' -o -name '*.pyo' \) -print0 | xargs -0 -r rm -f

log "=== Clean-tree check (post 3/3) ==="

# Find junk outside of venv folders
JUNK=$(find "$SCRIPT_DIR" \
  \( -path "$SCRIPT_DIR/.venv" -o -path "$SCRIPT_DIR/.venv/*" -o -path "$SCRIPT_DIR/venv" -o -path "$SCRIPT_DIR/venv/*" \) -prune -o \
  \( -name '__pycache__' -o -name '.pytest_cache' -o -name '.mypy_cache' -o -name '.ruff_cache' -o -name 'build' -o -name 'dist' -o -name '*.egg-info' \) -print -o \
  \( -type f \( -name '*.pyc' -o -name '*.pyo' -o -name '*.tmp' -o -name '*.bak' -o -name '*~' \) \) -print \
)

if [[ -n "$JUNK" ]]; then
  log "[FAIL] Clean-tree: junk found"
  while IFS= read -r line; do
    [[ -n "$line" ]] && log "  JUNK: $line"
  done <<< "$JUNK"
  echo "[FAIL] Clean-tree: junk found. See log: $LOG_FILE" >&2
  exit 3
fi

log "[OK] Clean-tree: OK (no junk found)"
log "=== Stage C exit-gate: 3/3 PASS + clean-tree (DONE) ==="

echo "[OK] Stage C exit-gate PASSED: 3/3 PASS + clean-tree"
echo "Log: $LOG_FILE"
exit 0

#!/usr/bin/env bash
set -euo pipefail

RUNS="${1:-}"
BASE_DIR="${2:-}"

if [ -z "$RUNS" ] || [ -z "$BASE_DIR" ]; then
  echo "[FAIL] usage: qa_stage_c_runner.sh <runs> <base_dir>" >&2
  exit 2
fi

SCRIPT_DIR="$(cd "$BASE_DIR" && pwd)"

find_repo_root() {
  local d="$1"
  for _ in {1..12}; do
    if [ -f "$d/radio_link_calc.py" ]; then
      echo "$d"
      return 0
    fi
    local p
    p="$(cd "$d/.." && pwd)"
    if [ "$p" = "$d" ]; then
      break
    fi
    d="$p"
  done
  return 1
}

REPO_ROOT=""
if [ -n "${KASHKA_REPO:-}" ] && [ -f "$KASHKA_REPO/radio_link_calc.py" ]; then
  REPO_ROOT="$(cd "$KASHKA_REPO" && pwd)"
else
  REPO_ROOT="$(find_repo_root "$SCRIPT_DIR" || true)"
fi

if [ -z "$REPO_ROOT" ]; then
  echo "[FAIL] Repo root not found (radio_link_calc.py)." >&2
  exit 2
fi

# Shared root resolver:
# 1) KASHKA_SHARED_ROOT
# 2) KASHKA_ROOT
# 3) parent(REPO_ROOT)
# 4) fallback to parent(REPO_ROOT)
normalize_shared() {
  local cand="${1:-}"
  if [ -z "$cand" ] || [ ! -d "$cand" ]; then
    return 1
  fi
  local p
  p="$(cd "$cand" && pwd)"
  if [ "$p" = "$REPO_ROOT" ]; then
    return 1
  fi
  case "$p" in
    "$REPO_ROOT"/*) return 1 ;;
  esac
  echo "$p"
  return 0
}

SHARED_ROOT=""
SHARED_ROOT="$(normalize_shared "${KASHKA_SHARED_ROOT:-}" || true)"
if [ -z "$SHARED_ROOT" ]; then
  SHARED_ROOT="$(normalize_shared "${KASHKA_ROOT:-}" || true)"
fi
if [ -z "$SHARED_ROOT" ]; then
  SHARED_ROOT="$(cd "$REPO_ROOT/.." && pwd)"
fi

# Hard safety
case "$SHARED_ROOT" in
  "$REPO_ROOT"|"$REPO_ROOT"/*)
    SHARED_ROOT="$(cd "$REPO_ROOT/.." && pwd)"
    ;;
  *)
    :
    ;;
 esac

LOG_ROOT="$SHARED_ROOT/_logs"
mkdir -p "$LOG_ROOT"
TS="$(date +%Y%m%d_%H%M%S)"
LOG_FILE="$LOG_ROOT/stage_c_${RUNS}x_${TS}.log"

CLEAN_SH="$REPO_ROOT/tools/gatepack/clean_sprint_tree.sh"
if [ -x "$CLEAN_SH" ]; then
  "$CLEAN_SH" "$REPO_ROOT" || true
fi

STAGE_SH="$REPO_ROOT/qa_stage_c.sh"
if [ ! -f "$STAGE_SH" ]; then
  echo "[FAIL] Stage C script not found: $STAGE_SH" >&2
  exit 2
fi

log() {
  local ts
  ts="$(date '+%Y-%m-%d %H:%M:%S')"
  echo "[$ts] $*" | tee -a "$LOG_FILE"
}

log "=== Stage C exit-gate: ${RUNS}x runs (start) ==="
log "Repo root: $REPO_ROOT"
log "Shared root: $SHARED_ROOT"
log "Stage C script: $STAGE_SH"
log "Log file: $LOG_FILE"

all_ok=1
for i in $(seq 1 "$RUNS"); do
  log "Step ${i}/${RUNS}"
  log "=== Stage C run ${i}/${RUNS} ==="
  set +e
  out="$($STAGE_SH 2>&1)"
  code=$?
  set -e
  printf '%s\n' "$out" | tee -a "$LOG_FILE"
  if [ $code -ne 0 ]; then
    all_ok=0
    log "[FAIL] Stage C run ${i}/${RUNS} failed with exit code $code"
    break
  fi
done

if [ -x "$CLEAN_SH" ]; then
  "$CLEAN_SH" "$REPO_ROOT" || true
fi

if [ $all_ok -eq 1 ]; then
  log "=== Stage C exit-gate: PASS (${RUNS}/${RUNS}) ==="
  exit 0
else
  log "[FAIL] Stage C failed. See log: $LOG_FILE"
  exit 2
fi

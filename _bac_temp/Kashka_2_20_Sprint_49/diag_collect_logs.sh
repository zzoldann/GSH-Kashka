#!/usr/bin/env bash
set -euo pipefail

# SuperHronuS Kashka - collect logs bundle (Linux)
# Sprint2.18.32

LAST="${1:-80}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

find_repo_root() {
  local d="$1"
  for _ in $(seq 1 12); do
    if [[ -f "$d/radio_link_calc.py" ]]; then echo "$d"; return 0; fi
    local p
    p="$(dirname "$d")"
    [[ "$p" == "$d" ]] && break
    d="$p"
  done
  return 1
}

REPO_ROOT="${KASHKA_REPO:-}"
if [[ -z "$REPO_ROOT" || ! -f "$REPO_ROOT/radio_link_calc.py" ]]; then
  REPO_ROOT="$(find_repo_root "$SCRIPT_DIR" || true)"
fi
if [[ -z "$REPO_ROOT" ]]; then
  echo "[FAIL] Repo root not found (radio_link_calc.py)." >&2
  exit 1
fi

SHARED_ROOT="${KASHKA_SHARED_ROOT:-${KASHKA_ROOT:-"$(dirname "$REPO_ROOT")"}}"
LOG_DIR="$SHARED_ROOT/_logs"
if [[ ! -d "$LOG_DIR" ]]; then
  echo "[FAIL] Logs folder not found: $LOG_DIR" >&2
  exit 1
fi

ts="$(date +%Y%m%d_%H%M%S)"
tmp="${TMPDIR:-/tmp}/Kashka_diag_${ts}"
zip="$LOG_DIR/diag_logs_${ts}.zip"

mkdir -p "$tmp"

ls -1t "$LOG_DIR" 2>/dev/null | head -n "$LAST" | while read -r f; do
  [[ -f "$LOG_DIR/$f" ]] && cp -f "$LOG_DIR/$f" "$tmp/" || true
done

{
  echo "Timestamp: $(date -Is)"
  echo "RepoRoot: $REPO_ROOT"
  echo "SharedRoot: $SHARED_ROOT"
  echo "LogsDir: $LOG_DIR"
  echo ""
  env | grep -E '^KASHKA' || true
} > "$tmp/env_snapshot.txt"

(cd "$tmp" && zip -qr "$zip" .)
rm -rf "$tmp"

echo "[OK] Logs bundle created: $zip"

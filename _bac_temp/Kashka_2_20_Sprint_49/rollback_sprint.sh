#!/usr/bin/env bash
# Roll back a sprint folder (safe prompt).
# Usage:
#   ./rollback_sprint.sh /path/to/sprint_dir [/path/to/backup.zip]
set -euo pipefail

SPRINT_DIR="${1:-}"
BACKUP_ZIP="${2:-}"

if [[ -z "$SPRINT_DIR" ]]; then
  echo "[FAIL] Missing sprint_dir. Usage: $0 /path/to/sprint_dir [/path/to/backup.zip]" >&2
  exit 1
fi

if [[ ! -d "$SPRINT_DIR" ]]; then
  echo "[FAIL] Sprint dir not found: $SPRINT_DIR" >&2
  exit 1
fi

PROJECT_ROOT="$(cd "$(dirname "$SPRINT_DIR")" && pwd)"
SPRINT_DIR="$(cd "$SPRINT_DIR" && pwd)"

echo "[INFO] Rollback will REMOVE folder:"
echo "       $SPRINT_DIR"
if [[ -n "$BACKUP_ZIP" ]]; then
  echo "[INFO] After removal, will RESTORE from ZIP:"
  echo "       $BACKUP_ZIP"
fi

read -r -p "Type YES to continue: " ans
if [[ "$ans" != "YES" ]]; then
  echo "[INFO] Canceled."
  exit 0
fi

rm -rf "$SPRINT_DIR"
echo "[OK] Removed: $SPRINT_DIR"

if [[ -n "$BACKUP_ZIP" ]]; then
  if [[ ! -f "$BACKUP_ZIP" ]]; then
    echo "[FAIL] Backup zip not found: $BACKUP_ZIP" >&2
    exit 1
  fi
  unzip -o "$BACKUP_ZIP" -d "$PROJECT_ROOT" >/dev/null
  echo "[OK] Restored into: $PROJECT_ROOT"
fi

echo "[OK] Rollback complete."

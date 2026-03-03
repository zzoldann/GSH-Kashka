#!/usr/bin/env bash
set -euo pipefail

# SuperHronuS Kashka - export ALL sample profiles (Linux bash)
# Sprint2.9.1

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="$ROOT/.venv"

if [ ! -d "$VENV_DIR" ]; then
  echo "[ERR] .venv not found. Run ./setup_venv.sh first." >&2
  exit 1
fi

# shellcheck disable=SC1091
source "$VENV_DIR/bin/activate"

export PYTHONDONTWRITEBYTECODE=1

ENTRY="./radio_link_calc.py"
PROFILES_DIR="./sample_profiles_P1812"
OUT_BASE="/tmp/Kashka_batch_export"

rm -rf "$OUT_BASE" || true
mkdir -p "$OUT_BASE"

echo "[INFO] Export all profiles to: $OUT_BASE"
python "$ENTRY" --batch-dir "$PROFILES_DIR" --export-dir "$OUT_BASE"

echo "[OK] Batch export finished."
echo "Open folder: $OUT_BASE"

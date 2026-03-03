#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="$ROOT/.venv"


# SuperHronuS Kashka - run headless (Linux bash)
# Sprint2.9.1

if [ ! -d "$VENV_DIR" ]; then
  echo "[ERR] .venv not found. Run ./setup_venv.sh first." >&2
  exit 1
fi

# shellcheck disable=SC1091
source "$VENV_DIR/bin/activate"

export PYTHONDONTWRITEBYTECODE=1

ENTRY="./radio_link_calc.py"
DEFAULT_PROFILE="./sample_profiles_P1812/Z_Losses_Detailed_AdaptiveFresnel_M15.json"
DEFAULT_OUT="/tmp/Kashka_out_export"

if [ "$#" -eq 0 ]; then
  set -- --calc-profile "$DEFAULT_PROFILE" --export-dir "$DEFAULT_OUT"
fi

python "$ENTRY" "$@"

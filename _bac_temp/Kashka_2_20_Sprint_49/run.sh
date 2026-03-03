#!/usr/bin/env bash
set -euo pipefail

# SuperHronuS Kashka - run wrapper (Linux bash)
# Sprint2.18.26

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$SCRIPT_DIR"

# Shared root resolver (RegOps)
# Priority: KASHKA_SHARED_ROOT -> KASHKA_ROOT -> parent of repo root
SHARED_ROOT="${KASHKA_SHARED_ROOT:-${KASHKA_ROOT:-"$(cd "$REPO_ROOT/.." && pwd)"}}"
VENV_DIR="$SHARED_ROOT/.venv"

PY=${PYTHON:-python3}

if [ ! -d "$VENV_DIR" ]; then
  echo "[ERR] .venv not found at: $VENV_DIR. Run ./setup_venv.sh first." >&2
  exit 1
fi

# shellcheck disable=SC1091
source "$VENV_DIR/bin/activate"

export PYTHONDONTWRITEBYTECODE=1

# UI-only runtime patch (sitecustomize.py) must not run for headless CLI paths.
headless=0
for a in "$@"; do
  case "$a" in
    --regression|--calc-profile|--batch-dir|--export-dir|--headless|--no-gui)
      headless=1
      ;;
  esac
done

if [ "$headless" -eq 1 ]; then
  export KASHKA_HEADLESS=1
  unset KASHKA_GUI || true
else
  export KASHKA_GUI=1
  unset KASHKA_HEADLESS || true
fi

"$PY" radio_link_calc.py "$@"

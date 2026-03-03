#!/usr/bin/env bash
set -euo pipefail

# SuperHronuS Kashka - setup venv (Linux bash)
# Sprint2.18.26

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$SCRIPT_DIR"

# Shared root resolver (RegOps)
# Priority: KASHKA_SHARED_ROOT -> KASHKA_ROOT -> parent of repo root
SHARED_ROOT="${KASHKA_SHARED_ROOT:-${KASHKA_ROOT:-"$(cd "$REPO_ROOT/.." && pwd)"}}"
VENV_DIR="$SHARED_ROOT/.venv"

PY=${PYTHON:-python3}

mkdir -p "$SHARED_ROOT"

if [ ! -d "$VENV_DIR" ]; then
  "$PY" -m venv "$VENV_DIR"
fi

# shellcheck disable=SC1091
source "$VENV_DIR/bin/activate"

export PYTHONDONTWRITEBYTECODE=1

"$PY" -m pip install --upgrade pip

# Core + GUI
"$PY" -m pip install -r requirements_core.txt -r requirements_gui.txt

echo "[OK] venv ready at: $VENV_DIR"

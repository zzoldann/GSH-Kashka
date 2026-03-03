#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

ROOT="$SCRIPT_DIR"
VENV_DIR="$SCRIPT_DIR/../.venv"


# SuperHronuS Kashka - Stage C gate (Headless + DOCX export/check)
# Sprint2.8.32

if [ ! -d "$VENV_DIR" ]; then
  echo "[ERR] Shared venv not found: $VENV_DIR" >&2
  echo "[HINT] Create shared venv in parent folder (project root)" >&2
  exit 1
fi

# shellcheck disable=SC1091
source "$VENV_DIR/bin/activate"

export PYTHONDONTWRITEBYTECODE=1

# QA is headless: keep UI-only sitecustomize patches disabled.
export KASHKA_HEADLESS=1
unset KASHKA_GUI || true

# One log per run (kept OUTSIDE repo tree to not break clean-tree checks)
LOG_DIR="${TMPDIR:-/tmp}/Kashka_StageC_logs"
mkdir -p "$LOG_DIR"
LOG_PATH="$LOG_DIR/stage_c_$(date +%Y%m%d_%H%M%S).log"
exec > >(tee -a "$LOG_PATH") 2>&1

echo "[INFO] Stage C log: $LOG_PATH"
echo "[INFO] Repo root: $ROOT"
cd "$ROOT"

PY=python
ENTRY="./radio_link_calc.py"
PROFILES_DIR="./sample_profiles_P1812"
PROFILE_ONE="${PROFILES_DIR}/Z_Losses_Detailed_AdaptiveFresnel_M15.json"

fail() {
  echo "[FAIL] $1" >&2
  exit 1
}

info() {
  echo "[INFO] $1"
}

ok() {
  echo "[OK] $1"
}

[ -f "$ENTRY" ] || fail "Entrypoint missing: $ENTRY"

info "Python: $(command -v "$PY")"

# Preflight (source-level): ensure GUI LOS updater exists (avoid regression like missing _update_los)
MW="./kashka/ui/main_window.py"
[ -f "$MW" ] || fail "MainWindow source missing: $MW"
grep -q "def _update_los" "$MW" || fail "Preflight: missing def _update_los in $MW"
ok "Preflight: MainWindow._update_los present."

echo "=== Stage C: Repo preflight ==="
"$PY" ./tools/preflight_repo.py
ok "Repo preflight: OK"

echo "=== Stage C: ASCII-only scripts ==="
"$PY" ./tools/check_ascii_ps.py
ok "ASCII-only scripts: OK"

echo "=== Stage C: Syntax check (no bytecode) ==="
"$PY" ./tools/syntax_check.py
ok "Syntax check: OK"

echo "=== Stage C: Regression ==="
"$PY" "$ENTRY" --regression --profiles "$PROFILES_DIR"
ok "Regression passed."

echo
echo "=== Stage C: export-dir + DOCX check ==="
TMP_OUT="${TMPDIR:-/tmp}/Kashka_qa_export_$(date +%Y%m%d_%H%M%S)_$$"
rm -rf "$TMP_OUT"
"$PY" "$ENTRY" --calc-profile "$PROFILE_ONE" --export-dir "$TMP_OUT"
[ -f "$TMP_OUT/results.csv" ] || fail "export-dir: results.csv missing"
[ -f "$TMP_OUT/results.json" ] || fail "export-dir: results.json missing"

[ -f "$TMP_OUT/report.docx" ] || fail "export-dir: report.docx missing (DOCX is required)"
"$PY" ./tools/docx_check.py "$TMP_OUT/report.docx"
ok "DOCX export + docx_check: OK"

rm -rf "$TMP_OUT"

echo
echo "=== Stage C: batch-dir (strict) ==="
TMP_BATCH="${TMPDIR:-/tmp}/Kashka_qa_batch_$(date +%Y%m%d_%H%M%S)_$$"
rm -rf "$TMP_BATCH"
"$PY" "$ENTRY" --batch-dir "$PROFILES_DIR" --export-dir "$TMP_BATCH"

# Export dir must not be empty
ANY_FILE=$(find "$TMP_BATCH" -type f | head -n 1 || true)
[ -n "$ANY_FILE" ] || fail "batch-dir: export tree is empty"

# STRICT: for EACH profile, require results.csv/results.json/report.docx + docx_check PASS.
shopt -s nullglob
PROFILES=("$PROFILES_DIR"/*.json)
shopt -u nullglob

if [ ${#PROFILES[@]} -eq 0 ]; then
  fail "batch-dir: no .json profiles in $PROFILES_DIR"
fi

ERRS=()
for pf in "${PROFILES[@]}"; do
  stem=$(basename "$pf" .json)
  out="$TMP_BATCH/$stem"
  csv="$out/results.csv"
  js="$out/results.json"
  doc="$out/report.docx"

  if [ ! -d "$out" ]; then ERRS+=("$stem: missing out dir"); continue; fi
  if [ ! -f "$csv" ]; then ERRS+=("$stem: results.csv missing"); continue; fi
  if [ ! -f "$js" ]; then ERRS+=("$stem: results.json missing"); continue; fi
  if [ ! -f "$doc" ]; then ERRS+=("$stem: report.docx missing"); continue; fi

  if ! "$PY" ./tools/docx_check.py "$doc"; then
    ERRS+=("$stem: docx_check FAIL")
    continue
  fi
done

if [ ${#ERRS[@]} -gt 0 ]; then
  preview=$(printf "%s; " "${ERRS[@]:0:8}")
  fail "batch-dir strict check failed: $preview"
fi

ok "batch-dir strict: OK (${#PROFILES[@]} profiles)"

rm -rf "$TMP_BATCH"

# Cleanup: remove bytecode caches created during this run (keep repo tree clean)
find "$SCRIPT_DIR" \
  \( -path "$SCRIPT_DIR/.venv" -o -path "$SCRIPT_DIR/.venv/*" -o -path "$SCRIPT_DIR/venv" -o -path "$SCRIPT_DIR/venv/*" \) -prune -o \
  -type d -name '__pycache__' -print0 | xargs -0 -r rm -rf
find "$SCRIPT_DIR" \
  \( -path "$SCRIPT_DIR/.venv" -o -path "$SCRIPT_DIR/.venv/*" -o -path "$SCRIPT_DIR/venv" -o -path "$SCRIPT_DIR/venv/*" \) -prune -o \
  -type f \( -name '*.pyc' -o -name '*.pyo' \) -print0 | xargs -0 -r rm -f

ok "Stage C gate passed."

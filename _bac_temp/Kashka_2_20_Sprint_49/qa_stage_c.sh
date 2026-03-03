#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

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
elif REPO_ROOT="$(find_repo_root "$SCRIPT_DIR")"; then
  :
elif REPO_ROOT="$(find_repo_root "$(pwd)")"; then
  :
else
  echo "[ERR] Repo root not found (radio_link_calc.py)." >&2
  echo "[HINT] Unpack GatePack_STABLE inside sprint folder or export KASHKA_REPO=/path/to/sprint." >&2
  exit 1
fi

cd "$REPO_ROOT"

ROOT="$REPO_ROOT"

SHARED_ROOT="$(cd "$REPO_ROOT/.." && pwd)"
VENV_DIR="$SHARED_ROOT/.venv"


# SuperHronuS Kashka - Stage C gate (Headless + DOCX export/check)
# Sprint2.9.7

if [ ! -d "$VENV_DIR" ]; then
  echo "[ERR] Shared venv not found: $VENV_DIR" >&2
  echo "[HINT] Create shared venv in parent folder (project root)" >&2
  exit 1
fi

# shellcheck disable=SC1091
source "$VENV_DIR/bin/activate"

export PYTHONDONTWRITEBYTECODE=1

# Clean-tree scrub (caches/junk)
find "$REPO_ROOT" -type d \( -name "__pycache__" -o -name ".pytest_cache" -o -name ".mypy_cache" -o -name ".ruff_cache" -o -name "logs" -o -name "build" -o -name "dist" -o -name ".eggs" \) -prune -exec rm -rf {} + 2>/dev/null || true
find "$REPO_ROOT" -type d -name "*.egg-info" -prune -exec rm -rf {} + 2>/dev/null || true
find "$REPO_ROOT" -type f \( -name "*.pyc" -o -name "*.pyo" -o -name "*.tmp" -o -name "*.bak" -o -name "*.log" -o -name "Thumbs.db" -o -name ".DS_Store" \) -delete 2>/dev/null || true


# QA is headless: keep UI-only sitecustomize patches disabled.
export KASHKA_HEADLESS=1
unset KASHKA_GUI || true

# One log per run (kept OUTSIDE repo tree to not break clean-tree checks)
LOG_DIR="$SHARED_ROOT/_logs"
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
# Preflight (source-level): enforce export contract (DTO-only). Avoid regression to "two sources of truth".
if grep -q "rows = self\._rows" "$MW"; then
  fail "Preflight: export fallback found (rows = self._rows). Exports must use DTO rows only."
fi
ok "Preflight: exports are DTO-only (no rows = self._rows fallback)."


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


echo "=== Stage C: MAT influence check ==="
"$PY" ./tools/mat_influence_check.py
ok "MAT influence check: OK"

echo "=== Stage C: Golden math check ==="
"" ./tools/golden_math_check.py
ok "Golden math check: OK"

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
echo "=== Stage C: export-zip + bundle_check ==="
TMP_ZIP="${TMPDIR:-/tmp}/Kashka_qa_bundle_$(date +%Y%m%d_%H%M%S)_$$.zip"
rm -f "$TMP_ZIP" || true
"$PY" "$ENTRY" --calc-profile "$PROFILE_ONE" --export-zip "$TMP_ZIP"
[ -f "$TMP_ZIP" ] || fail "export-zip: bundle zip missing"
"$PY" ./tools/bundle_check.py "$TMP_ZIP"
ok "Bundle ZIP export + bundle_check: OK"
rm -f "$TMP_ZIP" || true

echo

echo "=== Stage C: compare-docx + compare_docx_check ==="
TMP_CMP="${TMPDIR:-/tmp}/Kashka_qa_compare_$(date +%Y%m%d_%H%M%S)_$$.docx"
rm -f "$TMP_CMP" || true
"$PY" ./tools/export_compare_headless.py ten4_a2g_915_baseline taisync_a2g_lc10w_1437_36km_m15 "$TMP_CMP"
[ -f "$TMP_CMP" ] || fail "compare-docx: docx missing"
"$PY" ./tools/compare_docx_check.py "$TMP_CMP"
ok "Compare DOCX export + compare_docx_check: OK"
rm -f "$TMP_CMP" || true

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

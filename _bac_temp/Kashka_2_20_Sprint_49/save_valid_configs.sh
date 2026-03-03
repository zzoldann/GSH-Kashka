#!/usr/bin/env bash
set -euo pipefail

ROOT="${1:-.}"
PROFILE_PATH="${2:-}"
OUTROOT="${3:-$ROOT/_configs}"

SPRINT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TS="$(date +%Y%m%d_%H%M%S)"
OUTDIR="$OUTROOT/valid_$TS"
LOGROOT="$ROOT/_logs"
LOG="$LOGROOT/save_valid_configs_$TS.log"

mkdir -p "$OUTDIR" "$LOGROOT"

{
  echo "[INFO] SprintRoot: $SPRINT_ROOT"
  echo "[INFO] OutDir: $OUTDIR"

  copy_if_exists () {
    local src="$1"
    local dst="$2"
    if [ -e "$src" ]; then
      mkdir -p "$(dirname "$dst")"
      cp -a "$src" "$dst"
      return 0
    fi
    return 1
  }

  copy_if_exists "$SPRINT_ROOT/docs" "$OUTDIR/docs" || true
  copy_if_exists "$SPRINT_ROOT/icon.png" "$OUTDIR/icon.png" || true
  copy_if_exists "$SPRINT_ROOT/SuperHronuS_Kashka.desktop" "$OUTDIR/SuperHronuS_Kashka.desktop" || true

  copy_if_exists "$SPRINT_ROOT/qa_stage_c_3x.ps1" "$OUTDIR/qa_stage_c_3x.ps1" || true
  copy_if_exists "$SPRINT_ROOT/qa_stage_c_3x.cmd" "$OUTDIR/qa_stage_c_3x.cmd" || true
  copy_if_exists "$SPRINT_ROOT/qa_stage_c_3x.sh" "$OUTDIR/qa_stage_c_3x.sh" || true
  copy_if_exists "$SPRINT_ROOT/bootstrap_gatepack_stable.ps1" "$OUTDIR/bootstrap_gatepack_stable.ps1" || true
  copy_if_exists "$SPRINT_ROOT/Kashka_StageC_GatePack_STABLE.zip" "$OUTDIR/Kashka_StageC_GatePack_STABLE.zip" || true

  copy_if_exists "$SPRINT_ROOT/sample_profiles_P1812" "$OUTDIR/sample_profiles_P1812" || true

  if [ -n "$PROFILE_PATH" ]; then
    copy_if_exists "$PROFILE_PATH" "$OUTDIR/profile.json" || true
  fi

  (cd "$OUTDIR" && find . -type f -print0 | sort -z | xargs -0 sha256sum) > "$OUTDIR/MANIFEST_SHA256.txt"

  echo "[OK] Saved valid configs: $OUTDIR"
  echo "[OK] Manifest: $OUTDIR/MANIFEST_SHA256.txt"
} | tee "$LOG"

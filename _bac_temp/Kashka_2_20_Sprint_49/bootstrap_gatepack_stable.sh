#!/usr/bin/env bash
# bootstrap_gatepack_stable.sh
# Ensures GatePack_STABLE exists (restore from Kashka_StageC_GatePack_STABLE.zip if needed).

set -euo pipefail

ZIP_PATH="${1:-./Kashka_StageC_GatePack_STABLE.zip}"
DEST_PATH="${2:-./GatePack_STABLE}"

has_gate() {
  [[ -f "${DEST_PATH}/qa_stage_c_3x.sh" ]] || [[ -f "${DEST_PATH}/qa_stage_c_3x.ps1" ]]
}

if has_gate; then
  echo "[OK] GatePack_STABLE already present."
  exit 0
fi

if [[ ! -f "${ZIP_PATH}" ]]; then
  echo "[MISS] GatePack zip not found: ${ZIP_PATH}"
  echo "[HINT] Put Kashka_StageC_GatePack_STABLE.zip next to this script, or restore GatePack_STABLE folder."
  exit 2
fi

rm -rf "${DEST_PATH}"
mkdir -p "${DEST_PATH}"

# unzip into DEST_PATH (zip is expected to be flat: qa_* at root, tools/ under it)
unzip -o "${ZIP_PATH}" -d "${DEST_PATH}" >/dev/null

if has_gate; then
  echo "[OK] GatePack_STABLE restored from zip."
  exit 0
fi

echo "[FAIL] GatePack_STABLE restore did not produce qa_stage_c_3x."
exit 3

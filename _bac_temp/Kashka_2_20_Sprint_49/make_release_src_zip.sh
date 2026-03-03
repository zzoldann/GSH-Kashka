#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUT_DIR="$(pwd)"

if [[ "$ROOT" =~ Kashka_2_13_Sprint_([0-9]+)$ ]]; then
  SPRINT_N="${BASH_REMATCH[1]}"
else
  echo "[FAIL] Cannot detect sprint number from folder name: $ROOT" >&2
  exit 1
fi

ZIP_NAME="SuperHronuS_Kashka_v2_13_Sprint_${SPRINT_N}_src.zip"
SHA_NAME="SHA256_SuperHronuS_Kashka_v2_13_Sprint_${SPRINT_N}_src.txt"

ZIP_PATH="${OUT_DIR}/${ZIP_NAME}"
SHA_PATH="${OUT_DIR}/${SHA_NAME}"

echo "[INFO] Sprint: ${SPRINT_N}"
echo "[INFO] Root:   ${ROOT}"
echo "[INFO] Out:    ${OUT_DIR}"
echo "[INFO] ZIP:    ${ZIP_NAME}"
echo "[INFO] SHA:    ${SHA_NAME}"

rm -f "${ZIP_PATH}" "${SHA_PATH}"

tmp="$(mktemp -d)"
staging="${tmp}/$(basename "${ROOT}")"
mkdir -p "${staging}"

# copy files excluding venv/cache/git/build outputs
rsync -a \
  --exclude ".venv" \
  --exclude "__pycache__" \
  --exclude "logs" \
  --exclude "_logs" \
  --exclude "_inbox" \
  --exclude ".pytest_cache" \
  --exclude ".mypy_cache" \
  --exclude ".ruff_cache" \
  --exclude ".idea" \
  --exclude ".vscode" \
  --exclude "*.log" \
  --exclude "*.tmp" \
  --exclude "*.pyc" \
  --exclude "*.pyo" \
  --exclude "dist" \
  --exclude "build" \
  --exclude "output" \
  --exclude "_out" \
  --exclude ".git" \
  --exclude ".gitignore" \
  --exclude "SuperHronuS_Kashka*_src.zip" \
  --exclude "SHA256_SuperHronuS_Kashka*_src.txt" \
  "${ROOT}/" "${staging}/"

( cd "${tmp}" && zip -qr "${ZIP_PATH}" "$(basename "${ROOT}")" )

hash="$(sha256sum "${ZIP_PATH}" | awk '{print tolower($1)}')"
printf "%s  %s\n" "${hash}" "${ZIP_NAME}" > "${SHA_PATH}"

echo "[OK] Created: ${ZIP_PATH}"
echo "[OK] SHA256:  ${hash}"

rm -rf "${tmp}"

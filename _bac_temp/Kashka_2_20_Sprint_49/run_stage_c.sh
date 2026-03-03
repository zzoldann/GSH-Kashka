#!/usr/bin/env bash
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SHARED_ROOT="$(cd "${REPO_ROOT}/.." && pwd)"
export PYTHONDONTWRITEBYTECODE=1
cd "${REPO_ROOT}"

if [[ "${1:-}" == "--gatepack" ]]; then
  shift
  bash "./GatePack_STABLE/qa_stage_c_3x.sh" "$@"
else
  bash "./qa_stage_c_3x.sh" "$@"
fi

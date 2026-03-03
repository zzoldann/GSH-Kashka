#!/usr/bin/env bash
set -euo pipefail

ACTION="${1:-ui}"

case "${ACTION,,}" in
  ui)
    bash "$(dirname "$0")/run_ui.sh"
    ;;
  stagec)
    bash "$(dirname "$0")/qa_stage_c_3x.sh"
    ;;
  stagec_diag)
    bash "$(dirname "$0")/run_stage_c_diag.sh"
    ;;
  diag)
    bash "$(dirname "$0")/diag_collect_logs.sh"
    ;;
  resetui)
    echo "[INFO] resetui: not implemented on Linux (no registry/QSettings store)."
    ;;
  help|-h|--help)
    ;;
  *)
    echo "[FAIL] Unknown action: ${ACTION}" >&2
    exit 2
    ;;
esac

if [[ "${ACTION,,}" =~ ^(help|-h|--help)$ ]]; then
  echo "RUN_CURRENT.sh [ui|stagec|stagec_diag|diag]"
  echo "  ui          - start GUI"
  echo "  stagec      - Stage C (3x)"
  echo "  stagec_diag - Stage C (3x) + auto diag pack on FAIL"
  echo "  diag        - collect logs to diag_logs_*.zip"
fi

#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUNNER="$SCRIPT_DIR/tools/gatepack/qa_stage_c_runner.sh"
exec "$RUNNER" 2 "$SCRIPT_DIR"

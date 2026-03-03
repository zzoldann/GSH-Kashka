#!/usr/bin/env bash
set -euo pipefail

clear || true
echo "[INFO] SuperHronuS Kashka: starting UI (Sprint_17)"

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec "$ROOT/run.sh"

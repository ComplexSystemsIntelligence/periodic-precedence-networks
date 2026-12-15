#!/usr/bin/env bash
# Recompute every table and figure of the paper into results/.
set -euo pipefail
cd "$(dirname "$0")/.."
python -m periodnet.cli reproduce --out results "$@"

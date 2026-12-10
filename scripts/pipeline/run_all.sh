#!/usr/bin/env bash
# Run the full Jaipur world pipeline (00→05), idempotently.
# Usage: bash scripts/pipeline/run_all.sh [--force]
#
# --force: delete the download cache first so step 00 re-fetches everything
# (default: reuse scripts/pipeline/cache/, making re-runs fast).
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="$HERE/../../tools/venv-pipeline/bin/python"

if [[ ! -x "$PY" ]]; then
  echo "run_all: missing venv at tools/venv-pipeline (see requirements.txt)" >&2
  exit 1
fi

if [[ "${1:-}" == "--force" ]]; then
  echo "run_all: --force -> clearing scripts/pipeline/cache/"
  rm -rf "$HERE/cache"
fi

cd "$HERE/../.."
for step in 00_download 01_process 02_chunks 03_heightmap 04_minimap 05_validate; do
  echo "=============================================================="
  echo ">>> $step"
  echo "=============================================================="
  "$PY" "$HERE/$step.py"
done

echo "run_all: DONE — public/world/ regenerated."

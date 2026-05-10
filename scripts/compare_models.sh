#!/usr/bin/env bash
# Compare all three models. You'll need to manually restart the LLM server
# between models (since each loads a different one in vRAM).
#
# Recommended flow:
#   1. Terminal A: bash scripts/start_server.sh qwen3-4b
#      Terminal B: bash scripts/run_benchmark.sh qwen3-4b
#      → Stop server in Terminal A (Ctrl-C)
#   2. Terminal A: bash scripts/start_server.sh qwen3-14b
#      Terminal B: bash scripts/run_benchmark.sh qwen3-14b
#      → Stop server
#   3. Terminal A: bash scripts/start_server.sh qwen3-30b-a3b
#      Terminal B: bash scripts/run_benchmark.sh qwen3-30b-a3b
#
# Then this script renders all results side by side:
#   bash scripts/compare_models.sh
set -euo pipefail

cd "$(dirname "$0")/.."

if ls results/run_*.json >/dev/null 2>&1; then
  python -m src.report results/run_*.json
else
  echo "No results found in results/" >&2
  echo "Run benchmarks first: bash scripts/run_benchmark.sh <alias>" >&2
  exit 1
fi

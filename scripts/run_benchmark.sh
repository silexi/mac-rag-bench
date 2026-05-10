#!/usr/bin/env bash
# Run the concurrency benchmark for one model.
#
# Pre-requisites:
#   - Qdrant up (docker compose up -d) and corpus ingested (scripts/ingest_corpus.sh)
#   - LLM server running in another terminal (scripts/start_server.sh <alias>)
#
# Usage:
#   bash scripts/run_benchmark.sh                # default qwen3-14b
#   bash scripts/run_benchmark.sh qwen3-4b
#   bash scripts/run_benchmark.sh qwen3-30b-a3b
set -euo pipefail

cd "$(dirname "$0")/.."

ALIAS="${1:-qwen3-14b}"

# Sanity checks
LLM_SERVER_URL="${LLM_SERVER_URL:-http://127.0.0.1:8000/v1}"
if ! curl -sf "${LLM_SERVER_URL%/v1}/v1/models" >/dev/null 2>&1; then
  echo "LLM server not reachable at $LLM_SERVER_URL" >&2
  echo "Start it with: bash scripts/start_server.sh $ALIAS" >&2
  exit 1
fi

QDRANT_URL="${QDRANT_URL:-http://127.0.0.1:6333}"
if ! curl -sf "${QDRANT_URL}/" >/dev/null 2>&1; then
  echo "Qdrant not reachable at $QDRANT_URL" >&2
  exit 1
fi

echo "Running benchmark for alias=$ALIAS"
echo "  LLM:    $LLM_SERVER_URL"
echo "  Qdrant: $QDRANT_URL"
echo
python -m src.load_test --model "$ALIAS"

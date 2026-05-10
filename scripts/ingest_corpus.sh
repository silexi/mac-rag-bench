#!/usr/bin/env bash
# Ingest the corpus into Qdrant. Run once before benchmarking, or whenever
# you change documents under corpus/.
#
# Usage: bash scripts/ingest_corpus.sh
set -euo pipefail

cd "$(dirname "$0")/.."

# Verify Qdrant is reachable
QDRANT_URL="${QDRANT_URL:-http://127.0.0.1:6333}"
if ! curl -sf "${QDRANT_URL}/" >/dev/null 2>&1; then
  echo "Qdrant not reachable at $QDRANT_URL" >&2
  echo "Start it with: docker compose up -d" >&2
  exit 1
fi

echo "Ingesting corpus → Qdrant ($QDRANT_URL)"
python -m src.ingest

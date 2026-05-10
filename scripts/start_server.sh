#!/usr/bin/env bash
# Start the LLM server (vllm-mlx) for the chosen model alias.
#
# Usage:
#   bash scripts/start_server.sh qwen3-14b
#   bash scripts/start_server.sh qwen3-4b
#   bash scripts/start_server.sh qwen3-30b-a3b
#
# Run this in a dedicated terminal. Keep it open while benchmarking.
set -euo pipefail

cd "$(dirname "$0")/.."
source .env 2>/dev/null || true

ALIAS="${1:-qwen3-14b}"

case "$ALIAS" in
  qwen3-4b|small)
    MODEL="${LLM_MODEL_SMALL:-mlx-community/Qwen3-4B-Instruct-2507-4bit}"
    ;;
  qwen3-14b|medium)
    MODEL="${LLM_MODEL_MEDIUM:-mlx-community/Qwen3-14B-4bit}"
    ;;
  qwen3-30b-a3b|large)
    MODEL="${LLM_MODEL_LARGE:-mlx-community/Qwen3-Coder-30B-A3B-4bit-DWQ}"
    ;;
  *)
    echo "Unknown alias: $ALIAS" >&2
    echo "Use one of: qwen3-4b qwen3-14b qwen3-30b-a3b" >&2
    exit 1
    ;;
esac

PORT="${PORT:-8000}"
HOST="${HOST:-127.0.0.1}"

echo "Starting vllm-mlx server"
echo "  Model: $MODEL"
echo "  Listen: $HOST:$PORT"
echo "  Continuous batching: on"
echo

if ! command -v vllm-mlx >/dev/null 2>&1; then
  echo "vllm-mlx not found." >&2
  echo "Install with: pip install vllm-mlx" >&2
  echo "If that fails: pip install git+https://github.com/waybarrios/vllm-mlx" >&2
  echo
  echo "Alternative (Apple's official server, no continuous batching):" >&2
  echo "  python -m mlx_lm.server --model $MODEL --host $HOST --port $PORT" >&2
  exit 1
fi

# --continuous-batching enables paged KV cache + scheduled decoding.
# Add --max-model-len <N> if you hit context-length issues; vllm-mlx default is fine for our queries.
exec vllm-mlx serve "$MODEL" \
  --host "$HOST" \
  --port "$PORT" \
  --continuous-batching

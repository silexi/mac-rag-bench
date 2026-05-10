#!/usr/bin/env bash
# Download all benchmark models from HuggingFace.
# Models are cached under ~/.cache/huggingface/hub by default.
#
# Usage: bash scripts/download_models.sh
set -euo pipefail

cd "$(dirname "$0")/.."
source .env 2>/dev/null || true

# Defaults match .env.example
LLM_MODEL_SMALL="${LLM_MODEL_SMALL:-mlx-community/Qwen3-4B-Instruct-2507-4bit}"
LLM_MODEL_MEDIUM="${LLM_MODEL_MEDIUM:-mlx-community/Qwen3-14B-4bit}"
LLM_MODEL_LARGE="${LLM_MODEL_LARGE:-mlx-community/Qwen3-Coder-30B-A3B-4bit-DWQ}"
EMBED_MODEL="${EMBED_MODEL:-mlx-community/bge-m3-mlx-fp16}"

if ! command -v huggingface-cli >/dev/null 2>&1; then
  echo "huggingface-cli not found. Installing huggingface_hub[cli]..."
  pip install -U "huggingface_hub[cli]"
fi

echo "Downloading models (this can take 30-60 min on first run, ~25-40GB total)..."
echo

for model in "$LLM_MODEL_SMALL" "$LLM_MODEL_MEDIUM" "$LLM_MODEL_LARGE" "$EMBED_MODEL"; do
  echo "→ $model"
  huggingface-cli download "$model" --quiet
done

echo
echo "Done. Models cached at: $(huggingface-cli env 2>/dev/null | grep -i 'cache' || echo '~/.cache/huggingface/hub')"

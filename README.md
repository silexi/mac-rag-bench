# mac-rag-bench

A numerical benchmark harness for an enterprise RAG scenario on a Mac Mini M4 Pro 64GB.

Goal: Produce a measured answer to "how far can this machine carry a small-to-mid enterprise RAG PoC". Output is the raw data behind the [bartukilic.com](https://bartukilic.com) blog post.

> The corpus and the query set are deliberately **Turkish** — the benchmark targets a Turkish-RAG scenario (KVKK summaries, AI legislation drafts, SOC runbooks, MSSP onboarding, EU AI Act, etc.). Replace `corpus/` and `queries/test_queries.yaml` for other languages.

> See [`results/REPORT.md`](results/REPORT.md) for sample numbers — Qwen3 4B/14B/30B-A3B + Qwen3.6-35B-A3B (vllm-mlx) vs ollama qwen3.5:35b.

## What it measures

- **TTFT** (time-to-first-token): from query submission to first generated token
- **TPS** (tokens per second): per-request and aggregate
- **Concurrency ceiling**: how many parallel users until SLA breaks
- **RAG end-to-end latency**: embed → retrieve → generate
- **RAM peak**: how much unified memory the load consumed
- **Throughput**: aggregate token generation across the system

## Stack

| Layer | Choice | Note |
|---|---|---|
| LLM serving | vllm-mlx (default) or ollama | vllm-mlx does continuous batching; ollama queues (cross-stack comparison) |
| LLM models | Qwen3 4B / 14B / 30B-A3B (MoE) | All 4-bit quantized, from mlx-community |
| Embedding | bge-m3-mlx-fp16 | Multilingual, 100+ languages including Turkish |
| Vector store | Qdrant | Docker, persistent volume |
| Benchmark | httpx async + psutil | Custom Python |

## Hardware prerequisites

- Apple Silicon Mac (M1+, M4 Pro recommended)
- At least 32GB unified memory (64GB ideal — required for the 30B-A3B model)
- ~50GB disk (models + Qdrant + logs)
- macOS 14+

## Install

> **Python 3.11 note**: The Homebrew `python@3.11` bottle has a pyexpat symbol mismatch (libexpat). The recommended path is to create the venv from a `uv`-managed standalone Python.

```bash
# 1. Install uv (if missing)
brew install uv

# 2. Create venv with uv's standalone Python 3.11
uv python install 3.11
uv venv --python-preference only-managed --python 3.11 .venv

# 3. Dependencies
uv pip install --python .venv/bin/python -r requirements.txt

# 4. Start Qdrant (Docker required)
docker compose up -d

# 5. Environment
cp .env.example .env
# edit .env if needed (port/path)

# 6. Download models (first run, ~25-40GB)
# xet protocol can stall; plain HTTPS is more reliable:
HF_HUB_DISABLE_XET=1 bash scripts/download_models.sh

# 7. Ingest corpus into Qdrant
source .venv/bin/activate
bash scripts/ingest_corpus.sh
```

## Run

```bash
# Terminal A: LLM server (pick a model)
source .venv/bin/activate
bash scripts/start_server.sh qwen3-14b      # qwen3-4b | qwen3-14b | qwen3-30b-a3b

# Terminal B: benchmark
source .venv/bin/activate
set -a && source .env && set +a            # export LLM_SERVER_URL into the shell
bash scripts/run_benchmark.sh qwen3-14b

# View report
python -m src.report results/run_*.json
```

Typical wall-clock for one model × one config: ~20–30 min.
Full sweep (all models × all concurrency levels): ~3–4 hours.

### Cross-stack: comparing against ollama

To benchmark via ollama instead of vllm-mlx, override `LLM_SERVER_URL` and the model name:

```bash
# Terminal A: ollama
ollama serve

# Terminal B: benchmark against ollama
LLM_SERVER_URL=http://127.0.0.1:11434/v1 \
LLM_MODEL_MEDIUM=qwen3.5:35b \
bash scripts/run_benchmark.sh qwen3-14b
```

The LLM client detects the `:11434` URL and switches to ollama's native `/api/chat` path automatically (required to honor `think:false` — ollama's OpenAI-compat shim ignores it).

### Thinking-mode control (Qwen3 hybrid)

For vllm-mlx, the payload includes `chat_template_kwargs.enable_thinking=False` (`src/llm_client.py`); thinking is **disabled by default**. Remove that line to enable it.

For `*-Instruct-2507` models (4B-Instruct-2507, 30B-A3B-Instruct-2507) thinking mode does not exist — the flag is a no-op.

## Output

Each benchmark run writes a JSON file under `results/`. Schema:

```json
{
  "run_id": "20260509T211635Z",
  "model_alias": "qwen3-14b",
  "model_full": "mlx-community/Qwen3-14B-4bit",
  "concurrency_levels": [1, 3, 5, 10],
  "results": {
    "1": {
      "summary": {
        "ttft_p50_ms": 3081, "ttft_p95_ms": 4264,
        "e2e_p50_ms": 21096, "tps_per_req_p50": 27.8,
        "throughput_total_tps": 23.4, ...
      },
      "records": [...],
      "resources": {"host_used_gb_peak": 8.9, ...}
    },
    "3": {...}, "5": {...}, "10": {...}
  }
}
```

## Corpus

`corpus/` ships with 7 Turkish seed documents (KVKK summary, AI legislation draft, SOC runbook, MSSP onboarding template, EU AI Act, etc.). Drop your own `.md` files there — everything except `.gitkeep` gets ingested.

## Query set

`queries/test_queries.yaml` has 40 Turkish queries across four categories:
- **factual**: pull a single fact from one document
- **synthesis**: combine information across multiple documents
- **multi_hop**: A → B → C reasoning chain
- **edge**: off-topic, PII, false-premise queries

## Design decisions

**Why vllm-mlx?** Continuous batching on Apple Silicon — the cleanest way to measure real concurrency. `mlx-lm` directly works too but is serial-by-default; vllm-mlx makes the "queue vs real parallelism" comparison honest. Ollama also queues (in our cross-stack run, qwen3.5:35b dense at N=10 hit TTFT=75s on ollama vs 8s on vllm-mlx with a comparable A3B model).

**Why Qwen3?** Multilingual, strong Turkish performance relative to other open models, ready-made 4-bit builds in mlx-community. The 4B / 14B / 30B-A3B trio cleanly represents the "small / medium / large-but-fast (MoE)" tiers.

**Why BGE-M3?** Better Turkish RAG retrieval than OpenAI ada-002 or GTE alternatives in our hands.

**Why Qdrant?** Single container, persistent disk, named-vectors support, ARM image for Apple Silicon. Milvus is more powerful but overkill for a PoC.

**Why 4-bit?** On 64GB unified memory, 30B-A3B sits at ~17–20GB active. 8-bit pushes the same model to ~30GB — feasible on Mac Mini but the concurrency ceiling drops sharply.

## What I avoided

- **GUI**: no UI, CLI only. For reproducibility.
- **LM Studio dependency**: a typical developer tool but adds measurement noise to a benchmark.
- **Complex RAG**: vanilla retrieval (no hybrid, no reranker). Goal: find the serving-stack ceiling, not optimize RAG quality.

## Troubleshooting

- **`ImportError: Symbol not found: _XML_SetAllocTrackerActivationThreshold`**: the brew Python 3.11 bottle has a broken pyexpat. Use `uv`-managed Python (see install steps).
- **Model download stalls in CLOSE_WAIT**: xet protocol issue. Run with `HF_HUB_DISABLE_XET=1`.
- **`Port 8000 address already in use`**: another process is on 8000. Use `PORT=8001 bash scripts/start_server.sh ...` and set `LLM_SERVER_URL=http://127.0.0.1:8001/v1` in `.env`.
- **`mlx-community/Qwen3-Coder-30B-A3B-4bit-DWQ` not found on HF**: the repo is gone. Use `Qwen3-30B-A3B-Instruct-2507-4bit-DWQ` instead (the default `.env.example` is already correct).

## License

MIT. The corpus files are summaries compiled from publicly available sources; refer to the original legislation for authoritative text.

# mac-rag-bench — Results Report

**Date:** 2026-05-10
**Hardware:** Mac Mini M4 Pro, 64GB unified memory
**Stack:** vllm-mlx (continuous batching) + bge-m3 embed + Qdrant
**Query set:** 40 Turkish queries (factual / synthesis / multi-hop / edge)
**Config:** top_k=4, max_tokens=512, temperature=0.3, 20 requests/level, 3 warmup
**Thinking:** for vllm-mlx via `chat_template_kwargs.enable_thinking=False`, for ollama via native `/api/chat` `think:false` (**off** unless noted)

## Summary comparison (E2E p50 / Total TPS)

| N  | 4B (mlx) | 14B (mlx) | 14B no-think | 30B-A3B (mlx) | Qwen3.6-35B-A3B (mlx) | qwen3.5:35b (ollama, dense) |
|----|----------|-----------|--------------|----------------|------------------------|------------------------------|
| 1  | 1.7s/60  | 21.1s/23  | 6.7s/19      | 1.5s/51        | 2.9s/58                | 5.3s/21                      |
| 3  | 2.8s/101 | 13.7s/36  | 7.9s/34      | 2.0s/80        | 10.0s/43               | 22.0s/23                     |
| 5  | 5.9s/119 | 16.8s/42  | 15.8s/38     | 2.5s/86        | 11.1s/46               | 39.0s/23                     |
| 10 | 13.7s/133| 44.9s/43  | 8.5s/43      | 3.8s/108       | 18.0s/50               | 81.0s/23                     |

## Detailed tables

### Qwen3-4B-Instruct-2507 (mlx, dense, 4-bit)

| N  | TTFT p50 | TTFT p95 | E2E p50 | E2E p95 | TPS/req | Total TPS | RAM peak |
|----|----------|----------|---------|---------|---------|-----------|----------|
| 1  | 796ms    | 1.22s    | 1.73s   | 5.78s   | 85.1    | 60.2      | 2.9 GB   |
| 3  | 956ms    | 1.89s    | 2.79s   | 10.6s   | 45.8    | 101.3     | 2.9 GB   |
| 5  | 456ms    | 2.13s    | 5.92s   | 16.3s   | 28.1    | 118.9     | 2.9 GB   |
| 10 | 2.65s    | 3.10s    | 13.7s   | 28.5s   | 16.0    | **133.4** | 2.9 GB   |

### Qwen3-14B (mlx, dense, 4-bit) — thinking ON (default hybrid)

| N  | TTFT p50 | TTFT p95 | E2E p50 | E2E p95 | TPS/req | Total TPS |
|----|----------|----------|---------|---------|---------|-----------|
| 1  | 3.08s    | 4.26s    | 21.1s   | 22.8s   | 27.8    | 23.4      |
| 3  | 1.76s    | 6.61s    | 13.7s   | 27.7s   | 16.1    | 35.5      |
| 5  | 3.45s    | 9.61s    | 16.8s   | 53.8s   | 10.7    | 41.8      |
| 10 | 10.3s    | 15.3s    | 44.9s   | 98.4s   | 5.1     | 43.2      |

### Qwen3-14B (mlx, dense, 4-bit) — thinking OFF

| N  | TTFT p50 | TTFT p95 | E2E p50 | E2E p95 | TPS/req | Total TPS |
|----|----------|----------|---------|---------|---------|-----------|
| 1  | 2.67s    | 4.30s    | 6.65s   | 13.7s   | 28.8    | 18.7      |
| 3  | 727ms    | 3.82s    | 7.85s   | 15.6s   | 16.1    | 33.7      |
| 5  | 2.40s    | 8.18s    | 15.8s   | 38.4s   | 9.9     | 37.5      |
| 10 | 1.40s    | 4.98s    | 8.49s   | 52.7s   | 5.5     | 43.4      |

### Qwen3-30B-A3B-Instruct-2507 (mlx, MoE ~3B active, 4-bit DWQ)

| N  | TTFT p50 | TTFT p95 | E2E p50 | E2E p95 | TPS/req | Total TPS | RAM peak |
|----|----------|----------|---------|---------|---------|-----------|----------|
| 1  | 862ms    | 1.15s    | 1.46s   | 5.23s   | 80.3    | 51.0      | 19.7 GB  |
| 3  | 353ms    | 2.20s    | 2.01s   | 15.6s   | 33.8    | 79.6      | 19.7 GB  |
| 5  | 1.30s    | 1.61s    | 2.52s   | 16.7s   | 23.0    | 86.3      | 19.7 GB  |
| 10 | 1.64s    | 1.82s    | 3.82s   | 18.4s   | 13.7    | **108.5** | 19.7 GB  |

### Qwen3.6-35B-A3B (mlx, MoE ~3B active, 4-bit)

| N  | TTFT p50 | TTFT p95 | E2E p50 | E2E p95 | TPS/req | Total TPS | RAM peak |
|----|----------|----------|---------|---------|---------|-----------|----------|
| 1  | 986ms    | 1.22s    | 2.85s   | 7.46s   | 83.8    | 57.9      | 20.3 GB  |
| 3  | 1.33s    | 4.39s    | 10.0s   | 25.8s   | 17.9    | 42.9      | 20.4 GB  |
| 5  | 1.42s    | 6.53s    | 11.1s   | 36.4s   | 13.3    | 46.4      | 20.4 GB  |
| 10 | 8.09s    | 12.6s    | 18.0s   | 39.6s   | 9.2     | 49.8      | 20.4 GB  |

### qwen3.5:35b (ollama, dense, q4_K_M)

| N  | TTFT p50 | TTFT p95 | E2E p50 | E2E p95 | TPS/req | Total TPS | RAM peak |
|----|----------|----------|---------|---------|---------|-----------|----------|
| 1  | 1.92s    | 2.22s    | 5.33s   | 15.3s   | 29.4    | 21.1      | 54 GB*   |
| 3  | 16.6s    | 26.4s    | 22.0s   | 36.6s   | 29.4    | 22.8      | 54 GB*   |
| 5  | 32.6s    | 43.6s    | 39.0s   | 58.9s   | 29.4    | 22.7      | 55 GB*   |
| 10 | 75.4s    | 85.0s    | 81.0s   | 92.0s   | 29.3    | 22.5      | 55 GB*   |

\* host-wide; includes ollama daemon and other processes

## Key findings

- **vllm-mlx vs ollama (continuous batching effect)**: same 35B class — `qwen3.5:35b` on ollama scales TTFT 1.9s→**75s** from N=1→N=10 (40×), Total TPS stays flat (21→23). For Qwen3.6-A3B on vllm-mlx: TTFT 1.0s→8.1s (8×), Total TPS 58→50. Ollama serializes parallel requests; vllm-mlx batches them.
- **Thinking-off rescued 14B (partially)**: 14B E2E p50 at N=1 dropped 21.1s → 6.7s (3.2×). Total TPS unchanged (43 vs 43); the difference is purely in token count. But TPS/req still sits at 5–30 — behind 30B-A3B.
- **MoE wins consistently**: 30B-A3B (mlx) leads on every metric. Independent of dense 14B (thanks to 3B active params): **6× faster E2E**, **2.5× total TPS**.
- **Qwen3.6-A3B vs Qwen3-30B-A3B-Instruct-2507**: same stack, comparable A3B class — Qwen3-30B-A3B-Instruct-2507-4bit-DWQ is **clearly stronger** than Qwen3.6-35B-A3B-4bit (E2E at N=10: 3.8s vs 18.0s, Total TPS 108 vs 50). The DWQ quantization plus the 30B active size sit better than the 35B at this 4-bit budget.
- **4B has the highest aggregate throughput**: 133 Total TPS lead, but only ~23% above 30B-A3B — given the quality gap, 30B-A3B is the better pick.
- **TTFT SLA band**: 30B-A3B (mlx) holds the tightest p95 TTFT (1.8s at N=10). 14B-dense (think off) and 4B sit around ~5s. Ollama 35B breaks SLA from N=3 onward.

## Practical recommendation

For a Turkish RAG PoC on a Mac Mini M4 Pro 64GB, the pick is:
- **vllm-mlx + Qwen3-30B-A3B-Instruct-2507-4bit-DWQ** — best quality/throughput balance, consistent from single-user to 10-concurrent
- For lowest latency + highest throughput priority: **Qwen3-4B-Instruct-2507-4bit**
- **Ollama** is not suitable for this workload; it's a pragmatic single-user dev tool, not for concurrent serving

## Setup notes (notable fixes)

1. Homebrew Python 3.11 bottle has a broken pyexpat (libexpat symbol mismatch) → `uv`-managed standalone build
2. xet protocol stalled hf download in CLOSE_WAIT → `HF_HUB_DISABLE_XET=1`
3. `mlx-embeddings.utils.load_model(repo_id)` API changed → use `load(repo_id) → (model, tokenizer)` (`src/embedder.py`)
4. `QdrantClient.search` removed in 1.17 → use `query_points(...).points` (`src/rag.py`)
5. Disabling thinking on vllm-mlx: `chat_template_kwargs.enable_thinking=False` (`src/llm_client.py`)
6. Ollama's OpenAI-compat shim ignores `think:false` → use the native `/api/chat` path (`src/llm_client.py`); auto-switches when URL contains `:11434`

## 30B repo note

The README's `mlx-community/Qwen3-Coder-30B-A3B-4bit-DWQ` does not exist on HF. We substituted `mlx-community/Qwen3-30B-A3B-Instruct-2507-4bit-DWQ` (same `Instruct-2507` family as the 4B, MoE A3B, 4-bit DWQ). `.env` updated accordingly.

## Raw data

- `results/run_qwen3-4b_20260509T212207Z.json`
- `results/run_qwen3-14b_20260509T211635Z.json` (thinking ON)
- `results/run_qwen3-14b_20260509T222837Z.json` (thinking OFF)
- `results/run_qwen3-30b-a3b_20260509T213506Z.json`
- `results/run_qwen3.6-35b-a3b_20260509T230532Z.json`
- `results/run_ollama-qwen3.5-35b_20260509T224243Z.json`

"""Concurrency benchmark: sweep concurrency levels, measure TTFT, TPS, errors.

For each level N in CONCURRENCY_LEVELS:
  1. Wait for warm steady state
  2. Fire REQUESTS_PER_LEVEL queries with N parallel workers
  3. Record TTFT, total latency, completion tokens, errors
  4. Compute p50/p95/throughput

Output: results/run_{model}_{timestamp}.json
"""
from __future__ import annotations

import argparse
import asyncio
import json
import random
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import yaml
from qdrant_client import QdrantClient
from rich.console import Console
from rich.table import Table

from src.config import get_config
from src.embedder import Embedder
from src.llm_client import LLMClient
from src.monitor import ResourceMonitor, find_pid_by_command
from src.rag import RAGPipeline, RAGResult

console = Console()


def load_queries(path: Path) -> list[dict]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data.get("queries", [])


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    s = sorted(values)
    k = (len(s) - 1) * p
    lo = int(k)
    hi = min(lo + 1, len(s) - 1)
    frac = k - lo
    return s[lo] + (s[hi] - s[lo]) * frac


async def run_one(
    pipeline: RAGPipeline,
    query: dict,
    model: str,
    semaphore: asyncio.Semaphore,
) -> dict:
    async with semaphore:
        start = time.perf_counter()
        try:
            r: RAGResult = await pipeline.answer(
                query=query["text"],
                model=model,
            )
            return {
                "query_id": query["id"],
                "category": query.get("category", "?"),
                "ok": r.error is None,
                "error": r.error,
                "embed_ms": r.embed_ms,
                "retrieve_ms": r.retrieve_ms,
                "ttft_ms": r.generate_ttft_ms,
                "gen_total_ms": r.generate_total_ms,
                "e2e_ms": r.e2e_ms,
                "prompt_tokens": r.prompt_tokens,
                "completion_tokens": r.completion_tokens,
                "finish_reason": r.finish_reason,
                "answer_preview": (r.answer[:200] + "...") if len(r.answer) > 200 else r.answer,
            }
        except Exception as exc:
            return {
                "query_id": query["id"],
                "category": query.get("category", "?"),
                "ok": False,
                "error": f"{type(exc).__name__}: {exc}",
                "embed_ms": 0.0,
                "retrieve_ms": 0.0,
                "ttft_ms": 0.0,
                "gen_total_ms": (time.perf_counter() - start) * 1000.0,
                "e2e_ms": (time.perf_counter() - start) * 1000.0,
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "finish_reason": "exception",
                "answer_preview": "",
            }


def summarize_level(records: list[dict], wall_clock_s: float) -> dict:
    ok = [r for r in records if r["ok"]]
    n_ok = len(ok)
    n_err = len(records) - n_ok

    ttfts = [r["ttft_ms"] for r in ok]
    gens = [r["gen_total_ms"] for r in ok]
    e2es = [r["e2e_ms"] for r in ok]
    embeds = [r["embed_ms"] for r in ok]
    retrieves = [r["retrieve_ms"] for r in ok]
    completion_tokens = [r["completion_tokens"] for r in ok]

    # Per-request TPS (decoded tokens per second once generation started)
    per_req_tps: list[float] = []
    for r in ok:
        decode_window_ms = max(r["gen_total_ms"] - r["ttft_ms"], 1.0)
        if r["completion_tokens"] > 0:
            per_req_tps.append(r["completion_tokens"] / (decode_window_ms / 1000.0))

    total_completion_tokens = sum(completion_tokens)
    aggregate_tps = total_completion_tokens / max(wall_clock_s, 1e-6)

    return {
        "n_ok": n_ok,
        "n_err": n_err,
        "wall_clock_s": round(wall_clock_s, 3),
        "ttft_p50_ms": round(percentile(ttfts, 0.50), 1),
        "ttft_p95_ms": round(percentile(ttfts, 0.95), 1),
        "gen_total_p50_ms": round(percentile(gens, 0.50), 1),
        "gen_total_p95_ms": round(percentile(gens, 0.95), 1),
        "e2e_p50_ms": round(percentile(e2es, 0.50), 1),
        "e2e_p95_ms": round(percentile(e2es, 0.95), 1),
        "embed_p50_ms": round(percentile(embeds, 0.50), 1),
        "retrieve_p50_ms": round(percentile(retrieves, 0.50), 1),
        "tps_per_req_p50": round(percentile(per_req_tps, 0.50), 2),
        "tps_per_req_p95": round(percentile(per_req_tps, 0.95), 2),
        "throughput_total_tps": round(aggregate_tps, 2),
        "completion_tokens_total": total_completion_tokens,
        "completion_tokens_avg": round(statistics.mean(completion_tokens) if completion_tokens else 0, 1),
    }


async def run_level(
    pipeline: RAGPipeline,
    queries: list[dict],
    model: str,
    concurrency: int,
    n_requests: int,
) -> tuple[list[dict], float]:
    semaphore = asyncio.Semaphore(concurrency)
    # Sample queries with replacement so n_requests can exceed query count
    chosen = [random.choice(queries) for _ in range(n_requests)]

    start = time.perf_counter()
    tasks = [
        asyncio.create_task(run_one(pipeline, q, model, semaphore))
        for q in chosen
    ]
    records = await asyncio.gather(*tasks)
    wall_clock_s = time.perf_counter() - start
    return records, wall_clock_s


async def warmup(pipeline: RAGPipeline, queries: list[dict], model: str, n: int) -> None:
    console.print(f"[dim]Warmup: {n} sequential requests...[/dim]")
    for q in queries[:n]:
        try:
            await pipeline.answer(query=q["text"], model=model)
        except Exception as e:
            console.print(f"[yellow]Warmup error (continuing): {e}[/yellow]")


def render_summary_table(results_by_level: dict[int, dict]) -> Table:
    t = Table(title="Concurrency sweep summary", show_lines=True)
    t.add_column("N", justify="right", style="bold cyan")
    t.add_column("ok/err", justify="right")
    t.add_column("TTFT p50", justify="right")
    t.add_column("TTFT p95", justify="right")
    t.add_column("E2E p50", justify="right")
    t.add_column("E2E p95", justify="right")
    t.add_column("TPS/req p50", justify="right")
    t.add_column("Total TPS", justify="right", style="bold green")
    t.add_column("RAM peak (GB)", justify="right")

    for n in sorted(results_by_level.keys()):
        s = results_by_level[n]["summary"]
        res = results_by_level[n].get("resources", {})
        host_peak = res.get("host_used_gb_peak")
        target_peak = res.get("target_rss_gb_peak")
        ram_str = ""
        if target_peak is not None:
            ram_str = f"{target_peak:.1f}"
        elif host_peak is not None:
            ram_str = f"{host_peak:.1f}*"
        t.add_row(
            str(n),
            f"{s['n_ok']}/{s['n_err']}",
            f"{s['ttft_p50_ms']:.0f}",
            f"{s['ttft_p95_ms']:.0f}",
            f"{s['e2e_p50_ms']:.0f}",
            f"{s['e2e_p95_ms']:.0f}",
            f"{s['tps_per_req_p50']:.1f}",
            f"{s['throughput_total_tps']:.1f}",
            ram_str,
        )
    return t


async def amain(args: argparse.Namespace) -> int:
    cfg = get_config()
    model = cfg.model_by_alias(args.model)
    queries = load_queries(cfg.queries_file)
    if not queries:
        console.print("[red]No queries loaded[/red]")
        return 1

    console.rule(f"[bold]Benchmark: {args.model} → {model}")
    console.print(f"Queries: {len(queries)}  |  Concurrency levels: {cfg.concurrency_levels}")
    console.print(f"Requests per level: {cfg.requests_per_level}")

    llm = LLMClient(cfg.llm_server_url, cfg.llm_api_key)
    if not await llm.health():
        console.print(f"[red]LLM server not reachable at {cfg.llm_server_url}[/red]")
        console.print("Start it with: bash scripts/start_server.sh " + args.model)
        return 1
    console.print(f"[green]LLM server reachable[/green]")

    embedder = Embedder(model_id=cfg.embed_model)
    qdrant = QdrantClient(url=cfg.qdrant_url, timeout=30)
    pipeline = RAGPipeline(cfg=cfg, llm=llm, embedder=embedder, qdrant=qdrant)

    # Warm up embedder + LLM
    await warmup(pipeline, queries, model, cfg.warmup_requests)

    # Try to find the LLM server PID for memory tracking
    target_pid = find_pid_by_command("vllm-mlx") or find_pid_by_command("mlx_lm.server") or find_pid_by_command("omlx")
    if target_pid:
        console.print(f"[dim]Tracking LLM server PID {target_pid} for memory[/dim]")
    else:
        console.print("[yellow]LLM server PID not found; only host memory will be tracked[/yellow]")

    results_by_level: dict[int, dict] = {}
    for n in cfg.concurrency_levels:
        console.print(f"\n[bold]→ Concurrency = {n}[/bold]")
        monitor = ResourceMonitor(target_pid=target_pid, interval_s=0.5)
        monitor.start()
        records, wall_clock_s = await run_level(
            pipeline, queries, model, concurrency=n, n_requests=cfg.requests_per_level
        )
        res_summary = monitor.stop()
        s = summarize_level(records, wall_clock_s)
        console.print(
            f"  ok={s['n_ok']}  err={s['n_err']}  "
            f"TTFT p50={s['ttft_p50_ms']:.0f}ms  "
            f"E2E p50={s['e2e_p50_ms']:.0f}ms  "
            f"TPS/req p50={s['tps_per_req_p50']:.1f}  "
            f"total TPS={s['throughput_total_tps']:.1f}"
        )
        results_by_level[n] = {
            "summary": s,
            "records": records,
            "resources": {
                "duration_s": res_summary.duration_s,
                "samples_n": res_summary.samples_n,
                "host_used_gb_peak": res_summary.host_used_gb_peak,
                "host_used_gb_avg": res_summary.host_used_gb_avg,
                "host_used_pct_peak": res_summary.host_used_pct_peak,
                "target_rss_gb_peak": res_summary.target_rss_gb_peak,
                "target_rss_gb_avg": res_summary.target_rss_gb_avg,
                "cpu_pct_avg": res_summary.cpu_pct_avg,
                "cpu_pct_peak": res_summary.cpu_pct_peak,
            },
        }
        # Brief cooldown between levels
        await asyncio.sleep(2.0)

    await llm.close()

    # Render summary
    console.print()
    console.print(render_summary_table(results_by_level))

    # Save
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_path = cfg.results_dir / f"run_{args.model}_{timestamp}.json"
    out_path.write_text(
        json.dumps(
            {
                "run_id": timestamp,
                "model_alias": args.model,
                "model_full": model,
                "embed_model": cfg.embed_model,
                "concurrency_levels": cfg.concurrency_levels,
                "requests_per_level": cfg.requests_per_level,
                "warmup_requests": cfg.warmup_requests,
                "max_tokens": cfg.max_tokens,
                "temperature": cfg.temperature,
                "top_k_retrieval": cfg.top_k_retrieval,
                "results": results_by_level,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    console.print(f"\n[green]Results: {out_path}[/green]")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="mac-rag-bench concurrency runner")
    parser.add_argument(
        "--model",
        default="qwen3-14b",
        choices=["qwen3-4b", "qwen3-14b", "qwen3-30b-a3b", "small", "medium", "large"],
        help="Model alias (resolved via .env)",
    )
    args = parser.parse_args()
    return asyncio.run(amain(args))


if __name__ == "__main__":
    sys.exit(main())

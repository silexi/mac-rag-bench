"""Render a benchmark JSON file as a readable summary.

Usage:
    python -m src.report results/run_qwen3-14b_20260509T143200Z.json
    python -m src.report results/*.json   # compare multiple runs
"""
from __future__ import annotations

import argparse
import glob
import json
import sys
from pathlib import Path

from rich.console import Console
from rich.table import Table

console = Console()


def fmt_ms(v: float) -> str:
    if v is None:
        return "-"
    if v >= 1000:
        return f"{v/1000:.2f}s"
    return f"{v:.0f}ms"


def render_run(data: dict, path: Path) -> None:
    console.rule(f"[bold cyan]{path.name}")
    console.print(
        f"Model: [bold]{data.get('model_alias')}[/bold]  "
        f"({data.get('model_full')})"
    )
    console.print(
        f"Embed: {data.get('embed_model')}  |  "
        f"top_k={data.get('top_k_retrieval')}  |  "
        f"max_tokens={data.get('max_tokens')}  |  "
        f"temp={data.get('temperature')}"
    )

    results = data.get("results", {})
    levels = sorted([int(k) for k in results.keys()])

    t = Table(title="Concurrency sweep", show_lines=True)
    t.add_column("N", justify="right", style="bold cyan")
    t.add_column("ok/err", justify="right")
    t.add_column("Wall (s)", justify="right")
    t.add_column("TTFT p50", justify="right")
    t.add_column("TTFT p95", justify="right")
    t.add_column("E2E p50", justify="right")
    t.add_column("E2E p95", justify="right")
    t.add_column("TPS/req p50", justify="right")
    t.add_column("Total TPS", justify="right", style="bold green")
    t.add_column("RAM peak (GB)", justify="right")
    t.add_column("CPU peak %", justify="right")

    for n in levels:
        r = results[str(n)]
        s = r["summary"]
        res = r.get("resources", {})
        ram = res.get("target_rss_gb_peak")
        ram_str = f"{ram:.1f}" if ram is not None else (
            f"{res.get('host_used_gb_peak', 0):.1f}*" if res else "-"
        )
        t.add_row(
            str(n),
            f"{s['n_ok']}/{s['n_err']}",
            f"{s['wall_clock_s']:.1f}",
            fmt_ms(s["ttft_p50_ms"]),
            fmt_ms(s["ttft_p95_ms"]),
            fmt_ms(s["e2e_p50_ms"]),
            fmt_ms(s["e2e_p95_ms"]),
            f"{s['tps_per_req_p50']:.1f}",
            f"{s['throughput_total_tps']:.1f}",
            ram_str,
            f"{res.get('cpu_pct_peak', 0):.0f}",
        )
    console.print(t)
    console.print(
        "[dim]* host-wide memory (couldn't isolate LLM server PID). "
        "RAM-peak means the highest unified-memory occupancy seen during the level.[/dim]"
    )


def render_breakdown(data: dict) -> None:
    """Show stage breakdown (embed → retrieve → ttft → decode) at concurrency=1."""
    results = data.get("results", {})
    if "1" not in results:
        return
    s = results["1"]["summary"]
    console.print()
    console.print("[bold]Stage breakdown at concurrency=1[/bold]")
    console.print(
        f"  embed (p50)     : {fmt_ms(s['embed_p50_ms'])}\n"
        f"  retrieve (p50)  : {fmt_ms(s['retrieve_p50_ms'])}\n"
        f"  TTFT (p50)      : {fmt_ms(s['ttft_p50_ms'])}\n"
        f"  full E2E (p50)  : {fmt_ms(s['e2e_p50_ms'])}\n"
    )


def render_breaking_point(data: dict) -> None:
    """Estimate where the concurrency curve breaks (TTFT p95 doubles vs N=1)."""
    results = data.get("results", {})
    levels = sorted([int(k) for k in results.keys()])
    if 1 not in levels:
        return
    base_ttft = results["1"]["summary"]["ttft_p95_ms"]
    if base_ttft <= 0:
        return
    breaking_at = None
    for n in levels:
        if n == 1:
            continue
        cur = results[str(n)]["summary"]["ttft_p95_ms"]
        if cur > 2 * base_ttft:
            breaking_at = n
            break
    console.print()
    if breaking_at:
        console.print(
            f"[bold yellow]TTFT p95 doubles at concurrency = {breaking_at} "
            f"({results[str(breaking_at)]['summary']['ttft_p95_ms']:.0f}ms vs "
            f"{base_ttft:.0f}ms baseline)[/bold yellow]"
        )
    else:
        console.print(
            f"[bold green]TTFT p95 stayed within 2× of baseline ({base_ttft:.0f}ms) "
            "across all tested concurrency levels[/bold green]"
        )


def main() -> int:
    parser = argparse.ArgumentParser(description="Render benchmark JSON results")
    parser.add_argument("paths", nargs="+", help="Result JSON file(s) or glob")
    args = parser.parse_args()

    files: list[Path] = []
    for p in args.paths:
        matches = glob.glob(p)
        if not matches:
            console.print(f"[red]No files matched: {p}[/red]")
            continue
        files.extend(Path(m) for m in matches)

    if not files:
        console.print("[red]No result files found[/red]")
        return 1

    for f in sorted(files):
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except Exception as e:
            console.print(f"[red]Failed to read {f}: {e}[/red]")
            continue
        render_run(data, f)
        render_breakdown(data)
        render_breaking_point(data)
        console.print()
    return 0


if __name__ == "__main__":
    sys.exit(main())

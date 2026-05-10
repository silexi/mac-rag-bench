"""Background resource sampler for the benchmark process and the host.

On Apple Silicon with unified memory, "RAM" is also "VRAM". We sample:
- Process RSS (resident set size) for a target PID (the LLM server)
- Total used memory on the host
- CPU usage

Sampling runs in a background thread; results are aggregated at stop().
"""
from __future__ import annotations

import threading
import time
from dataclasses import dataclass, field

import psutil


@dataclass
class ResourceSample:
    t: float                 # seconds since monitor start
    host_used_gb: float
    host_used_pct: float
    target_rss_gb: float | None
    cpu_pct: float


@dataclass
class ResourceSummary:
    duration_s: float
    samples_n: int
    host_used_gb_peak: float
    host_used_gb_avg: float
    host_used_pct_peak: float
    target_rss_gb_peak: float | None
    target_rss_gb_avg: float | None
    cpu_pct_avg: float
    cpu_pct_peak: float
    raw: list[ResourceSample] = field(default_factory=list)


class ResourceMonitor:
    def __init__(self, target_pid: int | None = None, interval_s: float = 0.5) -> None:
        self.target_pid = target_pid
        self.interval_s = interval_s
        self._samples: list[ResourceSample] = []
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None
        self._start_t: float = 0.0

    def _sample_once(self) -> ResourceSample:
        vm = psutil.virtual_memory()
        host_used_gb = (vm.total - vm.available) / 1e9
        host_used_pct = vm.percent

        target_rss_gb: float | None = None
        if self.target_pid is not None:
            try:
                p = psutil.Process(self.target_pid)
                # rss for parent + children (vllm-mlx may spawn workers)
                rss = p.memory_info().rss
                for child in p.children(recursive=True):
                    try:
                        rss += child.memory_info().rss
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        pass
                target_rss_gb = rss / 1e9
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                target_rss_gb = None

        cpu = psutil.cpu_percent(interval=None)
        return ResourceSample(
            t=time.perf_counter() - self._start_t,
            host_used_gb=host_used_gb,
            host_used_pct=host_used_pct,
            target_rss_gb=target_rss_gb,
            cpu_pct=cpu,
        )

    def _loop(self) -> None:
        # Prime cpu_percent so first sample isn't 0
        psutil.cpu_percent(interval=None)
        while not self._stop_event.is_set():
            try:
                self._samples.append(self._sample_once())
            except Exception:
                pass
            self._stop_event.wait(self.interval_s)

    def start(self) -> None:
        self._samples.clear()
        self._stop_event.clear()
        self._start_t = time.perf_counter()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self) -> ResourceSummary:
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=5.0)
        duration = time.perf_counter() - self._start_t
        if not self._samples:
            return ResourceSummary(
                duration_s=duration,
                samples_n=0,
                host_used_gb_peak=0,
                host_used_gb_avg=0,
                host_used_pct_peak=0,
                target_rss_gb_peak=None,
                target_rss_gb_avg=None,
                cpu_pct_avg=0,
                cpu_pct_peak=0,
            )
        host_used_vals = [s.host_used_gb for s in self._samples]
        host_pct_vals = [s.host_used_pct for s in self._samples]
        target_vals = [s.target_rss_gb for s in self._samples if s.target_rss_gb is not None]
        cpu_vals = [s.cpu_pct for s in self._samples]
        return ResourceSummary(
            duration_s=duration,
            samples_n=len(self._samples),
            host_used_gb_peak=max(host_used_vals),
            host_used_gb_avg=sum(host_used_vals) / len(host_used_vals),
            host_used_pct_peak=max(host_pct_vals),
            target_rss_gb_peak=(max(target_vals) if target_vals else None),
            target_rss_gb_avg=(sum(target_vals) / len(target_vals) if target_vals else None),
            cpu_pct_avg=sum(cpu_vals) / len(cpu_vals),
            cpu_pct_peak=max(cpu_vals),
            raw=self._samples,
        )


def find_pid_by_command(needle: str) -> int | None:
    """Scan psutil for a process whose cmdline contains `needle`. Best-effort."""
    for proc in psutil.process_iter(["pid", "cmdline"]):
        try:
            cmd = " ".join(proc.info.get("cmdline") or [])
            if needle in cmd:
                return int(proc.info["pid"])
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return None

"""Configuration loader. Reads from .env (via python-dotenv) and environment."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

# Load .env from project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


def _env(key: str, default: str | None = None) -> str:
    val = os.getenv(key, default)
    if val is None:
        raise RuntimeError(f"Missing required env var: {key}")
    return val


def _env_int(key: str, default: int) -> int:
    raw = os.getenv(key)
    if raw is None or raw == "":
        return default
    return int(raw)


def _env_float(key: str, default: float) -> float:
    raw = os.getenv(key)
    if raw is None or raw == "":
        return default
    return float(raw)


def _env_int_list(key: str, default: list[int]) -> list[int]:
    raw = os.getenv(key)
    if raw is None or raw == "":
        return default
    return [int(x.strip()) for x in raw.split(",") if x.strip()]


@dataclass
class Config:
    # LLM
    llm_server_url: str = field(default_factory=lambda: _env("LLM_SERVER_URL", "http://127.0.0.1:8000/v1"))
    llm_api_key: str = field(default_factory=lambda: _env("LLM_API_KEY", "not-needed"))
    llm_model_small: str = field(default_factory=lambda: _env("LLM_MODEL_SMALL", "mlx-community/Qwen3-4B-Instruct-2507-4bit"))
    llm_model_medium: str = field(default_factory=lambda: _env("LLM_MODEL_MEDIUM", "mlx-community/Qwen3-14B-4bit"))
    llm_model_large: str = field(default_factory=lambda: _env("LLM_MODEL_LARGE", "mlx-community/Qwen3-Coder-30B-A3B-4bit-DWQ"))

    # Embedding
    embed_model: str = field(default_factory=lambda: _env("EMBED_MODEL", "mlx-community/bge-m3-mlx-fp16"))
    embed_dim: int = field(default_factory=lambda: _env_int("EMBED_DIM", 1024))

    # Qdrant
    qdrant_url: str = field(default_factory=lambda: _env("QDRANT_URL", "http://127.0.0.1:6333"))
    qdrant_collection: str = field(default_factory=lambda: _env("QDRANT_COLLECTION", "mac_rag_bench"))

    # Benchmark
    results_dir: Path = field(default_factory=lambda: Path(_env("RESULTS_DIR", "./results")))
    concurrency_levels: list[int] = field(default_factory=lambda: _env_int_list("CONCURRENCY_LEVELS", [1, 3, 5, 10]))
    requests_per_level: int = field(default_factory=lambda: _env_int("REQUESTS_PER_LEVEL", 20))
    warmup_requests: int = field(default_factory=lambda: _env_int("WARMUP_REQUESTS", 3))

    # Generation
    max_tokens: int = field(default_factory=lambda: _env_int("MAX_TOKENS", 512))
    temperature: float = field(default_factory=lambda: _env_float("TEMPERATURE", 0.3))
    top_k_retrieval: int = field(default_factory=lambda: _env_int("TOP_K_RETRIEVAL", 4))

    # Paths
    project_root: Path = PROJECT_ROOT
    corpus_dir: Path = PROJECT_ROOT / "corpus"
    queries_file: Path = PROJECT_ROOT / "queries" / "test_queries.yaml"

    def model_by_alias(self, alias: str) -> str:
        """Map a friendly alias to the full model id."""
        mapping = {
            "qwen3-4b": self.llm_model_small,
            "qwen3-14b": self.llm_model_medium,
            "qwen3-30b-a3b": self.llm_model_large,
            "small": self.llm_model_small,
            "medium": self.llm_model_medium,
            "large": self.llm_model_large,
        }
        if alias not in mapping:
            raise KeyError(f"Unknown model alias: {alias}. Use one of {list(mapping)}")
        return mapping[alias]


# Singleton-ish accessor
_config: Config | None = None


def get_config() -> Config:
    global _config
    if _config is None:
        _config = Config()
        _config.results_dir.mkdir(parents=True, exist_ok=True)
    return _config

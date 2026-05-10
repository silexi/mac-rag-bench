"""BGE-M3 embedding wrapper for Apple Silicon via mlx-embeddings.

Loads the model lazily on first use. Single-process embeddings (we run them
in the benchmark client itself; for production-like deployments, you'd put
this behind an HTTP service like oMLX).
"""
from __future__ import annotations

import time
from dataclasses import dataclass


@dataclass
class EmbedResult:
    vector: list[float]
    elapsed_ms: float
    token_count: int


class Embedder:
    def __init__(self, model_id: str = "mlx-community/bge-m3-mlx-fp16") -> None:
        self.model_id = model_id
        self._model = None
        self._tokenizer = None

    def _load(self) -> None:
        if self._model is not None:
            return
        try:
            # Lazy import so the rest of the code can be analyzed without mlx.
            from mlx_embeddings.utils import load  # type: ignore
        except ImportError as e:
            raise RuntimeError(
                "mlx-embeddings is required for local BGE-M3 embedding. "
                "Install with: pip install mlx-embeddings"
            ) from e

        self._model, self._tokenizer = load(self.model_id)

    def embed(self, text: str) -> EmbedResult:
        self._load()
        import mlx.core as mx  # type: ignore

        start = time.perf_counter()
        tokens = self._tokenizer.encode(text, truncation=True, max_length=8192)
        input_ids = mx.array([tokens])
        output = self._model(input_ids)
        # Mean pooling over sequence dimension
        embedding = output.last_hidden_state.mean(axis=1)
        # Normalize for cosine similarity
        norm = mx.linalg.norm(embedding, axis=-1, keepdims=True)
        embedding = embedding / norm
        # To Python list
        vec = embedding.tolist()[0]
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        return EmbedResult(vector=vec, elapsed_ms=elapsed_ms, token_count=len(tokens))

    def embed_batch(self, texts: list[str]) -> list[EmbedResult]:
        # Naive batching — mlx-embeddings handles internal batching but we expose
        # one-at-a-time results to keep timing per-text accurate.
        return [self.embed(t) for t in texts]

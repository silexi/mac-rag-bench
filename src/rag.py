"""RAG pipeline: embed query → retrieve from Qdrant → generate via LLM.

Each stage is timed separately so the benchmark can attribute latency.
"""
from __future__ import annotations

import time
from dataclasses import dataclass

from qdrant_client import QdrantClient

from src.config import Config
from src.embedder import Embedder
from src.llm_client import GenerationResult, LLMClient


SYSTEM_PROMPT = (
    "Sen Türkiye'de bir kurumun iç bilgi tabanı için çalışan bir asistansın. "
    "Cevaplarını yalnızca sana verilen BAĞLAM bölümündeki bilgilere dayandır. "
    "Bağlamda yanıt yoksa, kibarca \"Bu bilgi bana verilen kaynaklarda mevcut değil\" de. "
    "Asla uydurma, asla bağlam dışı genel bilgi katmadan cevap üretme. "
    "Cevapların kısa, net ve Türkçe olsun. "
    "/no_think"
)

USER_TEMPLATE = """BAĞLAM:
{context}

SORU:
{question}

Cevap:"""


@dataclass
class RetrievedChunk:
    doc_id: str
    section: str
    text: str
    score: float


@dataclass
class RAGResult:
    query: str
    answer: str
    retrieved: list[RetrievedChunk]
    embed_ms: float
    retrieve_ms: float
    generate_ttft_ms: float
    generate_total_ms: float
    e2e_ms: float
    prompt_tokens: int
    completion_tokens: int
    finish_reason: str | None
    error: str | None


def build_context(chunks: list[RetrievedChunk]) -> str:
    """Pack retrieved chunks into a numbered context block."""
    parts: list[str] = []
    for i, c in enumerate(chunks, start=1):
        header = f"[Kaynak {i} — {c.doc_id} > {c.section}]"
        parts.append(f"{header}\n{c.text}")
    return "\n\n".join(parts)


class RAGPipeline:
    def __init__(
        self,
        cfg: Config,
        llm: LLMClient,
        embedder: Embedder,
        qdrant: QdrantClient,
    ) -> None:
        self.cfg = cfg
        self.llm = llm
        self.embedder = embedder
        self.qdrant = qdrant

    def retrieve(self, query: str, top_k: int) -> tuple[list[RetrievedChunk], float, float]:
        """Returns (chunks, embed_ms, retrieve_ms)."""
        emb = self.embedder.embed(query)
        embed_ms = emb.elapsed_ms

        start = time.perf_counter()
        results = self.qdrant.query_points(
            collection_name=self.cfg.qdrant_collection,
            query=emb.vector,
            limit=top_k,
            with_payload=True,
        ).points
        retrieve_ms = (time.perf_counter() - start) * 1000.0

        chunks: list[RetrievedChunk] = []
        for r in results:
            payload = r.payload or {}
            chunks.append(
                RetrievedChunk(
                    doc_id=payload.get("doc_id", "?"),
                    section=payload.get("section", "?"),
                    text=payload.get("text", ""),
                    score=float(r.score),
                )
            )
        return chunks, embed_ms, retrieve_ms

    async def answer(
        self,
        query: str,
        model: str,
        top_k: int | None = None,
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> RAGResult:
        top_k = top_k or self.cfg.top_k_retrieval
        max_tokens = max_tokens or self.cfg.max_tokens
        temperature = temperature or self.cfg.temperature

        e2e_start = time.perf_counter()

        chunks, embed_ms, retrieve_ms = self.retrieve(query, top_k)
        context = build_context(chunks)
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": USER_TEMPLATE.format(context=context, question=query)},
        ]

        gen: GenerationResult = await self.llm.chat_stream(
            model=model,
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature,
        )

        e2e_ms = (time.perf_counter() - e2e_start) * 1000.0

        return RAGResult(
            query=query,
            answer=gen.text,
            retrieved=chunks,
            embed_ms=embed_ms,
            retrieve_ms=retrieve_ms,
            generate_ttft_ms=gen.ttft_ms,
            generate_total_ms=gen.total_ms,
            e2e_ms=e2e_ms,
            prompt_tokens=gen.prompt_tokens,
            completion_tokens=gen.completion_tokens,
            finish_reason=gen.finish_reason,
            error=gen.error,
        )

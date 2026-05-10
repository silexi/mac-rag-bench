"""Ingest pipeline: corpus markdown → chunks → BGE-M3 embeddings → Qdrant.

Run once to populate the vector store before benchmarking.

Usage:
    python -m src.ingest
"""
from __future__ import annotations

import hashlib
import sys
import time
from pathlib import Path

from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    PointStruct,
    VectorParams,
)
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn

from src.config import get_config
from src.embedder import Embedder

console = Console()


HEADERS_TO_SPLIT_ON = [
    ("#", "h1"),
    ("##", "h2"),
    ("###", "h3"),
]

CHUNK_SIZE = 800       # characters
CHUNK_OVERLAP = 120


def load_corpus(corpus_dir: Path) -> list[tuple[str, str]]:
    """Returns list of (doc_id, text) for every .md file in the corpus dir."""
    files = sorted(corpus_dir.glob("*.md"))
    out: list[tuple[str, str]] = []
    for f in files:
        if f.name.startswith("."):
            continue
        text = f.read_text(encoding="utf-8")
        # doc_id = filename without extension
        doc_id = f.stem
        out.append((doc_id, text))
    return out


def chunk_document(doc_id: str, text: str) -> list[dict]:
    """Two-stage chunking: first split by headers, then by size."""
    header_splitter = MarkdownHeaderTextSplitter(headers_to_split_on=HEADERS_TO_SPLIT_ON)
    char_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks: list[dict] = []
    header_docs = header_splitter.split_text(text)
    for hd in header_docs:
        section_path = " > ".join(
            v for k, v in sorted(hd.metadata.items()) if v
        )
        sub_chunks = char_splitter.split_text(hd.page_content)
        for i, sc in enumerate(sub_chunks):
            if not sc.strip():
                continue
            chunks.append(
                {
                    "doc_id": doc_id,
                    "section": section_path or "(intro)",
                    "chunk_index": len(chunks),
                    "text": sc.strip(),
                }
            )
    return chunks


def stable_id(doc_id: str, chunk_index: int, text: str) -> int:
    """Deterministic 64-bit point id from (doc_id, chunk_index, text hash)."""
    h = hashlib.sha256(f"{doc_id}:{chunk_index}:{text}".encode("utf-8")).digest()
    # Take first 8 bytes, big-endian, masked to fit in signed 64-bit positive range
    return int.from_bytes(h[:8], byteorder="big") & 0x7FFFFFFFFFFFFFFF


def ensure_collection(qc: QdrantClient, name: str, dim: int) -> None:
    existing = {c.name for c in qc.get_collections().collections}
    if name in existing:
        # Get dim and verify
        info = qc.get_collection(name)
        existing_dim = info.config.params.vectors.size
        if existing_dim != dim:
            console.print(
                f"[yellow]Collection {name} exists with dim={existing_dim}, "
                f"recreating with dim={dim}[/yellow]"
            )
            qc.delete_collection(name)
        else:
            return
    qc.create_collection(
        collection_name=name,
        vectors_config=VectorParams(size=dim, distance=Distance.COSINE),
    )
    console.print(f"[green]Created collection {name} (dim={dim})[/green]")


def main() -> int:
    cfg = get_config()
    console.rule("[bold]mac-rag-bench: ingest")

    if not cfg.corpus_dir.exists():
        console.print(f"[red]Corpus dir not found: {cfg.corpus_dir}[/red]")
        return 1

    docs = load_corpus(cfg.corpus_dir)
    if not docs:
        console.print(f"[red]No .md files found in {cfg.corpus_dir}[/red]")
        return 1
    console.print(f"Loaded [bold]{len(docs)}[/bold] documents from corpus")

    # Chunk
    all_chunks: list[dict] = []
    for doc_id, text in docs:
        chunks = chunk_document(doc_id, text)
        console.print(f"  {doc_id}: {len(chunks)} chunks")
        all_chunks.extend(chunks)
    console.print(f"Total chunks: [bold]{len(all_chunks)}[/bold]")

    # Connect Qdrant
    console.print(f"Connecting to Qdrant at {cfg.qdrant_url}")
    qc = QdrantClient(url=cfg.qdrant_url, timeout=30)
    ensure_collection(qc, cfg.qdrant_collection, cfg.embed_dim)

    # Embed and upload
    console.print(f"Loading embedder: {cfg.embed_model}")
    embedder = Embedder(model_id=cfg.embed_model)
    # Warm up
    embedder.embed("warmup")

    points: list[PointStruct] = []
    embed_start = time.perf_counter()
    with Progress(
        SpinnerColumn(),
        TextColumn("[bold blue]{task.description}"),
        BarColumn(),
        TextColumn("{task.completed}/{task.total}"),
        TimeElapsedColumn(),
        console=console,
    ) as progress:
        task = progress.add_task("Embedding chunks", total=len(all_chunks))
        for c in all_chunks:
            r = embedder.embed(c["text"])
            pid = stable_id(c["doc_id"], c["chunk_index"], c["text"])
            points.append(
                PointStruct(
                    id=pid,
                    vector=r.vector,
                    payload={
                        "doc_id": c["doc_id"],
                        "section": c["section"],
                        "chunk_index": c["chunk_index"],
                        "text": c["text"],
                    },
                )
            )
            progress.advance(task)

    embed_elapsed = time.perf_counter() - embed_start
    console.print(
        f"Embedded {len(points)} chunks in {embed_elapsed:.1f}s "
        f"({len(points) / max(embed_elapsed, 1e-6):.1f} chunks/s)"
    )

    # Upload in batches
    console.print("Uploading to Qdrant...")
    BATCH = 64
    for i in range(0, len(points), BATCH):
        qc.upsert(collection_name=cfg.qdrant_collection, points=points[i : i + BATCH])
    console.print(f"[green]Done. {len(points)} points in '{cfg.qdrant_collection}'[/green]")

    # Quick sanity check
    info = qc.get_collection(cfg.qdrant_collection)
    console.print(f"Collection vector count: {info.points_count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

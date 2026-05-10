"""Async OpenAI-compatible HTTP client for the local LLM server.

Designed to be drop-in compatible with vllm-mlx, oMLX, mlx-lm.server, etc.
"""
from __future__ import annotations

import time
from dataclasses import dataclass

import httpx


@dataclass
class GenerationResult:
    """Single generation outcome with the timings we care about."""
    text: str
    prompt_tokens: int
    completion_tokens: int
    ttft_ms: float            # time-to-first-token (ms)
    total_ms: float           # full request time (ms)
    finish_reason: str | None = None
    error: str | None = None


class LLMClient:
    """Streaming-aware OpenAI-compatible chat client.

    We stream by default so that TTFT can be measured separately from the
    rest of generation. If only completion endpoints are available, fall back
    to non-streaming and report total_ms for both ttft and total.
    """

    def __init__(
        self,
        base_url: str,
        api_key: str = "not-needed",
        timeout_s: float = 120.0,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout_s = timeout_s
        self._client = httpx.AsyncClient(
            timeout=httpx.Timeout(timeout=timeout_s, connect=10.0),
            headers={"Authorization": f"Bearer {api_key}"},
        )
        # Ollama OpenAI shim doesn't honor `think:false`; route to native /api/chat instead.
        self._ollama_native = ":11434" in base_url
        if self._ollama_native:
            self._ollama_root = base_url.rsplit("/v1", 1)[0]

    async def close(self) -> None:
        await self._client.aclose()

    async def chat_stream(
        self,
        model: str,
        messages: list[dict],
        max_tokens: int = 512,
        temperature: float = 0.3,
    ) -> GenerationResult:
        """Streaming chat completion. Captures TTFT and total time."""
        if self._ollama_native:
            return await self._chat_stream_ollama(model, messages, max_tokens, temperature)
        payload = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "stream": True,
            "stream_options": {"include_usage": True},
            "chat_template_kwargs": {"enable_thinking": False},
        }

        start = time.perf_counter()
        ttft_at: float | None = None
        chunks: list[str] = []
        prompt_tokens = 0
        completion_tokens = 0
        finish_reason: str | None = None

        try:
            async with self._client.stream(
                "POST",
                f"{self.base_url}/chat/completions",
                json=payload,
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line or not line.startswith("data: "):
                        continue
                    data = line[6:].strip()
                    if data == "[DONE]":
                        break
                    try:
                        import json
                        obj = json.loads(data)
                    except Exception:
                        continue

                    # Usage block (final stream chunk in OpenAI spec)
                    if "usage" in obj and obj["usage"]:
                        u = obj["usage"]
                        prompt_tokens = u.get("prompt_tokens", prompt_tokens)
                        completion_tokens = u.get("completion_tokens", completion_tokens)

                    choices = obj.get("choices") or []
                    if not choices:
                        continue
                    choice = choices[0]
                    delta = choice.get("delta") or {}
                    content_piece = delta.get("content") or ""
                    if content_piece:
                        if ttft_at is None:
                            ttft_at = time.perf_counter()
                        chunks.append(content_piece)
                    if choice.get("finish_reason"):
                        finish_reason = choice["finish_reason"]

            end = time.perf_counter()
            total_ms = (end - start) * 1000.0
            ttft_ms = ((ttft_at - start) * 1000.0) if ttft_at else total_ms
            text = "".join(chunks)

            # If the server didn't include usage, estimate via word count (rough).
            if completion_tokens == 0 and text:
                completion_tokens = max(1, len(text) // 4)  # conservative estimate

            return GenerationResult(
                text=text,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                ttft_ms=ttft_ms,
                total_ms=total_ms,
                finish_reason=finish_reason,
            )
        except Exception as exc:
            end = time.perf_counter()
            total_ms = (end - start) * 1000.0
            return GenerationResult(
                text="",
                prompt_tokens=0,
                completion_tokens=0,
                ttft_ms=total_ms,
                total_ms=total_ms,
                finish_reason="error",
                error=f"{type(exc).__name__}: {exc}",
            )

    async def health(self) -> bool:
        """Quick health check via /models endpoint."""
        try:
            r = await self._client.get(f"{self.base_url}/models", timeout=5.0)
            return r.status_code == 200
        except Exception:
            return False

    async def _chat_stream_ollama(
        self,
        model: str,
        messages: list[dict],
        max_tokens: int,
        temperature: float,
    ) -> GenerationResult:
        """Streaming via Ollama native /api/chat with think=False (hard switch)."""
        import json

        payload = {
            "model": model,
            "messages": messages,
            "stream": True,
            "think": False,
            "options": {
                "num_predict": max_tokens,
                "temperature": temperature,
            },
        }

        start = time.perf_counter()
        ttft_at: float | None = None
        chunks: list[str] = []
        prompt_tokens = 0
        completion_tokens = 0
        finish_reason: str | None = None

        try:
            async with self._client.stream(
                "POST",
                f"{self._ollama_root}/api/chat",
                json=payload,
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line:
                        continue
                    try:
                        obj = json.loads(line)
                    except Exception:
                        continue
                    msg = obj.get("message") or {}
                    piece = msg.get("content") or ""
                    if piece:
                        if ttft_at is None:
                            ttft_at = time.perf_counter()
                        chunks.append(piece)
                    if obj.get("done"):
                        finish_reason = obj.get("done_reason") or "stop"
                        prompt_tokens = obj.get("prompt_eval_count", prompt_tokens)
                        completion_tokens = obj.get("eval_count", completion_tokens)

            end = time.perf_counter()
            total_ms = (end - start) * 1000.0
            ttft_ms = ((ttft_at - start) * 1000.0) if ttft_at else total_ms
            text = "".join(chunks)

            if completion_tokens == 0 and text:
                completion_tokens = max(1, len(text) // 4)

            return GenerationResult(
                text=text,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                ttft_ms=ttft_ms,
                total_ms=total_ms,
                finish_reason=finish_reason,
            )
        except Exception as exc:
            end = time.perf_counter()
            total_ms = (end - start) * 1000.0
            return GenerationResult(
                text="",
                prompt_tokens=0,
                completion_tokens=0,
                ttft_ms=total_ms,
                total_ms=total_ms,
                finish_reason="error",
                error=f"{type(exc).__name__}: {exc}",
            )

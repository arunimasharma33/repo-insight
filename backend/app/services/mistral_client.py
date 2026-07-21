"""
Thin wrapper around the official `mistralai` SDK.

Every agent goes through this module rather than calling the SDK directly so
that:
  - the "API key not configured" error is raised once, with a clear message
  - retries/backoff are centralized
  - we can swap models (chat vs. small) per call without touching agents
"""
from __future__ import annotations

import logging
from typing import List, Optional, Dict, Any

from mistralai import Mistral
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from app.config import get_settings

logger = logging.getLogger("repo_insight.mistral")


class MistralNotConfiguredError(RuntimeError):
    """Raised when a call is made before MISTRAL_API_KEY has been set."""

    def __init__(self) -> None:
        super().__init__(
            "MISTRAL_API_KEY is not set. Add your key to backend/.env "
            "(copy from .env.example) and restart the backend."
        )


class MistralService:
    def __init__(self) -> None:
        self._client: Optional[Mistral] = None

    def _get_client(self) -> Mistral:
        settings = get_settings()
        if not settings.mistral_configured:
            raise MistralNotConfiguredError()
        if self._client is None:
            self._client = Mistral(api_key=settings.MISTRAL_API_KEY)
        return self._client

    async def chat(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.3,
        max_tokens: int = 2000,
        json_mode: bool = False,
    ) -> str:
        # Fail fast (no retries) when the key just isn't set — retrying a
        # deterministic config error only delays the "add your key" message.
        client = self._get_client()
        return await self._chat_impl(client, messages, model, temperature, max_tokens, json_mode)

    @retry(
        reraise=True,
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=8),
        retry=retry_if_exception_type(Exception),
    )
    async def _chat_impl(
        self,
        client: Mistral,
        messages: List[Dict[str, str]],
        model: Optional[str],
        temperature: float,
        max_tokens: int,
        json_mode: bool,
    ) -> str:
        settings = get_settings()
        model = model or settings.MISTRAL_CHAT_MODEL

        kwargs: Dict[str, Any] = dict(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}

        resp = await client.chat.complete_async(**kwargs)
        return resp.choices[0].message.content

    async def embed(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []
        client = self._get_client()
        return await self._embed_impl(client, texts)

    @retry(
        reraise=True,
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=8),
        retry=retry_if_exception_type(Exception),
    )
    async def _embed_impl(self, client: Mistral, texts: List[str]) -> List[List[float]]:
        settings = get_settings()
        resp = await client.embeddings.create_async(
            model=settings.MISTRAL_EMBED_MODEL,
            inputs=texts,
        )
        return [d.embedding for d in resp.data]


mistral_service = MistralService()

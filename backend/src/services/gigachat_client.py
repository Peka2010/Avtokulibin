"""GigaChat Production Client

Production-grade GigaChat API client with retry, timeout, auth token refresh,
and streaming SSE support.

Token Logger Middleware: captures and logs token usage from all API calls.

Replaces mock AI analysis (Sprint 2) with real GigaChat calls (Sprint 4).
Uses GigaChat Python SDK or raw HTTP API.

Environment variables:
  - GIGACHAT_CLIENT_ID: SberCloud client ID
  - GIGACHAT_CLIENT_SECRET: SberCloud client secret
  - GIGACHAT_SCOPE: typically "GIGACHAT_API_PERS"
  - GIGACHAT_ENDPOINT: default "https://gigachat.devices.sberbank.ru"

Strategy:
  - Token cached in memory with TTL (refresh before expiry)
  - Exponential backoff retry on 429/5xx
  - Timeout per request (default 30s)
  - Streaming via SSE for long-running diagnoses
"""

from __future__ import annotations

import asyncio
import logging
import time
from dataclasses import dataclass, field
from typing import Any, AsyncIterator, Optional

import httpx

# ─── Token Logger Middleware ──────────────────────────────────────────────────
from src.services import token_logger as _tl

logger = logging.getLogger(__name__)


# ─── GigaChat Auth Token ───────────────────────────────────────────

@dataclass
class GigaChatToken:
    """Cached GigaChat access token."""
    access_token: str
    expires_at: float  # Unix timestamp

    @property
    def is_expired(self) -> bool:
        return time.time() >= self.expires_at


# ─── GigaChat Client ──────────────────────────────────────────────

class GigaChatClient:
    """
    Production GigaChat HTTP client.

    Handles:
    - OAuth2 client credentials flow
    - Token caching and automatic refresh
    - Chat completions with JSON mode
    - SSE streaming for diagnosis
    - Retry with exponential backoff
    """

    DEFAULT_ENDPOINT = "https://gigachat.devices.sberbank.ru"
    DEFAULT_TIMEOUT = 30
    MAX_RETRIES = 3
    BACKOFF_BASE = 2  # seconds

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        scope: str = "GIGACHAT_API_PERS",
        endpoint: str = DEFAULT_ENDPOINT,
        timeout: int = DEFAULT_TIMEOUT,
        max_retries: int = MAX_RETRIES,
    ):
        self.client_id = client_id
        self.client_secret = client_secret
        self.scope = scope
        self.endpoint = endpoint.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self._token: Optional[GigaChatToken] = None
        self._http_client = httpx.AsyncClient(timeout=self.timeout)

    # ─── Auth ───────────────────────────────────────────────────────

    async def _authenticate(self) -> GigaChatToken:
        """Exchange client credentials for GigaChat access token."""
        auth_url = f"{self.endpoint}/api/token"
        logger.info("Authenticating GigaChat (client_credentials)")

        try:
            resp = await self._http_client.post(
                auth_url,
                data={
                    "scope": self.scope,
                },
                auth=(self.client_id, self.client_secret),
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
            resp.raise_for_status()
            data = resp.json()

            access_token = data["access_token"]
            expires_in = data.get("expires_in", 3600)

            token = GigaChatToken(
                access_token=access_token,
                expires_at=time.time() + expires_in - 60,  # 60s buffer
            )
            self._token = token
            logger.info("GigaChat authenticated (expires in %ds)", expires_in)
            return token

        except httpx.HTTPStatusError as e:
            logger.error("GigaChat auth failed: %s", e.response.text)
            raise GigaChatAuthError(f"Auth failed: {e.response.status_code}")
        except Exception as e:
            logger.error("GigaChat auth error: %s", e)
            raise GigaChatAuthError(f"Auth error: {e}")

    async def get_token(self) -> str:
        """Get a valid access token (refreshes if expired)."""
        if self._token is None or self._token.is_expired:
            self._token = await self._authenticate()
        return self._token.access_token

    # ─── Chat Completions ───────────────────────────────────────────

    async def chat(
        self,
        messages: list[dict[str, str]],
        model: str = "GigaChat",
        temperature: float = 0.3,
        max_tokens: int = 2000,
    ) -> str:
        """
        Get a chat completion from GigaChat.

        Token Logger Middleware: captures token usage from response.

        Returns the assistant's response text.
        """
        token = await self.get_token()

        payload: dict[str, Any] = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False,
        }

        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Chat-Options": "proceed",
        }

        last_error: Optional[Exception] = None

        for attempt in range(self.max_retries):
            try:
                resp = await self._http_client.post(
                    f"{self.endpoint}/api/chat",
                    json=payload,
                    headers=headers,
                )
                resp.raise_for_status()
                data = resp.json()

                # Extract text from response
                choices = data.get("choices", [])
                if choices:
                    response_text = choices[0].get("message", {}).get("content", "")

                    # Token Logger: capture usage from response (counters only)
                    if _tl.is_enabled():
                        usage = data.get("usage", {})
                        _tl.log_token_usage(
                            prompt_tokens=usage.get("prompt_tokens", usage.get("input_tokens", 0)),
                            completion_tokens=usage.get("completion_tokens", usage.get("output_tokens", 0)),
                            total_tokens=usage.get("total_tokens", 0),
                        )

                    return response_text

                logger.warning("GigaChat returned empty choices")
                return "Ошибка генерации ответа. Попробуйте позже."

            except httpx.HTTPStatusError as e:
                last_error = e
                if e.response.status_code in (429, 500, 502, 503, 504):
                    wait = self.BACKOFF_BASE ** (attempt + 1)
                    logger.warning(
                        "GigaChat retry %d/%d (%d) — waiting %ds",
                        attempt + 1, self.max_retries, e.response.status_code, wait,
                    )
                    await asyncio.sleep(wait)
                else:
                    break  # Non-retryable error
            except Exception as e:
                last_error = e
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(self.BACKOFF_BASE)

        # Token Logger: log failed call (0 tokens)
        if _tl.is_enabled():
            _tl.log_token_usage(
                prompt_tokens=0,
                completion_tokens=0,
                total_tokens=0,
            )

        logger.error("GigaChat failed after %d retries: %s", self.max_retries, last_error)
        raise GigaChatAPIError(f"GigaChat failed: {last_error}")

    # ─── SSE Streaming ──────────────────────────────────────────────

    async def stream(
        self,
        messages: list[dict[str, str]],
        model: str = "GigaChat",
        temperature: float = 0.3,
    ) -> AsyncIterator[str]:
        """
        SSE streaming chat completion.

        Yields text chunks as they arrive from GigaChat.
        Format: `data: {chunk_text}` per SSE spec.
        """
        token = await self.get_token()

        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "stream": True,
        }

        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Chat-Options": "proceed",
            "Accept": "text/event-stream",
        }

        try:
            async with self._http_client.stream(
                "POST",
                f"{self.endpoint}/api/chat",
                json=payload,
                headers=headers,
            ) as resp:
                resp.raise_for_status()

                async for line in resp.aiter_lines():
                    if not line or line.startswith(":"):
                        continue

                    if line.startswith("data: "):
                        data = line[6:]
                        if data == "[DONE]":
                            break
                        try:
                            chunk = __import__("json").loads(data)
                            content = chunk.get("choices", [{}])[0].get("delta", {}).get("content", "")
                            if content:
                                yield content
                        except __import__("json").JSONDecodeError:
                            continue

        except Exception as e:
            logger.error("GigaChat stream error: %s", e)
            raise GigaChatAPIError(f"Stream error: {e}")

    async def close(self):
        """Close the HTTP client."""
        await self._http_client.aclose()


# ─── Exceptions ────────────────────────────────────────────────────

class GigaChatError(Exception):
    """Base GigaChat error."""


class GigaChatAuthError(GigaChatError):
    """Authentication failed."""


class GigaChatAPIError(GigaChatError):
    """API call failed."""


# ─── Singleton instance (initialized from settings) ───────────────

_client: Optional[GigaChatClient] = None


def get_gigachat_client() -> GigaChatClient:
    """Get the global GigaChat client instance."""
    global _client
    if _client is None:
        from src.core.config import settings
        _client = GigaChatClient(
            client_id=settings.GIGACHAT_CLIENT_ID,
            client_secret=settings.GIGACHAT_CLIENT_SECRET,
            scope=settings.GIGACHAT_SCOPE,
            endpoint=settings.GIGACHAT_ENDPOINT,
            timeout=settings.GIGACHAT_TIMEOUT,
        )
    return _client

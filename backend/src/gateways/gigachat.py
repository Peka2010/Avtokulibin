"""
GigaChatModel — Production GigaChat AI implementation.

Implements the AIModel ABC to provide real GigaChat API integration.
Switches from MockAIModel via GatewayFactory when MOCK_GIGACHAT=false.

GigaChat API spec (OpenAPI 3.1.1):
- OAuth2: POST https://ngw.devices.sberbank.ru:9443/api/v2/oauth
           Headers: Authorization: Basic <base64(client_id:client_secret)>, RqUID: <uuid4>
           Body: scope=GIGACHAT_API_PERS
           Token expires in 30 min (expires_at is Unix ms timestamp)
- API:      https://api.giga.chat/v1/
            Headers: Authorization: Bearer <ACCESS_TOKEN>

Usage:
    model = GigaChatModel(client_id="...", client_secret="...")
    response = await model.chat("system prompt", "user query")
"""

from __future__ import annotations

import asyncio
import base64
import json
import logging
import time
import uuid
from typing import AsyncIterator, List, Optional

import httpx

from .base import AIModel, ChatChunk, ChatResponse, EmbeddingResponse, TokenUsage

# ─── Token Logger Middleware ──────────────────────────────────────────────────
from src.services import token_logger as _tl

logger = logging.getLogger(__name__)

# GigaChat API endpoints (from OpenAPI 3.1.1 spec)
NGW_ENDPOINT = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
GIGACHAT_API_ENDPOINT = "https://api.giga.chat/v1"


class GigaChatModel(AIModel):
    """Production GigaChat implementation of the AIModel ABC.

    Uses GigaChat API (api.giga.chat) with OAuth2 Basic auth.
    Authorization = base64(client_id:client_secret) per official spec.
    """

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        scope: str = "GIGACHAT_API_PERS",
        endpoint: str = GIGACHAT_API_ENDPOINT,
        model: str = "GigaChat",
        max_rpm: int = 60,
        request_timeout: int = 30,
        max_retries: int = 3,
        retry_base_delay: float = 2.0,
    ):
        self._client_id = client_id
        self._client_secret = client_secret
        self._scope = scope
        self._endpoint = endpoint
        self._model = model
        self._max_rpm = max_rpm
        self._request_timeout = request_timeout
        self._max_retries = max_retries
        self._retry_base_delay = retry_base_delay

        self._access_token: Optional[str] = ""
        self._token_expires_at: float = 0.0
        self._calls_this_minute: List[float] = []

    async def _get_access_token(self) -> str:
        """
        OAuth2 client_credentials flow per GigaChat spec.

        POST https://ngw.devices.sberbank.ru:9443/api/v2/oauth
        Headers:
          Authorization: Basic <base64(client_id:client_secret)>
          RqUID: <uuid4>          (request tracking ID)
        Body: scope=GIGACHAT_API_PERS

        Response: { "access_token": "...", "expires_at": <unix_ms_timestamp> }
        Token valid for 30 minutes. Max 10 requests/sec for token endpoint.
        """
        # Reuse token if still valid (with 5 min buffer)
        if self._access_token and self._access_token != "":
            if time.time() < self._token_expires_at - 300:
                return self._access_token

        # Spec: Authorization = base64(client_id:client_secret)
        auth_str = f"{self._client_id}:{self._client_secret}"
        auth_b64 = base64.b64encode(auth_str.encode()).decode()
        rquid = str(uuid.uuid4())

        payload = {
            "scope": self._scope,
        }

        for attempt in range(self._max_retries + 1):
            try:
                async with httpx.AsyncClient(timeout=self._request_timeout) as client:
                    response = await client.post(
                        NGW_ENDPOINT,
                        data=payload,
                        headers={
                            "Content-Type": "application/x-www-form-urlencoded",
                            "Accept": "application/json",
                            "Authorization": f"Basic {auth_b64}",
                            "RqUID": rquid,
                        },
                    )
                    response.raise_for_status()
                    data = response.json()

                    self._access_token = data["access_token"]
                    # expires_at is Unix timestamp in MILLISECONDS per spec
                    expires_at_ms = data.get("expires_at", data.get("expires_in", 1800000))
                    if expires_at_ms > 1000000000000:
                        # Milliseconds timestamp
                        self._token_expires_at = (expires_at_ms / 1000) - 60
                    else:
                        # Seconds duration
                        self._token_expires_at = time.time() + expires_at_ms - 60

                    logger.info(
                        "GigaChat access token obtained, expires in ~%.0f seconds",
                        self._token_expires_at - time.time(),
                    )
                    return self._access_token

            except httpx.HTTPStatusError as e:
                error_body = ""
                try:
                    error_body = e.response.text
                except Exception:
                    pass
                if attempt < self._max_retries:
                    delay = self._retry_base_delay * (2 ** attempt)
                    logger.warning(
                        "GigaChat token request failed (attempt %d/%d): HTTP %s %s, retrying in %.1fs",
                        attempt + 1, self._max_retries, e.response.status_code, error_body, delay,
                    )
                    await asyncio.sleep(delay)
                else:
                    raise RuntimeError(
                        f"GigaChat token request failed after {self._max_retries} retries: "
                        f"HTTP {e.response.status_code} {error_body}"
                    ) from e
            except Exception as e:
                if attempt < self._max_retries:
                    delay = self._retry_base_delay * (2 ** attempt)
                    logger.warning(
                        "GigaChat token request failed (attempt %d/%d): %s, retrying in %.1fs",
                        attempt + 1, self._max_retries, e, delay,
                    )
                    await asyncio.sleep(delay)
                else:
                    raise

        raise RuntimeError("GigaChat token request failed after all retries")

    def _check_rate_limit(self) -> None:
        """Token bucket rate limiter for API calls."""
        now = time.monotonic()
        cutoff = now - 60.0
        self._calls_this_minute = [t for t in self._calls_this_minute if t > cutoff]
        if len(self._calls_this_minute) >= self._max_rpm:
            wait = self._calls_this_minute[0] - cutoff
            logger.warning("GigaChat rate limit reached, waiting %.1fs", wait)
            raise RuntimeError(f"GigaChat rate limit exceeded. Wait {wait:.1f}s")
        self._calls_this_minute.append(now)

    async def _call_api(self, method: str, path: str, **kwargs) -> httpx.Response:
        """
        Generic API call with automatic token refresh.

        Args:
            method: HTTP method (GET, POST, PUT, DELETE)
            path: API path (e.g. "/chat/completions")
            **kwargs: Passed to httpx (json, params, etc.)

        Raises:
            RuntimeError: If all retries exhausted
        """
        token = await self._get_access_token()
        self._check_rate_limit()

        url = f"{self._endpoint}{path}"
        headers = {
            "Accept": "application/json",
            "Authorization": f"Bearer {token}",
            **kwargs.pop("extra_headers", {}),
        }

        last_exception: Optional[Exception] = None

        for attempt in range(self._max_retries + 1):
            try:
                async with httpx.AsyncClient(timeout=self._request_timeout) as client:
                    if method == "POST":
                        response = await client.post(url, headers=headers, **kwargs)
                    elif method == "GET":
                        response = await client.get(url, headers=headers, **kwargs)
                    elif method == "PUT":
                        response = await client.put(url, headers=headers, **kwargs)
                    elif method == "DELETE":
                        response = await client.delete(url, headers=headers, **kwargs)
                    else:
                        raise ValueError(f"Unsupported method: {method}")

                    # 401 = token expired, refresh and retry once
                    if response.status_code == 401:
                        logger.warning("GigaChat token expired, refreshing and retrying")
                        self._access_token = ""
                        token = await self._get_access_token()
                        headers["Authorization"] = f"Bearer {token}"
                        if attempt < self._max_retries:
                            continue
                        else:
                            raise RuntimeError("GigaChat auth failed after token refresh")

                    response.raise_for_status()
                    return response

            except httpx.RemoteProtocolError as e:
                last_exception = e
                if attempt < self._max_retries:
                    delay = self._retry_base_delay * (2 ** attempt)
                    logger.warning("GigaChat API protocol error (attempt %d/%d): %s",
                                   attempt + 1, self._max_retries, e)
                    await asyncio.sleep(delay)

            except httpx.TimeoutException as e:
                last_exception = e
                if attempt < self._max_retries:
                    delay = self._retry_base_delay * (2 ** attempt)
                    logger.warning("GigaChat API timeout (attempt %d/%d)",
                                   attempt + 1, self._max_retries)
                    await asyncio.sleep(delay)

            except Exception as e:
                last_exception = e
                if attempt < self._max_retries:
                    delay = self._retry_base_delay * (2 ** attempt)
                    logger.warning("GigaChat API error (attempt %d/%d): %s",
                                   attempt + 1, self._max_retries, e)
                    await asyncio.sleep(delay)

        raise last_exception or RuntimeError("GigaChat API failed after all retries")

    async def chat(self, system_prompt: str, user_query: str, **kwargs) -> ChatResponse:
        """Non-streaming chat completion per GigaChat spec.

        Token Logger Middleware: logs token usage after successful API call.
        """
        payload = {
            "model": kwargs.get("model", self._model),
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_query},
            ],
            "stream": False,
            "temperature": kwargs.get("temperature", 0.7),
            "max_tokens": kwargs.get("max_tokens", 4096),
        }

        try:
            response = await self._call_api("POST", "/chat/completions", json=payload)
            data = response.json()

            # Spec response format
            messages = data.get("messages", [])
            if messages:
                content = messages[0].get("content", "")
            else:
                # Fallback for older format
                choices = data.get("choices", [{}])
                message = choices[0].get("message", {})
                content = message.get("content", "")

            usage = data.get("usage", {})
            usage_obj = TokenUsage(
                prompt_tokens=usage.get("input_tokens", usage.get("prompt_tokens", 0)),
                completion_tokens=usage.get("output_tokens", usage.get("completion_tokens", 0)),
                total_tokens=usage.get("total_tokens", 0),
            )

            finish_reason = data.get("finish_reason", "stop")

            response_obj = ChatResponse(
                content=content,
                usage=usage_obj,
                model=data.get("model", self._model),
                finish_reason=finish_reason,
            )

            # Token Logger: log after successful call (counters only)
            if _tl.is_enabled():
                _tl.log_token_usage(
                    prompt_tokens=usage_obj.prompt_tokens,
                    completion_tokens=usage_obj.completion_tokens,
                    total_tokens=usage_obj.total_tokens,
                )

            return response_obj

        except Exception as e:
            # Token Logger: log failed call (0 tokens)
            if _tl.is_enabled():
                _tl.log_token_usage(
                    prompt_tokens=0,
                    completion_tokens=0,
                    total_tokens=0,
                )
            raise

    async def chat_streaming(
        self,
        system_prompt: str,
        user_query: str,
        **kwargs,
    ) -> AsyncIterator[ChatChunk]:
        """Streaming chat completion (SSE) per GigaChat spec.

        Token Logger Middleware: captures token usage from last chunk and logs it.

        Events:
          response.message.delta  — content delta
          response.message.done   — final chunk
        """
        payload = {
            "model": kwargs.get("model", self._model),
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_query},
            ],
            "stream": True,
            "temperature": kwargs.get("temperature", 0.7),
            "max_tokens": kwargs.get("max_tokens", 4096),
        }

        token = await self._get_access_token()
        self._check_rate_limit()

        url = f"{self._endpoint}/chat/completions"
        headers = {
            "Accept": "text/event-stream",
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",
        }

        # Accumulate token usage from SSE chunks
        accumulated_usage = TokenUsage(prompt_tokens=0, completion_tokens=0, total_tokens=0)

        try:
            async with httpx.AsyncClient(timeout=self._request_timeout) as client:
                async with client.stream("POST", url, headers=headers, json=payload) as response:
                    response.raise_for_status()
                    async for line in response.aiter_lines():
                        # SSE format: "event: ...\ndata: ..." or just "data: ..."
                        if not line or line.startswith(":"):
                            continue

                        if line.startswith("event: "):
                            # Store event type for next data line
                            continue
                        if line.startswith("data: "):
                            data_str = line[6:]
                            if data_str == "[DONE]":
                                # Final chunk with accumulated usage
                                yield ChatChunk(delta="", finish=True, usage=accumulated_usage)

                                # Token Logger: log streaming usage after completion
                                if _tl.is_enabled() and accumulated_usage.total_tokens > 0:
                                    _tl.log_token_usage(
                                        prompt_tokens=accumulated_usage.prompt_tokens,
                                        completion_tokens=accumulated_usage.completion_tokens,
                                        total_tokens=accumulated_usage.total_tokens,
                                    )
                                return

                            try:
                                data = json.loads(data_str)
                                # GigaChat SSE format: messages[0].delta.content
                                messages = data.get("messages", [])
                                if messages:
                                    content = messages[0].get("delta", {}).get("content", "")
                                    # Also capture usage from SSE chunk (if present)
                                    chunk_usage = data.get("usage", {})
                                    if chunk_usage:
                                        accumulated_usage = TokenUsage(
                                            prompt_tokens=chunk_usage.get("input_tokens", chunk_usage.get("prompt_tokens", accumulated_usage.prompt_tokens)),
                                            completion_tokens=chunk_usage.get("output_tokens", chunk_usage.get("completion_tokens", accumulated_usage.completion_tokens)),
                                            total_tokens=chunk_usage.get("total_tokens", accumulated_usage.total_tokens),
                                        )
                                else:
                                    # Fallback to choices format
                                    choices = data.get("choices", [])
                                    if choices:
                                        delta = choices[0].get("delta", {})
                                        content = delta.get("content", "")
                                        # Capture usage from choices format
                                        chunk_usage = data.get("usage", {})
                                        if chunk_usage:
                                            accumulated_usage = TokenUsage(
                                                prompt_tokens=chunk_usage.get("prompt_tokens", accumulated_usage.prompt_tokens),
                                                completion_tokens=chunk_usage.get("completion_tokens", accumulated_usage.completion_tokens),
                                                total_tokens=chunk_usage.get("total_tokens", accumulated_usage.total_tokens),
                                            )
                                    else:
                                        content = ""

                                # Pass usage to last chunk
                                yield ChatChunk(delta=content, finish=False, usage=accumulated_usage if content else None)
                            except json.JSONDecodeError:
                                logger.warning("Failed to parse SSE chunk: %s", data_str)

        except Exception as e:
            logger.error("GigaChat streaming error: %s", e)
            # Token Logger: log streaming failure (0 tokens)
            if _tl.is_enabled():
                _tl.log_token_usage(
                    prompt_tokens=0,
                    completion_tokens=0,
                    total_tokens=0,
                )
            yield ChatChunk(delta="", finish=True)

    async def embed(self, text: str, **kwargs) -> EmbeddingResponse:
        """Generate embedding vector per GigaChat spec.

        Token Logger Middleware: logs token usage after successful API call.

        Models: Embeddings, Embeddings-2, EmbeddingsGigaR
        Dimension: depends on model (typically 1536 for pgvector)
        """
        payload = {
            "model": kwargs.get("model", "Embeddings"),
            "input": [text],
        }

        try:
            response = await self._call_api("POST", "/embeddings", json=payload)
            data = response.json()

            embedding_data = data.get("data", [{}])[0]
            embedding = embedding_data.get("embedding", [])
            usage = embedding_data.get("usage", {})

            usage_obj = TokenUsage(
                prompt_tokens=usage.get("prompt_tokens", usage.get("input_tokens", 0)),
                completion_tokens=0,
                total_tokens=usage.get("total_tokens", 0),
            )

            response_obj = EmbeddingResponse(
                embedding=embedding,
                usage=usage_obj,
                model=data.get("model", "Embeddings"),
            )

            # Token Logger: log after successful call (counters only)
            if _tl.is_enabled():
                _tl.log_token_usage(
                    prompt_tokens=usage_obj.prompt_tokens,
                    completion_tokens=usage_obj.completion_tokens,
                    total_tokens=usage_obj.total_tokens,
                )

            return response_obj

        except Exception as e:
            # Token Logger: log failed call (0 tokens)
            if _tl.is_enabled():
                _tl.log_token_usage(
                    prompt_tokens=0,
                    completion_tokens=0,
                    total_tokens=0,
                )
            raise

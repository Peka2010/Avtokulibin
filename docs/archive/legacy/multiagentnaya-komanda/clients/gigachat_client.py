"""
GigaChat API client с retry, rate limiting и error handling.

Обёртка над официальным SDK gigachat (0.2.3+), адаптированная
для мультиагентной системы «АвтоКулибин».

Особенности:
- Automatic retry с exponential backoff (унаследовано от settings)
- Rate limiting: не более N вызовов в минуту
- Model routing: разные модели для разных типов задач
- Structured error handling с классификацией ошибок
- Token usage tracking для биллинга
"""

import asyncio
import logging
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, List, Optional, Sequence

from gigachat import GigaChat

logger = logging.getLogger(__name__)


class ChatErrorType(Enum):
    """Классификация ошибок GigaChat API."""
    RATE_LIMITED = "rate_limited"       # 429 — превышен лимит вызовов
    AUTH_ERROR = "auth_error"           # 401 — невалидные credentials
    MODEL_ERROR = "model_error"         # 400 — неверная модель / параметры
    SERVER_ERROR = "server_error"       # 5xx — ошибка сервера
    TIMEOUT = "timeout"                 # таймаут запроса
    NETWORK_ERROR = "network_error"     # недоступность сети
    UNKNOWN = "unknown"                 # другая ошибка


@dataclass
class ChatMessage:
    """Сообщение для чата."""
    role: str          # "system" | "user" | "assistant"
    content: str


@dataclass
class TokenUsage:
    """Использование токенов для биллинга."""
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    model: str = ""

    @property
    def estimated_cost_rub(self) -> float:
        """
        Приближённая оценка стоимости вызова.
        Точные ставки — из прайса GigaChat API, здесь примерные значения.
        """
        input_cost = self.prompt_tokens / 1000 * 3.60
        output_cost = self.completion_tokens / 1000 * 7.20
        return round(input_cost + output_cost, 4)


@dataclass
class ChatResponse:
    """Ответ от GigaChat API."""
    content: str
    usage: Optional[TokenUsage] = None
    error_type: Optional[ChatErrorType] = None
    error_message: Optional[str] = None
    is_error: bool = False

    def __bool__(self) -> bool:
        return not self.is_error


class RateLimiter:
    """Token bucket rate limiter (простой, thread-safe)."""

    def __init__(self, max_calls: int, per_seconds: float = 60.0):
        self.max_calls = max_calls
        self.per_seconds = per_seconds
        self._timestamps: List[float] = []
        self._lock = asyncio.Lock()

    async def acquire(self) -> None:
        """Блокирует допустимый вызов."""
        async with self._lock:
            now = time.monotonic()
            cutoff = now - self.per_seconds
            self._timestamps = [t for t in self._timestamps if t > cutoff]

            if len(self._timestamps) >= self.max_calls:
                wait_time = self._timestamps[0] - cutoff
                logger.debug(f"Rate limiter: waiting {wait_time:.2f}s")
                await asyncio.sleep(wait_time)

            self._timestamps.append(time.monotonic())


class GigaChatClient:
    """
    Typed client для GigaChat API (SDK 0.2.3+).

    GigaChat SDK 0.2.3 использует:
        async with g.achat as chat:
            response = chat.create(request)

    Usage:
        client = GigaChatClient()
        response = await client.chat_with_system("system", "user")
        print(response.content)
    """

    def __init__(
        self,
        model: Optional[str] = None,
        credentials: Optional[str] = None,
        max_rpm: int = 60,
        request_timeout: int = 30,
        max_retries: int = 3,
        retry_base_delay: float = 2.0,
        verify_ssl_certs: bool = True,
    ):
        self._model = model or "GPT-3.5-Chat"
        self._credentials = credentials
        self._max_rpm = max_rpm
        self._request_timeout = request_timeout
        self._max_retries = max_retries
        self._retry_base_delay = retry_base_delay
        self._verify_ssl = verify_ssl_certs

        self._gigachat: Optional[GigaChat] = None
        self._rate_limiter = RateLimiter(max_calls=max_rpm, per_seconds=60.0)
        self._total_calls: int = 0
        self._total_tokens: int = 0
        self._total_cost_rub: float = 0.0

    async def _ensure_gigachat(self) -> GigaChat:
        """Lazy-init GigaChat client с кэшированием."""
        if self._gigachat is not None:
            return self._gigachat

        logger.info(f"Initializing GigaChat client, model={self._model}")
        try:
            self._gigachat = GigaChat(
                credentials=self._credentials,
                verify_ssl_certs=self._verify_ssl,
                model=self._model,
                timeout=self._request_timeout,
            )
            logger.info("GigaChat client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize GigaChat: {e}")
            raise

        return self._gigachat

    def _classify_error(self, exc: Exception) -> ChatErrorType:
        """Классифицирует исключение GigaChat API."""
        error_str = str(exc).lower()
        if "429" in error_str or "rate" in error_str or "too many" in error_str:
            return ChatErrorType.RATE_LIMITED
        if "401" in error_str or "auth" in error_str or "credential" in error_str:
            return ChatErrorType.AUTH_ERROR
        if "400" in error_str or "model" in error_str or "param" in error_str:
            return ChatErrorType.MODEL_ERROR
        if any(code in error_str for code in ["502", "503", "504"]):
            return ChatErrorType.SERVER_ERROR
        if "timeout" in error_str:
            return ChatErrorType.TIMEOUT
        if any(t in error_str for t in ["network", "connection", "connect", "dns"]):
            return ChatErrorType.NETWORK_ERROR
        return ChatErrorType.UNKNOWN

    async def chat_with_system(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> ChatResponse:
        """
        Вызов GigaChat API через system + user messages.
        """
        import httpx

        last_exception: Optional[Exception] = None

        for attempt in range(self._max_retries + 1):
            try:
                # Rate limiting
                await self._rate_limiter.acquire()

                # Lazy init
                gigachat = await self._ensure_gigachat()

                # GigaChat SDK 0.2.3: direct call, no context manager
                response = await gigachat.achat.create({
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "model": self._model,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                })

                # Parse response
                content = ""
                usage = None

                if hasattr(response, "choices") and response.choices:
                    choice = response.choices[0]
                    if hasattr(choice, "message") and choice.message:
                        content = choice.message.content or ""
                    elif hasattr(choice, "text"):
                        content = choice.text or ""

                if hasattr(response, "usage"):
                    usage = TokenUsage(
                        prompt_tokens=getattr(response.usage, "prompt_tokens", 0),
                        completion_tokens=getattr(response.usage, "completion_tokens", 0),
                        total_tokens=getattr(response.usage, "total_tokens", 0),
                        model=self._model,
                    )
                    self._total_tokens += usage.total_tokens
                    self._total_cost_rub += usage.estimated_cost_rub

                self._total_calls += 1

                if content:
                    logger.debug(f"GigaChat call #{self._total_calls}: OK, tokens={usage.total_tokens if usage else 'N/A'}")
                    return ChatResponse(content=content, usage=usage)
                else:
                    logger.warning(f"GigaChat call #{self._total_calls}: empty content")
                    return ChatResponse(
                        content="",
                        is_error=True,
                        error_message="Empty response from GigaChat",
                    )

            except httpx.RemoteProtocolError as e:
                last_exception = e
                if attempt < self._max_retries:
                    delay = self._retry_base_delay * (2 ** attempt)
                    logger.warning(f"GigaChat retry #{attempt + 1}/{self._max_retries} after RemoteProtocolError in {delay:.1f}s: {e}")
                    await asyncio.sleep(delay)

            except httpx.TimeoutException as e:
                last_exception = e
                if attempt < self._max_retries:
                    delay = self._retry_base_delay * (2 ** attempt)
                    logger.warning(f"GigaChat retry #{attempt + 1}/{self._max_retries} after Timeout in {delay:.1f}s")
                    await asyncio.sleep(delay)

            except Exception as e:
                error_type = self._classify_error(e)
                logger.error(f"GigaChat call #{self._total_calls + 1} error: type={error_type.value}, msg={e}")
                if error_type == ChatErrorType.AUTH_ERROR:
                    return ChatResponse(
                        content="", is_error=True,
                        error_type=error_type,
                        error_message=f"Auth error: {e}",
                    )
                if attempt < self._max_retries:
                    delay = self._retry_base_delay * (2 ** attempt)
                    logger.warning(f"GigaChat retry #{attempt + 1}/{self._max_retries} after {error_type.value} in {delay:.1f}s: {e}")
                    await asyncio.sleep(delay)

        return ChatResponse(
            content="",
            is_error=True,
            error_type=ChatErrorType.UNKNOWN,
            error_message=f"GigaChat failed after {self._max_retries} retries: {last_exception}",
        )

    async def chat(
        self,
        messages: Sequence[ChatMessage],
        *,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        model: Optional[str] = None,
    ) -> ChatResponse:
        """
        Вызов с произвольным списком сообщений.
        """
        import httpx

        last_exception: Optional[Exception] = None

        for attempt in range(self._max_retries + 1):
            try:
                await self._rate_limiter.acquire()

                gigachat = await self._ensure_gigachat()

                # GigaChat SDK 0.2.3: direct call
                response = await gigachat.achat.create({
                    "messages": [
                        {"role": m.role, "content": m.content}
                        for m in messages
                    ],
                    "model": model or self._model,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                })

                content = ""
                usage = None

                if hasattr(response, "choices") and response.choices:
                    choice = response.choices[0]
                    if hasattr(choice, "message") and choice.message:
                        content = choice.message.content or ""

                if hasattr(response, "usage"):
                    usage = TokenUsage(
                        prompt_tokens=getattr(response.usage, "prompt_tokens", 0),
                        completion_tokens=getattr(response.usage, "completion_tokens", 0),
                        total_tokens=getattr(response.usage, "total_tokens", 0),
                        model=model or self._model,
                    )
                    self._total_tokens += usage.total_tokens
                    self._total_cost_rub += usage.estimated_cost_rub

                self._total_calls += 1

                return ChatResponse(
                    content=content, usage=usage,
                    is_error=not bool(content),
                    error_message="Empty response" if not content else None,
                )

            except Exception as e:
                last_exception = e
                error_type = self._classify_error(e)
                if error_type == ChatErrorType.AUTH_ERROR:
                    return ChatResponse(
                        content="", is_error=True,
                        error_type=error_type,
                        error_message=f"Auth error: {e}",
                    )
                if attempt < self._max_retries:
                    delay = self._retry_base_delay * (2 ** attempt)
                    await asyncio.sleep(delay)

        return ChatResponse(
            content="", is_error=True,
            error_type=ChatErrorType.UNKNOWN,
            error_message=f"GigaChat failed: {last_exception}",
        )

    @property
    def stats(self) -> dict:
        """Метрики использования клиента."""
        return {
            "total_calls": self._total_calls,
            "total_tokens": self._total_tokens,
            "estimated_cost_rub": round(self._total_cost_rub, 4),
            "model": self._model,
        }

    async def close(self) -> None:
        """Закрывает сессию GigaChat."""
        if self._gigachat is not None:
            try:
                self._gigachat.close()
            except Exception as e:
                logger.warning(f"Error closing GigaChat: {e}")
            self._gigachat = None

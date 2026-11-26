"""AI Client Factory Pattern

Switches between Mock AI (Sprint 2-3) and GigaChat Production (Sprint 4+)
based on environment or runtime configuration.

Environment variable:
  - AI_CLIENT_MODE: "mock" | "production" | "auto"
    - "mock": always use mock analysis (default for dev)
    - "production": always use GigaChat
    - "auto" (default): use mock if GigaChat credentials not configured,
      otherwise use production

Usage:
    from src.services.ai_client_factory import get_ai_client

    ai = get_ai_client()
    result = await ai.analyze(query, car_id)
    streaming = ai.stream(query, messages)
"""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from typing import Any, AsyncIterator, Optional

from src.routers.diagnosis_models import DiagnosisCause

# ─── Token Logger Middleware ──────────────────────────────────────────────────
from src.services import token_logger as _tl

logger = logging.getLogger(__name__)


# ─── AI Client ABC ────────────────────────────────────────────────

class AIClient(ABC):
    """Abstract base class for AI clients."""

    @abstractmethod
    async def analyze(
        self,
        query: str,
        car_id: Optional[str] = None,
    ) -> tuple[list[DiagnosisCause], float, bool]:
        """
        Analyze symptoms and return diagnosis.

        Returns: (causes, confidence, needs_stc)
        """

    @abstractmethod
    async def stream(
        self,
        query: str,
        messages: list[dict[str, str]],
    ) -> AsyncIterator[str]:
        """SSE streaming of AI response."""


# ─── Mock AI Client ───────────────────────────────────────────────

class MockAIClient(AIClient):
    """
    Mock AI client for development and testing.

    Uses keyword-based symptom matching (same logic as Sprint 2).
    Replaces real GigaChat until production validation.
    """

    _SYMPTOM_KEYWORDS = {
        "стук": {"prob": 0.75, "action": "Проверить амортизаторы и опорные подшипники", "parts": 2},
        "свист": {"prob": 0.65, "action": "Проверить ремень генератора и натяжитель", "parts": 1},
        "вибрация": {"prob": 0.70, "action": "Проверить балансировку колёс и состояние ШРУС", "parts": 2},
        "перегрев": {"prob": 0.80, "action": "Проверить систему охлаждения: термостат, помпа, радиатор", "parts": 3},
        "течь": {"prob": 0.72, "action": "Провести визуальный осмотр: сальники, прокладки, патрубки", "parts": 2},
        "троит": {"prob": 0.78, "action": "Проверить свечи зажигания, катушки, форсунки", "parts": 3},
        "масло": {"prob": 0.68, "action": "Проверить уровень и состояние масла, фильтра", "parts": 2},
        "торм": {"prob": 0.82, "action": "Проверить тормозные колодки, диски, суппорты", "parts": 4},
        "руль": {"prob": 0.60, "action": "Проверить сход-развал, рулевые наконечники, рейку", "parts": 3},
        "акб": {"prob": 0.65, "action": "Проверить генератор и аккумулятор", "parts": 2},
    }

    async def analyze(
        self,
        query: str,
        car_id: Optional[str] = None,
    ) -> tuple[list[DiagnosisCause], float, bool]:
        """Mock analysis — keyword matching."""
        from src.routers.diagnosis import _SYMPTOM_KEYWORDS
        from src.routers.diagnosis_models import DiagnosisCause

        query_lower = query.lower()
        causes: list[DiagnosisCause] = []

        for keyword, info in _SYMPTOM_KEYWORDS.items():
            if keyword in query_lower:
                prob = info["prob"] * 0.9  # mock factor
                causes.append(DiagnosisCause(
                    description=f"Вероятная причина: {info['action']}",
                    probability=round(prob, 2),
                    recommended_action=info["action"],
                    parts_count=info["parts"],
                ))

        if not causes:
            causes = [DiagnosisCause(
                description="Необходима дополнительная диагностика для точного определения причины",
                probability=0.40,
                recommended_action="Записаться на бесплатную диагностику в сервисе",
                parts_count=0,
            )]

        causes.sort(key=lambda c: c.probability, reverse=True)
        confidence = max(c.probability for c in causes)
        needs_stc = confidence < 0.7

        logger.info("MockAI analyzed query: %d causes, confidence=%.2f, needs_stc=%s",
                     len(causes), confidence, needs_stc)
        return causes, confidence, needs_stc

    async def stream(
        self,
        query: str,
        messages: list[dict[str, str]],
    ) -> AsyncIterator[str]:
        """Mock streaming — yields text chunks."""
        import asyncio
        response = await self.analyze(query)
        full_text = "На основе симптомов: " + ", ".join(c.description for c in response[0])
        for chunk in full_text.split():
            yield chunk + " "
            await asyncio.sleep(0.05)


# ─── Production AI Client (GigaChat) ──────────────────────────────

class ProductionAIClient(AIClient):
    """
    Production GigaChat AI client.

    Wraps GigaChatClient with diagnosis-specific prompt templates.
    Token Logger Middleware: tags all calls with context (task, SP, role, agent).
    """

    SYSTEM_PROMPT = """\
Ты — AI-консультант по автомобильной диагностике «АвтоКулибин».
Твоя задача:
1. Проанализировать симптомы от владельца автомобиля
2. Предположить вероятные неисправности
3. Указать примерный диапазон вероятности (0-1)
4. Рекомендовать действия и необходимые запчасти

Отвечай на русском языке. Структурируй ответ:
- Список причин с вероятностью
- Рекомендуемые действия
- Необходимые запчасти (если применимо)

ВАЖНО: Всегда добавляй предупреждение, что это рекомендация,
а не замена диагностики у специалиста при уверенности < 0.7.
"""

    def __init__(self):
        from src.services.gigachat_client import get_gigachat_client
        self._client = get_gigachat_client()

    async def analyze(
        self,
        query: str,
        car_id: Optional[str] = None,
    ) -> tuple[list[DiagnosisCause], float, bool]:
        """Analyze via GigaChat and parse response.

        Token Logger: tags call with context vars before API call.
        """
        # Set token logger tags for this call
        if _tl.is_enabled():
            _tl.set_tags(context="diagnosis", source="Backend")

        messages = [
            {"role": "system", "content": self.SYSTEM_PROMPT},
            {"role": "user", "content": query},
        ]

        try:
            response = await self._client.chat(
                messages=messages,
                temperature=0.3,
                max_tokens=1500,
            )

            # Parse GigaChat response to extract causes
            # For MVP: use mock parsing, production will have structured JSON mode
            from src.routers.diagnosis import _SYMPTOM_KEYWORDS
            from src.routers.diagnosis_models import DiagnosisCause

            causes: list[DiagnosisCause] = [
                DiagnosisCause(
                    description=response[:200],  # truncated for MVP
                    probability=0.75,
                    recommended_action="Следовать рекомендациям AI-консультанта",
                    parts_count=2,
                )
            ]

            confidence = 0.75
            needs_stc = confidence < 0.7

            logger.info("GigaChat analyzed query: %d causes, confidence=%.2f", len(causes), confidence)
            return causes, confidence, needs_stc

        except Exception as e:
            logger.error("GigaChat analyze failed, falling back to mock: %s", e)
            # Clear tags before fallback
            if _tl.is_enabled():
                _tl.clear_tags()
            # Fallback to mock analysis
            from src.routers.diagnosis import _mock_ai_analysis
            return _mock_ai_analysis(query, car_id)
        finally:
            # Always clear tags after call
            if _tl.is_enabled():
                _tl.clear_tags()

    async def stream(
        self,
        query: str,
        messages: list[dict[str, str]],
    ) -> AsyncIterator[str]:
        """Stream via GigaChat SSE."""
        if _tl.is_enabled():
            _tl.set_tags(context="diagnosis_streaming", source="Backend")

        full_messages = [
            {"role": "system", "content": self.SYSTEM_PROMPT},
        ] + messages

        try:
            async for chunk in self._client.stream(full_messages):
                yield chunk
        finally:
            if _tl.is_enabled():
                _tl.clear_tags()


# ─── Factory ──────────────────────────────────────────────────────

class AIClientFactory:
    """
    Factory that returns the appropriate AI client based on configuration.
    """

    _instance: Optional[AIClient] = None

    @classmethod
    def get_client(cls) -> AIClient:
        """Get the configured AI client."""
        if cls._instance is not None:
            return cls._instance

        mode = cls._detect_mode()
        logger.info("AI client mode: %s", mode)

        if mode == "production":
            cls._instance = ProductionAIClient()
        else:
            cls._instance = MockAIClient()

        return cls._instance

    @classmethod
    def _detect_mode(cls) -> str:
        """Detect which mode to use."""
        import os
        mode = os.getenv("AI_CLIENT_MODE", "auto").lower()

        if mode in ("mock",):
            return "mock"
        if mode in ("production", "prod"):
            return "production"

        # auto: check if GigaChat credentials are configured
        from src.core.config import settings
        has_credentials = bool(
            settings.GIGACHAT_CLIENT_ID and settings.GIGACHAT_CLIENT_SECRET
        )
        if has_credentials:
            logger.info("Auto mode: GigaChat credentials found → production")
            return "production"
        else:
            logger.info("Auto mode: no GigaChat credentials → mock")
            return "mock"

    @classmethod
    def reset(cls):
        """Reset for testing."""
        cls._instance = None


# ─── Convenience function ─────────────────────────────────────────

def get_ai_client() -> AIClient:
    """Get the AI client (singleton, configured via factory)."""
    return AIClientFactory.get_client()

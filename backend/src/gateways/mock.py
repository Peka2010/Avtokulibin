"""
Mock Gateway Implementations
Mock implementations of AIModel, SMSGateway, and PaymentGateway.

Used during development and testing. All mock implementations
return synthetic responses without making real API calls.

Token Logger Middleware: logs mock token counts (for testing metrics pipeline).
"""

from __future__ import annotations

import asyncio
import secrets
from typing import AsyncIterator, List, Optional

from src.gateways.base import (
    AIModel,
    ChatChunk,
    ChatResponse,
    EmbeddingResponse,
    PaymentGateway,
    PaymentIntent,
    PaymentWebhook,
    SMSGateway,
    SMSResponse,
    TokenUsage,
    VerifyResponse,
)

# ─── Token Logger Middleware ──────────────────────────────────────────────────
from src.services import token_logger as _tl


# ═══════════════════════════════════════════════════════════
# MOCK AI MODEL
# ═══════════════════════════════════════════════════════════


class MockAIModel(AIModel):
    """Mock AI model for development/testing.

    Returns deterministic responses based on query keywords.
    Simulates network latency with asyncio.sleep.
    """

    MOCK_MODEL_NAME = "mock-gigachat:latest"
    MOCK_LATENCY_MS = 50  # Simulate 50ms network latency

    _DIAGNOSIS_RESPONSES = {
        "stuki": [
            {
                "description": "Неисправность ступицы переднего колеса",
                "probability": 0.65,
                "recommended_action": "Диагностика ступичного подшипника в СТО",
            },
            {
                "description": "Износ тормозных колодок",
                "probability": 0.25,
                "recommended_action": "Замена тормозных колодок",
            },
        ],
        "масло": [
            {
                "description": "Утечка масла из двигателя",
                "probability": 0.7,
                "recommended_action": "Проверка прокладок и сальников",
            },
            {
                "description": "Излишний расход масла (масложор)",
                "probability": 0.2,
                "recommended_action": "Диагностика поршневой группы",
            },
        ],
    }

    async def chat(self, system_prompt: str, user_query: str, **kwargs) -> ChatResponse:
        """Return a mock diagnosis response based on query content.

        Token Logger Middleware: logs mock token counts for metrics pipeline testing.
        """
        await asyncio.sleep(self.MOCK_LATENCY_MS / 1000)

        # Find matching diagnosis
        response_text = "Модель не определила конкретную причину. Рекомендуется обращение в СТО."
        causes = []
        confidence = 0.0

        for keyword, matches in self._DIAGNOSIS_RESPONSES.items():
            if keyword in user_query.lower():
                causes = matches
                confidence = max(c["probability"] for c in causes)
                response_text = causes[0]["description"]
                break

        mock_usage = TokenUsage(
            prompt_tokens=len(system_prompt.split()) if system_prompt else 100,
            completion_tokens=len(response_text.split()) if response_text else 10,
            total_tokens=150,
        )

        # Token Logger: log mock usage (counters only)
        if _tl.is_enabled():
            _tl.log_token_usage(
                prompt_tokens=mock_usage.prompt_tokens,
                completion_tokens=mock_usage.completion_tokens,
                total_tokens=mock_usage.total_tokens,
            )

        return ChatResponse(
            content=response_text,
            usage=mock_usage,
            model=self.MOCK_MODEL_NAME,
            finish_reason="stop",
        )

    async def embed(self, text: str) -> EmbeddingResponse:
        """Return a mock 1536-dimensional embedding vector.

        Token Logger Middleware: logs mock token counts for metrics pipeline testing.
        """
        # Generate deterministic but fake embedding (seeded by text hash)
        seed = int(secrets.token_hex(8), 16) % (2**32)
        import random
        rng = random.Random(seed)
        embedding = [rng.gauss(0, 1) for _ in range(1536)]
        # Normalize
        norm = (sum(x**2 for x in embedding)) ** 0.5
        embedding = [x / norm for x in embedding]

        mock_usage = TokenUsage(prompt_tokens=len(text.split()), completion_tokens=0, total_tokens=50)

        # Token Logger: log mock usage (counters only)
        if _tl.is_enabled():
            _tl.log_token_usage(
                prompt_tokens=mock_usage.prompt_tokens,
                completion_tokens=mock_usage.completion_tokens,
                total_tokens=mock_usage.total_tokens,
            )

        return EmbeddingResponse(
            embedding=embedding,
            usage=mock_usage,
            model=self.MOCK_MODEL_NAME,
        )

    async def chat_streaming(self, system_prompt: str, user_query: str, **kwargs) -> AsyncIterator[ChatChunk]:
        """Stream mock diagnosis response."""
        # First chunk: analyzing
        yield ChatChunk(delta="[analyzing...]", finish=False)
        await asyncio.sleep(0.1)

        # Second chunk: partial content
        response = await self.chat(system_prompt, user_query)
        chunks = [response.content[i:i + 20] for i in range(0, len(response.content), 20)]

        for chunk in chunks[:-1]:
            yield ChatChunk(delta=chunk, finish=False)
            await asyncio.sleep(0.05)

        # Last chunk
        yield ChatChunk(delta=chunks[-1], finish=True, usage=response.usage)


# ═══════════════════════════════════════════════════════════
# MOCK SMS GATEWAY
# ═══════════════════════════════════════════════════════════


class MockSMSGateway(SMSGateway):
    """Mock SMS gateway for development/testing.

    Always returns success without sending real SMS.
    Logs the phone and code to stdout for debugging.
    """

    async def send_code(self, phone: str, code: str) -> SMSResponse:
        """Simulate sending SMS code."""
        await asyncio.sleep(0.01)
        print(f"[Mock SMS] Code {code} → {phone}")
        return SMSResponse(
            success=True,
            message_id=f"mock-{secrets.token_hex(4)}",
        )

    async def verify_code(self, phone: str, code: str) -> VerifyResponse:
        """Simulate code verification."""
        await asyncio.sleep(0.01)
        return VerifyResponse(verified=True)


# ═══════════════════════════════════════════════════════════
# MOCK PAYMENT GATEWAY
# ═══════════════════════════════════════════════════════════


class MockPaymentGateway(PaymentGateway):
    """Mock payment gateway for development/testing.

    Returns synthetic payment intents without contacting real
    payment providers. Simulates payment flow:
    pending → paid (after webhook simulation).
    """

    _PAYMENT_STATES = ("pending", "processing", "paid", "failed", "refunded")

    async def create_payment(
        self,
        amount: float,
        method: str,
        customer_id: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> PaymentIntent:
        """Create a mock payment intent."""
        intent_id = f"mock-intent-{secrets.token_hex(8)}"
        return PaymentIntent(
            intent_id=intent_id,
            checkout_url=f"https://mock-pay.autokulibin.internal/checkout/{intent_id}",
            amount=amount,
            currency="RUB",
            status="pending",
            expires_at="2026-10-29T00:00:00Z",
        )

    async def verify_webhook(self, webhook: PaymentWebhook) -> bool:
        """Always returns True for mock webhooks."""
        return True

    async def get_payment_status(self, intent_id: str) -> PaymentIntent:
        """Return mock payment status."""
        return PaymentIntent(
            intent_id=intent_id,
            checkout_url="",
            amount=1000.0,
            status="paid",
        )

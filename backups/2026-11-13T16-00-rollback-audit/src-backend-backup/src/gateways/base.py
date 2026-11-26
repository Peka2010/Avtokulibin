"""
Gateway Factory Pattern — Abstract Base Classes
ARCH-INFRA-002 fix: Provides ABCs for all external gateway services.

This module defines the abstract interfaces (ABCs) that all gateway
implementations must conform to. The GatewayFactory returns the
appropriate concrete implementation based on settings (mock vs production).

Gateway types:
- AIModel: AI chat/embedding/streaming (GigaChat or any LLM provider)
- SMSGateway: SMS code delivery (SberSMS, Twilio, SMS.ru, etc.)
- PaymentGateway: Payment creation/intent (SBP, YooMoney, etc.)

Architecture:
  GatewayFactory.get_ai()    → MockAIModel / GigaChatModel
  GatewayFactory.get_sms()   → MockSMSGateway / SmssGateway / TwilioGateway
  GatewayFactory.get_payment() → MockPaymentGateway / SBPGateway / YooMoneyGateway

The mock implementations allow full integration testing without real API calls.
Switching to production is done via settings.GATEWAY_MODE or MOCK_* flags.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import AsyncIterator, List, Optional

from dataclasses import dataclass


# ═══════════════════════════════════════════════════════════
# AI MODEL
# ═══════════════════════════════════════════════════════════


@dataclass
class TokenUsage:
    """Token usage report for cost tracking."""
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


@dataclass
class ChatResponse:
    """Standard chat response from AI model."""
    content: str
    usage: TokenUsage
    model: str
    finish_reason: str  # 'stop' | 'length' | 'error'


@dataclass
class EmbeddingResponse:
    """Embedding vector response."""
    embedding: List[float]  # 1536 dims for GigaChat
    usage: TokenUsage
    model: str


@dataclass
class ChatChunk:
    """Streaming chunk for SSE responses."""
    delta: str
    finish: bool = False
    usage: Optional[TokenUsage] = None


class AIModel(ABC):
    """Abstract interface for AI/LLM models.

    All AI providers (GigaChat, OpenAI, etc.) must implement this interface.
    This enables seamless switching between providers without changing
    application code.
    """

    @abstractmethod
    async def chat(self, system_prompt: str, user_query: str, **kwargs) -> ChatResponse:
        """Non-streaming chat completion.

        Args:
            system_prompt: System message for the AI
            user_query: User's question/diagnosis request
            **kwargs: Additional parameters (model, temperature, etc.)
        """
        ...

    @abstractmethod
    async def embed(self, text: str) -> EmbeddingResponse:
        """Generate embedding vector for text.

        Args:
            text: Text to embed
        """
        ...

    @abstractmethod
    async def chat_streaming(
        self,
        system_prompt: str,
        user_query: str,
        **kwargs,
    ) -> AsyncIterator[ChatChunk]:
        """Streaming chat for SSE delivery to mobile clients.

        Yields chunks as they arrive. The last chunk has finish=True.

        FIX (CF-06, v14): Used for diagnosis SSE protocol.
        Clients map chunk types to loading states (analyzing → clarifying → complete).
        """
        ...


# ═══════════════════════════════════════════════════════════
# SMS GATEWAY
# ═══════════════════════════════════════════════════════════


@dataclass
class SMSResponse:
    """Response from SMS gateway send operation."""
    success: bool
    message_id: str
    error: Optional[str] = None


@dataclass
class VerifyResponse:
    """Response from SMS code verification."""
    verified: bool
    error: Optional[str] = None


class SMSGateway(ABC):
    """Abstract interface for SMS delivery services.

    All SMS providers (SberSMS, Twilio, SMS.ru) must implement this.
    MockSMSGateway returns success without sending real SMS.
    """

    @abstractmethod
    async def send_code(self, phone: str, code: str) -> SMSResponse:
        """Send a 6-digit verification code via SMS.

        Args:
            phone: E.164 formatted phone number
            code: 6-digit numeric code
        """
        ...

    @abstractmethod
    async def verify_code(self, phone: str, code: str) -> VerifyResponse:
        """Verify a submitted code (if gateway supports verification).

        Some gateways (like Twilio) support server-side verification.
        Others rely on application-level hash comparison (see auth_service.py).
        """
        ...


# ═══════════════════════════════════════════════════════════
# PAYMENT GATEWAY
# ═══════════════════════════════════════════════════════════


@dataclass
class PaymentIntent:
    """Payment intent returned by payment gateway."""
    intent_id: str  # VARCHAR for SBP (non-UUID provider IDs)
    checkout_url: str  # Payment page URL
    amount: float
    currency: str = "RUB"
    status: str = "pending"  # pending | processing | paid | failed | refunded
    expires_at: Optional[str] = None  # ISO datetime


@dataclass
class PaymentWebhook:
    """Raw webhook data from payment gateway."""
    event: str  # paid | failed | refunded
    intent_id: str
    amount: float
    signature: str  # HMAC-SHA256 signature for verification


class PaymentGateway(ABC):
    """Abstract interface for payment services.

    All payment providers (SBP, YooMoney, etc.) must implement this.
    MockPaymentGateway returns synthetic payment intents for testing.

    Security:
    - Never store card data (use gateway tokens)
    - Verify webhook HMAC signatures
    - amount is validated server-side against service_prices catalog
    """

    @abstractmethod
    async def create_payment(
        self,
        amount: float,
        method: str,
        customer_id: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> PaymentIntent:
        """Create a new payment intent.

        Args:
            amount: Amount in RUB (validated server-side)
            method: Payment method (SBP | card | wallet)
            customer_id: Customer identifier (optional for anonymous)
            idempotency_key: Key for idempotent payment creation
        """
        ...

    @abstractmethod
    async def verify_webhook(self, webhook: PaymentWebhook) -> bool:
        """Verify HMAC-SHA256 signature from payment gateway.

        Returns True if signature is valid.

        Security: MUST verify before processing any webhook events.
        """
        ...

    @abstractmethod
    async def get_payment_status(self, intent_id: str) -> PaymentIntent:
        """Get current status of a payment intent."""
        ...


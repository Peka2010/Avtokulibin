"""
Gateways package — Abstract interfaces and implementations for external services.

Modules:
- base: Abstract base classes (AIModel, SMSGateway, PaymentGateway)
- mock: Mock implementations for development/testing
- factory: GatewayFactory for creating gateway instances

Usage:
    from src.gateways.factory import GatewayFactory
    from src.core.config import settings

    ai = GatewayFactory.get_ai(settings)
    sms = GatewayFactory.get_sms(settings)
    payment = GatewayFactory.get_payment(settings)
"""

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
from src.gateways.factory import GatewayFactory
from src.gateways.mock import (
    MockAIModel,
    MockPaymentGateway,
    MockSMSGateway,
)

__all__ = [
    # Base classes
    "AIModel",
    "ChatChunk",
    "ChatResponse",
    "EmbeddingResponse",
    "SMSGateway",
    "SMSResponse",
    "VerifyResponse",
    "PaymentGateway",
    "PaymentIntent",
    "PaymentWebhook",
    "TokenUsage",
    # Factory
    "GatewayFactory",
    # Mocks
    "MockAIModel",
    "MockSMSGateway",
    "MockPaymentGateway",
]

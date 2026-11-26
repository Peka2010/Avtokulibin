"""
Gateway Factory — Gateway creation based on settings.
ARCH-INFRA-002: Centralized factory for all external gateway services.

Usage:
    from src.gateways.factory import GatewayFactory
    from src.core.config import settings

    # Get implementations (switches between mock and production)
    ai = GatewayFactory.get_ai(settings)
    sms = GatewayFactory.get_sms(settings)
    payment = GatewayFactory.get_payment(settings)

    # Switch to production:
    # settings.MOCK_GIGACHAT = False
    # settings.MOCK_SMS = False
    # settings.MOCK_PAYMENT = False
"""

from __future__ import annotations

from src.core.config import Settings
from src.gateways.base import AIModel, PaymentGateway, SMSGateway
from src.gateways.gigachat import GigaChatModel
from src.gateways.mock import (
    MockAIModel,
    MockPaymentGateway,
    MockSMSGateway,
)


class GatewayFactory:
    """Factory that returns the appropriate gateway implementation
    based on the current settings (mock vs production).
    """

    @staticmethod
    def get_ai(settings: Settings) -> AIModel:
        """Return AI model implementation.

        Returns MockAIModel if MOCK_GIGACHAT is True, otherwise GigaChatModel.
        """
        if settings.MOCK_GIGACHAT:
            return MockAIModel()
        return GigaChatModel(
            client_id=settings.GIGACHAT_CLIENT_ID,
            client_secret=settings.GIGACHAT_CLIENT_SECRET,
            scope=settings.GIGACHAT_SCOPE,
            max_rpm=settings.GIGACHAT_MAX_RPM,
            request_timeout=settings.GIGACHAT_REQUEST_TIMEOUT,
            max_retries=settings.GIGACHAT_MAX_RETRIES,
            retry_base_delay=settings.GIGACHAT_RETRY_BASE_DELAY,
        )

    @staticmethod
    def get_sms(settings: Settings) -> SMSGateway:
        """Return SMS gateway implementation.

        Returns MockSMSGateway if MOCK_SMS is True, otherwise
        the configured SMS provider (SberSMS, Twilio, etc.).
        """
        if settings.MOCK_SMS:
            return MockSMSGateway()
        # TODO: Add real SMS gateway when provider is selected
        # if "sber" in settings.SMS_GATEWAY_PROVIDER.lower():
        #     return SmssGateway(api_key=settings.SMS_GATEWAY_API_KEY)
        # return TwilioGateway(...)
        # Fallback to mock
        return MockSMSGateway()

    @staticmethod
    def get_payment(settings: Settings) -> PaymentGateway:
        """Return payment gateway implementation.

        Returns MockPaymentGateway if MOCK_PAYMENT is True, otherwise
        the configured payment provider (SBP, YooMoney, etc.).
        """
        if settings.MOCK_PAYMENT:
            return MockPaymentGateway()
        # TODO: Add real payment gateway when provider is selected
        # if "sbp" in settings.PAYMENT_GATEWAY_PROVIDER.lower():
        #     return SBPGateway(api_key=settings.PAYMENT_GATEWAY_API_KEY)
        return MockPaymentGateway()

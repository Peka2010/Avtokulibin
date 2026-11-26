"""Gateway Modules — Comprehensive tests.

Covers:
- src/gateways/base.py — dataclasses
- src/gateways/mock.py — MockAIModel, MockSMSGateway, MockPaymentGateway
- src/gateways/factory.py — GatewayFactory dispatch logic
- src/gateways/gigachat.py — GigaChatModel unit tests (no network)
"""

import pytest
from unittest.mock import AsyncMock, MagicMock

from src.gateways.base import (
    TokenUsage,
    ChatResponse,
    ChatChunk,
    EmbeddingResponse,
    SMSResponse,
    VerifyResponse,
    PaymentIntent,
    PaymentWebhook,
)
from src.gateways.mock import (
    MockAIModel,
    MockSMSGateway,
    MockPaymentGateway,
)
from src.gateways.gigachat import GigaChatModel
from src.gateways.factory import GatewayFactory


# ═══════════════════════════════════════════════════════════
# BASE — Dataclasses
# ═══════════════════════════════════════════════════════════


class TestTokenUsage:
    """Test TokenUsage dataclass."""

    def test_full_values(self):
        usage = TokenUsage(prompt_tokens=100, completion_tokens=50, total_tokens=150)
        assert usage.prompt_tokens == 100
        assert usage.completion_tokens == 50
        assert usage.total_tokens == 150


class TestChatResponse:
    """Test ChatResponse dataclass."""

    def test_full_values(self):
        usage = TokenUsage(prompt_tokens=100, completion_tokens=50, total_tokens=150)
        resp = ChatResponse(
            content="Hello world",
            usage=usage,
            model="mock-gigachat:latest",
            finish_reason="stop",
        )
        assert resp.content == "Hello world"
        assert resp.usage.prompt_tokens == 100
        assert resp.model == "mock-gigachat:latest"
        assert resp.finish_reason == "stop"


class TestChatChunk:
    """Test ChatChunk dataclass."""

    def test_default_finish_and_usage(self):
        chunk = ChatChunk(delta="test")
        assert chunk.delta == "test"
        assert chunk.finish is False
        assert chunk.usage is None


class TestEmbeddingResponse:
    """Test EmbeddingResponse dataclass."""

    def test_with_embedding(self):
        usage = TokenUsage(prompt_tokens=10, completion_tokens=0, total_tokens=50)
        resp = EmbeddingResponse(
            embedding=[0.1, 0.2, 0.3],
            usage=usage,
            model="mock-embed:v1",
        )
        assert len(resp.embedding) == 3
        assert resp.model == "mock-embed:v1"


class TestSMSResponse:
    """Test SMSResponse dataclass."""

    def test_success(self):
        resp = SMSResponse(success=True, message_id="msg-001")
        assert resp.success is True
        assert resp.message_id == "msg-001"
        assert resp.error is None

    def test_failure(self):
        resp = SMSResponse(success=False, message_id="msg-fail", error="Service unavailable")
        assert resp.success is False
        assert resp.error == "Service unavailable"


class TestVerifyResponse:
    """Test VerifyResponse dataclass."""

    def test_verified(self):
        resp = VerifyResponse(verified=True)
        assert resp.verified is True
        assert resp.error is None

    def test_not_verified(self):
        resp = VerifyResponse(verified=False, error="Invalid code")
        assert resp.verified is False
        assert resp.error == "Invalid code"


class TestPaymentIntent:
    """Test PaymentIntent dataclass."""

    def test_with_defaults(self):
        intent = PaymentIntent(intent_id="pay-001", checkout_url="https://pay.example.com/p", amount=1500.0)
        assert intent.intent_id == "pay-001"
        assert intent.currency == "RUB"
        assert intent.status == "pending"

    def test_full_values(self):
        intent = PaymentIntent(
            intent_id="pay-001",
            checkout_url="https://pay.example.com/checkout/pay-001",
            amount=1500.0,
            currency="RUB",
            status="pending",
            expires_at="2026-12-31T23:59:59Z",
        )
        assert intent.intent_id == "pay-001"
        assert intent.amount == 1500.0
        assert intent.status == "pending"


class TestPaymentWebhook:
    """Test PaymentWebhook dataclass."""

    def test_full_values(self):
        wh = PaymentWebhook(
            event="payment.completed",
            intent_id="pay-001",
            amount=1500.0,
            signature="abc123hmac",
        )
        assert wh.event == "payment.completed"
        assert wh.amount == 1500.0


# ═══════════════════════════════════════════════════════════
# MOCK AI MODEL
# ═══════════════════════════════════════════════════════════


class TestMockAIModel:
    """Test MockAIModel behavior."""

    @pytest.mark.asyncio
    async def test_chat_keyword_match_stuki(self):
        mock = MockAIModel()
        response = await mock.chat("You are a mechanic.", "Стучит подвеска на кочках")
        assert response.content == "Неисправность ступицы переднего колеса"
        assert response.model == MockAIModel.MOCK_MODEL_NAME
        assert response.finish_reason == "stop"
        assert response.usage.prompt_tokens > 0

    @pytest.mark.asyncio
    async def test_chat_keyword_match_maslo(self):
        mock = MockAIModel()
        response = await mock.chat("You are a mechanic.", "Масло течет из двигателя")
        assert response.content == "Утечка масла из двигателя"

    @pytest.mark.asyncio
    async def test_chat_no_keyword_match(self):
        mock = MockAIModel()
        response = await mock.chat("You are a mechanic.", "Как дела сегодня")
        assert response.content == "Модель не определила конкретную причину. Рекомендуется обращение в СТО."

    @pytest.mark.asyncio
    async def test_chat_case_insensitive(self):
        mock = MockAIModel()
        response = await mock.chat("You are a mechanic.", "СТУКИ в подвеске")
        assert response.content == "Неисправность ступицы переднего колеса"

    @pytest.mark.asyncio
    async def test_embed_returns_1536_dims(self):
        mock = MockAIModel()
        response = await mock.embed("Тестовый текст для эмбеддинга")
        assert len(response.embedding) == 1536

    @pytest.mark.asyncio
    async def test_embed_deterministic(self):
        mock = MockAIModel()
        resp1 = await mock.embed("одинаковый текст")
        resp2 = await mock.embed("одинаковый текст")
        assert resp1.embedding == resp2.embedding


# ═══════════════════════════════════════════════════════════
# MOCK SMS GATEWAY
# ═══════════════════════════════════════════════════════════


class TestMockSMSGateway:
    """Test MockSMSGateway behavior."""

    @pytest.mark.asyncio
    async def test_send_code_success(self):
        gateway = MockSMSGateway()
        response = await gateway.send_code("+79991234567", "123456")
        assert response.success is True
        assert response.message_id.startswith("mock-")

    @pytest.mark.asyncio
    async def test_verify_code_always_verified(self):
        gateway = MockSMSGateway()
        response = await gateway.verify_code("+79991234567", "123456")
        assert response.verified is True


# ═══════════════════════════════════════════════════════════
# MOCK PAYMENT GATEWAY
# ═══════════════════════════════════════════════════════════


class TestMockPaymentGateway:
    """Test MockPaymentGateway behavior."""

    @pytest.mark.asyncio
    async def test_create_payment_pending(self):
        gateway = MockPaymentGateway()
        intent = await gateway.create_payment(amount=1500.0, method="SBP", customer_id="user-001", idempotency_key="idem-001")
        assert intent.intent_id.startswith("mock-intent-")
        assert intent.checkout_url.startswith("https://mock-pay.")
        assert intent.amount == 1500.0
        assert intent.currency == "RUB"
        assert intent.status == "pending"

    @pytest.mark.asyncio
    async def test_verify_webhook_always_true(self):
        gateway = MockPaymentGateway()
        result = await gateway.verify_webhook(
            PaymentWebhook(event="payment.completed", intent_id="pay-001", amount=1500.0, signature="sig")
        )
        assert result is True

    @pytest.mark.asyncio
    async def test_get_payment_status_paid(self):
        gateway = MockPaymentGateway()
        intent = await gateway.get_payment_status("mock-intent-abc123")
        assert intent.intent_id == "mock-intent-abc123"
        assert intent.status == "paid"


# ═══════════════════════════════════════════════════════════
# GATEWAY FACTORY
# ═══════════════════════════════════════════════════════════


class TestGatewayFactory:
    """Test GatewayFactory dispatch logic."""

    def test_get_ai_mock_enabled(self):
        mock_settings = MagicMock()
        mock_settings.MOCK_GIGACHAT = True
        ai = GatewayFactory.get_ai(mock_settings)
        assert isinstance(ai, MockAIModel)

    def test_get_ai_production(self):
        mock_settings = MagicMock()
        mock_settings.MOCK_GIGACHAT = False
        mock_settings.GIGACHAT_CLIENT_ID = "test-client-id"
        mock_settings.GIGACHAT_CLIENT_SECRET = "test-secret"
        mock_settings.GIGACHAT_SCOPE = "GIGACHAT_API_PERS"
        mock_settings.GIGACHAT_MAX_RPM = 60
        mock_settings.GIGACHAT_REQUEST_TIMEOUT = 30
        mock_settings.GIGACHAT_MAX_RETRIES = 3
        mock_settings.GIGACHAT_RETRY_BASE_DELAY = 2.0

        ai = GatewayFactory.get_ai(mock_settings)
        from src.gateways.gigachat import GigaChatModel
        assert isinstance(ai, GigaChatModel)
        assert ai._max_retries == 3
        assert ai._max_rpm == 60

    def test_get_sms_mock_enabled(self):
        mock_settings = MagicMock()
        mock_settings.MOCK_SMS = True
        sms = GatewayFactory.get_sms(mock_settings)
        assert isinstance(sms, MockSMSGateway)

    def test_get_sms_mock_fallback(self):
        mock_settings = MagicMock()
        mock_settings.MOCK_SMS = False
        sms = GatewayFactory.get_sms(mock_settings)
        assert isinstance(sms, MockSMSGateway)

    def test_get_payment_mock_enabled(self):
        mock_settings = MagicMock()
        mock_settings.MOCK_PAYMENT = True
        payment = GatewayFactory.get_payment(mock_settings)
        assert isinstance(payment, MockPaymentGateway)

    def test_get_payment_mock_fallback(self):
        mock_settings = MagicMock()
        mock_settings.MOCK_PAYMENT = False
        payment = GatewayFactory.get_payment(mock_settings)
        assert isinstance(payment, MockPaymentGateway)

    def test_get_ai_production_custom_params(self):
        mock_settings = MagicMock()
        mock_settings.MOCK_GIGACHAT = False
        mock_settings.GIGACHAT_CLIENT_ID = "my-client-id"
        mock_settings.GIGACHAT_CLIENT_SECRET = "my-secret"
        mock_settings.GIGACHAT_SCOPE = "CUSTOM_SCOPE"
        mock_settings.GIGACHAT_MAX_RPM = 120
        mock_settings.GIGACHAT_REQUEST_TIMEOUT = 60
        mock_settings.GIGACHAT_MAX_RETRIES = 5
        mock_settings.GIGACHAT_RETRY_BASE_DELAY = 5.0

        ai = GatewayFactory.get_ai(mock_settings)
        from src.gateways.gigachat import GigaChatModel
        assert isinstance(ai, GigaChatModel)
        assert ai._max_retries == 5
        assert ai._max_rpm == 120
        assert ai._request_timeout == 60
        assert ai._retry_base_delay == 5.0

    def test_factory_all_three_gateways(self):
        mock_settings = MagicMock()
        mock_settings.MOCK_GIGACHAT = True
        mock_settings.MOCK_SMS = True
        mock_settings.MOCK_PAYMENT = True

        ai = GatewayFactory.get_ai(mock_settings)
        sms = GatewayFactory.get_sms(mock_settings)
        payment = GatewayFactory.get_payment(mock_settings)

        assert isinstance(ai, MockAIModel)
        assert isinstance(sms, MockSMSGateway)
        assert isinstance(payment, MockPaymentGateway)


# ═══════════════════════════════════════════════════════════
# GIGACHAT MODEL — Unit tests (no network)
# ═══════════════════════════════════════════════════════════


class TestGigaChatModel:
    """Test GigaChatModel internal logic without network calls."""

    def test_init_defaults(self):
        model = GigaChatModel(client_id="test-id", client_secret="test-secret")
        assert model._access_token == ""
        assert model._token_expires_at == 0.0
        assert model._calls_this_minute == []
        assert model._max_rpm == 60
        assert model._max_retries == 3
        assert model._request_timeout == 30
        assert model._retry_base_delay == 2.0
        assert model._model == "GigaChat"
        assert model._endpoint == "https://api.giga.chat/v1"

    def test_init_custom_params(self):
        model = GigaChatModel(
            client_id="custom-id",
            client_secret="custom-secret",
            scope="CUSTOM_SCOPE",
            endpoint="https://custom.endpoint/v1",
            model="GigaChatMax",
            max_rpm=100,
            request_timeout=60,
            max_retries=5,
            retry_base_delay=5.0,
        )
        assert model._max_rpm == 100
        assert model._model == "GigaChatMax"
        assert model._endpoint == "https://custom.endpoint/v1"
        assert model._max_retries == 5

    def test_check_rate_limit_normal(self):
        """Rate limit check passes when calls < max_rpm."""
        import time
        model = GigaChatModel(client_id="test-id", client_secret="test-secret", max_rpm=10)
        now = time.monotonic()
        model._calls_this_minute = [now - i for i in range(5)]
        # Should NOT raise
        model._check_rate_limit()
        assert len(model._calls_this_minute) == 6  # One more added

    def test_check_rate_limit_exceeded(self):
        """Rate limit raises when calls >= max_rpm."""
        import time
        model = GigaChatModel(client_id="test-id", client_secret="test-secret", max_rpm=3)
        now = time.monotonic()
        model._calls_this_minute = [now - i for i in range(3)]
        with pytest.raises(RuntimeError, match="rate limit exceeded"):
            model._check_rate_limit()

    def test_check_rate_limit_stale_calls_filtered(self):
        """Rate limit ignores calls older than 60 seconds."""
        import time
        model = GigaChatModel(client_id="test-id", client_secret="test-secret", max_rpm=2)
        now = time.monotonic()
        # 2 calls from 2 minutes ago (stale) + 1 recent
        model._calls_this_minute = [now - 120, now - 90, now - 10]
        # Should not raise — stale calls are filtered out
        model._check_rate_limit()

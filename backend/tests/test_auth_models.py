# Auth Models Tests
# Tests for Pydantic request/response models

"""
Unit tests for auth_models — schema validation for phone numbers,
passwords, tokens, and responses.
"""

import pytest
from datetime import datetime
from src.routers.auth_models import (
    PhoneRequest,
    SmsVerifyRequest,
    PasswordSetRequest,
    ProfileUpdateRequest,
    TokenRefreshRequest,
    TokenResponse,
    SmsRequestResponse,
    RateLimitResponse,
    UserProfileResponse,
    LogoutRequest,
)


class TestPhoneRequest:
    """Tests for PhoneRequest E.164 validation."""

    def test_valid_russian_phone(self):
        req = PhoneRequest(phone="+79991234567")
        assert req.phone == "+79991234567"

    def test_valid_us_phone(self):
        req = PhoneRequest(phone="+14155552368")
        assert req.phone == "+14155552368"

    def test_missing_plus_prefix(self):
        with pytest.raises(ValueError, match="E.164"):
            PhoneRequest(phone="89991234567")

    def test_invalid_characters(self):
        with pytest.raises(ValueError, match="E.164"):
            PhoneRequest(phone="+7999ABCDEF12")

    def test_too_short(self):
        with pytest.raises(ValueError, match="E.164"):
            PhoneRequest(phone="+123")

    def test_empty_phone(self):
        with pytest.raises(ValueError):
            PhoneRequest(phone="")

    def test_none_phone(self):
        with pytest.raises(ValueError):
            PhoneRequest(phone=None)  # type: ignore


class TestSmsVerifyRequest:
    """Tests for SMS verification code validation."""

    def test_valid_code(self):
        req = SmsVerifyRequest(phone="+79991234567", code="123456")
        assert req.code == "123456"

    def test_code_too_short(self):
        with pytest.raises(ValueError, match="6 digits"):
            SmsVerifyRequest(phone="+79991234567", code="12345")

    def test_code_too_long(self):
        with pytest.raises(ValueError, match="6 digits"):
            SmsVerifyRequest(phone="+79991234567", code="1234567")

    def test_code_with_letters(self):
        with pytest.raises(ValueError, match="6 digits"):
            SmsVerifyRequest(phone="+79991234567", code="123abc")

    def test_code_with_special_chars(self):
        with pytest.raises(ValueError, match="6 digits"):
            SmsVerifyRequest(phone="+79991234567", code="12-34-56")

    def test_zeroes_code(self):
        req = SmsVerifyRequest(phone="+79991234567", code="000000")
        assert req.code == "000000"


class TestPasswordSetRequest:
    """Tests for password complexity validation."""

    def test_password_meets_requirements(self):
        req = PasswordSetRequest(password="Passw0rd!abc")
        assert req.password == "Passw0rd!abc"

    def test_password_no_uppercase(self):
        with pytest.raises(ValueError, match="uppercase"):
            PasswordSetRequest(password="password!abc")

    def test_password_no_lowercase(self):
        # PASSWORD!ABC has no lowercase — validators should fail on lowercase
        with pytest.raises(ValueError, match="lowercase"):
            PasswordSetRequest(password="PASSWORD!ABC1")

    def test_password_no_digit(self):
        with pytest.raises(ValueError, match="digit"):
            PasswordSetRequest(password="Password!abc")

    def test_password_no_special(self):
        with pytest.raises(ValueError, match="special"):
            PasswordSetRequest(password="Password1abc")

    def test_password_too_short(self):
        with pytest.raises(ValueError):
            PasswordSetRequest(password="Ab1!")

    def test_password_too_long(self):
        with pytest.raises(ValueError):
            PasswordSetRequest(password="A" * 129)

    def test_password_with_russian_upper(self):
        # "А" (Cyrillic A) is in the regex [A-ZАЯЁ]
        req = PasswordSetRequest(password="Аркада1!abc")
        assert req.password == "Аркада1!abc"

    def test_password_all_special_chars(self):
        req = PasswordSetRequest(password="Ab1!@#$%^&*")
        assert req.password == "Ab1!@#$%^&*"


class TestProfileUpdateRequest:
    """Tests for profile update validation."""

    def test_valid_display_name(self):
        req = ProfileUpdateRequest(display_name="John Doe")
        assert req.display_name == "John Doe"

    def test_empty_display_name(self):
        req = ProfileUpdateRequest(display_name=None)
        assert req.display_name is None

    def test_display_name_max_length(self):
        req = ProfileUpdateRequest(display_name="A" * 128)
        assert req.display_name == "A" * 128

    def test_display_name_too_long(self):
        with pytest.raises(ValueError):
            ProfileUpdateRequest(display_name="A" * 129)


class TestTokenRefreshRequest:
    """Tests for token refresh request."""

    def test_valid_request(self):
        req = TokenRefreshRequest(refresh_token="some-refresh-token")
        assert req.refresh_token == "some-refresh-token"
        assert req.idempotency_key is None

    def test_with_idempotency_key(self):
        req = TokenRefreshRequest(
            refresh_token="some-refresh-token",
            idempotency_key="unique-key-123",
        )
        assert req.idempotency_key == "unique-key-123"


class TestTokenResponse:
    """Tests for token response model."""

    def test_defaults(self):
        resp = TokenResponse(
            access_token="access",
            refresh_token="refresh",
            expires_in=7200,
        )
        assert resp.token_type == "bearer"
        assert resp.user_id is None

    def test_with_user_id(self):
        resp = TokenResponse(
            access_token="access",
            refresh_token="refresh",
            expires_in=7200,
            user_id="550e8400-e29b-41d4-a716-446655440000",
        )
        assert resp.user_id == "550e8400-e29b-41d4-a716-446655440000"

    def test_token_type_lowercase(self):
        """token_type should be lowercase 'bearer' per API spec."""
        resp = TokenResponse(
            access_token="access",
            refresh_token="refresh",
            expires_in=7200,
        )
        assert resp.token_type == "bearer"


class TestSmsRequestResponse:
    """Tests for SMS request response."""

    def test_defaults(self):
        resp = SmsRequestResponse()
        assert resp.message == "SMS-код отправлен"
        assert resp.code_expires_in_seconds == 300

    def test_custom_values(self):
        resp = SmsRequestResponse(
            message="Custom message",
            code_expires_in_seconds=600,
        )
        assert resp.message == "Custom message"
        assert resp.code_expires_in_seconds == 600


class TestRateLimitResponse:
    """Tests for rate limit response."""

    def test_defaults(self):
        resp = RateLimitResponse()
        assert resp.message == "Превышен лимит запросов. Попробуйте позже."
        assert resp.retry_after == 300


class TestUserProfileResponse:
    """Tests for user profile response."""

    def test_full_profile(self):
        now = datetime.now()
        resp = UserProfileResponse(
            id="550e8400-e29b-41d4-a716-446655440000",
            phone="+7***-45-67",
            has_password=True,
            has_biometric=False,
            created_at=now,
            car_count=1,
            diagnosis_count=3,
            is_locked=False,
            is_suspended=False,
        )
        assert resp.id == "550e8400-e29b-41d4-a716-446655440000"
        assert resp.car_count == 1
        assert resp.is_locked is False


class TestLogoutRequest:
    """Tests for logout request (no body required)."""

    def test_empty_body(self):
        req = LogoutRequest()
        # Should have no required fields

# Auth Service Tests
# Tests for AuthService business logic

"""
Unit tests for auth_service — SMS code generation, hashing,
JWT tokens, masking, and helper functions.
"""

import hashlib
import hmac
import pytest
from datetime import datetime, timezone, timedelta
from unittest.mock import AsyncMock, MagicMock, patch

from src.services.auth_service import (
    _generate_sms_code,
    _mask_phone,
    _user_row_to_dict,
    create_access_token,
    create_refresh_token,
    decode_token,
    _get_ph,
    SMS_CODE_TTL,
    ACCESS_TTL_SECONDS,
    REFRESH_TTL_SECONDS,
    PHONE_LOCK_FAILED_ATTEMPTS,
)


class TestGenerateSmsCode:
    """Tests for SMS code generation."""

    def test_code_is_six_digits(self):
        code = _generate_sms_code()
        assert len(code) == 6
        assert code.isdigit()

    def test_code_leading_zeros(self):
        """Codes can start with zero (e.g., '000123')."""
        # Run many times to try to get edge cases
        codes = {_generate_sms_code() for _ in range(1000)}
        # Check that some codes have leading zeros (low numbers)
        low_codes = [c for c in codes if c.startswith("0")]
        assert len(low_codes) > 0, "Should generate codes with leading zeros"

    def test_code_uniqueness(self):
        """1000 codes should be unique (probability of collision is negligible)."""
        codes = {_generate_sms_code() for _ in range(1000)}
        assert len(codes) == 1000


class TestMaskPhone:
    """Tests for phone number masking."""

    def test_russian_phone_masking(self):
        masked = _mask_phone("+79991234567")
        assert masked == "+799-45-67" or masked == "+79***-45-67"

    def test_short_phone(self):
        """Phones <= 6 chars are returned as-is."""
        assert _mask_phone("123456") == "123456"

    def test_empty_phone(self):
        assert _mask_phone("") == ""


class TestUserRowToDict:
    """Tests for database row to dict conversion."""

    def test_full_row(self):
        row = MagicMock()
        row.__getitem__ = lambda self, key: {
            "id": "550e8400-e29b-41d4-a716-446655440000",
            "phone_encrypted": "encrypted",
            "phone_index": "+79991234567",
            "has_password": True,
            "has_biometric": False,
            "is_locked": False,
            "locked_until": None,
            "is_suspended": False,
            "suspended_reason": None,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
        }[key]

        result = _user_row_to_dict(row)
        assert result["id"] == "550e8400-e29b-41d4-a716-446655440000"
        assert result["phone_index"] == "+79991234567"
        assert result["has_password"] is True
        assert result["has_biometric"] is False
        assert result["is_locked"] is False
        assert result["is_suspended"] is False

    def test_missing_updated_at(self):
        row = MagicMock()
        row.__getitem__ = lambda self, key: {
            "id": "550e8400-e29b-41d4-a716-446655440000",
            "phone_encrypted": "encrypted",
            "phone_index": "+79991234567",
            "has_password": False,
            "has_biometric": False,
            "is_locked": False,
            "locked_until": None,
            "is_suspended": False,
            "suspended_reason": None,
            "created_at": datetime.now(timezone.utc),
        }[key]

        result = _user_row_to_dict(row)
        assert result["updated_at"] is None


class TestJwtTokens:
    """Tests for JWT token creation and decoding."""

    @pytest.fixture
    def mock_settings(self):
        settings = MagicMock()
        settings.JWT_SECRET = "test-jwt-secret-for-unit-tests"
        settings.JWT_ALGORITHM = "HS256"
        settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES = 120
        settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS = 30
        return settings

    def test_access_token_creation(self, mock_settings):
        user_id = "550e8400-e29b-41d4-a716-446655440000"
        token = create_access_token(user_id, mock_settings)
        assert isinstance(token, str)
        assert len(token) > 0

    def test_access_token_payload(self, mock_settings):
        user_id = "550e8400-e29b-41d4-a716-446655440000"
        token = create_access_token(user_id, mock_settings)
        payload = decode_token(token, mock_settings, expected_type="access")
        assert payload["sub"] == user_id
        assert payload["type"] == "access"
        assert "exp" in payload

    def test_refresh_token_creation(self, mock_settings):
        user_id = "550e8400-e29b-41d4-a716-446655440000"
        token = create_refresh_token(user_id, mock_settings)
        assert isinstance(token, str)
        assert len(token) > 0

    def test_refresh_token_payload(self, mock_settings):
        user_id = "550e8400-e29b-41d4-a716-446655440000"
        token = create_refresh_token(user_id, mock_settings)
        payload = decode_token(token, mock_settings, expected_type="refresh")
        assert payload["sub"] == user_id
        assert payload["type"] == "refresh"
        assert "exp" in payload

    def test_refresh_token_has_longer_expiry(self, mock_settings):
        user_id = "550e8400-e29b-41d4-a716-446655440000"
        access = create_access_token(user_id, mock_settings)
        refresh = create_refresh_token(user_id, mock_settings)

        access_exp = decode_token(access, mock_settings, "access")["exp"]
        refresh_exp = decode_token(refresh, mock_settings, "refresh")["exp"]

        # Refresh should expire much later
        assert refresh_exp - access_exp > 86400  # > 1 day difference

    def test_invalid_token_raises(self, mock_settings):
        with pytest.raises(Exception):  # jwt.PyJWTError
            decode_token("invalid.token.here", mock_settings)

    def test_expired_token_raises(self, mock_settings):
        import jwt
        payload = {
            "sub": "550e8400",
            "exp": datetime.now(timezone.utc) - timedelta(hours=1),
            "type": "access",
        }
        token = jwt.encode(payload, mock_settings.JWT_SECRET, algorithm=mock_settings.JWT_ALGORITHM)
        with pytest.raises(jwt.ExpiredSignatureError):
            decode_token(token, mock_settings)


class TestArgon2Hasher:
    """Tests for argon2 password hasher singleton."""

    def test_get_ph_returns_hasher(self):
        ph = _get_ph()
        assert ph is not None

    def test_ph_is_singleton(self):
        ph1 = _get_ph()
        ph2 = _get_ph()
        assert ph1 is ph2

    def test_hash_and_verify(self):
        ph = _get_ph()
        password = "SecureP@ss1"
        hashed = ph.hash(password)
        assert ph.verify(hashed, password)

    def test_wrong_password_raises(self):
        ph = _get_ph()
        hashed = ph.hash("password123")
        with pytest.raises(Exception):  # VerifyMismatchError
            ph.verify(hashed, "wrong_password")


class TestConstants:
    """Tests for auth service constants."""

    def test_sms_code_ttl(self):
        assert SMS_CODE_TTL == 300  # 5 minutes

    def test_access_token_ttl(self):
        assert ACCESS_TTL_SECONDS == 7200  # 2 hours

    def test_refresh_token_ttl(self):
        assert REFRESH_TTL_SECONDS == 2592000  # 30 days

    def test_lock_threshold(self):
        assert PHONE_LOCK_FAILED_ATTEMPTS == 5

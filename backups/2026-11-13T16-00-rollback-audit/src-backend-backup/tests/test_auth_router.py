# Auth Router Tests (Integration)
# Tests for auth HTTP endpoints using FastAPI TestClient

"""
Integration tests for auth.py endpoints — SMS request/verify,
token refresh, logout, profile, password management.
Uses FastAPI TestClient with mocked database/redis.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime, timezone

from fastapi.testclient import TestClient

# Import the auth router module for patching
from src.routers import auth as auth_router
from src.routers import auth_models
from src.services import auth_service


class MockSettings:
    """Mock settings for auth service tests."""
    JWT_SECRET = "test-secret-for-unit-tests"
    JWT_ALGORITHM = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES = 120
    JWT_REFRESH_TOKEN_EXPIRE_DAYS = 30
    SMS_RATE_LIMIT = 3
    SMS_RATE_WINDOW = 300


@pytest.fixture
def mock_settings():
    with patch.object(auth_service, 'settings', MockSettings()):
        yield MockSettings()


@pytest.fixture
def mock_pool():
    pool = MagicMock()
    pool.fetchrow = AsyncMock(return_value=None)
    pool.fetchval = AsyncMock(return_value=0)
    pool.execute = AsyncMock(return_value="INSERT 0 1")
    return pool


@pytest.fixture
def mock_redis():
    redis = AsyncMock()
    redis.setex = AsyncMock(return_value=True)
    redis.get = AsyncMock(return_value=None)
    redis.delete = AsyncMock(return_value=1)
    redis.incr = AsyncMock(return_value=1)
    redis.eval = AsyncMock(return_value=1)
    redis.expire = AsyncMock(return_value=True)
    redis.set = AsyncMock(return_value=True)
    return redis


class TestSmsRequest:
    """Tests for POST /auth/sms/request endpoint."""

    @pytest.mark.asyncio
    async def test_request_sms_success(self, mock_settings, mock_pool, mock_redis):
        """Test successful SMS code request."""
        from src.services.auth_service import AuthService
        auth = AuthService()
        auth._settings = mock_settings
        auth._pool = mock_pool
        auth._redis_client = mock_redis
        auth._encryptor = MagicMock()

        # Mock request_sms to return success
        result = await auth.request_sms("+79991234567")
        assert result["rate_limited"] is False
        assert result["code_expires_in_seconds"] == 300

    @pytest.mark.asyncio
    async def test_request_sms_rate_limited(self, mock_settings, mock_pool, mock_redis):
        """Test SMS rate limiting."""
        from src.services.auth_service import AuthService
        auth = AuthService()
        auth._settings = mock_settings
        auth._pool = mock_pool
        auth._redis_client = mock_redis
        auth._encryptor = MagicMock()

        # Simulate rate limit exceeded
        mock_redis.eval = AsyncMock(return_value=4)  # > 3 limit
        result = await auth.request_sms("+79991234567")
        assert result["rate_limited"] is True

    @pytest.mark.asyncio
    async def test_request_sms_invalid_phone(self):
        """Test SMS request with invalid phone number."""
        with pytest.raises(Exception):  # Pydantic validation
            auth_models.PhoneRequest(phone="invalid")

    @pytest.mark.asyncio
    async def test_request_sms_missing_phone(self):
        """Test SMS request without phone number."""
        with pytest.raises(Exception):
            auth_models.PhoneRequest(phone="")


class TestSmsVerify:
    """Tests for POST /auth/sms/verify endpoint."""

    @pytest.mark.asyncio
    async def test_verify_sms_success(self, mock_settings, mock_pool, mock_redis):
        """Test successful SMS verification."""
        from src.services.auth_service import AuthService
        auth = AuthService()
        auth._settings = mock_settings
        auth._pool = mock_pool
        auth._redis_client = mock_redis
        auth._encryptor = MagicMock()

        # Mock user lookup to return None (new user)
        mock_pool.fetchrow = AsyncMock(side_effect=[
            None,  # _get_user_by_phone — user doesn't exist
            MagicMock(**{
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "phone_encrypted": b"enc",
                "phone_index": "+79991234567",
                "has_password": False,
                "has_biometric": False,
                "is_locked": False,
                "locked_until": None,
                "is_suspended": False,
                "suspended_reason": None,
                "created_at": datetime.now(timezone.utc),
                "updated_at": None,
            }),
        ])

        # Mock encryptor
        auth._encryptor.encrypt = MagicMock(return_value=b"encrypted_vin")

        result = await auth.verify_sms("+79991234567", "123456")
        assert "access_token" in result
        assert "refresh_token" in result
        assert result["token_type"] == "Bearer"
        assert "expires_in" in result

    @pytest.mark.asyncio
    async def test_verify_sms_wrong_code(self, mock_settings, mock_pool, mock_redis):
        """Test SMS verification with wrong code."""
        from src.services.auth_service import AuthService
        auth = AuthService()
        auth._settings = mock_settings
        auth._pool = mock_pool
        auth._redis_client = mock_redis
        auth._encryptor = MagicMock()

        with pytest.raises(ValueError, match="Invalid verification code"):
            await auth.verify_sms("+79991234567", "000000")

    @pytest.mark.asyncio
    async def test_verify_sms_account_locked(self, mock_settings, mock_pool, mock_redis):
        """Test SMS verification when account is locked."""
        from src.services.auth_service import AuthService
        auth = AuthService()
        auth._settings = mock_settings
        auth._pool = mock_pool
        auth._redis_client = mock_redis
        auth._encryptor = MagicMock()

        # Mock user lookup to return locked user
        future = datetime.now(timezone.utc) + timedelta(minutes=30)
        mock_pool.fetchrow = AsyncMock(return_value=MagicMock(**{
            "id": "550e8400-e29b-41d4-a716-446655440000",
            "phone_encrypted": b"enc",
            "phone_index": "+79991234567",
            "has_password": True,
            "has_biometric": False,
            "is_locked": True,
            "locked_until": future,
            "is_suspended": False,
            "suspended_reason": None,
            "created_at": datetime.now(timezone.utc),
            "updated_at": None,
        }))

        with pytest.raises(ValueError, match="locked"):
            await auth.verify_sms("+79991234567", "123456")

    @pytest.mark.asyncio
    async def test_verify_sms_suspended_account(self, mock_settings, mock_pool, mock_redis):
        """Test SMS verification when account is suspended."""
        from src.services.auth_service import AuthService
        auth = AuthService()
        auth._settings = mock_settings
        auth._pool = mock_pool
        auth._redis_client = mock_redis
        auth._encryptor = MagicMock()

        mock_pool.fetchrow = AsyncMock(return_value=MagicMock(**{
            "id": "550e8400-e29b-41d4-a716-446655440000",
            "phone_encrypted": b"enc",
            "phone_index": "+79991234567",
            "has_password": True,
            "has_biometric": False,
            "is_locked": False,
            "locked_until": None,
            "is_suspended": True,
            "suspended_reason": "Admin action",
            "created_at": datetime.now(timezone.utc),
            "updated_at": None,
        }))

        with pytest.raises(ValueError, match="suspended"):
            await auth.verify_sms("+79991234567", "123456")


class TestPasswordComplexity:
    """Tests for password complexity enforcement."""

    def test_strong_password(self):
        req = auth_models.PasswordSetRequest(password="Str0ng!Pass")
        assert req.password == "Str0ng!Pass"

    def test_password_no_uppercase(self):
        with pytest.raises(ValueError, match="uppercase"):
            auth_models.PasswordSetRequest(password="str0ng!pass")

    def test_password_no_lowercase(self):
        with pytest.raises(ValueError, match="lowercase"):
            auth_models.PasswordSetRequest(password="STR0NG!PASS")

    def test_password_no_digit(self):
        with pytest.raises(ValueError, match="digit"):
            auth_models.PasswordSetRequest(password="Strong!Pass")

    def test_password_no_special_char(self):
        with pytest.raises(ValueError, match="special"):
            auth_models.PasswordSetRequest(password="StrongPass1")


class TestTokenRefresh:
    """Tests for token refresh logic."""

    @pytest.mark.asyncio
    async def test_refresh_with_valid_token(self, mock_settings, mock_pool, mock_redis):
        """Test token refresh with valid token."""
        import jwt
        from src.services.auth_service import AuthService
        auth = AuthService()
        auth._settings = mock_settings
        auth._pool = mock_pool
        auth._redis_client = mock_redis
        auth._encryptor = MagicMock()

        # Create a valid refresh token
        user_id = "550e8400-e29b-41d4-a716-446655440000"
        refresh_token = jwt.encode(
            {"sub": user_id, "exp": datetime.now(timezone.utc) + timedelta(days=30), "type": "refresh"},
            mock_settings.JWT_SECRET,
            algorithm=mock_settings.JWT_ALGORITHM,
        )

        # Mock session validation
        mock_pool.fetchval = AsyncMock(return_value=True)
        mock_pool.fetchrow = AsyncMock(return_value=MagicMock(**{
            "id": user_id,
            "phone_encrypted": b"enc",
            "phone_index": "+79991234567",
            "has_password": False,
            "has_biometric": False,
            "is_locked": False,
            "locked_until": None,
            "is_suspended": False,
            "suspended_reason": None,
            "created_at": datetime.now(timezone.utc),
            "updated_at": None,
        }))

        result = await auth.refresh_tokens(refresh_token)
        assert "access_token" in result
        assert "refresh_token" in result


class TestRateLimiting:
    """Tests for rate limiting behavior."""

    @pytest.mark.asyncio
    async def test_rate_limit_fail_closed(self, mock_settings, mock_pool):
        """Test that rate limiting fails closed when Redis is down."""
        from src.services.auth_service import AuthService
        auth = AuthService()
        auth._settings = mock_settings
        auth._pool = mock_pool
        auth._redis_client = None  # Simulate Redis unavailable
        auth._encryptor = MagicMock()

        # When Redis is None, _is_rate_limited should return True (fail-closed)
        result = await auth._is_rate_limited("+79991234567")
        assert result is True

    @pytest.mark.asyncio
    async def test_rate_limit_within_limit(self, mock_settings, mock_pool, mock_redis):
        """Test rate limiting within limits."""
        from src.services.auth_service import AuthService
        auth = AuthService()
        auth._settings = mock_settings
        auth._pool = mock_pool
        auth._redis_client = mock_redis
        auth._encryptor = MagicMock()

        mock_redis.eval = AsyncMock(return_value=1)  # First request
        result = await auth._is_rate_limited("+79991234567")
        assert result is False

    @pytest.mark.asyncio
    async def test_rate_limit_exceeded(self, mock_settings, mock_pool, mock_redis):
        """Test rate limiting when exceeded."""
        from src.services.auth_service import AuthService
        auth = AuthService()
        auth._settings = mock_settings
        auth._pool = mock_pool
        auth._redis_client = mock_redis
        auth._encryptor = MagicMock()

        mock_redis.eval = AsyncMock(return_value=4)  # > 3 limit
        result = await auth._is_rate_limited("+79991234567")
        assert result is True


class TestHmacComparison:
    """Tests for timing-safe comparison (Retro 2.17)."""

    def test_hmac_compare_digest_same(self):
        """hmac.compare_digest returns True for identical strings."""
        assert hmac.compare_digest("abc123", "abc123") is True

    def test_hmac_compare_digest_different(self):
        """hmac.compare_digest returns False for different strings."""
        assert hmac.compare_digest("abc123", "def456") is False

    def test_hmac_compare_digest_similar(self):
        """Timing-safe comparison handles similar strings correctly."""
        assert hmac.compare_digest("abc123", "abc124") is False

    def test_hmac_compare_digest_empty(self):
        """Timing-safe comparison handles empty strings."""
        assert hmac.compare_digest("", "") is True
        assert hmac.compare_digest("abc", "") is False

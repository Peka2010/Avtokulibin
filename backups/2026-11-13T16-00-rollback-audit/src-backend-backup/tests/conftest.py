# Shared test fixtures for API integration tests
# Conftest provides mock DB pool, Redis, auth token helpers, and FastAPI TestClient

"""
Shared pytest fixtures for the entire backend test suite.

Provides:
- ``client``: FastAPI TestClient with ``create_app()``
- ``mock_db_pool``: AsyncMock pool with ``fetchrow``, ``fetchval``, ``fetch``, ``execute``
- ``mock_redis``: AsyncMock Redis client
- ``mock_encryptor``: Fernet-like encrypt/decrypt mock
- ``jwt_token``: Helper to generate valid JWT access tokens
- ``expired_jwt_token``: Helper to generate expired JWT tokens
- ``settings_override``: Patches Settings with test defaults
"""

from __future__ import annotations

import asyncio
import hmac
import json
from datetime import datetime, timedelta, timezone
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import jwt
import pytest

from fastapi.testclient import TestClient
from src.app import create_app


# ── Test JWT secrets and keys ──────────────────────────────────────

_TEST_JWT_SECRET = "test-jwt-secret-for-integration-tests-only"
_TEST_ENCRYPTION_KEY = "test-fernet-key-32-bytes!!"
_TEST_HEALTH_TOKEN = "test-health-token"
_TEST_WEBHOOK_SECRET = "test-webhook-secret"


def _make_access_token(user_id: str = "test-user-001", expires_delta: timedelta | None = None) -> str:
    """Create a valid JWT access token for testing."""
    now = datetime.now(timezone.utc)
    exp = now + (expires_delta or timedelta(hours=2))
    return jwt.encode(
        {"sub": user_id, "type": "access", "exp": exp, "iat": now, "role": "user"},
        _TEST_JWT_SECRET,
        algorithm="HS256",
    )


def _make_refresh_token(user_id: str = "test-user-001", expires_delta: timedelta | None = None) -> str:
    """Create a valid JWT refresh token for testing."""
    now = datetime.now(timezone.utc)
    exp = now + (expires_delta or timedelta(days=30))
    return jwt.encode(
        {"sub": user_id, "type": "refresh", "exp": exp, "iat": now},
        _TEST_JWT_SECRET,
        algorithm="HS256",
    )


def _make_invalid_token() -> str:
    """Create an obviously invalid JWT token."""
    return "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.invalid.signature"


def _make_wrong_type_token(user_id: str = "test-user-001") -> str:
    """Create a JWT with type='refresh' where 'access' is expected."""
    return jwt.encode(
        {"sub": user_id, "type": "refresh"},
        _TEST_JWT_SECRET,
        algorithm="HS256",
    )


# ── Shared Fixtures ───────────────────────────────────────────────


@pytest.fixture
def mock_encryptor():
    """Fernet-like encrypt/decrypt mock."""
    enc = MagicMock()
    enc.encrypt = MagicMock(side_effect=lambda x: x.encode() if isinstance(x, str) else x)
    enc.decrypt = MagicMock(side_effect=lambda x: x.decode() if isinstance(x, bytes) else x)
    enc.delete = MagicMock()
    yield enc


@pytest.fixture
def mock_db_pool():
    """AsyncMock database pool with common method stubs."""
    pool = MagicMock()
    pool.fetchrow = AsyncMock(return_value=None)
    pool.fetchval = AsyncMock(return_value=None)
    pool.fetch = AsyncMock(return_value=[])
    pool.execute = AsyncMock(return_value="INSERT 0 1")
    pool.status = "running"
    yield pool


@pytest.fixture
def mock_redis():
    """AsyncMock Redis client."""
    redis = AsyncMock()
    redis.get = AsyncMock(return_value=None)
    redis.setex = AsyncMock(return_value=True)
    redis.set = AsyncMock(return_value=True)
    redis.delete = AsyncMock(return_value=1)
    redis.incr = AsyncMock(return_value=1)
    redis.eval = AsyncMock(return_value=1)
    redis.expire = AsyncMock(return_value=True)
    redis.ping = AsyncMock(return_value=True)
    yield redis


@pytest.fixture
def mock_sse_manager():
    """Mock SSE manager."""
    sse = AsyncMock()
    sse.start = AsyncMock()
    sse.stop = AsyncMock()
    sse.create_session = MagicMock(return_value="test-session-id")
    sse.send_event = AsyncMock()
    sse.close_session = AsyncMock()
    yield sse


@pytest.fixture
def settings_override():
    """Patch Settings with test defaults for all integration tests."""
    test_settings = {
        "JWT_SECRET": _TEST_JWT_SECRET,
        "JWT_ALGORITHM": "HS256",
        "JWT_ACCESS_TOKEN_EXPIRE_MINUTES": 120,
        "JWT_REFRESH_TOKEN_EXPIRE_DAYS": 30,
        "PIE_CRYPTO_KEY": _TEST_ENCRYPTION_KEY,
        "HEALTH_TOKEN": _TEST_HEALTH_TOKEN,
        "BILLING_WEBHOOK_SECRET": _TEST_WEBHOOK_SECRET,
        "ENVIRONMENT": "dev",
        "CORS_ORIGINS": ["http://localhost:3000"],
        "MOCK_GIGACHAT": True,
        "MOCK_SMS": True,
        "MOCK_PAYMENT": True,
    }
    with patch("src.core.config.Settings") as MockSettings:
        instance = MagicMock()
        for key, value in test_settings.items():
            setattr(instance, key, value)
        instance.validate_secrets = MagicMock()
        MockSettings.return_value = instance
        yield instance


@pytest.fixture
def client(mock_db_pool, mock_redis, mock_encryptor, mock_sse_manager, settings_override):
    """
    FastAPI TestClient with all dependencies mocked.

    Overrides app.state.db.pool, app.state.redis, app.state.pii_encryptor,
    and app.state.sse_manager with mocks.
    """
    from src.core import config
    from src.routers import cars, diagnosis
    from src.routers import auth as auth_mod
    from src.routers import auth_utils
    from src.services import auth_service
    from src.services import gigachat_client
    original_settings = config.settings

    test_app = create_app()

    # Patch settings at every import site where Settings is used
    config.settings = settings_override
    cars.app_settings = settings_override
    diagnosis.app_settings = settings_override
    auth_mod.app_settings = settings_override
    auth_utils.app_settings = settings_override
    auth_service.settings = settings_override

    # Wire up mock dependencies
    test_app.state.db = MagicMock()
    test_app.state.db.pool = mock_db_pool
    test_app.state.db.health_check = AsyncMock(return_value=True)

    test_app.state.redis = MagicMock()
    test_app.state.redis.get_health = AsyncMock(return_value={"status": "ok"})

    test_app.state.pii_encryptor = mock_encryptor
    test_app.state.sse_manager = mock_sse_manager

    # Use raise_server_exceptions=False so 404/401 are returned as responses, not raised
    test_client = TestClient(test_app, raise_server_exceptions=False)

    yield test_client

    # Cleanup
    config.settings = original_settings
    mock_db_pool.reset_mock()
    mock_redis.reset_mock()


def _auth_header(token: str) -> dict[str, str]:
    """Build Authorization header dict."""
    return {"Authorization": f"Bearer {token}"}


# ── Helper classes for test methods ───────────────────────────────


class TestHelpers:
    """Collection of helper methods usable in test classes."""

    @staticmethod
    def auth_headers(token: str = "auto") -> dict[str, str]:
        """Return Authorization header dict.

        If token == 'auto', generates a valid test access token.
        """
        if token == "auto":
            token = _make_access_token()
        return _auth_header(token)

    @staticmethod
    def invalid_auth_headers() -> dict[str, str]:
        """Return Authorization header with an invalid token."""
        return _auth_header(_make_invalid_token())

    @staticmethod
    def no_auth_headers() -> dict[str, str]:
        """Return empty headers (no auth)."""
        return {}

    @staticmethod
    def mock_db_successful_car() -> dict[str, Any]:
        """Return a mock car DB row dict."""
        return {
            "id": "car-001",
            "make": "Toyota",
            "model": "Camry",
            "year": 2020,
            "vin_index": "JTDKN3DU5A0123456",
            "body_type": "sedan",
            "engine": "2.5L",
            "created_at": datetime.now(timezone.utc),
        }

    @staticmethod
    def mock_db_diagnosis_row(user_id: str = "test-user-001") -> dict[str, Any]:
        """Return a mock diagnosis DB row dict."""
        return {
            "id": "diag-001",
            "user_id": user_id,
            "car_id": "car-001",
            "query": "Стук при торможении",
            "causes": json.dumps([
                {
                    "description": "Износ тормозных колодок",
                    "probability": 0.82,
                    "recommended_action": "Заменить тормозные колодки",
                    "parts_count": 4,
                }
            ]),
            "confidence": 0.82,
            "needs_stc": False,
            "parts_needed": True,
            "is_confirmed": False,
            "status": "complete",
            "suggested_parts_query": "тормозные колодки",
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

    @staticmethod
    def mock_db_user_row(user_id: str = "test-user-001") -> dict[str, Any]:
        """Return a mock user DB row dict."""
        return {
            "id": user_id,
            "phone_encrypted": b"+79991234567",
            "phone_index": "+79991234567",
            "has_password": True,
            "has_biometric": False,
            "is_locked": False,
            "locked_until": None,
            "is_suspended": False,
            "suspended_reason": None,
            "created_at": datetime.now(timezone.utc),
            "updated_at": None,
        }

    @staticmethod
    def mock_db_car_owner_row() -> dict[str, Any]:
        """Return a mock car DB row that includes user_id for ownership checks."""
        row = TestHelpers.mock_db_successful_car()
        row["user_id"] = "test-user-001"
        return row

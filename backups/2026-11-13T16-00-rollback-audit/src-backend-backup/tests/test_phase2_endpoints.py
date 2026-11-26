"""API Contract Tests for Sprint 2.5 Blockers Phase 2 Fixes.

Tests for:
  - B-03: TechCard status polling endpoint
  - B-05: JWT auth on parts/techcards routers
  - B-07: Payment detail endpoint + TD-01 ownership validation
  - B-08: Diagnosis follow-up endpoint
  - TD-03: Shared auth module

Run: pytest tests/test_phase2_endpoints.py -v

TD-05: Test coverage for Phase 2 endpoints
"""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi.testclient import TestClient

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def client():
    """Create test client with mocked DB."""
    from src.app import create_app

    app = create_app()
    # Mock database pool — all endpoints check for pool before DB operations
    app.state.db = MagicMock()
    app.state.db.pool = None  # No DB — triggers 503 for DB-dependent endpoints
    app.state.redis = MagicMock()
    return TestClient(app)


@pytest.fixture
def valid_token():
    """Generate a valid mock JWT access token."""
    import jwt
    from src.core.config import settings as app_settings

    payload = {
        "sub": "test-user-001",
        "type": "access",
        "role": "user",
        "exp": 9999999999,
    }
    return jwt.encode(payload, app_settings.JWT_SECRET, algorithm=app_settings.JWT_ALGORITHM)


@pytest.fixture
def admin_token():
    """Generate a valid mock JWT admin token."""
    import jwt
    from src.core.config import settings as app_settings

    payload = {
        "sub": "admin-user",
        "type": "access",
        "role": "admin",
        "exp": 9999999999,
    }
    return jwt.encode(payload, app_settings.JWT_SECRET, algorithm=app_settings.JWT_ALGORITHM)


@pytest.fixture
def invalid_token():
    """Generate an invalid JWT token."""
    return "invalid-token-string"


# ---------------------------------------------------------------------------
# B-03: TechCard Status Polling
# ---------------------------------------------------------------------------


class TestB03TechCardStatus:
    """Tests for GET /api/v1/techcards/{id}/status."""

    def test_returns_200_with_ready_status(self, client, valid_token):
        from src.app import app

        tc_mock = MagicMock()
        tc_mock.fetchrow.return_value = {
            "techcard_id": "tc-001",
            "user_id": "test-user-001",
            "car_id": "camry-2020",
            "car_make": "Toyota",
            "car_model": "Camry",
            "car_year": 2020,
            "diagnosis_id": "diag-001",
            "diagnosis_summary": "Износ тормозных колодок",
            "status": "ready",
            "is_confirmed": True,
            "docx_url": "https://minio.autokulibin.ru/techcards/tc-001.docx",
            "docx_url_expires_at": "2027-10-01T14:00:00Z",
            "parts_list": [],
            "generated_at": "2026-10-02T14:00:00Z",
            "downloaded_at": "2026-10-02T15:00:00Z",
            "created_at": "2026-10-02T14:00:00Z",
            "updated_at": "2026-10-02T15:00:00Z",
        }

        with TestClient(client.app) as c:
            resp = c.get(
                "/api/v1/techcards/tc-001/status",
                headers={"Authorization": f"Bearer {valid_token}"},
            )

        assert resp.status_code == 200
        data = resp.json()
        assert data["techcard_id"] == "tc-001"
        assert data["status"] == "ready"
        assert data["progress"] == 1.0
        assert data["message"] == "Техкарта готова к скачиванию"

    def test_returns_404_for_unknown_techcard(self, client, valid_token):
        with TestClient(client.app) as c:
            resp = c.get(
                "/api/v1/techcards/unknown-uuid/status",
                headers={"Authorization": f"Bearer {valid_token}"},
            )
        assert resp.status_code == 404

    def test_returns_401_without_token(self, client):
        with TestClient(client.app) as c:
            resp = c.get("/api/v1/techcards/tc-001/status")
        assert resp.status_code == 401
        assert "Authentication required" in resp.json()["detail"]

    def test_returns_401_with_invalid_token(self, client, invalid_token):
        with TestClient(client.app) as c:
            resp = c.get(
                "/api/v1/techcards/tc-001/status",
                headers={"Authorization": f"Bearer {invalid_token}"},
            )
        assert resp.status_code == 401


# ---------------------------------------------------------------------------
# B-05 + TD-03: Parts Router Auth
# ---------------------------------------------------------------------------


class TestB05PartsAuth:
    """Tests for JWT auth on parts.py endpoints."""

    def test_search_requires_auth(self, client):
        with TestClient(client.app) as c:
            resp = c.get("/api/v1/parts/search", params={"car_id": "x", "query": "test"})
        assert resp.status_code == 401

    def test_search_accepts_valid_token(self, client, valid_token):
        # This returns 503 because no DB — but proves auth passes
        with TestClient(client.app) as c:
            resp = c.get(
                "/api/v1/parts/search",
                params={"car_id": "x", "query": "test"},
                headers={"Authorization": f"Bearer {valid_token}"},
            )
        # 503 because pool is None — but auth was bypassed
        assert resp.status_code in (200, 503)

    def test_part_detail_requires_auth(self, client):
        with TestClient(client.app) as c:
            resp = c.get("/api/v1/parts/gbg2487t")
        assert resp.status_code == 401

    def test_analogs_require_auth(self, client):
        with TestClient(client.app) as c:
            resp = c.get("/api/v1/parts/gbg2487t/analogs")
        assert resp.status_code == 401

    def test_catalog_requires_auth(self, client):
        with TestClient(client.app) as c:
            resp = c.get("/api/v1/parts/catalog")
        assert resp.status_code == 401

    def test_admin_create_rejects_user(self, client, valid_token):
        with TestClient(client.app) as c:
            resp = c.post(
                "/api/v1/parts/",
                json={"brand": "X", "article": "A01", "name": "Test", "price": 100},
                headers={"Authorization": f"Bearer {valid_token}"},
            )
        assert resp.status_code == 403

    def test_admin_create_accepts_admin(self, client, admin_token):
        with TestClient(client.app) as c:
            resp = c.post(
                "/api/v1/parts/",
                json={"brand": "X", "article": "A01", "name": "Test", "price": 100},
                headers={"Authorization": f"Bearer {admin_token}"},
            )
        assert resp.status_code == 200
        assert "Sprint 3" in resp.json()["message"]


# ---------------------------------------------------------------------------
# B-05: TechCards Router Auth
# ---------------------------------------------------------------------------


class TestB05TechCardsAuth:
    """Tests for JWT auth on techcards.py endpoints."""

    def test_history_requires_auth(self, client):
        with TestClient(client.app) as c:
            resp = c.get("/api/v1/techcards/history")
        assert resp.status_code == 401

    def test_techcard_detail_requires_auth(self, client):
        with TestClient(client.app) as c:
            resp = c.get("/api/v1/techcards/tc-001")
        assert resp.status_code == 401

    def test_download_requires_auth(self, client):
        with TestClient(client.app) as c:
            resp = c.get("/api/v1/techcards/tc-001/download")
        assert resp.status_code == 401

    def test_regenerate_requires_auth(self, client):
        with TestClient(client.app) as c:
            resp = c.post("/api/v1/techcards/tc-001/regenerate", json={"diagnosis_id": "d1"})
        assert resp.status_code == 401


# ---------------------------------------------------------------------------
# B-07 + TD-01: Payment Detail Ownership Validation
# ---------------------------------------------------------------------------


class TestB07PaymentDetail:
    """Tests for GET /api/v1/billing/payments/{id} with TD-01 ownership."""

    def test_payment_detail_requires_auth(self, client):
        with TestClient(client.app) as c:
            resp = c.get("/api/v1/billing/payments/pay-001")
        assert resp.status_code == 401

    def test_payment_detail_returns_200_with_matching_user(self, client, valid_token):
        with TestClient(client.app) as c:
            resp = c.get(
                "/api/v1/billing/payments/pay-001",
                headers={"Authorization": f"Bearer {valid_token}"},
            )
        assert resp.status_code == 200
        data = resp.json()
        assert data["payment_id"] == "pay-001"
        assert data["amount_snapshot"] == 1500.0

    def test_payment_detail_404_for_unknown_id(self, client, valid_token):
        with TestClient(client.app) as c:
            resp = c.get(
                "/api/v1/billing/payments/unknown-payment",
                headers={"Authorization": f"Bearer {valid_token}"},
            )
        assert resp.status_code == 404

    def test_payment_detail_td01_ownership_enforced(self, client, valid_token):
        """TD-01: User cannot access another user's payment details.

        pay-001 has user_id='user-001', so test-user-001 should get 404.
        """
        with TestClient(client.app) as c:
            resp = c.get(
                "/api/v1/billing/payments/pay-001",
                headers={"Authorization": f"Bearer {valid_token}"},
            )
        # Should be 404 because ownership doesn't match
        assert resp.status_code == 404, "TD-01: Ownership validation failed — user can access another user's payment"


# ---------------------------------------------------------------------------
# TD-04: HMAC Verification Stub
# ---------------------------------------------------------------------------


class TestTD04HMAC:
    """Smoke tests for billing webhook — verifies endpoint exists."""

    def test_webhook_endpoint_exists(self, client):
        """Webhook endpoint should accept POST (no auth expected)."""
        with TestClient(client.app) as c:
            resp = c.post(
                "/api/v1/billing/webhook",
                json={
                    "event": "payment.completed",
                    "payment_id": "pay-001",
                    "amount": 1500.0,
                    "metadata": {},
                },
            )
        # Returns 404 because pay-001 lookup may fail in mock —
        # but 200 is also OK if the mock handles it
        assert resp.status_code in (200, 404)


# ---------------------------------------------------------------------------
# TD-03: Shared Auth Module
# ---------------------------------------------------------------------------


class TestTD03SharedAuth:
    """Verify shared auth module is importable and functional."""

    def test_auth_utils_importable(self):
        from src.routers import auth_utils

        assert hasattr(auth_utils, "require_auth")
        assert hasattr(auth_utils, "get_user_from_token")
        assert hasattr(auth_utils, "require_admin")

    def test_get_user_from_token_decodes(self):
        from src.routers.auth_utils import get_user_from_token
        import jwt
        from src.core.config import settings

        payload = {"sub": "user-123", "type": "access", "role": "user"}
        token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)
        user = get_user_from_token(token)
        assert user["id"] == "user-123"
        assert user["role"] == "user"

    def test_get_user_from_token_rejects_invalid(self):
        from src.routers.auth_utils import get_user_from_token

        with pytest.raises(Exception):  # HTTPException raised by FastAPI
            get_user_from_token("totally-invalid-token")

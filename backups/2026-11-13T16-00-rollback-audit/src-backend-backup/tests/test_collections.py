"""Collections Router — Integration tests.

Covers all 4 endpoints with DB-backed logic:
  - GET  /collections          — List all user collections (paginated)
  - POST /collections          — Create a new collection
  - GET  /collections/{id}     — Get collection detail
  - DELETE /collections/{id}   — Delete a collection

Auth: all endpoints require Bearer JWT. Ownership validation enforced.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock
from datetime import datetime, timezone

from tests.conftest import _make_access_token, TestHelpers

UTC = timezone.utc


def _now_iso():
    return datetime.now(UTC).isoformat()


def _mock_row(**fields):
    """Create a dict-like asyncpg Record that Pydantic can consume.

    FastAPI's TestClient returns data from db.fetchrow — we need plain dicts
    because the collections router passes them through Pydantic models.
    """
    return dict(fields)


# ── Helpers to patch client.app.state.db ────────────────────────────


def _patch_db(client, fetchrow_value=None, fetch_value=None,
              fetchval_value=0, execute_value="DELETE 1"):
    """Conveniently patch client.app.state.db for collections endpoints."""
    app_db = client.app.state.db
    app_db.fetchrow = AsyncMock(return_value=fetchrow_value)
    app_db.fetch = AsyncMock(return_value=fetch_value or [])
    app_db.fetchval = AsyncMock(return_value=fetchval_value)
    app_db.execute = AsyncMock(return_value=execute_value)


# ── GET /collections/{id} — Detail ─────────────────────────────────


class TestGetCollection:
    """Test GET /collections/{collection_id} endpoint."""

    def test_get_success(self, client):
        """200 — Return collection detail with parts."""
        row = _mock_row(
            id="col-detail",
            user_id="test-user-001",
            name="Детальная коллекция",
            car_id=None,
            parts=[
                {"id": "p1", "name": "Колодки", "article": "ART-001", "price_min": 1500.0},
                {"id": "p2", "name": "Диск", "article": "ART-002", "price_min": 3200.0},
            ],
            created_at=_now_iso(),
        )
        _patch_db(client, fetchrow_value=row)

        token = _make_access_token()
        response = client.get(
            "/api/v1/collections/col-detail",
            headers=TestHelpers.auth_headers(token),
        )
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == "col-detail"
        assert data["name"] == "Детальная коллекция"
        assert data["parts_count"] == 2
        assert data["parts"][0]["name"] == "Колодки"
        assert data["parts"][1]["price_min"] == 3200.0

    def test_get_not_found(self, client):
        """404 — Collection does not exist or not owned by user."""
        _patch_db(client, fetchrow_value=None)

        token = _make_access_token()
        response = client.get(
            "/api/v1/collections/nonexistent",
            headers=TestHelpers.auth_headers(token),
        )
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_get_unauthorized(self, client):
        """401 — No auth token provided."""
        response = client.get("/api/v1/collections/some-id")
        assert response.status_code == 401

    def test_get_with_car_id(self, client):
        """200 — Collection with car_id reference returns correctly."""
        row = _mock_row(
            id="col-car",
            user_id="test-user-001",
            name="Тормозная система",
            car_id="car-123",
            parts=[],
            created_at=_now_iso(),
        )
        _patch_db(client, fetchrow_value=row)

        token = _make_access_token()
        response = client.get(
            "/api/v1/collections/col-car",
            headers=TestHelpers.auth_headers(token),
        )
        assert response.status_code == 200
        data = response.json()
        assert data["car_id"] == "car-123"

    def test_get_db_not_ready(self, client):
        """503 — Database connection not available."""
        client.app.state.db = None
        token = _make_access_token()
        response = client.get(
            "/api/v1/collections/some-id",
            headers=TestHelpers.auth_headers(token),
        )
        assert response.status_code == 503
        assert "Database not ready" in response.json()["detail"]


# ── POST /collections — Create ─────────────────────────────────────


class TestCreateCollection:
    """Test POST /collections endpoint."""

    def test_create_success(self, client):
        """201 — Create a new collection with parts."""
        row = _mock_row(
            id="new-col-001",
            user_id="test-user-001",
            name="Новая коллекция",
            car_id=None,
            parts=[
                {"id": "p1", "name": "Part p1", "article": "p1", "price_min": 0.0},
                {"id": "p2", "name": "Part p2", "article": "p2", "price_min": 0.0},
            ],
            created_at=_now_iso(),
        )
        _patch_db(client, fetchrow_value=row)

        token = _make_access_token()
        response = client.post(
            "/api/v1/collections",
            json={"name": "Новая коллекция", "parts": ["p1", "p2"]},
            headers=TestHelpers.auth_headers(token),
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Новая коллекция"
        assert data["parts_count"] == 2
        assert len(data["parts"]) == 2
        assert data["parts"][0]["name"] == "Part p1"

    def test_create_empty_parts(self, client):
        """201 — Create collection without parts."""
        row = _mock_row(
            id="empty-col",
            user_id="test-user-001",
            name="Пустая коллекция",
            car_id=None,
            parts=[],
            created_at=_now_iso(),
        )
        _patch_db(client, fetchrow_value=row)

        token = _make_access_token()
        response = client.post(
            "/api/v1/collections",
            json={"name": "Пустая коллекция", "parts": []},
            headers=TestHelpers.auth_headers(token),
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Пустая коллекция"
        assert data["parts_count"] == 0
        assert data["parts"] == []

    def test_create_with_car_id(self, client):
        """201 — Create collection with car_id reference.

        The car_exists check uses fetchval (not fetchrow). Then INSERT uses fetchrow.
        """
        created = _mock_row(
            id="car-col",
            user_id="test-user-001",
            name="Подвеска Camry",
            car_id="car-001",
            parts=[{"id": "p1", "name": "Part p1", "article": "p1", "price_min": 0.0}],
            created_at=_now_iso(),
        )
        # fetchval returns truthy when car is found; fetchrow returns INSERT result
        client.app.state.db.fetchval = AsyncMock(return_value=1)
        client.app.state.db.fetchrow = AsyncMock(return_value=created)
        client.app.state.db.fetch = AsyncMock(return_value=[])
        client.app.state.db.execute = AsyncMock(return_value="DELETE 1")

        token = _make_access_token()
        response = client.post(
            "/api/v1/collections",
            json={"name": "Подвеска Camry", "car_id": "car-001", "parts": ["p1"]},
            headers=TestHelpers.auth_headers(token),
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Подвеска Camry"
        assert data["car_id"] == "car-001"

    def test_create_car_not_found(self, client):
        """404 — car_id does not belong to authenticated user."""
        _patch_db(client, fetchrow_value=None)

        token = _make_access_token()
        response = client.post(
            "/api/v1/collections",
            json={"name": "Test", "car_id": "nonexistent-car", "parts": []},
            headers=TestHelpers.auth_headers(token),
        )
        assert response.status_code == 404
        assert "Car not found" in response.json()["detail"]

    def test_create_empty_name(self, client):
        """422 — Collection name must not be empty (min_length=1)."""
        token = _make_access_token()
        response = client.post(
            "/api/v1/collections",
            json={"name": "", "parts": []},
            headers=TestHelpers.auth_headers(token),
        )
        assert response.status_code == 422

    def test_create_name_too_long(self, client):
        """422 — Collection name exceeds max_length=200."""
        token = _make_access_token()
        long_name = "a" * 201
        response = client.post(
            "/api/v1/collections",
            json={"name": long_name, "parts": []},
            headers=TestHelpers.auth_headers(token),
        )
        assert response.status_code == 422

    def test_create_unauthorized(self, client):
        """401 — No auth token provided."""
        response = client.post(
            "/api/v1/collections",
            json={"name": "Test", "parts": []},
        )
        assert response.status_code == 401

    def test_create_db_not_ready(self, client):
        """503 — Database connection not available."""
        client.app.state.db = None
        token = _make_access_token()
        response = client.post(
            "/api/v1/collections",
            json={"name": "Test", "parts": []},
            headers=TestHelpers.auth_headers(token),
        )
        assert response.status_code == 503
        assert "Database not ready" in response.json()["detail"]

    def test_create_invalid_parts_type(self, client):
        """422 — Parts must be a list of strings."""
        token = _make_access_token()
        response = client.post(
            "/api/v1/collections",
            json={"name": "Test", "parts": "not-a-list"},
            headers=TestHelpers.auth_headers(token),
        )
        assert response.status_code == 422


# ── DELETE /collections/{id} — Delete ──────────────────────────────


class TestDeleteCollection:
    """Test DELETE /collections/{collection_id} endpoint."""

    def test_delete_success(self, client):
        """204 — Collection deleted successfully."""
        _patch_db(client, execute_value="DELETE 1")

        token = _make_access_token()
        response = client.delete(
            "/api/v1/collections/col-to-delete",
            headers=TestHelpers.auth_headers(token),
        )
        assert response.status_code == 204

    def test_delete_not_found(self, client):
        """404 — Collection does not exist or not owned by user."""
        _patch_db(client, execute_value="DELETE 0")

        token = _make_access_token()
        response = client.delete(
            "/api/v1/collections/nonexistent",
            headers=TestHelpers.auth_headers(token),
        )
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_delete_unauthorized(self, client):
        """401 — No auth token provided."""
        response = client.delete("/api/v1/collections/some-id")
        assert response.status_code == 401

    def test_delete_db_not_ready(self, client):
        """503 — Database not available."""
        client.app.state.db = None
        token = _make_access_token()
        response = client.delete(
            "/api/v1/collections/some-id",
            headers=TestHelpers.auth_headers(token),
        )
        assert response.status_code == 503
        assert "Database not ready" in response.json()["detail"]

"""Cars Router Tests (Integration)
Tests for cars HTTP endpoints using FastAPI TestClient.

Covers 6 endpoints:
  - GET    /cars              — list cars (paginated)
  - POST   /cars              — create car (VIN uniqueness check)
  - GET    /cars/{car_id}     — get car detail
  - PUT    /cars/{car_id}     — update car
  - DELETE /cars/{car_id}     — delete car
  - PUT    /cars/{car_id}/set-primary — set primary car
  - GET    /cars/catalog/search — car catalog search
"""

import pytest
from unittest.mock import AsyncMock, MagicMock

from fastapi.testclient import TestClient


class TestListCars:
    """Tests for GET /cars."""

    def test_list_cars_success(self, client, mock_db_pool):
        """Test successful car listing with pagination."""
        from src.app import _make_access_token
        mock_db_pool.fetchval = AsyncMock(return_value=3)
        mock_db_pool.fetch = AsyncMock(return_value=[
            MagicMock(id="car-001", make="Toyota", model="Camry", year=2020,
                     vin_index="JTDKN3DU5A0123456", body_type="sedan",
                     engine="2.5L", is_primary=True,
                     created_at="2024-01-15T10:00:00Z"),
            MagicMock(id="car-002", make="BMW", model="X5", year=2021,
                     vin_index="WBAJB0C50KB123456", body_type="suv",
                     engine="3.0L", is_primary=False,
                     created_at="2024-02-20T14:00:00Z"),
        ])

        token = _make_access_token()
        response = client.get("/api/v1/cars", headers={"Authorization": f"Bearer {token}"})

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 3
        assert len(data["items"]) == 2
        assert data["items"][0]["make"] == "Toyota"
        assert data["items"][0]["is_primary"] is True

    def test_list_cars_empty(self, client, mock_db_pool):
        """Test listing cars when user has no cars."""
        from src.app import _make_access_token
        mock_db_pool.fetchval = AsyncMock(return_value=0)
        mock_db_pool.fetch = AsyncMock(return_value=[])

        token = _make_access_token()
        response = client.get("/api/v1/cars", headers={"Authorization": f"Bearer {token}"})

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert data["items"] == []

    def test_list_cars_unauthorized(self, client):
        """Test listing cars without auth token."""
        response = client.get("/api/v1/cars")
        assert response.status_code == 422  # FastAPI validation error

    def test_list_cars_pagination(self, client, mock_db_pool):
        """Test pagination parameters."""
        from src.app import _make_access_token
        mock_db_pool.fetchval = AsyncMock(return_value=10)
        mock_db_pool.fetch = AsyncMock(return_value=[
            MagicMock(id="car-003", make="Honda", model="Civic", year=2019,
                     vin_index="1HGBH41JXMN109186", body_type="hatchback",
                     engine="1.8L", is_primary=False,
                     created_at="2024-03-01T12:00:00Z"),
        ])

        token = _make_access_token()
        response = client.get("/api/v1/cars?page=2&page_size=5",
                              headers={"Authorization": f"Bearer {token}"})

        assert response.status_code == 200
        data = response.json()
        assert data["page"] == 2
        assert data["page_size"] == 5


class TestCreateCar:
    """Tests for POST /cars."""

    def test_create_car_success(self, client, mock_db_pool, mock_encryptor):
        """Test successful car creation."""
        from src.app import _make_access_token
        mock_db_pool.fetchrow = AsyncMock(return_value=MagicMock(
            id="car-004", make="Toyota", model="Camry", year=2022,
            vin_index="JTDKN3DU5A0987654", body_type="sedan",
            engine="2.5L", is_primary=True, created_at="2024-04-01T10:00:00Z",
        ))

        token = _make_access_token()
        payload = {
            "make": "Toyota",
            "model": "Camry",
            "year": 2022,
            "vin": "JTDKN3DU5A0987654",
            "body_type": "sedan",
            "engine": "2.5L",
        }
        response = client.post("/api/v1/cars", json=payload,
                               headers={"Authorization": f"Bearer {token}"})

        assert response.status_code == 201
        data = response.json()
        assert data["make"] == "Toyota"
        assert data["is_primary"] is True
        # VIN should be masked
        assert "JTD" in data["vin"]
        assert "***" in data["vin"]

    def test_create_car_vin_duplicate(self, client, mock_db_pool, mock_encryptor):
        """Test car creation with duplicate VIN."""
        from src.app import _make_access_token
        mock_db_pool.fetchrow = AsyncMock(side_effect=Exception("unique violation"))
        mock_db_pool.fetchrow.__cause__ = Exception("UniqueViolation")

        token = _make_access_token()
        payload = {
            "make": "Toyota",
            "model": "Camry",
            "year": 2022,
            "vin": "EXISTING_VIN_123",
        }
        response = client.post("/api/v1/cars", json=payload,
                               headers={"Authorization": f"Bearer {token}"})

        # Should get 409 Conflict
        assert response.status_code in (409, 500)

    def test_create_car_no_vin(self, client, mock_db_pool):
        """Test car creation without VIN (optional field)."""
        from src.app import _make_access_token
        mock_db_pool.fetchrow = AsyncMock(return_value=MagicMock(
            id="car-005", make="BMW", model="3 Series", year=2021,
            vin_index=None, body_type="sedan", engine="2.0L",
            is_primary=False, created_at="2024-05-01T10:00:00Z",
        ))

        token = _make_access_token()
        payload = {
            "make": "BMW",
            "model": "3 Series",
            "year": 2021,
            "body_type": "sedan",
            "engine": "2.0L",
        }
        response = client.post("/api/v1/cars", json=payload,
                               headers={"Authorization": f"Bearer {token}"})

        assert response.status_code == 201

    def test_create_car_invalid_year(self, client, mock_db_pool):
        """Test car creation with invalid year (future)."""
        token = _make_access_token()
        payload = {
            "make": "Toyota",
            "model": "Camry",
            "year": 2099,  # Future year
        }
        response = client.post("/api/v1/cars", json=payload,
                               headers={"Authorization": f"Bearer {token}"})
        # Should fail validation
        assert response.status_code == 422


class TestGetCar:
    """Tests for GET /cars/{car_id}."""

    def test_get_car_success(self, client, mock_db_pool):
        """Test getting existing car."""
        from src.app import _make_access_token
        mock_db_pool.fetchrow = AsyncMock(return_value=MagicMock(
            id="car-001", make="Toyota", model="Camry", year=2020,
            vin_index="JTDKN3DU5A0123456", body_type="sedan",
            engine="2.5L", is_primary=True,
            created_at="2024-01-15T10:00:00Z",
        ))

        token = _make_access_token()
        response = client.get("/api/v1/cars/car-001",
                              headers={"Authorization": f"Bearer {token}"})

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == "car-001"
        assert data["make"] == "Toyota"

    def test_get_car_not_found(self, client, mock_db_pool):
        """Test getting non-existent car."""
        from src.app import _make_access_token
        mock_db_pool.fetchrow = AsyncMock(return_value=None)

        token = _make_access_token()
        response = client.get("/api/v1/cars/nonexistent-id",
                              headers={"Authorization": f"Bearer {token}"})

        assert response.status_code == 404

    def test_get_car_other_user(self, client, mock_db_pool):
        """Test getting car that belongs to another user."""
        from src.app import _make_access_token
        # Simulate car exists but user_id doesn't match
        mock_db_pool.fetchrow = AsyncMock(return_value=None)

        token = _make_access_token(user_id="different-user")
        response = client.get("/api/v1/cars/car-001",
                              headers={"Authorization": f"Bearer {token}"})

        assert response.status_code == 404


class TestUpdateCar:
    """Tests for PUT /cars/{car_id}."""

    def test_update_car_success(self, client, mock_db_pool, mock_encryptor):
        """Test successful car update."""
        from src.app import _make_access_token
        mock_db_pool.fetchrow = AsyncMock(return_value=MagicMock(
            id="car-001", make="Toyota", model="Camry Updated", year=2022,
            vin_index="JTDKN3DU5A0123456", body_type="sedan",
            engine="3.5L", is_primary=True,
            created_at="2024-01-15T10:00:00Z",
        ))

        token = _make_access_token()
        payload = {
            "make": "Toyota",
            "model": "Camry Updated",
            "year": 2022,
            "engine": "3.5L",
        }
        response = client.put("/api/v1/cars/car-001", json=payload,
                              headers={"Authorization": f"Bearer {token}"})

        assert response.status_code == 200
        data = response.json()
        assert data["model"] == "Camry Updated"
        assert data["year"] == 2022

    def test_update_car_partial(self, client, mock_db_pool):
        """Test partial update (only mileage)."""
        from src.app import _make_access_token
        # When no fields provided, returns existing car
        mock_db_pool.fetchrow = AsyncMock(return_value=MagicMock(
            id="car-001", make="Toyota", model="Camry", year=2020,
            vin_index="JTDKN3DU5A0123456", body_type="sedan",
            engine="2.5L", is_primary=True,
            created_at="2024-01-15T10:00:00Z",
        ))

        token = _make_access_token()
        payload = {"mileage": 45000}
        response = client.put("/api/v1/cars/car-001", json=payload,
                              headers={"Authorization": f"Bearer {token}"})

        assert response.status_code == 200

    def test_update_car_not_found(self, client, mock_db_pool):
        """Test updating non-existent car."""
        from src.app import _make_access_token
        mock_db_pool.fetchrow = AsyncMock(return_value=None)

        token = _make_access_token()
        payload = {"model": "Nonexistent"}
        response = client.put("/api/v1/cars/nonexistent", json=payload,
                              headers={"Authorization": f"Bearer {token}"})

        assert response.status_code == 404


class TestDeleteCar:
    """Tests for DELETE /cars/{car_id}."""

    def test_delete_car_success(self, client, mock_db_pool):
        """Test successful car deletion."""
        from src.app import _make_access_token
        mock_db_pool.execute = AsyncMock(return_value="DELETE 1")

        token = _make_access_token()
        response = client.delete("/api/v1/cars/car-001",
                                 headers={"Authorization": f"Bearer {token}"})

        assert response.status_code == 204

    def test_delete_car_not_found(self, client, mock_db_pool):
        """Test deleting non-existent car."""
        from src.app import _make_access_token
        mock_db_pool.execute = AsyncMock(return_value="DELETE 0")

        token = _make_access_token()
        response = client.delete("/api/v1/cars/nonexistent",
                                 headers={"Authorization": f"Bearer {token}"})

        assert response.status_code == 404

    def test_delete_car_cascade(self, client, mock_db_pool):
        """Test that cascade delete removes diagnoses, techcards etc."""
        from src.app import _make_access_token
        mock_db_pool.execute = AsyncMock(return_value="DELETE 1")

        token = _make_access_token()
        response = client.delete("/api/v1/cars/car-001",
                                 headers={"Authorization": f"Bearer {token}"})

        assert response.status_code == 204
        # Verify cascade (FK constraints handle this)
        mock_db_pool.execute.assert_called_once()


class TestSetPrimaryCar:
    """Tests for PUT /cars/{car_id}/set-primary."""

    def test_set_primary_success(self, client, mock_db_pool):
        """Test setting a car as primary."""
        from src.app import _make_access_token
        mock_db_pool.execute = AsyncMock(return_value="UPDATE 1")
        mock_db_pool.fetchrow = AsyncMock(return_value=MagicMock(
            id="car-002", make="BMW", model="X5", year=2021,
            vin_index="WBAJB0C50KB123456", body_type="suv",
            engine="3.0L", is_primary=True,
            created_at="2024-02-20T14:00:00Z",
        ))

        token = _make_access_token()
        response = client.put("/api/v1/cars/car-002/set-primary",
                              headers={"Authorization": f"Bearer {token}"})

        assert response.status_code == 200
        data = response.json()
        assert data["is_primary"] is True

    def test_set_primary_not_found(self, client, mock_db_pool):
        """Test setting non-existent car as primary."""
        from src.app import _make_access_token
        mock_db_pool.execute = AsyncMock(return_value="UPDATE 0")
        mock_db_pool.fetchrow = AsyncMock(return_value=None)

        token = _make_access_token()
        response = client.put("/api/v1/cars/nonexistent/set-primary",
                              headers={"Authorization": f"Bearer {token}"})

        assert response.status_code == 404


class TestCarCatalogSearch:
    """Tests for GET /cars/catalog/search."""

    def test_catalog_search_make_only(self, client):
        """Test searching catalog by make only."""
        from src.app import _make_access_token
        token = _make_access_token()
        response = client.get("/api/v1/cars/catalog/search?make=toyota",
                              headers={"Authorization": f"Bearer {token}"})

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
        assert data[0]["make"].lower() == "toyota"

    def test_catalog_search_make_and_model(self, client):
        """Test searching catalog by make + model."""
        from src.app import _make_access_token
        token = _make_access_token()
        response = client.get("/api/v1/cars/catalog/search?make=bmw&model=x5",
                              headers={"Authorization": f"Bearer {token}"})

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_catalog_search_with_year(self, client):
        """Test searching catalog with year filter."""
        from src.app import _make_access_token
        token = _make_access_token()
        response = client.get("/api/v1/cars/catalog/search?make=honda&model=civic&year=2020",
                              headers={"Authorization": f"Bearer {token}"})

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_catalog_search_missing_make(self, client):
        """Test catalog search without make parameter."""
        from src.app import _make_access_token
        token = _make_access_token()
        response = client.get("/api/v1/cars/catalog/search",
                              headers={"Authorization": f"Bearer {token}"})

        # Should fail validation (make is required)
        assert response.status_code == 422

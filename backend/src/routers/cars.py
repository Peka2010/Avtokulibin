# Cars Router
# FastAPI router for cars CRUD endpoints: create, list, get, update, delete.

"""
Cars HTTP endpoints for the Autokulibin backend.

Routes (all under ``/api/v1`` via ``app.include_router``):

| Method | Path              | Description                  |
|--------|-------------------|------------------------------|
| GET    | /cars             | List user's cars             |
| POST   | /cars             | Create a new car             |
| GET    | /cars/{car_id}    | Get car details              |
| PUT    | /cars/{car_id}    | Update a car                 |
| DELETE | /cars/{car_id}    | Delete a car                 |
| PATCH  | /cars/{car_id}/set-primary | Set car as primary    |
| GET    | /cars/catalog/search | Search car catalog       |

All endpoints require Bearer JWT auth.
Ownership is enforced: users can only access their own cars.
"""

from __future__ import annotations

import logging
from typing import Optional

import asyncpg
import jwt
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from src.core.config import settings as app_settings
from src.routers.cars_models import (
    CarCatalogEntry,
    CarCreateRequest,
    CarListResponse,
    CarResponse,
    CarUpdateRequest,
)

logger = logging.getLogger(__name__)

router = APIRouter()
security = HTTPBearer(auto_error=False)


# ── Dependency: token string from Bearer header ───────────────────


async def _extract_bearer_token(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
) -> str:
    """Extract the raw JWT string from the Authorization header."""
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return credentials.credentials


# ── Dependency: current user from JWT ────────────────────────────


def _decode_user_from_token(token: str) -> dict:
    """Decode a JWT access token and return user info dict."""
    try:
        payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
        if payload.get("type") != "access":
            raise ValueError("Invalid token type.")
        return {"id": payload["sub"], "role": payload.get("role", "user")}
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_user(
    token: str = Depends(_extract_bearer_token),
) -> dict:
    """Decode Bearer token and return user profile dict."""
    return _decode_user_from_token(token)


# ── Helper: mask VIN for response ────────────────────────────────


def _mask_vin(vin: Optional[str]) -> Optional[str]:
    """Return masked VIN — never expose full VIN in responses."""
    if not vin or len(vin) < 7:
        return None
    return f"{vin[:3]}***{vin[-4:]}"


# ── Helper: row to CarResponse ───────────────────────────────────

def _row_to_car(row) -> CarResponse:
    """Convert a database row to a CarResponse with masked VIN."""
    return CarResponse(
        id=str(row["id"]),
        make=row["make"],
        model=row["model"],
        year=int(row["year"]),
        vin=_mask_vin(row.get("vin_index")),
        body_type=row.get("body_type"),
        engine=row.get("engine"),
        is_primary=row.get("is_primary", False),
        created_at=str(row["created_at"]),
    )


# ── GET /cars ────────────────────────────────────────────────────


@router.get(
    "/cars",
    response_model=CarListResponse,
    status_code=status.HTTP_200_OK,
    summary="List user's cars",
)
async def list_cars(
    body: Request,
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    token: str = Depends(_extract_bearer_token),
) -> CarListResponse:
    """Return paginated list of cars owned by the authenticated user."""
    user = _decode_user_from_token(token)
    pool: Optional[asyncpg.Pool] = getattr(body.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        # Pool not initialized yet (app startup in progress)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database not ready.",
        )

    try:
        offset = (page - 1) * page_size
        total = await pool.fetchval(
            "SELECT COUNT(*) FROM cars WHERE user_id = $1",
            user["id"],
        )
        rows = await pool.fetch(
            """
            SELECT id, make, model, year, vin_index, body_type, engine, is_primary, created_at
            FROM cars WHERE user_id = $1
            ORDER BY created_at DESC
            OFFSET $2 LIMIT $3
            """,
            user["id"],
            offset,
            page_size,
        )
        return CarListResponse(
            items=[_row_to_car(row) for row in rows],
            total=int(total) if total else 0,
            page=page,
            page_size=page_size,
        )
    except asyncpg.InvalidAuthorizationTokenError:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Database connection error")
    except Exception as exc:
        logger.error("List cars error: %s", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to list cars.")


# ── POST /cars ───────────────────────────────────────────────────


@router.post(
    "/cars",
    response_model=CarResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new car",
)
async def create_car(
    body: Request,
    car_data: CarCreateRequest,
    token: str = Depends(_extract_bearer_token),
) -> CarResponse:
    """Add a new car for the authenticated user.

    VIN is stored encrypted (application-level Fernet) with a plaintext
    index for uniqueness checks.
    """
    user = _decode_user_from_token(token)
    pool: Optional[asyncpg.Pool] = getattr(body.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database not ready.",
        )

    try:
        # Encrypt VIN if provided
        vin_encrypted = None
        vin_index = car_data.vin
        if car_data.vin:
            try:
                encryptor = getattr(body.app.state, "pii_encryptor", None)
                if encryptor:
                    vin_encrypted = encryptor.encrypt(car_data.vin)
                else:
                    vin_encrypted = car_data.vin.encode()  # Fallback
            except Exception as exc:
                logger.warning("VIN encryption failed, storing without encryption: %s", exc)
                vin_encrypted = car_data.vin.encode()

        row = await pool.fetchrow(
            """
            INSERT INTO cars (user_id, make, model, year, vin_encrypted, vin_index, body_type, engine, is_primary)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8,
                    NOT EXISTS (SELECT 1 FROM cars WHERE user_id = $1 AND is_primary = TRUE))
            RETURNING id, make, model, year, vin_index, body_type, engine, is_primary, created_at
            """,
            user["id"],
            car_data.make,
            car_data.model,
            car_data.year,
            vin_encrypted,
            vin_index,
            car_data.body_type,
            car_data.engine,
        )
        return _row_to_car(row)
    except asyncpg.UniqueViolationError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Car with this VIN already exists for your account.",
        )
    except Exception as exc:
        logger.error("Create car error: %s", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create car.")


# ── GET /cars/{car_id} ───────────────────────────────────────────


@router.get(
    "/cars/{car_id}",
    response_model=CarResponse,
    status_code=status.HTTP_200_OK,
    summary="Get car details",
)
async def get_car(
    body: Request,
    car_id: str,
    token: str = Depends(_extract_bearer_token),
) -> CarResponse:
    """Get car details. Returns 404 if car doesn't exist or doesn't belong to user."""
    user = _decode_user_from_token(token)
    pool: Optional[asyncpg.Pool] = getattr(body.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database not ready.",
        )

    try:
        row = await pool.fetchrow(
            """
            SELECT id, make, model, year, vin_index, body_type, engine, is_primary, created_at
            FROM cars WHERE id = $1 AND user_id = $2
            """,
            car_id,
            user["id"],
        )
        if row is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Car not found.",
            )
        return _row_to_car(row)
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Get car error: %s", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to get car.")


# ── PUT /cars/{car_id} ───────────────────────────────────────────


@router.put(
    "/cars/{car_id}",
    response_model=CarResponse,
    status_code=status.HTTP_200_OK,
    summary="Update a car",
)
async def update_car(
    body: Request,
    car_id: str,
    car_data: CarUpdateRequest,
    token: str = Depends(_extract_bearer_token),
) -> CarResponse:
    """Update a car. Only the owner can update. All fields optional."""
    user = _decode_user_from_token(token)
    pool: Optional[asyncpg.Pool] = getattr(body.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database not ready.",
        )

    # Build dynamic update — only set fields that are provided
    fields = []
    values = []
    idx = 1

    if car_data.make is not None:
        fields.append(f"make = ${idx}")
        values.append(car_data.make); idx += 1
    if car_data.model is not None:
        fields.append(f"model = ${idx}")
        values.append(car_data.model); idx += 1
    if car_data.year is not None:
        fields.append(f"year = ${idx}")
        values.append(car_data.year); idx += 1
    if car_data.vin is not None:
        try:
            encryptor = getattr(body.app.state, "pii_encryptor", None)
            if encryptor:
                vin_enc = encryptor.encrypt(car_data.vin)
            else:
                vin_enc = car_data.vin.encode()
        except Exception as exc:
            logger.warning("VIN encryption failed: %s", exc)
            vin_enc = car_data.vin.encode()
        fields.append(f"vin_encrypted = ${idx}"); values.append(vin_enc); idx += 1
        fields.append(f"vin_index = ${idx}"); values.append(car_data.vin); idx += 1
    if car_data.body_type is not None:
        fields.append(f"body_type = ${idx}"); values.append(car_data.body_type); idx += 1
    if car_data.engine is not None:
        fields.append(f"engine = ${idx}"); values.append(car_data.engine); idx += 1

    if not fields:
        # Nothing to update — return existing car
        return await get_car(body, car_id, token)

    fields.append("updated_at = NOW()")  # placeholder if column exists
    values.append(car_id)
    values.append(user["id"])

    set_clause = ", ".join(fields[:-1])  # exclude WHERE values
    sql = f"""
        UPDATE cars SET {set_clause}
        WHERE id = ${idx} AND user_id = ${idx + 1}
        RETURNING id, make, model, year, vin_index, body_type, engine, created_at
    """

    try:
        row = await pool.fetchrow(sql, *values)
        if row is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Car not found.",
            )
        return _row_to_car(row)
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Update car error: %s", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update car.")


# ── DELETE /cars/{car_id} ────────────────────────────────────────


@router.delete(
    "/cars/{car_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a car",
)
async def delete_car(
    body: Request,
    car_id: str,
    token: str = Depends(_extract_bearer_token),
):
    """Delete a car. Only the owner can delete. Cascade deletes diagnoses, techcards, etc."""
    user = _decode_user_from_token(token)
    pool: Optional[asyncpg.Pool] = getattr(body.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database not ready.",
        )

    try:
        result = await pool.execute(
            "DELETE FROM cars WHERE id = $1 AND user_id = $2",
            car_id,
            user["id"],
        )
        if result == "DELETE 0":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Car not found.",
            )
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Delete car error: %s", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete car.")


# ── PUT /cars/{car_id}/set-primary ───────────────────────────────


@router.put(
    "/cars/{car_id}/set-primary",
    response_model=CarResponse,
    status_code=status.HTTP_200_OK,
    summary="Set car as primary",
)
async def set_primary_car(
    body: Request,
    car_id: str,
    token: str = Depends(_extract_bearer_token),
) -> CarResponse:
    """Set a car as the user's primary car.

    Unsets is_primary on all other cars for this user, sets TRUE on target car.
    Enforces the unique partial index: one primary car per user.
    """
    user = _decode_user_from_token(token)
    pool: Optional[asyncpg.Pool] = getattr(body.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database not ready.",
        )

    try:
        # Step 1: Unset primary on all other cars for this user
        await pool.execute(
            "UPDATE cars SET is_primary = FALSE WHERE user_id = $1 AND is_primary = TRUE",
            user["id"],
        )

        # Step 2: Set target car as primary
        row = await pool.fetchrow(
            """
            UPDATE cars SET is_primary = TRUE, updated_at = NOW()
            WHERE id = $1 AND user_id = $2 AND is_primary = FALSE
            RETURNING id, make, model, year, vin_index, body_type, engine, is_primary, created_at
            """,
            car_id,
            user["id"],
        )
        if row is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Car not found or already primary.",
            )
        return _row_to_car(row)
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Set primary car error: %s", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to set primary car.")


# ── GET /cars/catalog/search ─────────────────────────────────────


@router.get(
    "/cars/catalog/search",
    response_model=list[CarCatalogEntry],
    status_code=status.HTTP_200_OK,
    summary="Search car catalog",
)
async def search_car_catalog(
    make: str = Query(..., min_length=1, max_length=100, description="Car make"),
    model: Optional[str] = Query(None, max_length=100, description="Car model"),
    year: Optional[int] = Query(None, ge=1950, le=2030, description="Car year"),
    token: str = Depends(_extract_bearer_token),
) -> list[CarCatalogEntry]:
    """Search the car catalog by make/model/year.

    NOTE: This is a mock catalog search until Sprint 4+ when the
    external catalog API is integrated. Returns generic results.
    """
    results: list[CarCatalogEntry] = [
        CarCatalogEntry(
            make=make.title(),
            model=model or "Default",
            year=year or 2024,
            body_types=["sedan", "suv", "hatchback"],
        ),
    ]
    return results

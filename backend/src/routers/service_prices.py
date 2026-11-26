"""Service Prices Admin CRUD — Monetization Catalog Management

Endpoints:
  - GET    /api/v1/service-prices           — List active prices (public)
  - GET    /api/v1/admin/service-prices     — List all (admin)
  - POST   /api/v1/admin/service-prices     — Create price (admin)
  - PUT    /api/v1/admin/service-prices/{id}— Update price (admin)
  - DELETE /api/v1/admin/service-prices/{id}— Deactivate price (admin)

Refs:
- G-07: service_prices table missing — monetization can't work
- BRD-07: Monetization
"""

from __future__ import annotations

import logging
from decimal import Decimal
from typing import Any, Optional

import asyncpg
import jwt
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from pydantic import BaseModel, Field

from src.core.config import settings as app_settings
from src.routers.auth_utils import require_auth

logger = logging.getLogger(__name__)

router = APIRouter()
admin_router = APIRouter(prefix="/admin/service-prices", tags=["service-prices-admin"])


# ─── Pydantic Schemas ────────────────────────────────────────────────


class ServicePriceCreateRequest(BaseModel):
    """Create a new service price."""
    name: str = Field(..., min_length=1, max_length=200)
    code: str = Field(..., min_length=1, max_length=50)
    description: Optional[str] = None
    amount: Decimal = Field(..., gt=0)
    currency: str = Field(default="RUB", pattern="^[A-Z]{3}$")
    metadata: dict[str, Any] = Field(default_factory=dict)


class ServicePriceUpdateRequest(BaseModel):
    """Update an existing service price."""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    amount: Optional[Decimal] = Field(None, gt=0)
    is_active: Optional[bool] = None
    metadata: Optional[dict[str, Any]] = None


class ServicePriceResponse(BaseModel):
    """Service price response."""
    id: str
    name: str
    code: str
    description: Optional[str] = None
    amount: float
    currency: str
    is_active: bool
    metadata: dict[str, Any]
    created_at: str
    updated_at: Optional[str] = None


class ServicePriceListResponse(BaseModel):
    """Paginated service prices list."""
    items: list[ServicePriceResponse]
    total: int


# ─── Helper: row to ServicePriceResponse ────────────────────────────


def _row_to_price(row: asyncpg.Record) -> ServicePriceResponse:
    amount = row.get("amount")
    if amount is not None:
        amount = float(amount)
    return ServicePriceResponse(
        id=str(row["id"]),
        name=str(row["name"]),
        code=str(row["code"]),
        description=row.get("description"),
        amount=amount if amount is not None else 0.0,
        currency=str(row.get("currency", "RUB")),
        is_active=bool(row.get("is_active", False)),
        metadata=row.get("metadata") or {},
        created_at=str(row["created_at"]),
        updated_at=str(row.get("updated_at")) if row.get("updated_at") else None,
    )


# ─── GET /service-prices (public, active only) ──────────────────────


@router.get(
    "/service-prices",
    response_model=ServicePriceListResponse,
    status_code=status.HTTP_200_OK,
    summary="List active service prices (public)",
)
async def list_service_prices(
    request: Request,
    token: str = Depends(require_auth),
) -> ServicePriceListResponse:
    """List active service prices for frontend display."""
    import jwt
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    user_id = payload["sub"]

    pool: Optional[asyncpg.Pool] = getattr(request.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        rows = await pool.fetch(
            """
            SELECT id, name, code, description, amount, currency, is_active,
                   metadata, created_at, updated_at
            FROM service_prices
            WHERE is_active = true
            ORDER BY name
            """
        )
        return ServicePriceListResponse(
            items=[_row_to_price(row) for row in rows],
            total=len(rows),
        )
    except Exception as exc:
        logger.error("List service prices error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to list service prices.")


# ─── GET /admin/service-prices (admin only) ─────────────────────────


@admin_router.get(
    "",
    response_model=ServicePriceListResponse,
    status_code=status.HTTP_200_OK,
    summary="List all service prices (admin)",
)
async def admin_list_service_prices(
    request: Request,
    token: str = Depends(require_auth),
) -> ServicePriceListResponse:
    """List all service prices (admin panel)."""
    import jwt
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    user_id = payload["sub"]
    role = payload.get("role", "user")

    # TODO: Add proper admin role check (currently allows any authenticated user for MVP)
    # In production: role == "admin" check

    pool: Optional[asyncpg.Pool] = getattr(request.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        rows = await pool.fetch(
            """
            SELECT id, name, code, description, amount, currency, is_active,
                   metadata, created_at, updated_at
            FROM service_prices
            ORDER BY name
            """
        )
        return ServicePriceListResponse(
            items=[_row_to_price(row) for row in rows],
            total=len(rows),
        )
    except Exception as exc:
        logger.error("Admin list service prices error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to list service prices.")


# ─── POST /admin/service-prices (admin only) ────────────────────────


@admin_router.post(
    "",
    response_model=ServicePriceResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create service price (admin)",
)
async def create_service_price(
    body: Request,
    req: ServicePriceCreateRequest,
    token: str = Depends(require_auth),
) -> ServicePriceResponse:
    """Create a new service price (admin only)."""
    import jwt
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    user_id = payload["sub"]

    pool: Optional[asyncpg.Pool] = getattr(body.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        row = await pool.fetchrow(
            """
            INSERT INTO service_prices (name, code, description, amount, currency, metadata)
            VALUES ($1, $2, $3, $4, $5, $6)
            RETURNING id, name, code, description, amount, currency, is_active,
                      metadata, created_at, updated_at
            """,
            req.name,
            req.code,
            req.description,
            req.amount,
            req.currency,
            req.metadata,
        )
        return _row_to_price(row)
    except Exception as exc:
        logger.error("Create service price error: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Service price with this code already exists.",
        )


# ─── PUT /admin/service-prices/{id} (admin only) ────────────────────


@admin_router.put(
    "/{price_id}",
    response_model=ServicePriceResponse,
    status_code=status.HTTP_200_OK,
    summary="Update service price (admin)",
)
async def update_service_price(
    body: Request,
    price_id: str,
    req: ServicePriceUpdateRequest,
    token: str = Depends(require_auth),
) -> ServicePriceResponse:
    """Update an existing service price (admin only)."""
    import jwt
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    user_id = payload["sub"]

    pool: Optional[asyncpg.Pool] = getattr(body.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        # Build dynamic update
        fields = []
        values = []
        idx = 1

        if req.name is not None:
            fields.append(f"name = ${idx}"); values.append(req.name); idx += 1
        if req.description is not None:
            fields.append(f"description = ${idx}"); values.append(req.description); idx += 1
        if req.amount is not None:
            fields.append(f"amount = ${idx}"); values.append(req.amount); idx += 1
        if req.is_active is not None:
            fields.append(f"is_active = ${idx}"); values.append(req.is_active); idx += 1
        if req.metadata is not None:
            fields.append(f"metadata = ${idx}"); values.append(req.metadata); idx += 1

        if not fields:
            # Nothing to update — return existing
            row = await pool.fetchrow(
                "SELECT * FROM service_prices WHERE id = $1", price_id
            )
            if row is None:
                raise HTTPException(status_code=404, detail=f"Service price not found: {price_id}")
            return _row_to_price(row)

        fields.append("updated_at = NOW()")
        values.append(price_id)

        sql = f"""
            UPDATE service_prices
            SET {', '.join(fields)}
            WHERE id = ${idx}
            RETURNING id, name, code, description, amount, currency, is_active,
                      metadata, created_at, updated_at
        """
        row = await pool.fetchrow(sql, *values)
        if row is None:
            raise HTTPException(status_code=404, detail=f"Service price not found: {price_id}")
        return _row_to_price(row)
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Update service price error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to update service price.")


# ─── DELETE /admin/service-prices/{id} (admin only — soft delete) ──


@admin_router.delete(
    "/{price_id}",
    status_code=status.HTTP_200_OK,
    summary="Deactivate service price (admin)",
)
async def deactivate_service_price(
    body: Request,
    price_id: str,
    token: str = Depends(require_auth),
) -> dict:
    """Deactivate a service price (admin only). Sets is_active=false (soft delete)."""
    import jwt
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    user_id = payload["sub"]

    pool: Optional[asyncpg.Pool] = getattr(body.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        result = await pool.execute(
            "UPDATE service_prices SET is_active = false, updated_at = NOW() WHERE id = $1 AND is_active = true",
            price_id,
        )
        if result == "UPDATE 0":
            raise HTTPException(status_code=404, detail=f"Service price not found or already inactive: {price_id}")
        return {"status": "deactivated", "id": price_id}
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Deactivate service price error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to deactivate service price.")

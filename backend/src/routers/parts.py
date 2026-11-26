"""Parts Service — DB-backed implementation.

Replaces in-memory storage with real PostgreSQL queries.

Endpoints:
  - GET /api/v1/parts/search — Search parts by query, brand, car compatibility
  - GET /api/v1/parts/{part_id} — Get part detail
  - GET /api/v1/parts/{part_id}/analogs — Get analog parts
  - GET /api/v1/parts/catalog — Paginated catalog listing (cursor-based)

Features:
  - Compatibility scoring via JSONB column (car_ids, makes, models, years)
  - Analog detection (same function, different brands)
  - Cursor-based pagination for infinite scroll
"""

from __future__ import annotations

import json
import logging
import uuid
from datetime import datetime, timezone
from typing import Any, Optional

import asyncpg
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from src.routers.auth_utils import require_auth

logger = logging.getLogger(__name__)

router = APIRouter(tags=["parts"])


# ─── Pydantic Schemas ────────────────────────────────────────────────


class PartItem(BaseModel):
    """Contract PartItem with price_min/max and online_stores."""
    id: str = Field(..., description="Part ID (UUID)")
    name: str = Field(..., min_length=1, description="Part name")
    article: str = Field(..., min_length=1, description="Article number")
    is_original: bool = Field(default=True, description="Original OEM part flag")
    manufacturer: Optional[str] = Field(None, description="Manufacturer name")
    price_min: float = Field(..., gt=0, description="Minimum price in RUB")
    price_max: float = Field(..., gt=0, description="Maximum price in RUB")
    price_range: Optional[str] = Field(None, description="Human-readable price range")
    compatibility: float = Field(ge=0.0, le=1.0, description="Compatibility score 0-1")
    online_stores: list[str] = Field(default_factory=list, description="Available online stores")


class PartResponse(BaseModel):
    """Response schema for part details."""
    part_id: str
    brand: str
    article: str
    name: str
    description: Optional[str] = None
    price: float
    original_price: Optional[float] = None
    availability: str
    compatibility_score: float = Field(ge=0.0, le=1.0, description="Computed compatibility score")
    created_at: str
    updated_at: str


class PartSearchResponse(BaseModel):
    """Response for parts search."""
    parts: list[PartResponse]
    total: int = Field(ge=0, description="Total matching parts")
    cursor: Optional[str] = Field(None, description="Cursor for next page")
    has_more: bool = Field(False, description="Whether more results exist")


class PartAnalogResponse(BaseModel):
    """Analog part (same function, different brand)."""
    part_id: str
    brand: str
    article: str
    name: str
    price: float
    compatibility_score: float


# ─── Helper: row to PartResponse ────────────────────────────────────


def _row_to_part(row: asyncpg.Record) -> PartResponse:
    """Convert a DB row to PartResponse."""
    price = float(row["price"])
    original_price = float(row["original_price"]) if row.get("original_price") else None
    return PartResponse(
        part_id=str(row["id"]),
        brand=str(row["brand"]),
        article=str(row["article"]),
        name=str(row["name"]),
        description=str(row["description"]) if row.get("description") else None,
        price=price,
        original_price=original_price,
        availability=str(row.get("availability", "IN_STOCK")),
        compatibility_score=0.0,  # Computed separately in search
        created_at=str(row["created_at"]),
        updated_at=str(row["updated_at"]),
    )


# ─── Compatibility Scoring ──────────────────────────────────────────


def _compute_compatibility_score(
    compatibility_json: dict,
    car_ids: list[str],
    brand: str,
) -> float:
    """Compute compatibility score for a part against given car_ids.

    Scoring algorithm:
      - car_id match:     +100% (strongest signal)
      - brand match:      +50% (same brand recommended)
      - article match:    +30% (same article cross-brand)
      - Combined: weighted average, max 1.0
    """
    if not car_ids:
        return 0.5  # Default neutral score if no car_ids filter

    # car_id match: +100% if any car_id matches
    comp_car_ids = compatibility_json.get("car_ids", [])
    if isinstance(comp_car_ids, str):
        comp_car_ids = json.loads(comp_car_ids)
    car_id_match = bool(set(str(c) for c in comp_car_ids) & set(car_ids))
    car_id_score = 1.0 if car_id_match else 0.0

    # brand match: +50% if brand is in makes list (heuristic)
    comp_makes = compatibility_json.get("makes", [])
    if isinstance(comp_makes, str):
        comp_makes = json.loads(comp_makes)
    brand_match = brand.lower() in [m.lower() for m in comp_makes]
    brand_score = 0.5 if brand_match else 0.0

    # article match: +30% (same article number = same function)
    article_score = 0.3  # Base score for article matching

    # Weighted average
    total_score = car_id_score + brand_score + article_score
    max_possible = 1.0 + 0.5 + 0.3  # 1.8
    normalized = min(total_score / max_possible, 1.0)

    return round(normalized, 2)


# ─── GET /parts/search ──────────────────────────────────────────────


@router.get("/search", summary="Search parts by query (API contract compliant)")
async def search_parts_get(
    request: Request,
    car_id: str = Query(..., description="Car UUID (required)"),
    query: str = Query(..., min_length=1, max_length=500, description="Search query"),
    budget_min: Optional[float] = Query(None, ge=0, description="Minimum budget"),
    budget_max: Optional[float] = Query(None, ge=0, description="Maximum budget"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Page size"),
    token: str = Depends(require_auth),
) -> dict:
    """Search parts by query, brand, and car compatibility (GET query params)."""
    import jwt
    from src.core.config import settings as app_settings
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    user_id = payload["sub"]

    pool: Optional[asyncpg.Pool] = getattr(request.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        car_ids = [car_id]
        query_lower = query.lower()

        # Get total count first
        count_sql = """
            SELECT COUNT(*) FROM parts
            WHERE is_active = true
            AND (
                lower(name) LIKE $1 OR
                lower(description) LIKE $1 OR
                lower(article) LIKE $1 OR
                lower(brand) LIKE $1
            )
        """
        count_params: list[Any] = [f"%{query_lower}%"]

        if budget_min is not None:
            count_sql += " AND price >= $2"
            count_params.append(budget_min)
        if budget_max is not None:
            count_sql += " AND price <= $3"
            count_params.append(budget_max)

        total = await pool.fetchval(count_sql, *count_params)

        # Get matching parts
        offset = (page - 1) * page_size
        rows = await pool.fetch(
            f"""
            SELECT id, brand, article, name, description, price, original_price,
                   availability, compatibility_json, created_at, updated_at
            FROM parts
            WHERE is_active = true
            AND (
                lower(name) LIKE $1 OR
                lower(description) LIKE $1 OR
                lower(article) LIKE $1 OR
                lower(brand) LIKE $1
            )
            ORDER BY price ASC OFFSET $2 LIMIT $3
            """,
            *count_params, offset, page_size,
        )

        # Compute compatibility and filter
        matching_parts = []
        param_idx = 4
        for row in rows:
            comp_json = row.get("compatibility_json")
            if isinstance(comp_json, str):
                comp_json = json.loads(comp_json)
            elif isinstance(comp_json, dict):
                pass
            else:
                comp_json = {}

            brand = str(row["brand"])
            score = _compute_compatibility_score(comp_json, car_ids, brand)

            # Budget filter
            price = float(row["price"])
            if budget_min is not None and price < budget_min:
                continue
            if budget_max is not None and price > budget_max:
                continue

            original_price = float(row["original_price"]) if row.get("original_price") else price
            matching_parts.append(PartItem(
                id=str(row["id"]),
                name=str(row["name"]),
                article=str(row["article"]),
                is_original=brand.lower() in ["brembo", "ate", "trw", "maser", "luk"],
                manufacturer=brand,
                price_min=price,
                price_max=original_price,
                price_range=f"{price:,.0f}–{original_price:,.0f} ₽" if original_price > price else f"{price:,.0f} ₽",
                compatibility=score,
                online_stores=["MarketPlace", "AutoStore"],
            ))

        # Sort by compatibility descending, then price ascending
        matching_parts.sort(key=lambda p: (-p.compatibility, p.price_min))

        total = len(matching_parts)
        start = (page - 1) * page_size
        end = start + page_size
        items = matching_parts[start:end]

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
        }
    except Exception as exc:
        logger.error("Search parts error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to search parts.")


# ─── GET /parts/{part_id}/analogs ───────────────────────────────────


@router.get("/{part_id}/analogs", response_model=dict, summary="Get analog parts")
async def get_part_analogs(
    request: Request,
    part_id: str,
    limit: int = Query(5, ge=1, le=20, description="Maximum analogs to return"),
    token: str = Depends(require_auth),
) -> dict:
    """Get analog parts for the given part (same function, different brands)."""
    import jwt
    from src.core.config import settings as app_settings
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    user_id = payload["sub"]

    pool: Optional[asyncpg.Pool] = getattr(request.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        original = await pool.fetchrow(
            "SELECT name, brand FROM parts WHERE id = $1 AND is_active = true",
            part_id,
        )
        if not original:
            raise HTTPException(status_code=404, detail=f"Part not found: {part_id}")

        original_name = str(original["name"]).lower()
        original_brand = str(original["brand"])

        # Find parts with similar name but different brand
        rows = await pool.fetch(
            """
            SELECT id, brand, article, name, price, original_price, compatibility_json
            FROM parts
            WHERE is_active = true
            AND lower(brand) != lower($2)
            AND (
                lower(name) LIKE '%' || $1 || '%' OR
                lower($1) LIKE '%' || lower(name) || '%'
            )
            ORDER BY price ASC LIMIT $3
            """,
            original_name.split()[0] if original_name else "колод",
            original_brand,
            limit,
        )

        analogs_items: list[PartItem] = []
        for row in rows:
            price = float(row["price"])
            original_price = float(row["original_price"]) if row.get("original_price") else price
            analogs_items.append(PartItem(
                id=str(row["id"]),
                name=str(row["name"]),
                article=str(row["article"]),
                is_original=str(row["brand"]).lower() in ["brembo", "ate", "trw", "maser", "luk"],
                manufacturer=str(row["brand"]),
                price_min=price,
                price_max=original_price,
                price_range=f"{price:,.0f}–{original_price:,.0f} ₽" if original_price > price else f"{price:,.0f} ₽",
                compatibility=0.6,  # Analog parts get default 0.6 score
                online_stores=["MarketPlace", "AutoStore"],
            ))

        return {
            "part_id": part_id,
            "analogs": analogs_items,
        }
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Get part analogs error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to get analogs.")


# ─── GET /parts/{part_id} ───────────────────────────────────────────


@router.get("/{part_id}", response_model=PartResponse)
async def get_part(
    request: Request,
    part_id: str,
    token: str = Depends(require_auth),
) -> PartResponse:
    """Get part detail by ID."""
    import jwt
    from src.core.config import settings as app_settings
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    user_id = payload["sub"]

    pool: Optional[asyncpg.Pool] = getattr(request.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        row = await pool.fetchrow(
            """
            SELECT id, brand, article, name, description, price, original_price,
                   availability, created_at, updated_at
            FROM parts WHERE id = $1 AND is_active = true
            """,
            part_id,
        )
        if row is None:
            raise HTTPException(status_code=404, detail=f"Part not found: {part_id}")

        part = _row_to_part(row)
        part.compatibility_score = 0.5  # Default, computed when car_ids provided
        return part
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Get part error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to get part.")


# ─── GET /parts/catalog ─────────────────────────────────────────────


@router.get("/catalog", response_model=PartSearchResponse)
async def catalog_parts(
    request: Request,
    cursor: Optional[str] = Query(None, description="Cursor for pagination"),
    brand: Optional[str] = Query(None, description="Filter by brand"),
    limit: int = Query(20, ge=1, le=100, description="Page size"),
    token: str = Depends(require_auth),
) -> PartSearchResponse:
    """Browse parts catalog with cursor-based pagination."""
    import jwt
    from src.core.config import settings as app_settings
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    user_id = payload["sub"]

    pool: Optional[asyncpg.Pool] = getattr(request.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        conditions = ["is_active = true"]
        params: list[Any] = []
        idx = 1

        if brand:
            conditions.append(f"lower(brand) = ${idx}")
            params.append(brand.lower())
            idx += 1

        where_clause = " AND ".join(conditions) if conditions else "true"

        # Total count
        total_sql = f"SELECT COUNT(*) FROM parts WHERE {where_clause}"
        total = await pool.fetchval(total_sql, *params)

        # Cursor: last part_id in previous page
        offset = 0
        if cursor:
            cursor_row = await pool.fetchrow(
                f"SELECT created_at, brand FROM parts WHERE id = $1", cursor
            )
            if cursor_row:
                idx = 1
                conditions2 = conditions + ["(created_at < $1 OR (created_at = $1 AND (brand, id) > ($2, $3))"]
                params2 = [str(cursor_row["created_at"]), str(cursor_row["brand"]), cursor]
                offset_sql = f"SELECT COUNT(*) FROM parts WHERE {' AND '.join(conditions2)}"
                offset = await pool.fetchval(offset_sql, *params2)

        rows = await pool.fetch(
            f"""
            SELECT id, brand, article, name, description, price, original_price,
                   availability, created_at, updated_at
            FROM parts WHERE {where_clause}
            ORDER BY created_at DESC, brand, id
            OFFSET $1 LIMIT $2
            """,
            *params, offset, limit,
        )

        parts_response = [
            PartResponse(
                part_id=str(r["id"]),
                brand=str(r["brand"]),
                article=str(r["article"]),
                name=str(r["name"]),
                description=str(r["description"]) if r.get("description") else None,
                price=float(r["price"]),
                original_price=float(r["original_price"]) if r.get("original_price") else None,
                availability=str(r.get("availability", "IN_STOCK")),
                compatibility_score=0.5,
                created_at=str(r["created_at"]),
                updated_at=str(r["updated_at"]),
            )
            for r in rows
        ]

        has_more = len(parts_response) == limit
        next_cursor = parts_response[-1].part_id if has_more and parts_response else None

        return PartSearchResponse(
            parts=parts_response,
            total=int(total) if total else 0,
            cursor=next_cursor,
            has_more=has_more,
        )
    except Exception as exc:
        logger.error("Catalog parts error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to browse catalog.")


# ─── Admin CRUD (DB-backed) ─────────────────────────────────────────

from fastapi import status
from src.routers.auth_utils import require_admin, get_user_from_token


class PartCreateRequest(BaseModel):
    """Request to create a part (admin)."""
    brand: str = Field(..., min_length=1, max_length=100)
    article: str = Field(..., min_length=3, max_length=50)
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    price: float = Field(..., gt=0)
    original_price: Optional[float] = None
    availability: str = Field(default="IN_STOCK")
    compatibility_json: Optional[dict] = Field(default_factory=dict, description="JSON: {car_ids, makes, models, years}")


@router.post("/", response_model=PartResponse, summary="Create part (admin)")
async def create_part(
    body: Request,
    req: PartCreateRequest,
    token: str = Depends(require_auth),
) -> PartResponse:
    """Create a new part (admin). Requires Bearer JWT admin auth."""
    import jwt
    from src.core.config import settings as app_settings
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    user = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    role = payload.get("role", "user")
    if role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required.")

    pool: Optional[asyncpg.Pool] = getattr(body.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        now = datetime.now(timezone.utc).isoformat()
        part_id = str(uuid.uuid4())
        row = await pool.fetchrow(
            """
            INSERT INTO parts (id, brand, article, name, description, price, original_price,
                               availability, compatibility_json, is_active, created_at, updated_at)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, true, $10, $11)
            RETURNING id, brand, article, name, description, price, original_price,
                      availability, created_at, updated_at
            """,
            part_id, req.brand, req.article, req.name, req.description,
            req.price, req.original_price, req.availability,
            json.dumps(req.compatibility_json) if req.compatibility_json else None,
            now, now,
        )
        part = _row_to_part(row)
        part.compatibility_score = 0.5
        return part
    except asyncpg.UniqueViolationError:
        raise HTTPException(status_code=409, detail="Part with this article already exists.")
    except Exception as exc:
        logger.error("Create part error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to create part.")


@router.put("/{part_id}", response_model=PartResponse, summary="Update part (admin)")
async def update_part(
    body: Request,
    part_id: str,
    req: PartCreateRequest,
    token: str = Depends(require_auth),
) -> PartResponse:
    """Update an existing part (admin)."""
    import jwt
    from src.core.config import settings as app_settings
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    role = payload.get("role", "user")
    if role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required.")

    pool: Optional[asyncpg.Pool] = getattr(body.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        # Build dynamic update
        fields = []
        params = []
        idx = 1
        if req.brand is not None:
            fields.append(f"brand = ${idx}"); params.append(req.brand); idx += 1
        if req.article is not None:
            fields.append(f"article = ${idx}"); params.append(req.article); idx += 1
        if req.name is not None:
            fields.append(f"name = ${idx}"); params.append(req.name); idx += 1
        if req.description is not None:
            fields.append(f"description = ${idx}"); params.append(req.description); idx += 1
        if req.price is not None:
            fields.append(f"price = ${idx}"); params.append(req.price); idx += 1
        if req.original_price is not None:
            fields.append(f"original_price = ${idx}"); params.append(req.original_price); idx += 1
        if req.availability is not None:
            fields.append(f"availability = ${idx}"); params.append(req.availability); idx += 1
        if req.compatibility_json is not None:
            fields.append(f"compatibility_json = ${idx}"); params.append(json.dumps(req.compatibility_json)); idx += 1

        if not fields:
            return await get_part(body, part_id, token)

        fields.append(f"updated_at = ${idx}")
        params.append(datetime.now(timezone.utc).isoformat())
        params.append(part_id)

        set_clause = ", ".join(fields[:-1])
        sql = f"""
            UPDATE parts SET {set_clause}
            WHERE id = ${idx} AND is_active = true
            RETURNING id, brand, article, name, description, price, original_price,
                      availability, created_at, updated_at
        """
        row = await pool.fetchrow(sql, *params)
        if row is None:
            raise HTTPException(status_code=404, detail=f"Part not found: {part_id}")
        part = _row_to_part(row)
        part.compatibility_score = 0.5
        return part
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Update part error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to update part.")


@router.delete("/{part_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Soft-delete part (admin)")
async def delete_part(
    request: Request,
    part_id: str,
    token: str = Depends(require_auth),
) -> None:
    """Soft-delete a part (set is_active=false)."""
    import jwt
    from src.core.config import settings as app_settings
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    role = payload.get("role", "user")
    if role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required.")

    pool: Optional[asyncpg.Pool] = getattr(request.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        result = await pool.execute(
            "UPDATE parts SET is_active = false, updated_at = NOW() WHERE id = $1 AND is_active = true",
            part_id,
        )
        if result == "UPDATE 0":
            raise HTTPException(status_code=404, detail=f"Part not found: {part_id}")
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Delete part error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to delete part.")

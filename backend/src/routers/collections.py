"""Collections Router — DB-backed CRUD for saved collections.

Replaces in-memory storage with real PostgreSQL queries.
Uses the same DB access pattern as cars.py / diagnosis.py.

Endpoints:
  - GET  /api/v1/collections        — List all user collections
  - POST /api/v1/collections        — Create a new collection
  - PATCH /api/v1/collections/{id}  — Update collection (rename, edit parts)
  - GET  /api/v1/collections/{id}   — Get collection detail
  - DELETE /api/v1/collections/{id} — Delete a collection (permanent)
  - POST /api/v1/collections/{id}/restore — Restore a soft-deleted collection

All endpoints require Bearer JWT auth.
Ownership validation: users can only access their own collections.
"""

from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone
from typing import Any, Optional

import asyncpg
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from pydantic import BaseModel, Field

from src.routers.auth_utils import require_auth

logger = logging.getLogger(__name__)

router = APIRouter(tags=["collections"])


# ─── Pydantic Schemas ────────────────────────────────────────────────


class CollectionCreateRequest(BaseModel):
    """Request to create a collection."""
    name: str = Field(..., min_length=1, max_length=200, description="Collection name")
    car_id: Optional[str] = Field(None, description="Associated car UUID (optional)")
    parts: list[str] = Field(default_factory=list, description="Part IDs to save")


class CollectionItem(BaseModel):
    """Single part item stored in a collection (PartItem from contract)."""
    id: str = Field(..., description="Part ID")
    name: str = Field(..., description="Part name")
    article: str = Field(..., description="Article number")
    price_min: float = Field(..., description="Price in RUB")


class CollectionResponse(BaseModel):
    """Collection detail response (API Contract v1.2.1)."""
    id: str = Field(..., description="Collection UUID")
    name: str = Field(..., description="Collection name")
    car_id: Optional[str] = Field(None, description="Associated car UUID")
    parts_count: int = Field(..., ge=0, description="Number of items")
    parts: list[CollectionItem] = Field(default_factory=list, description="Saved parts")
    created_at: str = Field(..., description="Creation timestamp ISO-8601")


class CollectionListResponse(BaseModel):
    """Paginated collection list response."""
    items: list[CollectionResponse] = Field(default_factory=list)
    total: int = Field(ge=0, description="Total collections")
    page: int = Field(ge=1, description="Current page")
    page_size: int = Field(ge=1, le=100, description="Page size")


class CollectionUpdateRequest(BaseModel):
    """Request to update a collection (PATCH)."""
    name: Optional[str] = Field(None, min_length=1, max_length=200, description="New collection name")
    parts: Optional[list[str]] = Field(None, description="Updated part IDs list")


# ─── Helper: row to CollectionResponse ───────────────────────────────


def _row_to_collection(row: asyncpg.Record) -> CollectionResponse:
    """Convert a DB row to CollectionResponse."""
    parts_json = row.get("parts") or []
    parts_items = [
        CollectionItem(id=str(p["id"]), name=str(p.get("name", "")), article=str(p.get("article", "")), price_min=float(p.get("price_min", 0)))
        for p in parts_json
    ] if isinstance(parts_json, list) else []
    return CollectionResponse(
        id=str(row["id"]),
        name=row["name"],
        car_id=str(row["car_id"]) if row.get("car_id") else None,
        parts_count=len(parts_items),
        parts=parts_items,
        created_at=str(row["created_at"]),
    )


# ─── GET /collections ────────────────────────────────────────────────


@router.get("/collections", response_model=CollectionListResponse, summary="List collections")
async def list_collections(
    request: Request,
    token: str = Depends(require_auth),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Page size"),
) -> CollectionListResponse:
    """List all collections for the authenticated user."""
    import jwt
    from src.core.config import settings as app_settings
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    user_id = payload["sub"]

    pool: Optional[asyncpg.Pool] = getattr(request.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        offset = (page - 1) * page_size
        total = await pool.fetchval(
            "SELECT COUNT(*) FROM collections WHERE user_id = $1",
            user_id,
        )
        rows = await pool.fetch(
            """
            SELECT id, user_id, name, car_id, parts, created_at
            FROM collections WHERE user_id = $1
            ORDER BY created_at DESC OFFSET $2 LIMIT $3
            """,
            user_id, offset, page_size,
        )
        return CollectionListResponse(
            items=[_row_to_collection(row) for row in rows],
            total=int(total) if total else 0,
            page=page,
            page_size=page_size,
        )
    except Exception as exc:
        logger.error("List collections error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to list collections.")


# ─── POST /collections ───────────────────────────────────────────────


@router.post("/collections", response_model=CollectionResponse, status_code=status.HTTP_201_CREATED, summary="Create collection")
async def create_collection(
    body: Request,
    req: CollectionCreateRequest,
    token: str = Depends(require_auth),
) -> CollectionResponse:
    """Create a new collection for the authenticated user."""
    import jwt
    from src.core.config import settings as app_settings
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    user_id = payload["sub"]

    pool: Optional[asyncpg.Pool] = getattr(body.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        # Validate car_id belongs to user (if provided)
        if req.car_id:
            car_exists = await pool.fetchval(
                "SELECT 1 FROM cars WHERE id = $1 AND user_id = $2",
                req.car_id, user_id,
            )
            if not car_exists:
                raise HTTPException(status_code=404, detail=f"Car not found: {req.car_id}")

        # Convert part IDs to part items (stub names — real lookup in Sprint 6+)
        parts_items = [
            {"id": pid, "name": f"Part {pid}", "article": pid, "price_min": 0.0}
            for pid in req.parts
        ]

        collection_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc).isoformat()
        row = await pool.fetchrow(
            """
            INSERT INTO collections (id, user_id, name, car_id, parts, created_at)
            VALUES ($1, $2, $3, $4, $5, $6)
            RETURNING id, user_id, name, car_id, parts, created_at
            """,
            collection_id, user_id, req.name, req.car_id, parts_items, now,
        )
        return _row_to_collection(row)
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Create collection error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to create collection.")


# ─── GET /collections/{collection_id} ────────────────────────────────


@router.get("/collections/{collection_id}", response_model=CollectionResponse, summary="Get collection detail")
async def get_collection(
    request: Request,
    collection_id: str,
    token: str = Depends(require_auth),
) -> CollectionResponse:
    """Get a single collection by ID. Returns 404 if not found or not owned."""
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
            SELECT id, user_id, name, car_id, parts, created_at
            FROM collections WHERE id = $1 AND user_id = $2
            """,
            collection_id, user_id,
        )
        if row is None:
            raise HTTPException(status_code=404, detail=f"Collection not found: {collection_id}")
        return _row_to_collection(row)
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Get collection error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to get collection.")


# ─── DELETE /collections/{collection_id} ─────────────────────────────


@router.delete("/collections/{collection_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete collection")
async def delete_collection(
    request: Request,
    collection_id: str,
    token: str = Depends(require_auth),
) -> None:
    """Delete a collection by ID. Returns 204 on success, 404 if not found."""
    import jwt
    from src.core.config import settings as app_settings
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    user_id = payload["sub"]

    pool: Optional[asyncpg.Pool] = getattr(request.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        result = await pool.execute(
            "DELETE FROM collections WHERE id = $1 AND user_id = $2",
            collection_id, user_id,
        )
        if result == "DELETE 0":
            raise HTTPException(status_code=404, detail=f"Collection not found: {collection_id}")
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Delete collection error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to delete collection.")


# ─── PATCH /collections/{collection_id} ──────────────────────────────


@router.patch("/collections/{collection_id}", response_model=CollectionResponse, summary="Update collection")
async def update_collection(
    request: Request,
    collection_id: str,
    body: CollectionUpdateRequest,
    token: str = Depends(require_auth),
) -> CollectionResponse:
    """Update a collection (rename, edit parts). Partial update supported.
    Returns 404 if not found or not owned."""
    import jwt
    from src.core.config import settings as app_settings
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    user_id = payload["sub"]

    pool: Optional[asyncpg.Pool] = getattr(request.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        # Check collection exists and belongs to user
        existing = await pool.fetchrow(
            """
            SELECT id, name, car_id, parts, created_at
            FROM collections WHERE id = $1 AND user_id = $2
            """,
            collection_id, user_id,
        )
        if existing is None:
            raise HTTPException(status_code=404, detail=f"Collection not found: {collection_id}")

        # Build dynamic update query
        updates = []
        params = []
        idx = 1
        if body.name is not None:
            updates.append(f"name = ${idx}")
            params.append(body.name)
            idx += 1
        if body.parts is not None:
            updates.append(f"parts = ${idx}")
            parts_items = [
                {"id": pid, "name": f"Part {pid}", "article": pid, "price_min": 0.0}
                for pid in body.parts
            ]
            params.append(parts_items)
            idx += 1
        if body.car_id is not None:
            # Validate car_id belongs to user
            car_exists = await pool.fetchval(
                "SELECT 1 FROM cars WHERE id = $1 AND user_id = $2",
                body.car_id, user_id,
            )
            if not car_exists:
                raise HTTPException(status_code=404, detail=f"Car not found: {body.car_id}")
            updates.append(f"car_id = ${idx}")
            params.append(body.car_id)
            idx += 1

        if not updates:
            # No fields to update — return existing
            return _row_to_collection(existing)

        updates_str = ", ".join(updates)
        row = await pool.fetchrow(
            f"""
            UPDATE collections
            SET {updates_str}
            WHERE id = ${idx} AND user_id = ${idx + 1}
            RETURNING id, user_id, name, car_id, parts, created_at
            """,
            *params, collection_id, user_id,
        )
        return _row_to_collection(row)
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Update collection error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to update collection.")


# ─── POST /collections/{collection_id}/restore ───────────────────────


@router.post("/collections/{collection_id}/restore", response_model=CollectionResponse, summary="Restore soft-deleted collection")
async def restore_collection(
    request: Request,
    collection_id: str,
    token: str = Depends(require_auth),
) -> CollectionResponse:
    """Restore a soft-deleted collection (unmark deleted_at as NULL).
    Returns 404 if collection not found or not owned."""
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
            UPDATE collections
            SET deleted_at = NULL
            WHERE id = $1 AND user_id = $2 AND deleted_at IS NOT NULL
            RETURNING id, user_id, name, car_id, parts, created_at
            """,
            collection_id, user_id,
        )
        if row is None:
            raise HTTPException(status_code=404, detail=f"Collection not found or not soft-deleted: {collection_id}")
        return _row_to_collection(row)
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Restore collection error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to restore collection.")

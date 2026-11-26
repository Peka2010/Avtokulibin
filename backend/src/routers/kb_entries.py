"""KB Entries Router — DB-backed CRUD for knowledge base entries.

Replaces in-memory storage with real PostgreSQL queries.

Endpoints:
  - GET    /api/v1/kb/entries              — List entries (with filters)
  - POST   /api/v1/kb/entries              — Create entry
  - GET    /api/v1/kb/entries/{id}         — Get entry detail
  - PUT    /api/v1/kb/entries/{id}         — Update entry
  - DELETE /api/v1/kb/entries/{id}         — Soft delete (admin)

All endpoints require Bearer JWT auth.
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
from src.routers.kb_models import KBReviewRequest, KBReviewResponse

logger = logging.getLogger(__name__)

router = APIRouter(tags=["kb"])


# ─── Enums (inline — match kb_models) ──────────────────────────────


class KB_CATEGORY:
    DIAGNOSIS_GUIDE = "diagnosis_guide"
    PARTS_CATALOG = "parts_catalog"
    REPAIR_MANUAL = "repair_manual"
    TROUBLESHOOTING = "troubleshooting"


class KB_STATUS:
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"
    DELETED = "deleted"


# ─── Pydantic Schemas ────────────────────────────────────────────────


class KBEntryCreateRequest(BaseModel):
    """Request to create a KB entry."""
    title: str = Field(..., min_length=1, max_length=500, description="Entry title")
    content: str = Field(..., min_length=10, description="Entry content")
    category: str = Field(..., description="diagnosis_guide/parts_catalog/repair_manual/troubleshooting")
    car_compatibility_json: Optional[str] = Field(None, description="JSON string for car compatibility")


class KBEntryUpdateRequest(BaseModel):
    """Request to update a KB entry."""
    title: Optional[str] = Field(None, min_length=1, max_length=500)
    content: Optional[str] = Field(None, min_length=10)
    category: Optional[str] = None
    car_compatibility_json: Optional[str] = None
    status: Optional[str] = None


class KBEntryResponse(BaseModel):
    """KB entry detail response."""
    id: str
    title: str
    content: str
    category: str
    car_compatibility_json: Optional[str] = None
    relevance_score: Optional[float] = None
    status: str
    created_by: Optional[str] = None
    created_at: str
    updated_at: str


class KBEntryListResponse(BaseModel):
    """Paginated KB entry list."""
    items: list[KBEntryResponse]
    total: int
    page: int
    page_size: int


# ─── Helper: row to KBEntryResponse ─────────────────────────────────


def _row_to_kb_entry(row: asyncpg.Record) -> KBEntryResponse:
    """Convert a DB row to KBEntryResponse."""
    return KBEntryResponse(
        id=str(row["id"]),
        title=row["title"],
        content=row["content"],
        category=row["category"],
        car_compatibility_json=str(row["car_compatibility_json"]) if row.get("car_compatibility_json") else None,
        relevance_score=float(row["relevance_score"]) if row.get("relevance_score") else None,
        status=row["status"],
        created_by=str(row["created_by"]) if row.get("created_by") else None,
        created_at=str(row["created_at"]),
        updated_at=str(row["updated_at"]),
        reviewed_by=str(row["reviewed_by"]) if row.get("reviewed_by") else None,
        reviewed_at=str(row["reviewed_at"]) if row.get("reviewed_at") else None,
        review_comment=row.get("review_comment"),
    )


# ─── GET /kb/entries ────────────────────────────────────────────────


@router.get("/kb/entries", response_model=KBEntryListResponse, summary="List KB entries")
async def list_kb_entries(
    request: Request,
    token: str = Depends(require_auth),
    category: Optional[str] = Query(None, description="Filter by category"),
    status_filter: Optional[str] = Query(None, alias="status", description="Filter by status"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Page size"),
) -> KBEntryListResponse:
    """List all KB entries with optional filters."""
    import jwt
    from src.core.config import settings as app_settings
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    user_id = payload["sub"]

    pool: Optional[asyncpg.Pool] = getattr(request.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        # Build WHERE clause dynamically
        conditions = ["user_id = $1"]
        params: list[Any] = [user_id]
        idx = 2

        if category:
            conditions.append(f"category = ${idx}")
            params.append(category)
            idx += 1
        if status_filter:
            conditions.append(f"status = ${idx}")
            params.append(status_filter)
            idx += 1

        where_clause = " AND ".join(conditions)

        total = await pool.fetchval(
            f"SELECT COUNT(*) FROM kb_entries WHERE {where_clause}",
            *params,
        )
        offset = (page - 1) * page_size
        rows = await pool.fetch(
            f"""
            SELECT id, title, content, category, car_compatibility_json,
                   relevance_score, status, created_by, created_at, updated_at,
                   reviewed_by, reviewed_at, review_comment
            FROM kb_entries WHERE {where_clause}
            ORDER BY updated_at DESC OFFSET $1 LIMIT $2
            """,
            *params, offset, page_size,
        )
        return KBEntryListResponse(
            items=[_row_to_kb_entry(row) for row in rows],
            total=int(total) if total else 0,
            page=page,
            page_size=page_size,
        )
    except Exception as exc:
        logger.error("List KB entries error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to list KB entries.")


# ─── POST /kb/entries ───────────────────────────────────────────────


@router.post("/kb/entries", response_model=KBEntryResponse, status_code=status.HTTP_201_CREATED, summary="Create KB entry")
async def create_kb_entry(
    body: Request,
    req: KBEntryCreateRequest,
    token: str = Depends(require_auth),
) -> KBEntryResponse:
    """Create a new KB entry."""
    import jwt
    from src.core.config import settings as app_settings
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    user_id = payload["sub"]

    pool: Optional[asyncpg.Pool] = getattr(body.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        entry_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc).isoformat()
        row = await pool.fetchrow(
            """
            INSERT INTO kb_entries (id, user_id, title, content, category,
                                    car_compatibility_json, status, created_by, created_at, updated_at)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
            RETURNING id, title, content, category, car_compatibility_json,
                      relevance_score, status, created_by, created_at, updated_at,
                      reviewed_by, reviewed_at, review_comment
            """,
            entry_id, user_id, req.title, req.content, req.category,
            req.car_compatibility_json, KB_STATUS.DRAFT, user_id, now, now,
        )
        # Invalidate KB cache (non-blocking)
        try:
            from src.services.redis_kb_cache import invalidate_on_kb_change
            await invalidate_on_kb_change()
        except Exception:
            pass  # Cache invalidation failure is non-critical
        return _row_to_kb_entry(row)
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Create KB entry error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to create KB entry.")


# ─── GET /kb/entries/{entry_id} ─────────────────────────────────────


@router.get("/kb/entries/{entry_id}", response_model=KBEntryResponse, summary="Get KB entry")
async def get_kb_entry(
    request: Request,
    entry_id: str,
    token: str = Depends(require_auth),
) -> KBEntryResponse:
    """Get a single KB entry by ID. Returns 404 if not found."""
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
            SELECT id, title, content, category, car_compatibility_json,
                   relevance_score, status, created_by, created_at, updated_at,
                   reviewed_by, reviewed_at, review_comment
            FROM kb_entries WHERE id = $1 AND status != $2
            """,
            entry_id, KB_STATUS.DELETED,
        )
        if row is None:
            raise HTTPException(status_code=404, detail=f"KB entry not found: {entry_id}")
        return _row_to_kb_entry(row)
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Get KB entry error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to get KB entry.")


# ─── PUT /kb/entries/{entry_id} ─────────────────────────────────────


@router.put("/kb/entries/{entry_id}", response_model=KBEntryResponse, summary="Update KB entry")
async def update_kb_entry(
    body: Request,
    entry_id: str,
    req: KBEntryUpdateRequest,
    token: str = Depends(require_auth),
) -> KBEntryResponse:
    """Update a KB entry. Only provided fields are updated."""
    import jwt
    from src.core.config import settings as app_settings
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    user_id = payload["sub"]

    pool: Optional[asyncpg.Pool] = getattr(body.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        # Build dynamic update
        fields = []
        params = []
        idx = 1

        if req.title is not None:
            fields.append(f"title = ${idx}"); params.append(req.title); idx += 1
        if req.content is not None:
            fields.append(f"content = ${idx}"); params.append(req.content); idx += 1
        if req.category is not None:
            fields.append(f"category = ${idx}"); params.append(req.category); idx += 1
        if req.car_compatibility_json is not None:
            fields.append(f"car_compatibility_json = ${idx}"); params.append(req.car_compatibility_json); idx += 1
        if req.status is not None:
            fields.append(f"status = ${idx}"); params.append(req.status); idx += 1

        if not fields:
            # Nothing to update — return existing
            return await get_kb_entry(body, entry_id, token)

        fields.append(f"updated_at = ${idx}")
        params.append(datetime.now(timezone.utc).isoformat())
        params.append(entry_id)

        set_clause = ", ".join(fields[:-1])
        sql = f"""
            UPDATE kb_entries SET {set_clause}
            WHERE id = ${idx} AND status != $2
            RETURNING id, title, content, category, car_compatibility_json,
                      relevance_score, status, created_by, created_at, updated_at,
                      reviewed_by, reviewed_at, review_comment
        """

        row = await pool.fetchrow(sql, *params)
        if row is None:
            raise HTTPException(status_code=404, detail=f"KB entry not found: {entry_id}")

        # Invalidate cache on update
        try:
            from src.services.redis_kb_cache import invalidate_on_kb_change
            await invalidate_on_kb_change()
        except Exception:
            pass

        return _row_to_kb_entry(row)
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Update KB entry error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to update KB entry.")


# ─── DELETE /kb/entries/{entry_id} ──────────────────────────────────


@router.delete("/kb/entries/{entry_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete KB entry")
async def delete_kb_entry(
    request: Request,
    entry_id: str,
    token: str = Depends(require_auth),
) -> None:
    """Soft-delete a KB entry (sets status=deleted, removes content)."""
    import jwt
    from src.core.config import settings as app_settings
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    user_id = payload["sub"]

    pool: Optional[asyncpg.Pool] = getattr(request.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        now = datetime.now(timezone.utc).isoformat()
        result = await pool.execute(
            """
            UPDATE kb_entries SET status = $1, content = '', updated_at = $2
            WHERE id = $3 AND status != $4
            """,
            KB_STATUS.DELETED, now, entry_id, KB_STATUS.DELETED,
        )
        if result == "UPDATE 0":
            raise HTTPException(status_code=404, detail=f"KB entry not found: {entry_id}")

        # Invalidate cache
        try:
            from src.services.redis_kb_cache import invalidate_on_kb_change
            await invalidate_on_kb_change()
        except Exception:
            pass
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Delete KB entry error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to delete KB entry.")


# ─── POST /kb/entries/{entry_id}/review ──────────────────────────────


@router.post("/kb/entries/{entry_id}/review", response_model=KBReviewResponse, summary="Submit/approve/reject KB entry")
async def review_kb_entry(
    request: Request,
    entry_id: str,
    review_req: KBReviewRequest,
    token: str = Depends(require_auth),
) -> KBReviewResponse:
    """Moderation endpoint for KB entry workflow.
    
    Actions:
    - 'submit': DRAFT → REVIEWING (creator submits for review)
    - 'approve': REVIEWING → PUBLISHED (admin approves)
    - 'reject': REVIEWING → REJECTED (admin rejects with comment)
    """
    import jwt
    from src.core.config import settings as app_settings
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    user_id = payload["sub"]

    pool: Optional[asyncpg.Pool] = getattr(request.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        # Get current entry
        current = await pool.fetchrow(
            "SELECT id, title, status, content FROM kb_entries WHERE id = $1",
            entry_id,
        )
        if current is None:
            raise HTTPException(status_code=404, detail=f"KB entry not found: {entry_id}")

        current_status = current["status"]
        action = review_req.action
        now = datetime.now(timezone.utc).isoformat()

        # Validate state transitions
        if action == "submit":
            if current_status != KB_STATUS.DRAFT:
                raise HTTPException(status_code=400, detail=f"Can only submit DRAFT entries. Current: {current_status}")
            new_status = KB_STATUS.REVIEWING
        elif action == "approve":
            if current_status != KB_STATUS.REVIEWING:
                raise HTTPException(status_code=400, detail=f"Can only approve REVIEWING entries. Current: {current_status}")
            new_status = KB_STATUS.PUBLISHED
            # Publish content
            await pool.execute(
                "UPDATE kb_entries SET status = $1, updated_at = $2, reviewed_by = $3, reviewed_at = $4, review_comment = $5 WHERE id = $6",
                new_status, now, user_id, now, review_req.comment, entry_id,
            )
        elif action == "reject":
            if current_status != KB_STATUS.REVIEWING:
                raise HTTPException(status_code=400, detail=f"Can only reject REVIEWING entries. Current: {current_status}")
            if not review_req.comment or not review_req.comment.strip():
                raise HTTPException(status_code=400, detail="Comment is required for reject action")
            new_status = KB_STATUS.REJECTED
            await pool.execute(
                "UPDATE kb_entries SET status = $1, updated_at = $2, reviewed_by = $3, reviewed_at = $4, review_comment = $5 WHERE id = $6",
                new_status, now, user_id, now, review_req.comment, entry_id,
            )

        # Get updated entry
        updated = await pool.fetchrow(
            "SELECT id, title, status, created_at, updated_at, reviewed_by FROM kb_entries WHERE id = $1",
            entry_id,
        )

        # Invalidate cache
        try:
            from src.services.redis_kb_cache import invalidate_on_kb_change
            await invalidate_on_kb_change()
        except Exception:
            pass

        return KBReviewResponse(
            id=str(updated["id"]),
            title=str(updated["title"]),
            status=updated["status"],
            reviewed_by=str(updated["reviewed_by"]) if updated.get("reviewed_by") else None,
            reviewed_at=updated.get("reviewed_at"),
            comment=review_req.comment,
        )
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("KB review error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to process review.")

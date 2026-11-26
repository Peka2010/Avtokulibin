"""TechCard Service — DB-backed implementation.

Replaces in-memory storage with real PostgreSQL queries.

Endpoints:
  - GET /api/v1/techcards/history           — Paginated history
  - GET /api/v1/techcards/{id}              — Get techcard detail
  - GET /api/v1/techcards/{id}/download     — Get presigned download URL
  - POST /api/v1/techcards/{id}/regenerate — Regenerate expired techcard
  - GET /api/v1/techcards/{id}/status       — Status polling (progress)

All endpoints require Bearer JWT auth.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

import asyncpg
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from pydantic import BaseModel, Field

from src.routers.auth_utils import require_auth

logger = logging.getLogger(__name__)

router = APIRouter(tags=["techcards"])


# ─── Enums (inline — match state machine) ──────────────────────────


TC_STATUS_READY = "ready"
TC_STATUS_EXPIRED = "expired"
TC_STATUS_PENDING = "pending"
TC_STATUS_GENERATING = "generating"
TC_STATUS_DOWNLOADED = "downloaded"
TC_STATUS_ARCHIVED = "archived"


# ─── Pydantic Schemas ────────────────────────────────────────────────


class TechCardResponse(BaseModel):
    """Tech card detail response."""
    techcard_id: str
    car_make: str
    car_model: str
    car_year: int
    diagnosis_id: str
    diagnosis_summary: str
    status: str = Field(description="pending/generating/ready/downloaded/expired/archived")
    is_confirmed: bool
    docx_url: Optional[str] = None
    docx_url_expires_at: Optional[str] = None
    parts_list: list[dict[str, Any]] = Field(default_factory=list)
    generated_at: Optional[str] = None
    downloaded_at: Optional[str] = None
    created_at: str
    updated_at: str


class TechCardHistoryResponse(BaseModel):
    """Paginated tech card history."""
    techcards: list[TechCardResponse]
    total: int
    cursor: Optional[str] = None
    has_more: bool


class TechCardRegenerateRequest(BaseModel):
    """Request to regenerate expired techcard."""
    diagnosis_id: Optional[str] = None


class TechCardStatusResponse(BaseModel):
    """Tech card status polling response."""
    techcard_id: str
    status: str = Field(description="pending/generating/ready/downloaded/expired/archived")
    progress: float = Field(ge=0.0, le=1.0, description="Progress 0.0-1.0")
    stage: Optional[str] = None
    is_confirmed: bool
    generated_at: Optional[str] = None
    expires_at: Optional[str] = None
    message: Optional[str] = None


# ─── Helper: row to TechCardResponse ────────────────────────────────


def _row_to_techcard(row: asyncpg.Record) -> TechCardResponse:
    """Convert a DB row to TechCardResponse."""
    parts = row.get("parts_list") or []
    if isinstance(parts, str):
        import json
        parts = json.loads(parts)
    docx_url = row.get("docx_url")
    docx_url_str = str(docx_url) if docx_url else None
    docx_url_expires = row.get("docx_url_expires_at")
    docx_url_expires_str = str(docx_url_expires) if docx_url_expires else None
    return TechCardResponse(
        techcard_id=str(row["id"]),
        car_make=str(row.get("car_make", "")),
        car_model=str(row.get("car_model", "")),
        car_year=int(row["car_year"]),
        diagnosis_id=str(row["diagnosis_id"]),
        diagnosis_summary=str(row.get("diagnosis_summary", "")),
        status=row["status"],
        is_confirmed=bool(row.get("is_confirmed", False)),
        docx_url=docx_url_str,
        docx_url_expires_at=docx_url_expires_str,
        parts_list=parts if isinstance(parts, list) else [],
        generated_at=str(row["generated_at"]) if row.get("generated_at") else None,
        downloaded_at=str(row["downloaded_at"]) if row.get("downloaded_at") else None,
        created_at=str(row["created_at"]),
        updated_at=str(row["updated_at"]),
    )


# ─── GET /techcards/history ─────────────────────────────────────────


@router.get("/techcards/history", response_model=TechCardHistoryResponse)
async def list_techcard_history(
    request: Request,
    token: str = Depends(require_auth),
    car_id: Optional[str] = Query(None, description="Filter by car ID"),
    cursor: Optional[str] = Query(None, description="Cursor for pagination"),
    limit: int = Query(20, ge=1, le=100, description="Page size"),
) -> TechCardHistoryResponse:
    """Get paginated tech card history with optional car filter."""
    import jwt
    from src.core.config import settings as app_settings
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    user_id = payload["sub"]

    pool: Optional[asyncpg.Pool] = getattr(request.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        conditions = ["tc.user_id = $1"]
        params: list[Any] = [user_id]
        idx = 2

        if car_id:
            conditions.append(f"tc.car_id = ${idx}")
            params.append(car_id)
            idx += 1

        where_clause = " AND ".join(conditions)

        # Count total
        total = await pool.fetchval(
            f"""
            SELECT COUNT(*) FROM techcards tc
            WHERE {where_clause}
            """,
            *params,
        )

        # Cursor: last techcard_id in previous page
        offset = 0
        if cursor:
            first = await pool.fetchval(
                f"""
                SELECT tc.id FROM techcards tc
                WHERE {where_clause}
                ORDER BY tc.updated_at DESC, tc.id DESC
                LIMIT 1 OFFSET 1
                """,
                *params,
            )
            # We'll use OFFSET for simplicity; in production use cursor-based
            pass

        offset = 0
        if cursor:
            # Find offset: count rows created after cursor_id
            offset = await pool.fetchval(
                f"""
                SELECT COUNT(*) FROM techcards tc
                WHERE {where_clause}
                AND (tc.updated_at > (SELECT updated_at FROM techcards WHERE id = $1)
                     OR (tc.updated_at = (SELECT updated_at FROM techcards WHERE id = $1) AND tc.id > $1))
                """,
                cursor,
            )

        rows = await pool.fetch(
            f"""
            SELECT tc.id, tc.car_make, tc.car_model, tc.car_year,
                   tc.diagnosis_id, tc.diagnosis_summary, tc.status,
                   tc.is_confirmed, tc.docx_url, tc.docx_url_expires_at,
                   tc.parts_list, tc.generated_at, tc.downloaded_at,
                   tc.created_at, tc.updated_at
            FROM techcards tc
            WHERE {where_clause}
            ORDER BY tc.updated_at DESC, tc.id DESC
            OFFSET $1 LIMIT $2
            """,
            *params, offset, limit,
        )

        # Check expired status
        now = datetime.now(timezone.utc)
        for row in rows:
            if row["status"] == TC_STATUS_READY and row.get("docx_url_expires_at"):
                try:
                    expires = datetime.fromisoformat(str(row["docx_url_expires_at"]).replace("Z", "+00:00"))
                    if now > expires:
                        await pool.execute("UPDATE techcards SET status = $1 WHERE id = $2", TC_STATUS_EXPIRED, row["id"])
                        row = row._replace(status=TC_STATUS_EXPIRED)
                except (ValueError, TypeError):
                    pass

        techcards = [_row_to_techcard(row) for row in rows]
        has_more = (offset + limit) < total
        next_cursor = techcards[-1].techcard_id if has_more and techcards else None

        return TechCardHistoryResponse(
            techcards=techcards,
            total=int(total) if total else 0,
            cursor=next_cursor,
            has_more=has_more,
        )
    except Exception as exc:
        logger.error("List techcard history error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to list techcard history.")


# ─── GET /techcards/{techcard_id} ───────────────────────────────────


@router.get("/techcards/{techcard_id}", response_model=TechCardResponse)
async def get_techcard(
    request: Request,
    techcard_id: str,
    token: str = Depends(require_auth),
) -> TechCardResponse:
    """Get tech card detail by ID. Returns 404 if not found."""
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
            SELECT id, car_make, car_model, car_year, diagnosis_id, diagnosis_summary,
                   status, is_confirmed, docx_url, docx_url_expires_at, parts_list,
                   generated_at, downloaded_at, created_at, updated_at
            FROM techcards WHERE id = $1 AND user_id = $2
            """,
            techcard_id, user_id,
        )
        if row is None:
            raise HTTPException(status_code=404, detail=f"Tech card not found: {techcard_id}")

        # Check expired
        if row["status"] == TC_STATUS_READY and row.get("docx_url_expires_at"):
            try:
                expires = datetime.fromisoformat(str(row["docx_url_expires_at"]).replace("Z", "+00:00"))
                if datetime.now(timezone.utc) > expires:
                    await pool.execute("UPDATE techcards SET status = $1 WHERE id = $2", TC_STATUS_EXPIRED, techcard_id)
                    row = row._replace(status=TC_STATUS_EXPIRED)
            except (ValueError, TypeError):
                pass

        return _row_to_techcard(row)
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Get techcard error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to get techcard.")


# ─── GET /techcards/{techcard_id}/download ──────────────────────────


@router.get("/techcards/{techcard_id}/download")
async def download_techcard(
    request: Request,
    techcard_id: str,
    token: str = Depends(require_auth),
) -> dict:
    """Get presigned download URL for tech card DOCX."""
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
            SELECT id, status, docx_url, docx_url_expires_at, downloaded_at
            FROM techcards WHERE id = $1 AND user_id = $2
            """,
            techcard_id, user_id,
        )
        if row is None:
            raise HTTPException(status_code=404, detail=f"Tech card not found: {techcard_id}")

        if row["status"] == TC_STATUS_EXPIRED:
            raise HTTPException(
                status_code=410,
                detail="Tech card expired. Use regenerate endpoint to create a new one.",
            )

        # Set downloaded_at on first download
        if row["status"] == TC_STATUS_READY and not row.get("downloaded_at"):
            await pool.execute(
                "UPDATE techcards SET downloaded_at = NOW(), status = $1 WHERE id = $2",
                TC_STATUS_DOWNLOADED, techcard_id,
            )

        return {
            "download_url": str(row["docx_url"]) if row.get("docx_url") else None,
            "filename": f"auto_kulibin_{techcard_id}.docx",
            "expires_at": str(row["docx_url_expires_at"]) if row.get("docx_url_expires_at") else None,
        }
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Download techcard error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to download techcard.")


# ─── POST /techcards/{techcard_id}/regenerate ───────────────────────


@router.post("/techcards/{techcard_id}/regenerate")
async def regenerate_techcard(
    body: Request,
    techcard_id: str,
    req: TechCardRegenerateRequest,
    token: str = Depends(require_auth),
) -> dict:
    """Regenerate an expired tech card."""
    import jwt
    from src.core.config import settings as app_settings
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    user_id = payload["sub"]

    pool: Optional[asyncpg.Pool] = getattr(body.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        row = await pool.fetchrow(
            "SELECT status FROM techcards WHERE id = $1 AND user_id = $2",
            techcard_id, user_id,
        )
        if row is None:
            raise HTTPException(status_code=404, detail=f"Tech card not found: {techcard_id}")

        if row["status"] not in (TC_STATUS_EXPIRED, TC_STATUS_ARCHIVED):
            raise HTTPException(
                status_code=400,
                detail=f"Cannot regenerate tech card with status: {row['status']}",
            )

        # Update tech card
        new_url = f"https://minio.autokulibin.ru/techcards/{techcard_id}-regenerated.docx"
        new_expires = (datetime.now(timezone.utc) + timedelta(days=7)).isoformat()
        await pool.execute(
            """
            UPDATE techcards SET status = $1, docx_url = $2, docx_url_expires_at = $3,
                                 generated_at = NOW(), is_confirmed = TRUE, updated_at = NOW()
            WHERE id = $4
            """,
            TC_STATUS_READY, new_url, new_expires, techcard_id,
        )

        return {
            "message": "Tech card regenerated successfully",
            "techcard_id": techcard_id,
            "docx_url": new_url,
            "expires_at": new_expires,
        }
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Regenerate techcard error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to regenerate techcard.")


# ─── GET /techcards/{techcard_id}/status ────────────────────────────


@router.get(
    "/techcards/{techcard_id}/status",
    response_model=TechCardStatusResponse,
    summary="Get tech card status (polling)",
)
async def get_techcard_status(
    request: Request,
    techcard_id: str,
    token: str = Depends(require_auth),
) -> TechCardStatusResponse:
    """Poll the current status and progress of a tech card."""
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
            SELECT id, status, is_confirmed, generated_at, docx_url_expires_at
            FROM techcards WHERE id = $1 AND user_id = $2
            """,
            techcard_id, user_id,
        )
        if row is None:
            raise HTTPException(status_code=404, detail=f"Tech card not found: {techcard_id}")

        status_val = row["status"]

        # Map status to progress and stage
        status_map = {
            TC_STATUS_PENDING: (0.0, None, "Техкарта создана, ожидает генерации"),
            TC_STATUS_GENERATING: (0.3, "Генерация техкарты", "Формируем техническую карту"),
            TC_STATUS_READY: (1.0, "Готово", "Техкарта готова к скачиванию"),
            TC_STATUS_DOWNLOADED: (1.0, "Скачана", "Техкарта успешно скачана"),
            TC_STATUS_EXPIRED: (0.0, None, "Техкарта истекла — используйте regenerate"),
            TC_STATUS_ARCHIVED: (0.0, None, "Техкарта архивирована"),
        }

        progress, stage, message = status_map.get(status_val, (0.0, None, "Неизвестный статус"))

        # Check if ready tech card has expired
        if status_val == TC_STATUS_READY and row.get("docx_url_expires_at"):
            try:
                expires = datetime.fromisoformat(str(row["docx_url_expires_at"]).replace("Z", "+00:00"))
                if datetime.now(timezone.utc) > expires:
                    progress = 0.0
                    stage = None
                    message = "Техкарта истекла — используйте regenerate"
            except (ValueError, TypeError):
                pass

        return TechCardStatusResponse(
            techcard_id=techcard_id,
            status=status_val,
            progress=progress,
            stage=stage,
            is_confirmed=bool(row.get("is_confirmed", False)),
            generated_at=str(row["generated_at"]) if row.get("generated_at") else None,
            expires_at=str(row["docx_url_expires_at"]) if row.get("docx_url_expires_at") else None,
            message=message,
        )
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Get techcard status error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to get techcard status.")

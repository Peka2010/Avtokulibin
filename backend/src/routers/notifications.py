"""Notifications Router — CRUD + send endpoints.

Endpoints:
  - POST /api/v1/notifications/send      — Send a notification (in-memory + Redis push)
  - GET  /api/v1/notifications           — List user's notifications (paginated, filterable)
  - GET  /api/v1/notifications/{id}      — Get notification detail
  - PUT  /api/v1/notifications/{id}/read — Mark as read
  - PUT  /api/v1/notifications/read-all   — Mark all as read
  - DELETE /api/v1/notifications/{id}    — Delete notification
  - GET  /api/v1/notifications/unread-count — Unread count

All endpoints require Bearer JWT auth.
"""

from __future__ import annotations

import asyncio
import json
import logging
from datetime import datetime, timezone
from typing import Optional

import asyncpg
from fastapi import APIRouter, HTTPException, Query, Request, status
from pydantic import BaseModel, Field

from src.routers.auth_utils import require_auth

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Notifications"])


# ─── Pydantic Schemas ────────────────────────────────────────────────


class NotificationSendRequest(BaseModel):
    """Request to send a notification."""
    user_id: str = Field(..., description="Target user UUID")
    type: str = Field(default="system", pattern="^(system|diagnosis|collection|part|promo)$")
    title: str = Field(..., max_length=200)
    body: str = Field(..., max_length=2000)
    scheduled_at: Optional[datetime] = Field(None, description="Schedule for later delivery")


class NotificationResponse(BaseModel):
    """Single notification response."""
    id: str
    user_id: str
    type: str
    title: str
    body: str
    read: bool
    status: str
    scheduled_at: Optional[datetime] = None
    sent_at: Optional[datetime] = None
    created_at: datetime


class NotificationListResponse(BaseModel):
    """Paginated notification list."""
    items: list[NotificationResponse]
    total: int
    page: int
    page_size: int


class UnreadCountResponse(BaseModel):
    """Unread notification count."""
    unread_count: int = Field(..., ge=0)


class NotificationMarkReadRequest(BaseModel):
    """Mark notification as read."""
    notification_id: str


# ─── Helper: get DB pool from request ────────────────────────────────


def _get_pool(request: Request) -> Optional[asyncpg.Pool]:
    pool = getattr(request.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")
    return pool


def _get_redis(request: Request):
    redis = getattr(request.app.state, "redis", None)
    if not redis:
        logger.warning("Redis not available, skipping real-time push")
    return redis


def _notify_realtime(redis, user_id: str, notif_data: dict):
    """Push notification to user via Redis pub/sub (for real-time clients)."""
    if not redis or not redis.client:
        return
    try:
        redis.client.publish(
            f"user:{user_id}:notifications",
            json.dumps(notif_data)
        )
    except Exception as exc:
        logger.error("Redis push failed: %s", exc)


# ─── POST /notifications/send ────────────────────────────────────────


@router.post("/notifications/send", response_model=NotificationResponse, status_code=201)
async def send_notification(
    request: Request,
    payload: NotificationSendRequest,
    token_data: dict = Depends(require_auth),
) -> NotificationResponse:
    """Send a notification to a user.

    Creates notification record (pending/sent) and pushes to Redis for real-time delivery.
    Supports immediate or scheduled delivery.
    """
    pool = _get_pool(request)
    redis = _get_redis(request)

    try:
        now = datetime.now(timezone.utc)
        status_val = "sent" if payload.scheduled_at is None else "pending"
        sent_at = now if payload.scheduled_at is None else None

        result = await pool.fetchrow(
            """
            INSERT INTO notifications (user_id, type, title, body, status, scheduled_at, sent_at, created_at, updated_at)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
            RETURNING id, user_id, type, title, body, read, status, scheduled_at, sent_at, created_at
            """,
            payload.user_id,
            payload.type,
            payload.title,
            payload.body,
            status_val,
            payload.scheduled_at,
            sent_at,
            now,
            now,
        )

        if not result:
            raise HTTPException(status_code=500, detail="Failed to create notification.")

        notif_data = {
            "id": str(result["id"]),
            "user_id": str(result["user_id"]),
            "type": result["type"],
            "title": result["title"],
            "body": result["body"],
            "read": bool(result["read"]),
            "status": result["status"],
            "scheduled_at": result["scheduled_at"].isoformat() if result["scheduled_at"] else None,
            "sent_at": result["sent_at"].isoformat() if result["sent_at"] else None,
            "created_at": result["created_at"].isoformat(),
        }

        # Push to Redis for real-time clients
        _notify_realtime(redis, str(result["user_id"]), notif_data)

        return NotificationResponse(
            id=str(result["id"]),
            user_id=str(result["user_id"]),
            type=result["type"],
            title=result["title"],
            body=result["body"],
            read=bool(result["read"]),
            status=result["status"],
            scheduled_at=result["scheduled_at"],
            sent_at=result["sent_at"],
            created_at=result["created_at"],
        )

    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Send notification error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to send notification.")


# ─── GET /notifications ─────────────────────────────────────────────


@router.get("/notifications", response_model=NotificationListResponse)
async def list_notifications(
    request: Request,
    token_data: dict = Depends(require_auth),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    read_only: Optional[bool] = Query(None, description="Filter by read status"),
    type_filter: Optional[str] = Query(None, description="Filter by notification type"),
) -> NotificationListResponse:
    """List user's notifications (paginated)."""
    pool = _get_pool(request)
    user_id = token_data["user_id"]
    offset = (page - 1) * page_size

    try:
        # Build query with optional filters
        where_clauses = ["user_id = $1"]
        params: list = [user_id]
        param_idx = 2

        if read_only is not None:
            where_clauses.append(f"read = ${param_idx}")
            params.append(read_only)
            param_idx += 1

        if type_filter:
            where_clauses.append(f"type = ${param_idx}")
            params.append(type_filter)
            param_idx += 1

        where_sql = " AND ".join(where_clauses)

        # Get total count
        total = await pool.fetchval(
            f"SELECT COUNT(*) FROM notifications WHERE {where_sql}",
            *params,
        )

        # Get items
        rows = await pool.fetch(
            f"""
            SELECT id, user_id, type, title, body, read, status,
                   scheduled_at, sent_at, created_at
            FROM notifications
            WHERE {where_sql}
            ORDER BY created_at DESC
            LIMIT $1 OFFSET $2
            """,
            *params,
            page_size,
            offset,
        )

        items = [
            NotificationResponse(
                id=str(r["id"]),
                user_id=str(r["user_id"]),
                type=r["type"],
                title=r["title"],
                body=r["body"],
                read=bool(r["read"]),
                status=r["status"],
                scheduled_at=r["scheduled_at"],
                sent_at=r["sent_at"],
                created_at=r["created_at"],
            )
            for r in rows
        ]

        return NotificationListResponse(
            items=items,
            total=int(total),
            page=page,
            page_size=page_size,
        )

    except Exception as exc:
        logger.error("List notifications error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to fetch notifications.")


# ─── GET /notifications/unread-count ────────────────────────────────


@router.get("/notifications/unread-count", response_model=UnreadCountResponse)
async def get_unread_count(
    request: Request,
    token_data: dict = Depends(require_auth),
) -> UnreadCountResponse:
    """Get unread notification count for current user."""
    pool = _get_pool(request)
    user_id = token_data["user_id"]

    try:
        count = await pool.fetchval(
            "SELECT COUNT(*) FROM notifications WHERE user_id = $1 AND read = false",
            user_id,
        )
        return UnreadCountResponse(unread_count=int(count or 0))
    except Exception as exc:
        logger.error("Unread count error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to fetch unread count.")


# ─── PUT /notifications/{id}/read ───────────────────────────────────


@router.put("/notifications/{id}/read", response_model=NotificationResponse)
async def mark_notification_read(
    request: Request,
    notif_id: str,
    token_data: dict = Depends(require_auth),
) -> NotificationResponse:
    """Mark a single notification as read."""
    pool = _get_pool(request)
    user_id = token_data["user_id"]

    try:
        result = await pool.fetchrow(
            """
            UPDATE notifications
            SET read = true, updated_at = $1
            WHERE id = $2 AND user_id = $3
            RETURNING id, user_id, type, title, body, read, status, scheduled_at, sent_at, created_at
            """,
            datetime.now(timezone.utc),
            notif_id,
            user_id,
        )

        if not result:
            raise HTTPException(status_code=404, detail="Notification not found.")

        return NotificationResponse(
            id=str(result["id"]),
            user_id=str(result["user_id"]),
            type=result["type"],
            title=result["title"],
            body=result["body"],
            read=True,
            status=result["status"],
            scheduled_at=result["scheduled_at"],
            sent_at=result["sent_at"],
            created_at=result["created_at"],
        )

    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Mark read error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to mark notification as read.")


# ─── PUT /notifications/read-all ────────────────────────────────────


@router.put("/notifications/read-all", response_model=dict)
async def mark_all_notifications_read(
    request: Request,
    token_data: dict = Depends(require_auth),
) -> dict:
    """Mark all notifications as read for current user."""
    pool = _get_pool(request)
    user_id = token_data["user_id"]

    try:
        await pool.execute(
            "UPDATE notifications SET read = true, updated_at = $1 WHERE user_id = $2",
            datetime.now(timezone.utc),
            user_id,
        )
        return {"status": "ok", "message": "All notifications marked as read."}
    except Exception as exc:
        logger.error("Mark all read error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to mark all as read.")


# ─── DELETE /notifications/{id} ─────────────────────────────────────


@router.delete("/notifications/{id}", response_model=dict)
async def delete_notification(
    request: Request,
    notif_id: str,
    token_data: dict = Depends(require_auth),
) -> dict:
    """Delete a notification."""
    pool = _get_pool(request)
    user_id = token_data["user_id"]

    try:
        result = await pool.execute(
            "DELETE FROM notifications WHERE id = $1 AND user_id = $2",
            notif_id,
            user_id,
        )

        if result == "DELETE 0":
            raise HTTPException(status_code=404, detail="Notification not found.")

        return {"status": "ok", "message": "Notification deleted."}
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Delete notification error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to delete notification.")


# ─── Scheduled notifications worker (background task) ────────────────


async def process_scheduled_notifications(db_pool) -> None:
    """Background worker: send notifications that are past their scheduled_at time.

    Runs every 60 seconds. Changes status from 'pending' → 'sent' or 'failed'.
    """
    while True:
        try:
            now = datetime.now(timezone.utc)

            # Find due notifications
            rows = await db_pool.fetch(
                """
                SELECT id, user_id, title, body, type
                FROM notifications
                WHERE status = 'pending'
                  AND scheduled_at IS NOT NULL
                  AND scheduled_at <= $1
                """,
                now,
            )

            for row in rows:
                try:
                    # Mark as sent
                    await db_pool.execute(
                        """
                        UPDATE notifications
                        SET status = 'sent', sent_at = $1, updated_at = $1
                        WHERE id = $2
                        """,
                        now,
                        row["id"],
                    )

                    # Push to Redis for real-time clients
                    redis = None  # Would need access to RedisManager here
                    if redis:
                        _notify_realtime(redis, str(row["user_id"]), {
                            "id": str(row["id"]),
                            "user_id": str(row["user_id"]),
                            "title": row["title"],
                            "body": row["body"],
                            "type": row["type"],
                        })

                except Exception as item_exc:
                    logger.error("Failed to send scheduled notification %s: %s", row["id"], item_exc)
                    await db_pool.execute(
                        "UPDATE notifications SET status = 'failed', updated_at = $1 WHERE id = $2",
                        now,
                        row["id"],
                    )

        except Exception as worker_exc:
            logger.error("Scheduled notifications worker error: %s", worker_exc)

        await asyncio.sleep(60)  # Check every 60 seconds

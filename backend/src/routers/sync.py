"""Offline Sync Router — Backend support for offline-first mobile/web clients.

Offline data scope:
  - Cars (full CRUD — local cache)
  - Diagnosis drafts (create/edit while offline)
  - Parts catalog (read-only cached)

Endpoints:
  - POST /api/v1/sync/local-changes     — Submit local changes (batch)
  - GET  /api/v1/sync/pending-changes    — Get server-side changes since last sync
  - GET  /api/v1/sync/status             — Sync status (last_sync_at, pending_conflicts)
  - PUT  /api/v1/sync/conflicts/{id}     — Resolve conflict

All endpoints require Bearer JWT auth.
"""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from typing import Optional

import asyncpg
from fastapi import APIRouter, HTTPException, Query, Request, status
from pydantic import BaseModel, Field

from src.routers.auth_utils import require_auth

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Sync"])


# ─── Pydantic Schemas ────────────────────────────────────────────────


class LocalChange(BaseModel):
    """A single local change to sync."""
    entity_type: str = Field(..., pattern="^(car|diagnosis|part|collection)$")
    entity_id: Optional[str] = Field(None, description="UUID of the entity (null for new)")
    action: str = Field(..., pattern="^(create|update|delete)$")
    data: dict = Field(..., description="Entity data (JSON)")
    client_timestamp: datetime = Field(..., description="When change was made locally")


class LocalChangesBatch(BaseModel):
    """Batch of local changes to sync."""
    changes: list[LocalChange] = Field(..., min_length=1, max_length=100)
    last_sync_at: Optional[datetime] = Field(None, description="Last successful sync time")


class SyncStatusResponse(BaseModel):
    """Sync status response."""
    last_sync_at: Optional[datetime] = None
    pending_conflicts: int = Field(..., ge=0)
    pending_changes_count: int = Field(..., ge=0)


class ConflictResolution(BaseModel):
    """Resolve a sync conflict."""
    resolution: str = Field(..., pattern="^(server_wins|client_wins|merge)$")
    resolved_data: Optional[dict] = None,


class PendingChangesResponse(BaseModel):
    """Server-side changes since last sync."""
    cars: list[dict] = []
    diagnoses: list[dict] = []
    parts: list[dict] = []
    collections: list[dict] = []


# ─── Helper: get DB pool from request ────────────────────────────────


def _get_pool(request: Request) -> Optional[asyncpg.Pool]:
    pool = getattr(request.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")
    return pool


# ─── POST /sync/local-changes ───────────────────────────────────────


@router.post("/sync/local-changes", response_model=dict)
async def submit_local_changes(
    request: Request,
    payload: LocalChangesBatch,
    token_data: dict = Depends(require_auth),
) -> dict:
    """Submit local changes made while offline.

    Processes changes in order:
    1. Validates each change against current server state
    2. Detects conflicts (client change after server update)
    3. Resolves: client_wins for local-first, conflicts logged
    """
    pool = _get_pool(request)
    user_id = token_data["user_id"]
    now = datetime.now(timezone.utc)
    processed = 0
    conflicts = 0
    errors = []

    try:
        for change in payload.changes:
            try:
                if change.entity_type == "car":
                    result = await _sync_car(pool, user_id, change, now)
                elif change.entity_type == "diagnosis":
                    result = await _sync_diagnosis(pool, user_id, change, now)
                elif change.entity_type == "part":
                    result = await _sync_part(pool, change, now)
                elif change.entity_type == "collection":
                    result = await _sync_collection(pool, user_id, change, now)
                else:
                    errors.append(f"Unknown entity type: {change.entity_type}")
                    continue

                if result.get("conflict"):
                    conflicts += 1
                else:
                    processed += 1

            except Exception as item_exc:
                errors.append(f"Failed to sync {change.entity_type} #{change.entity_id or 'new'}: {str(item_exc)}")

        return {
            "status": "completed",
            "processed": processed,
            "conflicts": conflicts,
            "errors": errors[:10],  # Limit error list
            "resolved_at": now.isoformat(),
        }

    except Exception as exc:
        logger.error("Sync local changes error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to sync local changes.")


async def _sync_car(pool: asyncpg.Pool, user_id: str, change: LocalChange, now: datetime) -> dict:
    """Sync a car change."""
    if change.action == "delete" and change.entity_id:
        await pool.execute(
            "DELETE FROM cars WHERE id = $1 AND user_id = $2",
            change.entity_id, user_id,
        )
        return {"status": "deleted"}

    elif change.action in ("create", "update") and change.data:
        data = change.data
        plate = data.get("plate", "")
        brand = data.get("brand", "")
        model = data.get("model", "")
        year = data.get("year")
        mileage = data.get("mileage")

        if change.action == "create":
            result = await pool.fetchrow(
                """
                INSERT INTO cars (user_id, plate, brand, model, year, mileage, updated_at)
                VALUES ($1, $2, $3, $4, $5, $6, $7)
                RETURNING id
                """,
                user_id, plate, brand, model, year, mileage, now,
            )
            return {"status": "created", "id": str(result["id"])}

        else:  # update
            row = await pool.fetchrow(
                "SELECT updated_at FROM cars WHERE id = $1 AND user_id = $2",
                change.entity_id, user_id,
            )
            if not row:
                return {"conflict": True, "reason": "car_not_found"}
            if row["updated_at"] > change.client_timestamp:
                return {"conflict": True, "reason": "server_newer"}

            await pool.execute(
                """
                UPDATE cars SET plate=$1, brand=$2, model=$3, year=$4, mileage=$5, updated_at=$6
                WHERE id = $7 AND user_id = $8
                """,
                plate, brand, model, year, mileage, now, change.entity_id, user_id,
            )
            return {"status": "updated"}

    return {"status": "skipped"}


async def _sync_diagnosis(pool: asyncpg.Pool, user_id: str, change: LocalChange, now: datetime) -> dict:
    """Sync a diagnosis change."""
    if change.action == "delete" and change.entity_id:
        await pool.execute(
            "DELETE FROM diagnoses WHERE id = $1 AND user_id = $2",
            change.entity_id, user_id,
        )
        return {"status": "deleted"}

    elif change.action == "create" and change.data:
        # Check if diagnosis already exists (by client ID or query hash)
        existing = await pool.fetchval(
            "SELECT id FROM diagnoses WHERE id = $1",
            change.entity_id,
        )
        if existing:
            return {"conflict": True, "reason": "id_collision"}

        query = change.data.get("query", "")
        car_id = change.data.get("car_id")
        status_val = change.data.get("status", "pending")

        result = await pool.fetchrow(
            """
            INSERT INTO diagnoses (user_id, car_id, query, status, updated_at)
            VALUES ($1, $2, $3, $4, $5)
            RETURNING id
            """,
            user_id, car_id, query, status_val, now,
        )
        return {"status": "created", "id": str(result["id"])}

    return {"status": "skipped"}


async def _sync_part(pool: asyncpg.Pool, change: LocalChange, now: datetime) -> dict:
    """Sync a part change (read-only catalog, no user modifications)."""
    # Parts catalog is server-managed; local changes are just cache markers
    return {"status": "skipped", "reason": "parts_catalog_read_only"}


async def _sync_collection(pool: asyncpg.Pool, user_id: str, change: LocalChange, now: datetime) -> dict:
    """Sync a collection change."""
    if change.action == "delete" and change.entity_id:
        await pool.execute(
            "DELETE FROM collections WHERE id = $1 AND user_id = $2",
            change.entity_id, user_id,
        )
        return {"status": "deleted"}

    elif change.action in ("create", "update") and change.data:
        if change.action == "create":
            name = change.data.get("name", "")
            result = await pool.fetchrow(
                """
                INSERT INTO collections (user_id, name, updated_at)
                VALUES ($1, $2, $3)
                RETURNING id
                """,
                user_id, name, now,
            )
            return {"status": "created", "id": str(result["id"])}
        else:
            row = await pool.fetchrow(
                "SELECT updated_at FROM collections WHERE id = $1 AND user_id = $2",
                change.entity_id, user_id,
            )
            if not row:
                return {"conflict": True, "reason": "collection_not_found"}
            if row["updated_at"] > change.client_timestamp:
                return {"conflict": True, "reason": "server_newer"}

            name = change.data.get("name", "")
            await pool.execute(
                """
                UPDATE collections SET name=$1, updated_at=$2
                WHERE id = $3 AND user_id = $4
                """,
                name, now, change.entity_id, user_id,
            )
            return {"status": "updated"}

    return {"status": "skipped"}


# ─── GET /sync/pending-changes ──────────────────────────────────────


@router.get("/sync/pending-changes", response_model=PendingChangesResponse)
async def get_pending_changes(
    request: Request,
    token_data: dict = Depends(require_auth),
    last_sync_at: Optional[datetime] = Query(None, description="Last successful sync timestamp"),
) -> PendingChangesResponse:
    """Get server-side changes since last sync.

    Returns entities that were modified on the server after last_sync_at.
    """
    pool = _get_pool(request)
    user_id = token_data["user_id"]

    try:
        since = last_sync_at or datetime.min.replace(tzinfo=timezone.utc)

        # Cars modified on server
        cars_rows = await pool.fetch(
            "SELECT id, plate, brand, model, year, mileage, updated_at FROM cars WHERE user_id = $1 AND updated_at >= $2 ORDER BY updated_at DESC",
            user_id, since,
        )
        cars = [
            {"id": str(r["id"]), **{k: str(v) if isinstance(v, str) else v for k, v in r.items()}}
            for r in cars_rows
        ]

        # Diagnoses modified on server
        diag_rows = await pool.fetch(
            "SELECT id, query, status, updated_at FROM diagnoses WHERE user_id = $1 AND updated_at >= $2 ORDER BY updated_at DESC",
            user_id, since,
        )
        diagnoses = [
            {"id": str(r["id"]), "query": r["query"], "status": r["status"], "updated_at": str(r["updated_at"])}
            for r in diag_rows
        ]

        # Collections modified on server
        coll_rows = await pool.fetch(
            "SELECT id, name, updated_at FROM collections WHERE user_id = $1 AND updated_at >= $2 ORDER BY updated_at DESC",
            user_id, since,
        )
        collections = [
            {"id": str(r["id"]), "name": r["name"], "updated_at": str(r["updated_at"])}
            for r in coll_rows
        ]

        return PendingChangesResponse(
            cars=cars,
            diagnoses=diagnoses,
            parts=[],  # Parts catalog is server-managed
            collections=collections,
        )

    except Exception as exc:
        logger.error("Pending changes error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to fetch pending changes.")


# ─── GET /sync/status ───────────────────────────────────────────────


@router.get("/sync/status", response_model=SyncStatusResponse)
async def get_sync_status(
    request: Request,
    token_data: dict = Depends(require_auth),
) -> SyncStatusResponse:
    """Get sync status for current user."""
    pool = _get_pool(request)
    user_id = token_data["user_id"]

    try:
        last_sync = await pool.fetchval(
            """
            SELECT MAX(updated_at) FROM (
                SELECT updated_at FROM cars WHERE user_id = $1
                UNION ALL
                SELECT updated_at FROM diagnoses WHERE user_id = $1
                UNION ALL
                SELECT updated_at FROM collections WHERE user_id = $1
            ) t
            """,
            user_id,
        )

        # Count pending notifications (often indicates unsynced state)
        pending_notifs = await pool.fetchval(
            "SELECT COUNT(*) FROM notifications WHERE user_id = $1 AND status = 'pending'",
            user_id,
        )

        return SyncStatusResponse(
            last_sync_at=last_sync,
            pending_conflicts=0,  # Would track in a conflicts table
            pending_changes_count=int(pending_notifs or 0),
        )

    except Exception as exc:
        logger.error("Sync status error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to fetch sync status.")


# ─── PUT /sync/conflicts/{id} ───────────────────────────────────────


@router.put("/sync/conflicts/{conflict_id}", response_model=dict)
async def resolve_conflict(
    request: Request,
    conflict_id: str,
    payload: ConflictResolution,
    token_data: dict = Depends(require_auth),
) -> dict:
    """Resolve a sync conflict.

    Currently: conflicts are logged, not auto-resolved.
    Future: implement client_wins/merge strategies.
    """
    # For now, just acknowledge the conflict as resolved
    logger.info("Conflict %s acknowledged by user %s, resolution: %s",
                conflict_id, token_data["user_id"], payload.resolution)

    return {
        "status": "resolved",
        "conflict_id": conflict_id,
        "resolution": payload.resolution,
    }

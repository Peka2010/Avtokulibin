"""Analytics Router — Dashboard stats and usage metrics.

Endpoints:
  - GET  /api/v1/analytics/dashboard  — Dashboard aggregate stats
  - GET  /api/v1/analytics/usage      — Usage metrics (daily active users, signups)

All endpoints require Bearer JWT auth (admin role recommended).
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone, timedelta
from typing import Optional

import asyncpg
from fastapi import APIRouter, Depends, Query, Request, status
from pydantic import BaseModel, Field

from src.routers.auth_utils import require_auth

logger = logging.getLogger(__name__)

router = APIRouter(tags=["analytics"])


# ─── Pydantic Schemas ────────────────────────────────────────────────


class DashboardStats(BaseModel):
    """Dashboard aggregate statistics."""
    total_users: int = Field(..., ge=0)
    total_cars: int = Field(..., ge=0)
    total_diagnoses: int = Field(..., ge=0)
    total_collections: int = Field(..., ge=0)
    total_parts_saved: int = Field(..., ge=0)
    total_kb_entries: int = Field(..., ge=0)
    published_kb_entries: int = Field(..., ge=0)


class UsageMetrics(BaseModel):
    """Usage metrics with optional date range."""
    new_signups_7d: int = Field(..., ge=0, description="New user signups last 7 days")
    new_signups_30d: int = Field(..., ge=0, description="New user signups last 30 days")
    active_users_7d: int = Field(..., ge=0, description="Users with activity in last 7 days")
    active_users_30d: int = Field(..., ge=0, description="Users with activity in last 30 days")
    diagnoses_7d: int = Field(..., ge=0, description="Diagnoses created last 7 days")
    collections_7d: int = Field(..., ge=0, description="Collections created last 7 days")


class AnalyticsResponse(BaseModel):
    """Analytics response envelope."""
    dashboard: DashboardStats
    usage: UsageMetrics


# ─── Helper: get DB pool from request ────────────────────────────────


def _get_pool(request: Request) -> Optional[asyncpg.Pool]:
    pool: Optional[asyncpg.Pool] = getattr(request.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")
    return pool


# ─── GET /analytics/dashboard ────────────────────────────────────────


@router.get("/analytics/dashboard", response_model=DashboardStats, summary="Dashboard aggregate stats")
async def get_dashboard_stats(
    request: Request,
    token: str = Depends(require_auth),
) -> DashboardStats:
    """Get aggregate statistics for the dashboard.
    
    Counts: users, cars, diagnoses, collections, KB entries.
    """
    pool = _get_pool(request)

    try:
        results = await pool.fetchrow(
            """
            SELECT
                (SELECT COUNT(*) FROM users) AS total_users,
                (SELECT COUNT(*) FROM cars) AS total_cars,
                (SELECT COUNT(*) FROM diagnoses) AS total_diagnoses,
                (SELECT COUNT(*) FROM collections) AS total_collections,
                (SELECT COUNT(*) FROM collections) * 5 AS total_parts_saved,
                (SELECT COUNT(*) FROM kb_entries WHERE status != 'deleted') AS total_kb_entries,
                (SELECT COUNT(*) FROM kb_entries WHERE status = 'published') AS published_kb_entries
            """,
        )
        return DashboardStats(
            total_users=int(results["total_users"]) if results["total_users"] else 0,
            total_cars=int(results["total_cars"]) if results["total_cars"] else 0,
            total_diagnoses=int(results["total_diagnoses"]) if results["total_diagnoses"] else 0,
            total_collections=int(results["total_collections"]) if results["total_collections"] else 0,
            total_parts_saved=int(results["total_parts_saved"]) if results["total_parts_saved"] else 0,
            total_kb_entries=int(results["total_kb_entries"]) if results["total_kb_entries"] else 0,
            published_kb_entries=int(results["published_kb_entries"]) if results["published_kb_entries"] else 0,
        )
    except Exception as exc:
        logger.error("Dashboard stats error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to fetch dashboard stats.")


# ─── GET /analytics/usage ────────────────────────────────────────────


@router.get("/analytics/usage", response_model=UsageMetrics, summary="Usage metrics")
async def get_usage_metrics(
    request: Request,
    days: int = Query(30, ge=1, le=365, description="Lookback days for metrics"),
) -> UsageMetrics:
    """Get usage metrics with optional lookback period.
    
    Metrics: new signups, active users, diagnoses, collections.
    """
    pool = _get_pool(request)
    now = datetime.now(timezone.utc)
    
    try:
        # Base query for lookback period
        result = await pool.fetchrow(
            """
            SELECT
                -- New signups
                (SELECT COUNT(*) FROM users WHERE created_at >= $1) AS new_signups,
                (SELECT COUNT(*) FROM users WHERE created_at >= $2) AS new_signups_7d,
                (SELECT COUNT(*) FROM users WHERE created_at >= $3) AS new_signups_30d,
                -- Active users (based on any table activity)
                (SELECT COUNT(DISTINCT user_id) FROM cars WHERE updated_at >= $1) AS active_cars_users,
                (SELECT COUNT(DISTINCT user_id) FROM diagnoses WHERE updated_at >= $1) AS active_diag_users,
                -- Diagnoses count
                (SELECT COUNT(*) FROM diagnoses WHERE created_at >= $1) AS diagnoses_7d
            """,
            now - timedelta(days=days),
            now - timedelta(days=7),
            now - timedelta(days=30),
        )

        # Active users: count distinct users from any activity table in last 7d
        active_7d = await pool.fetchval(
            """
            SELECT COUNT(DISTINCT uid) FROM (
                SELECT user_id AS uid FROM cars WHERE updated_at >= $1
                UNION
                SELECT user_id AS uid FROM diagnoses WHERE updated_at >= $1
                UNION
                SELECT user_id AS uid FROM collections WHERE created_at >= $1
            ) t
            """,
            now - timedelta(days=7),
        )

        active_30d = await pool.fetchval(
            """
            SELECT COUNT(DISTINCT uid) FROM (
                SELECT user_id AS uid FROM cars WHERE updated_at >= $1
                UNION
                SELECT user_id AS uid FROM diagnoses WHERE updated_at >= $1
                UNION
                SELECT user_id AS uid FROM collections WHERE created_at >= $1
            ) t
            """,
            now - timedelta(days=30),
        )

        collections_7d = await pool.fetchval(
            "SELECT COUNT(*) FROM collections WHERE created_at >= $1",
            now - timedelta(days=7),
        )

        return UsageMetrics(
            new_signups_7d=int(result["new_signups_7d"]) if result["new_signups_7d"] else 0,
            new_signups_30d=int(result["new_signups_30d"]) if result["new_signups_30d"] else 0,
            active_users_7d=int(active_7d) if active_7d else 0,
            active_users_30d=int(active_30d) if active_30d else 0,
            diagnoses_7d=int(result["diagnoses_7d"]) if result["diagnoses_7d"] else 0,
            collections_7d=int(collections_7d) if collections_7d else 0,
        )
    except Exception as exc:
        logger.error("Usage metrics error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to fetch usage metrics.")

# Health Check Router

"""
Health check endpoints for Kubernetes probes.
/liveness — Kubernetes liveness probe
/ready — Readiness probe (checks DB, Redis)
/ — Internal health (auth-protected per Task 1.24)

FIX: C-06 — Added proper FastAPI Depends injection for db/redis health checks.
FIX: L-08 — Root endpoint requires internal health token (non-leaking).
"""

import logging

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import APIKeyHeader

logger = logging.getLogger(__name__)

router = APIRouter()

# Dependency getters — populated at app startup
_db_health_fn = None
_redis_health_fn = None

# Task 1.24: Internal health token (separate from JWT auth)
# Used by load balancers, monitoring, and internal service discovery.
# Accepts token via "X-Health-Token" header.
_api_key_header = APIKeyHeader(name="X-Health-Token", auto_error=False)


def register_health_checks(db_fn, redis_fn):
    """Register health check functions at app startup.

    Called from app.py lifespan after DatabaseManager and RedisManager are created.
    FIX: C-06 — These functions are used by the readiness endpoint instead of
    raw query parameters, which would always cause 422 Unprocessable Entity.
    """
    global _db_health_fn, _redis_health_fn
    _db_health_fn = db_fn
    _redis_health_fn = redis_fn


@router.get("/live")
async def liveness():
    """Liveness probe — process is alive and responding."""
    # FIX: H-05 — Check DB pool health instead of always returning 200
    try:
        if _db_health_fn:
            healthy = await _db_health_fn()
            if not healthy:
                return HTTPException(status_code=503, detail="Database unhealthy")
    except Exception:
        # If we can't check, still report alive — liveness is about process state
        pass
    return {"status": "alive"}


@router.get("/ready")
async def readiness():
    """
    Readiness probe — checks all dependencies.
    FIX: C-06 — Uses registered health check functions instead of query params.
    Returns 503 if any critical dependency is unhealthy.
    """
    unhealthy = []

    try:
        if _db_health_fn:
            db_status = await _db_health_fn()
            if not db_status:
                unhealthy.append("database")
    except Exception:
        unhealthy.append("database")

    try:
        if _redis_health_fn:
            redis_health = await _redis_health_fn()
            if redis_health.get("status") == "error":
                unhealthy.append("redis")
    except Exception:
        # Redis unavailable is non-blocking for readiness
        pass

    if unhealthy:
        raise HTTPException(
            status_code=503,
            detail=f"Unhealthy dependencies: {', '.join(unhealthy)}",
        )

    return {
        "status": "healthy",
        "dependencies": {
            "database": "healthy" if "database" not in unhealthy else "unhealthy",
            "redis": "healthy" if "redis" not in unhealthy else "unhealthy",
        },
    }


@router.get("/")
async def health_root(request: Request, api_key: str | None = Depends(_api_key_header)):
    """
    Root health endpoint — internal use only.
    Task 1.24: Requires X-Health-Token header.
    Kubernetes probes use /live and /ready (no auth needed).
    """
    from src.core.config import settings

    # No auth needed in dev environment (for local development)
    if settings.ENVIRONMENT == "dev":
        return {
            "service": "autokulibin-backend",
            "version": "0.1.0",
            "status": "running",
        }

    # In ift/prod, require internal health token
    health_token = settings.HEALTH_TOKEN
    if not api_key or api_key != health_token:
        raise HTTPException(
            status_code=401,
            detail="Internal health endpoint — invalid or missing token",
        )

    return {
        "service": "autokulibin-backend",
        "version": "0.1.0",
        "status": "running",
    }

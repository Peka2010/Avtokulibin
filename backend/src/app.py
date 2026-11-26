# FastAPI Application Lifespan
# CF-27: FastAPI lifespan with DB pool init, Redis connection, SSE workers

"""
Autokulibin Backend — FastAPI Application with Lifespan

This module creates the FastAPI application with proper lifecycle management:
- Database connection pool initialization
- Redis connection setup
- SSE worker startup/shutdown
- Crypto key loading
- Health check endpoints
"""

import asyncio
import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from src.core.config import settings
from src.core.database import DatabaseManager
from src.core.redis import RedisManager
from src.core.sse import SSEManager
from src.crypto.encryption import PIIEncryptionService
from src.routers import auth, diagnosis, parts, techcards, billing, users, health, collections, kb_entries, kb_search, service_prices
from src.routers import oauth, analytics, notifications, sync

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """
    Application lifespan: handles startup and shutdown events.
    CF-27: Full lifecycle management with proper resource cleanup.
    FIX: M-03 — Added try/finally to ensure partial-cleanup on startup failure.
    """
    initialized_services = []
    background_tasks = []
    try:
        # ---- STARTUP ----
        logger.info("Starting Autokulibin backend...")

        # Initialize PII encryption service
        app.state.pii_encryptor = PIIEncryptionService()
        initialized_services.append("pii_encryptor")
        logger.info("PII encryption service initialized")

        # Initialize database connection pool
        app.state.db = DatabaseManager()
        await app.state.db.connect()
        initialized_services.append("database")
        logger.info("Database connection pool initialized")

        # Initialize Redis connection
        app.state.redis = RedisManager()
        await app.state.redis.connect()
        initialized_services.append("redis")
        logger.info("Redis connection initialized")

        # Initialize SSE manager for diagnosis streaming
        app.state.sse_manager = SSEManager()
        await app.state.sse_manager.start()
        initialized_services.append("sse_manager")
        logger.info("SSE manager started")

        # Start session cleanup background task
        from src.services.session_cleanup import cleanup_expired_sessions
        cleanup_task = asyncio.create_task(
            cleanup_expired_sessions(app.state.db.pool),
        )
        initialized_services.append("session_cleanup")
        background_tasks.append(("session_cleanup", cleanup_task))
        logger.info("Session cleanup background task started")

        # Register health checks with the router
        from src.routers.health import register_health_checks
        register_health_checks(app.state.db.health_check, app.state.redis.get_health)

        logger.info("Backend startup complete")

        yield  # Application runs here

    except Exception as startup_error:
        logger.error("Backend startup failed: %s", startup_error)
        # Registering health checks with error state
        try:
            from src.routers.health import register_health_checks
            register_health_checks(
                lambda: False,
                lambda: {"status": "error", "detail": str(startup_error)}
            )
        except Exception:
            pass
        raise  # Re-raise to fail fast

    finally:
        # ---- SHUTDOWN (always runs, even on startup failure) ----
        logger.info("Shutting down Autokulibin backend (services: %s)...", initialized_services)

        # Cancel background tasks
        for name, task in background_tasks:
            task.cancel()
            logger.info("Cancelled background task: %s", name)

        # Shutdown SSE manager (has its own error handling)
        if "sse_manager" in initialized_services:
            try:
                await app.state.sse_manager.stop()
                logger.info("SSE manager stopped")
            except Exception as e:
                logger.error("Error stopping SSE manager: %s", e)

        # Close Redis connection
        if "redis" in initialized_services:
            try:
                await app.state.redis.disconnect()
                logger.info("Redis connection closed")
            except Exception as e:
                logger.error("Error closing Redis: %s", e)

        # Close database pool
        if "database" in initialized_services:
            try:
                await app.state.db.disconnect()
                logger.info("Database pool closed")
            except Exception as e:
                logger.error("Error closing database: %s", e)

        # FIX: L-07 — Zero out PII encryption key from memory
        if "pii_encryptor" in initialized_services:
            try:
                app.state.pii_encryptor.delete()
                logger.info("PII encryption key zeroed from memory")
            except Exception as e:
                logger.error("Error zeroing PII key: %s", e)

        logger.info("Backend shutdown complete")


def create_app() -> FastAPI:
    """
    Application factory with all middleware and routers configured.
    """
    app = FastAPI(
        title="АвтоКулибин — AI Diagnostic Consultant",
        description="AI-powered automotive diagnostic and parts consultation platform",
        version="0.1.0",
        lifespan=lifespan,
        docs_url="/docs" if settings.ENVIRONMENT != "prod" else None,
        redoc_url="/redoc" if settings.ENVIRONMENT != "prod" else None,
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # FIX: H-02 — TrustedHostMiddleware with actual domain list in production
    if settings.ENVIRONMENT == "prod":
        # Extract domains from CORS origins or use explicit ALLOWED_HOSTS env var
        allowed = settings.CORS_ORIGINS or ["*"]
        # Filter out wildcard and localhost
        production_hosts = [
            o.replace("http://", "").replace("https://", "").rstrip("/")
            for o in allowed
            if o and "*" not in o and "localhost" not in o and "127.0.0.1" not in o
        ]
        if production_hosts:
            app.add_middleware(TrustedHostMiddleware, allowed_hosts=production_hosts)
        # If no valid hosts configured, log warning but don't break deployment
        else:
            logger.warning(
                "No valid production hosts configured. TrustedHostMiddleware disabled. "
                "Set CORS_ORIGINS with production domains."
            )

    # Task 1.22: Register custom exception handlers
    from src.core.exceptions import register_exception_handlers
    register_exception_handlers(app)

    # Register routers
    app.include_router(auth.router, prefix="/api/v1", tags=["Auth"])
    app.include_router(diagnosis.router, prefix="/api/v1", tags=["Diagnosis"])
    app.include_router(parts.router, prefix="/api/v1", tags=["Parts"])
    app.include_router(collections.router, prefix="/api/v1", tags=["Collections"])
    app.include_router(techcards.router, prefix="/api/v1", tags=["TechCards"])
    app.include_router(billing.router, prefix="/api/v1/billing", tags=["Billing"])
    app.include_router(users.router, prefix="/api/v1", tags=["Users"])
    app.include_router(kb_entries.router, prefix="/api/v1", tags=["KB"])
    app.include_router(kb_search.router, prefix="/api/v1", tags=["KB-Search"])
    app.include_router(health.router, prefix="/health", tags=["Health"])
    app.include_router(service_prices.router, prefix="/api/v1", tags=["ServicePrices"])
    app.include_router(service_prices.admin_router, prefix="/api/v1", tags=["ServicePrices-Admin"])
    app.include_router(oauth.router, prefix="/api/v1", tags=["OAuth"])
    app.include_router(analytics.router, prefix="/api/v1", tags=["Analytics"])
    app.include_router(notifications.router, prefix="/api/v1", tags=["Notifications"])
    app.include_router(sync.router, prefix="/api/v1", tags=["Sync"])

    return app


app = create_app()

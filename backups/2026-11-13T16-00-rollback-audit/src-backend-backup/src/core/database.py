# Database Manager — Connection Pool with Lifespan Support

"""
Database connection pool manager for FastAPI lifespan.
Handles PostgreSQL connection pooling, health checks, and graceful shutdown.
"""

import logging
from typing import AsyncIterator

from asyncpg import Connection, Pool

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages PostgreSQL connection pool lifecycle."""

    def __init__(self, dsn: str = None):
        self._dsn = dsn
        self._pool: Pool = None

    async def connect(self) -> None:
        """Initialize connection pool."""
        if self._pool:
            return

        from src.core.config import settings
        self._dsn = settings.DATABASE_URL

        self._pool = await self._create_pool()
        logger.info("Database connection pool created")

    async def disconnect(self) -> None:
        """Close all connections in the pool."""
        if self._pool:
            await self._pool.close()
            self._pool = None
            logger.info("Database connection pool closed")

    async def _create_pool(self) -> Pool:
        """Create asyncpg connection pool.

        FIX: H-03 — Added SSL configuration for production environments.
        FIX: M-06 — Reduced command_timeout from 60s to 15s to prevent
        connection pool exhaustion during cascading failures.
        """
        import asyncpg
        from src.core.config import settings

        # FIX: H-03 — SSL configuration for production
        ssl_mode = None
        if settings.ENVIRONMENT == "prod":
            ssl_mode = "require"
        elif settings.ENVIRONMENT == "ift":
            ssl_mode = "prefer"

        ssl_context = None
        if ssl_mode:
            import ssl as ssl_mod
            ssl_context = ssl_mod.create_default_context()
            ssl_context.check_hostname = False
            ssl_context.verify_mode = ssl_mod.CERT_NONE

        return await asyncpg.create_pool(
            dsn=self._dsn,
            min_size=5,
            max_size=20,
            # FIX: M-06 — 15s pool timeout prevents pool exhaustion
            command_timeout=15,
            # FIX: L-04 — init callback to set statement_timeout on each connection
            init=lambda conn: conn.execute("SET statement_timeout = '30000'"),
            server_settings={
                "statement_timeout": "30000",
            },
            ssl=ssl_context,
        )

    @property
    def pool(self) -> Pool:
        """Get the connection pool."""
        if not self._pool:
            raise RuntimeError("Database not connected. Call connect() first.")
        return self._pool

    async def health_check(self) -> bool:
        """Check if database connection is healthy."""
        try:
            async with self.pool.acquire() as conn:
                await conn.fetchval("SELECT 1")
                return True
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False

    async def get_connection(self) -> Connection:
        """Get a connection from the pool."""
        return await self.pool.acquire()

    async def release_connection(self, conn: Connection) -> None:
        """Release a connection back to the pool."""
        await self.pool.release(conn)

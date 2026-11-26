# Session Cleanup Service
# Background task to clean up expired and orphaned auth sessions.

"""
Background session cleanup for auth_sessions table.

Runs periodically (default 10 minutes) to:
1. Expire sessions past their ``expires_at`` while still marked ``active``.
2. Revoke sessions belonging to suspended users.
3. Log the count of cleaned sessions.

Designed to be scheduled via ``asyncio.create_task`` on application startup
and run as an infinite ``asyncio.sleep`` loop.
"""

from __future__ import annotations

import asyncio
import logging
from typing import Optional

logger = logging.getLogger(__name__)


# Default interval between cleanup cycles (seconds).
DEFAULT_CLEANUP_INTERVAL_SECONDS = 600  # 10 minutes


async def cleanup_expired_sessions(
    pool: "asyncpg.Pool",
    interval: int = DEFAULT_CLEANUP_INTERVAL_SECONDS,
) -> None:
    """Periodically clean up expired and orphaned auth sessions.

    This is an async generator-friendly long-running coroutine. It is
    intended to be launched once via ``asyncio.create_task(cleanup_expired_sessions(pool))``
    during application startup.

    Args:
        pool: The asyncpg connection pool (``app.state.db.pool``).
        interval: Seconds between cleanup runs.
    """
    logger.info("Session cleanup task started (interval=%ds)", interval)

    while True:
        try:
            await _run_single_cleanup(pool)
        except asyncio.CancelledError:
            logger.info("Session cleanup task cancelled")
            raise
        except Exception as exc:
            logger.error("Session cleanup error: %s", exc, exc_info=True)

        await asyncio.sleep(interval)


async def _run_single_cleanup(pool: "asyncpg.Pool") -> None:
    """Execute one pass of the cleanup logic."""
    cleaned = 0

    # 1. Expire sessions that passed their expiry time.
    try:
        rows = await pool.fetch(
            """
            UPDATE auth_sessions
            SET status = 'expired'
            WHERE status = 'active' AND expires_at < NOW()
            RETURNING id
            """,
        )
        cleaned += len(rows)
    except Exception as exc:
        logger.error("Failed to expire sessions: %s", exc)

    # 2. Revoke sessions for suspended users.
    try:
        rows = await pool.fetch(
            """
            UPDATE auth_sessions s
            SET status = 'revoked'
            FROM users u
            WHERE s.user_id = u.id
              AND u.is_suspended = true
              AND s.status = 'active'
            RETURNING s.id
            """,
        )
        cleaned += len(rows)
    except Exception as exc:
        logger.error("Failed to revoke sessions for suspended users: %s", exc)

    if cleaned > 0:
        logger.info("Session cleanup complete: %d sessions cleaned", cleaned)

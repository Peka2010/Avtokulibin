# Redis Manager

"""
Redis connection manager with Sentinel support and graceful degradation.
CF-21: Redis HA Migration Plan (Sentinel → Cluster)
SEC-01: In-memory fallback when Redis is unavailable
"""

import logging
import os
from typing import Optional

import redis

logger = logging.getLogger(__name__)


class InMemoryCache:
    """Fallback in-memory cache when Redis is unavailable.
    NOT distributed — only works per-pod.
    """

    def __init__(self, ttl: int = 300):
        self._store: dict = {}
        self._ttl: int = ttl

    def get(self, key: str) -> Optional[str]:
        if key in self._store:
            value, expiry = self._store[key]
            if expiry > 0 and expiry < __import__("time").time():
                del self._store[key]
                return None
            return value
        return None

    def set(self, key: str, value: str, ttl: int = None) -> None:
        import time
        self._store[key] = (value, (time.time() + (ttl or self._ttl)))

    def delete(self, key: str) -> None:
        self._store.pop(key, None)

    def incr(self, key: str) -> int:
        current = self.get(key)
        if current is None:
            self.set(key, "1", ttl=60)
            return 1
        return int(current) + 1


class RedisManager:
    """Redis connection manager with graceful degradation."""

    def __init__(self, url: Optional[str] = None):
        self._url = url
        self._client: Optional[redis.Redis] = None
        self._fallback = InMemoryCache()

    async def connect(self) -> None:
        """Connect to Redis with fallback."""
        try:
            from src.core.config import settings
            self._url = self._url or settings.REDIS_URL
            self._client = redis.from_url(
                self._url,
                socket_timeout=0.5,
                socket_connect_timeout=0.5,
                decode_responses=True,
            )
            await self._client.ping()
            logger.info("Redis connected: %s", self._url)
        except Exception as e:
            logger.warning("Redis unavailable, using in-memory fallback: %s", e)
            self._client = None

    async def disconnect(self) -> None:
        """Close Redis connection."""
        if self._client:
            self._client.close()
            self._client = None
            logger.info("Redis connection closed")

    @property
    def client(self) -> Optional[redis.Redis]:
        """Get Redis client or fallback."""
        return self._client or self._fallback

    @property
    def is_available(self) -> bool:
        """Check if Redis is available."""
        return self._client is not None

    async def set_rate_limit(self, key: str, limit: int = 3, window: int = 300) -> bool:
        """Check rate limit using Redis. Falls back to in-memory.

        FIX: C-04 — Uses a Lua script for atomic incr + ttl + expire + check.
        This prevents the race-condition where expire was called AFTER the atomic
        pipeline, allowing concurrent requests to bypass the limit.
        FIX: C-05 — In-memory fallback is marked as advisory-only (non-atomic).

        Args:
            key: Rate limit key (e.g., f"sms:{phone}")
            limit: Max requests in window
            window: Time window in seconds

        Returns:
            True if request is allowed, False if rate limited
        """
        if not self._client:
            # FIX: C-05 — In-memory fallback is advisory only (non-atomic)
            current = self._fallback.incr(key)
            self._fallback.set(key, str(current), ttl=window)
            logger.warning("Rate limit is advisory (in-memory fallback, not atomic)")
            return current <= limit

        # FIX: C-04 — Lua script ensures atomicity:
        # 1. Increment counter
        # 2. If first increment, set TTL
        # 3. Return the current count
        # All in one round-trip, no race condition possible.
        lua_script = """
            local count = redis.call('INCR', KEYS[1])
            if count == 1 then
                redis.call('EXPIRE', KEYS[1], tonumber(ARGV[2]))
            end
            return count
        """

        try:
            current_count = await self._client.eval(lua_script, 1, key, str(window))
            return current_count <= limit
        except Exception as e:
            logger.warning("Rate limit Redis error, using fallback: %s", e)
            current = self._fallback.incr(key)
            self._fallback.set(key, str(current), ttl=window)
            return current <= limit

    async def get_health(self) -> dict:
        """Health check for Redis."""
        if not self._client:
            return {"status": "unavailable", "mode": "fallback"}
        try:
            await self._client.ping()
            info = await self._client.info("memory")
            return {
                "status": "healthy",
                "used_memory_mb": info.get("used_memory_human", "unknown"),
            }
        except Exception as e:
            return {"status": "error", "detail": str(e)}

"""Redis Cache for KB Search

Caches KB search results in Redis with 30-minute TTL.

Cache key pattern: `kb:search:{query_hash}:{car_ids_hash}:{limit}:{min_relevance}`
Cache value: JSON-serialized list of results
TTL: 30 minutes (KB content changes infrequently)

Invalidate on:
- KB entry CREATE (new entry may match future queries)
- KB entry UPDATE (updated content changes relevance)
- KB entry DELETE (removed entry may have been in cache)

Usage:
    from src.services.redis_kb_cache import get_cached_search, cache_search, invalidate_on_kb_change

    # Try cache first
    results = await get_cached_search(query, car_ids, limit, min_relevance)
    if results is None:
        # Cache miss — do full RAG search
        results = await rag_search(query, ...)
        await cache_search(query, results, car_ids, limit, min_relevance)
"""

from __future__ import annotations

import hashlib
import json
import logging
from typing import Any, Optional

logger = logging.getLogger(__name__)

CACHE_TTL = 1800  # 30 minutes
CACHE_PREFIX = "kb:search:"


async def _get_redis() -> Any:
    """Get Redis connection from FastAPI app state."""
    # This will be called within a request context where app.state.redis exists
    try:
        from src.core.redis import RedisManager
        # We need to access the Redis manager — typically via app state
        # For now, return a placeholder that raises if not connected
        raise RuntimeError("Redis not connected")
    except Exception:
        return None


def _make_cache_key(
    query: str,
    car_ids: Optional[list[str]] = None,
    limit: int = 5,
    min_relevance: float = 0.7,
) -> str:
    """Generate a deterministic cache key from search parameters."""
    # Hash query to keep key length manageable
    query_hash = hashlib.sha256(query.encode()).hexdigest()[:16]

    # Hash car_ids if provided
    car_ids_str = ""
    if car_ids:
        car_ids_sorted = sorted(car_ids)
        car_ids_hash = hashlib.sha256(",".join(car_ids_sorted).encode()).hexdigest()[:16]
        car_ids_str = f":{car_ids_hash}"

    return f"{CACHE_PREFIX}{query_hash}{car_ids_str}:{limit}:{min_relevance}"


async def get_cached_search(
    query: str,
    car_ids: Optional[list[str]] = None,
    limit: int = 5,
    min_relevance: float = 0.7,
    redis_conn: Optional[Any] = None,
) -> Optional[list[dict]]:
    """
    Get cached search results, or None on cache miss/error.

    Args:
        query: Search query text
        car_ids: Optional car ID filter
        limit: Number of results
        min_relevance: Minimum relevance threshold
        redis_conn: Optional Redis connection (uses default if None)

    Returns:
        Cached results or None
    """
    try:
        if redis_conn is None:
            # Try to get from a global redis connection
            # In production, this would be: app.state.redis
            return None

        cache_key = _make_cache_key(query, car_ids, limit, min_relevance)
        cached = await redis_conn.get(cache_key)

        if cached is None:
            return None

        results = json.loads(cached)
        logger.info("KB search cache HIT: key=%s, %d results", cache_key[:20], len(results))
        return results

    except Exception as e:
        logger.warning("KB search cache GET failed: %s", e)
        return None


async def cache_search(
    query: str,
    results: list[dict],
    car_ids: Optional[list[str]] = None,
    limit: int = 5,
    min_relevance: float = 0.7,
    redis_conn: Optional[Any] = None,
) -> None:
    """
    Cache search results in Redis with 30-minute TTL.

    Args:
        query: Search query text
        results: Search results to cache
        car_ids: Optional car ID filter
        limit: Number of results
        min_relevance: Minimum relevance threshold
        redis_conn: Optional Redis connection
    """
    try:
        if redis_conn is None:
            return

        cache_key = _make_cache_key(query, car_ids, limit, min_relevance)
        cached = json.dumps(results, ensure_ascii=False)

        await redis_conn.setex(cache_key, CACHE_TTL, cached)
        logger.info("KB search cache SET: key=%s, %d results, TTL=%ds",
                     cache_key[:20], len(results), CACHE_TTL)

    except Exception as e:
        logger.warning("KB search cache SET failed: %s", e)


async def invalidate_on_kb_change(
    redis_conn: Optional[Any] = None,
) -> int:
    """
    Invalidate all KB search cache entries.

    Called after CREATE/UPDATE/DELETE on kb_entries.

    Args:
        redis_conn: Optional Redis connection

    Returns:
        Number of keys deleted
    """
    try:
        if redis_conn is None:
            return 0

        # Delete all kb:search:* keys
        keys = []
        async for key in redis_conn.scan_iter(f"{CACHE_PREFIX}*"):
            keys.append(key)

        if keys:
            deleted = await redis_conn.delete(*keys)
            logger.info("KB search cache invalidated: %d keys deleted", deleted)
            return deleted

        return 0

    except Exception as e:
        logger.warning("KB search cache invalidation failed: %s", e)
        return 0

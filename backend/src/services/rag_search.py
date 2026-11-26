"""RAG Search Service

Performs vector similarity search against the knowledge base using pgvector.

Pipeline:
1. Generate embedding for query via GigaChat client
2. Perform cosine similarity search (≤ 1 - min_relevance)
3. Filter by car_compatibility_json (if provided)
4. Return top-N results sorted by relevance

Usage:
    from src.services.rag_search import rag_search

    results = await rag_search(
        query="Стук при торможении",
        limit=5,
        min_relevance=0.7,
        compatibility_filter={"car_ids": ["car-123"]},
    )
"""

from __future__ import annotations

import json
import logging
from typing import Any, Optional

import asyncpg

# ─── Token Logger Middleware ──────────────────────────────────────────────────
from src.services import token_logger as _tl

logger = logging.getLogger(__name__)


async def rag_search(
    query: str,
    limit: int = 5,
    min_relevance: float = 0.7,
    compatibility_filter: Optional[dict] = None,
) -> list[dict[str, Any]]:
    """
    RAG search: generate embedding + vector cosine similarity search.

    Args:
        query: User query text
        limit: Max results to return
        min_relevance: Minimum cosine similarity threshold
        compatibility_filter: Optional {"car_ids": [...]} to filter KB entries

    Returns:
        List of dict results with id, title, content, category,
        relevance_score, and car_compatibility fields.
    """
    from src.services.gigachat_client import get_gigachat_client

    # Step 1: Generate embedding for query
    client = get_gigachat_client()

    # Use a minimal embedding message (only needs the query text)
    messages = [
        {
            "role": "system",
            "content": "Generate a numeric vector embedding for the following text. "
                       "Return ONLY a comma-separated list of 1536 floating point numbers "
                       "between -1 and 1. No other text.",
        },
        {"role": "user", "content": query},
    ]

    try:
        # Set context tags for RAG search
        if _tl.is_enabled():
            _tl.set_tags(context="kb_search", source="Backend")

        # Try to get embedding from GigaChat
        embedding_text = await client.chat(
            messages=messages,
            temperature=0.0,  # Deterministic for embeddings
            max_tokens=8000,  # 1536 floats × ~5 chars each
        )

        # Parse embedding (format: "0.123,-0.456,0.789,...")
        embedding = _parse_embedding(embedding_text)
    except Exception as e:
        logger.error("Failed to generate embedding via GigaChat: %s", e)
        # Fallback: return text-based results via trigram search
        return await _fallback_text_search(query, limit, min_relevance, compatibility_filter)
    finally:
        # Always clear tags after call
        if _tl.is_enabled():
            _tl.clear_tags()

    # Step 2: Vector cosine similarity search
    max_distance = 1.0 - min_relevance  # cosine_distance = 1 - cosine_similarity

    # Build the SQL query with optional compatibility filter
    base_sql = """
        SELECT
            id,
            title,
            content,
            category,
            car_compatibility_json,
            1 - (embedding <=> $1::vector(1536)) AS relevance_score
        FROM kb_entries
        WHERE embedding IS NOT NULL
        AND status = 'published'
        AND 1 - (embedding <=> $1::vector(1536)) >= $2
    """

    params: list = [embedding, max_distance]
    param_idx = 3

    # Apply car_compatibility filter
    if compatibility_filter and compatibility_filter.get("car_ids"):
        car_ids_str = ",".join(f"'{cid}'" for cid in compatibility_filter["car_ids"])
        base_sql += f"""
            AND (
                car_compatibility_json IS NULL
                OR car_compatibility_json = '[]'
                OR car_compatibility_json @> '[{car_ids_str}]'
            )
        """

    base_sql += """
        ORDER BY relevance_score DESC
        LIMIT $%d
    """ % param_idx
    params.append(limit)

    # Step 3: Execute query
    try:
        from src.core.database import DatabaseManager
        db = DatabaseManager()

        if db.pool is None or db.pool.get_size() == 0:
            # Pool not initialized yet (e.g., during startup)
            return await _fallback_text_search(query, limit, min_relevance, compatibility_filter)

        rows = await db.pool.fetch(base_sql, *params)
        results = []

        for row in rows:
            results.append({
                "id": str(row["id"]),
                "title": row["title"],
                "content": row["content"] or "",
                "category": row["category"],
                "relevance_score": round(float(row["relevance_score"]), 4),
                "car_compatibility": row["car_compatibility_json"],
            })

        logger.info(
            "RAG search: %d results for '%s' (limit=%d, min_relevance=%.2f)",
            len(results), query[:50], limit, min_relevance,
        )
        return results

    except Exception as e:
        logger.error("RAG search DB error: %s", e)
        return await _fallback_text_search(query, limit, min_relevance, compatibility_filter)


async def get_kb_entry_by_id(entry_id: str) -> Optional[dict]:
    """Get a single KB entry by ID."""
    try:
        from src.core.database import DatabaseManager
        db = DatabaseManager()

        if db.pool is None:
            return None

        row = await db.fetch_one("""
            SELECT id, title, content, category, car_compatibility_json,
                   relevance_score, status, created_at, updated_at
            FROM kb_entries
            WHERE id = $1
        """, entry_id)

        if row is None:
            return None

        return {
            "id": str(row["id"]),
            "title": row["title"],
            "content": row["content"] or "",
            "category": row["category"],
            "relevance_score": float(row["relevance_score"]) if row.get("relevance_score") else None,
            "car_compatibility": row["car_compatibility_json"],
            "status": row["status"],
            "created_at": str(row["created_at"]) if row.get("created_at") else None,
            "updated_at": str(row["updated_at"]) if row.get("updated_at") else None,
        }
    except Exception as e:
        logger.error("get_kb_entry_by_id error: %s", e)
        return None


def _parse_embedding(text: str) -> list[float]:
    """Parse GigaChat embedding response into list of floats."""
    # Clean up the response (remove markdown code blocks if present)
    text = text.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        text = "\n".join(l for l in lines if not l.startswith("```"))

    try:
        # Split by comma, filter out non-numeric
        parts = text.replace("[", "").replace("]", "").split(",")
        embedding = [float(p.strip()) for p in parts if p.strip() and _is_float(p.strip())]

        # Truncate or pad to 1536 dimensions
        if len(embedding) > 1536:
            embedding = embedding[:1536]
        elif len(embedding) < 1536:
            embedding.extend([0.0] * (1536 - len(embedding)))

        return embedding
    except ValueError:
        logger.error("Failed to parse embedding: %s", text[:100])
        raise


def _is_float(s: str) -> bool:
    """Check if string is a valid float."""
    try:
        float(s)
        return -1.0 <= float(s) <= 1.0
    except ValueError:
        return False


async def _fallback_text_search(
    query: str,
    limit: int,
    min_relevance: float,
    compatibility_filter: Optional[dict],
) -> list[dict]:
    """
    Fallback text-based search when vector search fails.

    Uses pg_trgm trigram similarity on title + content.
    Lower quality but no dependency on GigaChat embeddings.
    """
    try:
        from src.core.database import DatabaseManager
        db = DatabaseManager()

        if db.pool is None:
            return []

        # Simple trigram similarity search
        rows = await db.fetch("""
            SELECT id, title, content, category, car_compatibility_json,
                   GREATEST(
                       similarity(title, $1),
                       similarity(content, $1)
                   ) AS relevance_score
            FROM kb_entries
            WHERE status = 'published'
            AND similarity(title, $1) > $2
            ORDER BY relevance_score DESC
            LIMIT $3
        """, query, min_relevance * 0.5, limit)  # Lower threshold for text search

        results = []
        for row in rows:
            results.append({
                "id": str(row["id"]),
                "title": row["title"],
                "content": row["content"] or "",
                "category": row["category"],
                "relevance_score": round(float(row["relevance_score"]), 4),
                "car_compatibility": row["car_compatibility_json"],
            })

        return results

    except Exception as e:
        logger.error("Fallback text search failed: %s", e)
        return []

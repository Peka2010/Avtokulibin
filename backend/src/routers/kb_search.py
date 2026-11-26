"""KB Search Router — RAG search endpoint for knowledge base.

POST /api/v1/kb/search — Vector similarity search with cosine distance.
Uses pgvector IVFFlat index for fast nearest-neighbor search.

Endpoints:
  - POST /api/v1/kb/search — RAG search (generate embedding + cosine similarity)

All endpoints require Bearer JWT auth.
"""

from __future__ import annotations

import logging
from typing import Optional

from fastapi import APIRouter, Depends, Query, Request, status
from pydantic import BaseModel, Field

from src.routers.auth_utils import require_auth, get_user_from_token
from src.services.rag_search import rag_search, get_kb_entry_by_id

logger = logging.getLogger(__name__)

router = APIRouter(tags=["kb-search"])


# ─── Request/Response Models ──────────────────────────────────────


class KBSearchRequest(BaseModel):
    """Request body for RAG search (query text)."""
    query: str = Field(..., min_length=5, max_length=2000, description="Search query text")
    car_ids: Optional[list[str]] = Field(None, description="Filter by car IDs")
    limit: int = Field(default=5, ge=1, le=20, description="Max results")
    min_relevance: float = Field(default=0.7, ge=0.0, le=1.0, description="Min cosine similarity")


class KBSearchResult(BaseModel):
    """Single search result with relevance score."""
    id: str = Field(..., description="Entry UUID")
    title: str = Field(..., description="Entry title")
    content: str = Field(..., description="Entry content (truncated)")
    category: str = Field(..., description="Entry category")
    relevance_score: float = Field(..., ge=0.0, le=1.0, description="Cosine similarity")
    car_compatibility: Optional[dict] = Field(None, description="Car compatibility filter")


class KBSearchResponse(BaseModel):
    """Paginated search response."""
    results: list[KBSearchResult] = Field(default_factory=list)
    total: int = Field(ge=0, description="Total results matching filter")
    query: str = Field(..., description="Original search query")


# ─── Endpoints ─────────────────────────────────────────────────────


@router.post("/kb/search", response_model=KBSearchResponse, summary="RAG knowledge base search")
async def search_kb(
    body: KBSearchRequest,
    request: Request,
    token: str = Depends(require_auth),
) -> KBSearchResponse:
    """
    Search knowledge base using vector similarity (RAG).

    Generates embedding for the query via GigaChat, then performs
    cosine similarity search against kb_entries using pgvector IVFFlat index.

    Returns results with relevance ≥ min_relevance threshold.
    """
    user = get_user_from_token(token)

    # Filter by car_compatibility if car_ids provided
    compatibility_filter = None
    if body.car_ids:
        import json
        compatibility_filter = {"car_ids": body.car_ids}

    try:
        results = await rag_search(
            query=body.query,
            limit=body.limit,
            min_relevance=body.min_relevance,
            compatibility_filter=compatibility_filter,
        )

        return KBSearchResponse(
            results=[
                KBSearchResult(
                    id=r["id"],
                    title=r["title"],
                    content=r["content"][:500] + "..." if len(r.get("content", "")) > 500 else r.get("content", ""),
                    category=r["category"],
                    relevance_score=r["relevance_score"],
                    car_compatibility=r.get("car_compatibility"),
                )
                for r in results
            ],
            total=len(results),
            query=body.query,
        )

    except Exception as e:
        logger.error("KB search failed: %s", e)
        # Fallback: return empty results (graceful degradation)
        return KBSearchResponse(results=[], total=0, query=body.query)


@router.get("/kb/search/{entry_id}", summary="Get KB entry by ID")
async def get_kb_entry(
    entry_id: str,
    request: Request,
    token: str = Depends(require_auth),
) -> dict:
    """
    Get a single KB entry by ID with full content.

    Used to fetch the full entry after a user clicks on a search result.
    """
    user = get_user_from_token(token)

    try:
        entry = await get_kb_entry_by_id(entry_id)
        if entry is None:
            raise HTTPException(status_code=404, detail=f"KB entry not found: {entry_id}")
        return entry
    except HTTPException:
        raise
    except Exception as e:
        logger.error("KB entry fetch failed: %s", e)
        raise HTTPException(status_code=500, detail="Failed to fetch KB entry")

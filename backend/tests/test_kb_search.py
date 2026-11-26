"""PgVector + RAG + Redis Cache Tests

Tests for pgvector migration, RAG search, and Redis caching.

Run: pytest tests/test_kb_search.py -v
"""

from __future__ import annotations

import pytest
from unittest.mock import AsyncMock, MagicMock, patch, MagicMock as MM


# ====================================================================
# PgVector Migration Tests
# ====================================================================

class TestPgVectorMigration:
    """Tests for M016 pgvector migration."""

    def test_migration_file_exists(self):
        """M016 migration file exists."""
        import os
        migration_path = "src/backend/alembic/versions/m016_pgvector_schema.py"
        assert os.path.exists(migration_path), "M016 migration file not found"

    def test_migration_has_version_chain(self):
        """Migration has correct version chain."""
        from src.alembic.versions import m016_pgvector_schema
        assert m016_pgvector_schema.revision == "m016_pgvector_schema"
        assert m016_pgvector_schema.down_revision == "m015_parts_catalog"

    def test_migration_upgrade_exists(self):
        """Migration has upgrade function."""
        from src.alembic.versions import m016_pgvector_schema
        assert hasattr(m016_pgvector_schema, "upgrade")
        assert hasattr(m016_pgvector_schema, "downgrade")

    def test_pgvector_extension_sql(self):
        """Migration creates pgvector extension."""
        from src.alembic.versions import m016_pgvector_schema
        import inspect
        source = inspect.getsource(m016_pgvector_schema.upgrade)
        assert "CREATE EXTENSION IF NOT EXISTS vector" in source


# ====================================================================
# RAG Search Tests
# ====================================================================

class TestRAGSearch:
    """Tests for RAG search service."""

    def test_parse_embedding_simple(self):
        """Parse simple embedding string."""
        from src.services.rag_search import _parse_embedding
        embedding_text = "0.1,0.2,0.3,-0.4,0.5"
        # Should parse without error (will be padded to 1536)
        embedding = _parse_embedding(embedding_text)
        assert len(embedding) == 1536
        assert embedding[0] == 0.1
        assert embedding[1] == 0.2

    def test_parse_embedding_with_brackets(self):
        """Parse embedding with array brackets."""
        from src.services.rag_search import _parse_embedding
        embedding_text = "[0.1, 0.2, -0.3]"
        embedding = _parse_embedding(embedding_text)
        assert len(embedding) == 1536
        assert embedding[0] == 0.1

    def test_parse_embedding_truncation(self):
        """Parse embedding longer than 1536 dims → truncate."""
        from src.services.rag_search import _parse_embedding
        long_text = ",".join([str(i * 0.01) for i in range(2000)])
        embedding = _parse_embedding(long_text)
        assert len(embedding) == 1536

    def test_parse_embedding_padding(self):
        """Parse embedding shorter than 1536 dims → pad with 0.0."""
        from src.services.rag_search import _parse_embedding
        short_text = "0.5"
        embedding = _parse_embedding(short_text)
        assert len(embedding) == 1536
        assert embedding[0] == 0.5
        assert embedding[1] == 0.0  # Padded

    def test_parse_embedding_invalid(self):
        """Parse invalid embedding string raises ValueError."""
        from src.services.rag_search import _parse_embedding
        with pytest.raises(ValueError):
            _parse_embedding("not,a,number,xyz")

    def test_is_float_validation(self):
        """Float validation works correctly."""
        from src.services.rag_search import _is_float
        assert _is_float("0.5") is True
        assert _is_float("-0.3") is True
        assert _is_float("1.0") is True
        assert _is_float("1.5") is False  # > 1.0
        assert _is_float("-1.5") is False  # < -1.0
        assert _is_float("abc") is False
        assert _is_float("") is False

    @pytest.mark.asyncio
    async def test_fallback_text_search(self):
        """Fallback text search returns results when DB available."""
        from src.services.rag_search import _fallback_text_search

        with patch('src.services.rag_search.DatabaseManager') as mock_db_class:
            mock_db = AsyncMock()
            mock_db.pool = MagicMock(get_size=MagicMock(return_value=1))
            mock_db_class.return_value = mock_db
            mock_db.fetch = AsyncMock(return_value=[])  # No results

            results = await _fallback_text_search(
                query="Стук при торможении",
                limit=5,
                min_relevance=0.7,
                compatibility_filter=None,
            )

            assert isinstance(results, list)


# ====================================================================
# Redis Cache Tests
# ====================================================================

class TestRedisKBCache:
    """Tests for Redis KB cache."""

    def test_cache_key_generation_deterministic(self):
        """Cache key is deterministic for same parameters."""
        from src.services.redis_kb_cache import _make_cache_key

        key1 = _make_cache_key("Стук при торможении", limit=5, min_relevance=0.7)
        key2 = _make_cache_key("Стук при торможении", limit=5, min_relevance=0.7)
        assert key1 == key2

    def test_cache_key_different_query(self):
        """Cache key differs for different queries."""
        from src.services.redis_kb_cache import _make_cache_key

        key1 = _make_cache_key("Стук при торможении")
        key2 = _make_cache_key("Перегрев двигателя")
        assert key1 != key2

    def test_cache_key_includes_car_ids(self):
        """Cache key includes car_ids in hash."""
        from src.services.redis_kb_cache import _make_cache_key

        key1 = _make_cache_key("test", car_ids=["car-1", "car-2"])
        key2 = _make_cache_key("test", car_ids=["car-3", "car-4"])
        assert key1 != key2

    def test_cache_key_order_independent(self):
        """Car IDs order doesn't affect cache key."""
        from src.services.redis_kb_cache import _make_cache_key

        key1 = _make_cache_key("test", car_ids=["car-2", "car-1"])
        key2 = _make_cache_key("test", car_ids=["car-1", "car-2"])
        assert key1 == key2  # Should be sorted internally

    def test_cache_key_different_limit(self):
        """Cache key differs for different limits."""
        from src.services.redis_kb_cache import _make_cache_key

        key1 = _make_cache_key("test", limit=5)
        key2 = _make_cache_key("test", limit=10)
        assert key1 != key2

    def test_cache_prefix(self):
        """Cache keys use correct prefix."""
        from src.services.redis_kb_cache import _make_cache_key, CACHE_PREFIX

        key = _make_cache_key("test")
        assert key.startswith(CACHE_PREFIX)

    @pytest.mark.asyncio
    async def test_get_cached_search_no_redis(self):
        """get_cached_search returns None when redis is None."""
        from src.services.redis_kb_cache import get_cached_search

        result = await get_cached_search(
            query="test",
            car_ids=None,
            limit=5,
            min_relevance=0.7,
            redis_conn=None,
        )
        assert result is None

    @pytest.mark.asyncio
    async def test_cache_search_no_redis(self):
        """cache_search silently skips when redis is None."""
        from src.services.redis_kb_cache import cache_search

        # Should not raise
        await cache_search(
            query="test",
            results=[{"id": "1", "title": "Test"}],
            car_ids=None,
            limit=5,
            min_relevance=0.7,
            redis_conn=None,
        )

    @pytest.mark.asyncio
    async def test_invalidate_cache_no_redis(self):
        """invalidate_on_kb_change returns 0 when redis is None."""
        from src.services.redis_kb_cache import invalidate_on_kb_change

        result = await invalidate_on_kb_change(redis_conn=None)
        assert result == 0


# ====================================================================
# KB Search Router Tests
# ====================================================================

class TestKBSearchRouter:
    """Tests for KB search endpoint."""

    def test_search_response_model(self):
        """KBSearchResponse model validates correctly."""
        from src.routers.kb_search import KBSearchResponse, KBSearchResult

        result = KBSearchResult(
            id="test-1",
            title="Test Title",
            content="Test content here",
            category="diagnosis_guide",
            relevance_score=0.85,
            car_compatibility=None,
        )
        assert result.id == "test-1"
        assert result.relevance_score == 0.85

        response = KBSearchResponse(
            results=[result],
            total=1,
            query="test query",
        )
        assert response.total == 1
        assert len(response.results) == 1

    def test_search_request_validation(self):
        """KBSearchRequest validates constraints."""
        from src.routers.kb_search import KBSearchRequest
        from pydantic import ValidationError

        # Valid request
        req = KBSearchRequest(query="Стук при торможении")
        assert req.query == "Стук при торможении"
        assert req.limit == 5  # default
        assert req.min_relevance == 0.7  # default

        # Query too short
        with pytest.raises(ValidationError):
            KBSearchRequest(query="abc")

        # Query too long
        with pytest.raises(ValidationError):
            KBSearchRequest(query="x" * 2001)

        # Limit too high
        with pytest.raises(ValidationError):
            KBSearchRequest(query="test", limit=21)

        # Limit too low
        with pytest.raises(ValidationError):
            KBSearchRequest(query="test", limit=0)


# ====================================================================
# Integration: KB Router + Search + Cache
# ====================================================================

class TestKBIntegration:
    """Integration tests for KB CRUD + search + cache."""

    def test_kb_entries_has_sample_data(self):
        """KB entries router has sample data."""
        from src.routers.kb_entries import _KB_DB

        assert len(_KB_DB) >= 3
        assert "kb-sample-001" in _KB_DB
        assert "kb-sample-002" in _KB_DB
        assert "kb-sample-003" in _KB_DB

    def test_kb_sample_001_category(self):
        """Sample entry 001 has correct category."""
        from src.routers.kb_entries import _KB_DB
        from src.routers.kb_models import KB_CATEGORY

        entry = _KB_DB["kb-sample-001"]
        assert entry["category"] == KB_CATEGORY.DIAGNOSIS_GUIDE

    def test_kb_sample_002_has_compatibility(self):
        """Sample entry 002 has car_compatibility_json."""
        from src.routers.kb_entries import _KB_DB

        entry = _KB_DB["kb-sample-002"]
        assert entry["car_compatibility_json"] is not None
        assert "Toyota" in entry["car_compatibility_json"]

    def test_kb_sample_003_is_draft(self):
        """Sample entry 003 is in draft status."""
        from src.routers.kb_entries import _KB_DB
        from src.routers.kb_models import KB_STATUS

        entry = _KB_DB["kb-sample-003"]
        assert entry["status"] == KB_STATUS.DRAFT

    def test_kb_models_have_enums(self):
        """KB models define category and status enums."""
        from src.routers.kb_models import KB_CATEGORY, KB_STATUS

        assert KB_CATEGORY.DIAGNOSIS_GUIDE == "diagnosis_guide"
        assert KB_CATEGORY.PARTS_CATALOG == "parts_catalog"
        assert KB_CATEGORY.REPAIR_MANUAL == "repair_manual"
        assert KB_CATEGORY.TROUBLESHOOTING == "troubleshooting"

        assert KB_STATUS.DRAFT == "draft"
        assert KB_STATUS.PUBLISHED == "published"
        assert KB_STATUS.ARCHIVED == "archived"
        assert KB_STATUS.DELETED == "deleted"

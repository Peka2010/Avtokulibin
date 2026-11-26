"""KB Entry Models — Pydantic schemas for knowledge base CRUD.

Covers KB entry creation, update, and response (API Contract §KB).
Category ENUM and status ENUM per data model.
"""

from __future__ import annotations

from typing import Optional
from pydantic import BaseModel, Field, field_validator


# ─── Category ENUM ──────────────────────────────────────────────────

class KB_CATEGORY:
    DIAGNOSIS_GUIDE = "diagnosis_guide"
    PARTS_CATALOG = "parts_catalog"
    REPAIR_MANUAL = "repair_manual"
    TROUBLESHOOTING = "troubleshooting"

    VALUES = [DIAGNOSIS_GUIDE, PARTS_CATALOG, REPAIR_MANUAL, TROUBLESHOOTING]


# ─── Status ENUM ────────────────────────────────────────────────────

class KB_STATUS:
    DRAFT = "draft"
    REVIEWING = "reviewing"
    PUBLISHED = "published"
    REJECTED = "rejected"
    ARCHIVED = "archived"
    DELETED = "deleted"

    VALUES = [DRAFT, REVIEWING, PUBLISHED, REJECTED, ARCHIVED, DELETED]


# ─── Request Schemas ────────────────────────────────────────────────


class KBEntryCreateRequest(BaseModel):
    """Request to create a KB entry."""
    title: str = Field(..., min_length=1, max_length=500, description="Entry title")
    content: str = Field(..., min_length=10, max_length=50000, description="Entry content body")
    category: str = Field(..., description=f"Category from {KB_CATEGORY.VALUES}")
    car_compatibility_json: Optional[str] = Field(None, description="JSON car compatibility filter")

    @field_validator("category")
    @classmethod
    def validate_category(cls, v: str) -> str:
        if v not in KB_CATEGORY.VALUES:
            raise ValueError(f"Category must be one of {KB_CATEGORY.VALUES}")
        return v


class KBEntryUpdateRequest(BaseModel):
    """Request to update a KB entry."""
    title: Optional[str] = Field(None, min_length=1, max_length=500, description="Entry title")
    content: Optional[str] = Field(None, min_length=10, max_length=50000, description="Entry content body")
    category: Optional[str] = Field(None, description=f"Category from {KB_CATEGORY.VALUES}")
    car_compatibility_json: Optional[str] = Field(None, description="JSON car compatibility filter")
    status: Optional[str] = Field(None, description=f"Status from {KB_STATUS.VALUES}")

    @field_validator("category")
    @classmethod
    def validate_category(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in KB_CATEGORY.VALUES:
            raise ValueError(f"Category must be one of {KB_CATEGORY.VALUES}")
        return v

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in KB_STATUS.VALUES:
            raise ValueError(f"Status must be one of {KB_STATUS.VALUES}")
        return v


# ─── Response Schemas ───────────────────────────────────────────────


class KBEntryResponse(BaseModel):
    """Single KB entry response (API Contract §KB)."""
    id: str = Field(..., description="Entry UUID")
    title: str = Field(..., description="Entry title")
    content: str = Field(..., description="Entry content body")
    category: str = Field(..., description="Entry category")
    car_compatibility_json: Optional[str] = Field(None, description="JSON car compatibility filter")
    relevance_score: Optional[float] = Field(None, ge=0.0, le=1.0, description="Relevance score")
    status: str = Field(..., description="Entry status")
    created_by: Optional[str] = Field(None, description="Creator user ID")
    created_at: str = Field(..., description="Creation timestamp ISO-8601")
    updated_at: str = Field(..., description="Last update timestamp ISO-8601")


class KBEntryListResponse(BaseModel):
    """Paginated KB entry list response."""
    items: list[KBEntryResponse] = Field(default_factory=list)
    total: int = Field(ge=0, description="Total entries")
    page: int = Field(ge=1, description="Current page")
    page_size: int = Field(ge=1, le=100, description="Page size")


# ─── Moderation Request Schemas ─────────────────────────────────────


class KBReviewRequest(BaseModel):
    """Request to submit/review a KB entry."""
    action: str = Field(..., description="Action: 'submit', 'approve', or 'reject'")
    comment: Optional[str] = Field(None, max_length=2000, description="Reviewer comment (required for reject)")

    @field_validator("action")
    @classmethod
    def validate_action(cls, v: str) -> str:
        allowed = ["submit", "approve", "reject"]
        if v not in allowed:
            raise ValueError(f"Action must be one of {allowed}")
        return v

    @field_validator("comment")
    @classmethod
    def validate_comment(cls, v: Optional[str], info) -> Optional[str]:
        action = info.data.get("action", "")
        if action == "reject" and (not v or not v.strip()):
            raise ValueError("Comment is required for 'reject' action")
        return v


class KBReviewResponse(BaseModel):
    """Response after review action."""
    id: str = Field(..., description="Entry UUID")
    title: str = Field(..., description="Entry title")
    status: str = Field(..., description="New status after review")
    reviewed_by: Optional[str] = Field(None, description="Reviewer user ID")
    reviewed_at: Optional[str] = Field(None, description="Review timestamp ISO-8601")
    comment: Optional[str] = Field(None, description="Reviewer comment")

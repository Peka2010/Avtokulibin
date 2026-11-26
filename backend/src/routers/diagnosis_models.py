# Diagnosis Models
# Pydantic v2 schemas for diagnosis endpoints

"""
Diagnosis request/response Pydantic models.

Defines schemas for AI diagnosis creation, confirmation,
clarification, and history listing.
"""

from __future__ import annotations

from enum import Enum
from typing import Annotated, List, Optional

from pydantic import BaseModel, Field, field_validator


class ConfidenceLevel(str, Enum):
    """Derived confidence level from the numeric confidence score."""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class DiagnosisStatus(str, Enum):
    """Valid states in the diagnosis state machine."""
    PENDING = "pending"
    ANALYZING = "analyzing"
    COMPLETE = "complete"
    CONFIRMED = "confirmed"
    CLARIFIED = "clarified"
    FAILED = "failed"
    ARCHIVED = "archived"


class DiagnosisCause(BaseModel):
    """A potential diagnosis cause with probability."""

    description: Annotated[str, Field(min_length=1, max_length=2000)]
    probability: Annotated[float, Field(ge=0.0, le=1.0)]
    recommended_action: Optional[Annotated[str, Field(max_length=1000)]] = None
    parts_count: Optional[int] = Field(None, ge=0)


class DiagnoseRequest(BaseModel):
    """Create a new AI diagnosis."""

    car_id: Annotated[str, Field(description="UUID of the user's car")]
    query: Annotated[str, Field(min_length=10, max_length=2000, description="Problem description")]

    @field_validator("query")
    @classmethod
    def validate_query_not_whitespace(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Query cannot be only whitespace")
        return value


class DiagnoseResponse(BaseModel):
    """Response after diagnosis (full or streaming final chunk)."""

    id: str
    car_id: str
    user_id: str
    query: str
    causes: List[DiagnosisCause] = Field(default_factory=list)
    confidence: Annotated[float, Field(ge=0.0, le=1.0, default=0.0)]
    confidence_level: ConfidenceLevel = ConfidenceLevel.LOW
    stc_warning_message: Optional[str] = None
    is_confirmed: bool = False
    status: DiagnosisStatus = DiagnosisStatus.PENDING
    needs_stc: bool = False
    parts_needed: bool = False
    follow_up_questions: List[str] = Field(default_factory=list)
    suggested_parts_query: Optional[str] = None
    created_at: str


class ConfirmDiagnosisResponse(BaseModel):
    """Alias for DiagnoseResponse used on /diagnose/{id}/confirm."""

    id: str
    car_id: str
    user_id: str
    query: str
    causes: List[DiagnosisCause] = Field(default_factory=list)
    confidence: Annotated[float, Field(ge=0.0, le=1.0, default=0.0)]
    confidence_level: ConfidenceLevel = ConfidenceLevel.LOW
    stc_warning_message: Optional[str] = None
    is_confirmed: bool = False
    status: DiagnosisStatus = DiagnosisStatus.PENDING
    needs_stc: bool = False
    parts_needed: bool = False
    follow_up_questions: List[str] = Field(default_factory=list)
    suggested_parts_query: Optional[str] = None
    created_at: str


class DiagnosisHistoryItem(BaseModel):
    """One item in the diagnosis history list."""

    id: str
    car_id: str
    query: str
    causes: List[DiagnosisCause] = Field(default_factory=list)
    confidence: Annotated[float, Field(ge=0.0, le=1.0, default=0.0)]
    status: DiagnosisStatus = DiagnosisStatus.PENDING
    is_confirmed: bool = False
    created_at: str


class DiagnosisHistoryResponse(BaseModel):
    """Paginated diagnosis history."""

    items: List[DiagnosisHistoryItem]
    total: int
    page: int
    page_size: int

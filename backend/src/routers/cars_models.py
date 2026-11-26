# Cars Models
# Pydantic v2 schemas for cars CRUD endpoints

"""
Cars request/response Pydantic models.

Defines schemas for car creation, update, listing, and catalog search.
VIN encryption is handled at the application level (Fernet) before storage.
"""

from __future__ import annotations

import re
from typing import Annotated, Optional

from pydantic import BaseModel, Field, field_validator

# VIN pattern: 17 chars, excludes I, O, Q (can be confused with 1, 0)
_VIN_RE = re.compile(r"^[A-HJ-NPR-Z0-9]{17}$")

BODY_TYPES = [
    "sedan", "suv", "hatchback", "wagon",
    "coupe", "minivan", "truck", "other",
]


# ── Request schemas ──────────────────────────────────────────────


class CarCreateRequest(BaseModel):
    """Create a new car for the authenticated user."""

    make: Annotated[str, Field(min_length=1, max_length=100)]
    model: Annotated[str, Field(min_length=1, max_length=100)]
    year: Annotated[int, Field(ge=1950, le=2030)]
    vin: Optional[Annotated[str, Field(pattern=r"^[A-HJ-NPR-Z0-9]{17}$")]] = None
    body_type: Optional[Annotated[str, Field(pattern=r"^(sedan|suv|hatchback|wagon|coupe|minivan|truck|other)$")]] = None
    engine: Optional[Annotated[str, Field(max_length=100)]] = None

    @field_validator("body_type")
    @classmethod
    def validate_body_type(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and value not in BODY_TYPES:
            raise ValueError(f"body_type must be one of {BODY_TYPES}")
        return value


class CarUpdateRequest(BaseModel):
    """Update an existing car (all fields optional)."""

    make: Optional[Annotated[str, Field(max_length=100)]] = None
    model: Optional[Annotated[str, Field(max_length=100)]] = None
    year: Optional[Annotated[int, Field(ge=1950, le=2030)]] = None
    vin: Optional[Annotated[str, Field(pattern=r"^[A-HJ-NPR-Z0-9]{17}$")]] = None
    body_type: Optional[Annotated[str, Field(pattern=r"^(sedan|suv|hatchback|wagon|coupe|minivan|truck|other)$")]] = None
    engine: Optional[Annotated[str, Field(max_length=100)]] = None

    @field_validator("body_type")
    @classmethod
    def validate_body_type(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and value not in BODY_TYPES:
            raise ValueError(f"body_type must be one of {BODY_TYPES}")
        return value


# ── Response schemas ─────────────────────────────────────────────


class CarResponse(BaseModel):
    """Car response (VIN is never returned in plaintext)."""

    id: str
    make: str
    model: str
    year: int
    vin: Optional[str] = None  # Masked/removed in response
    body_type: Optional[str] = None
    engine: Optional[str] = None
    is_primary: bool = False
    created_at: str


class CarListResponse(BaseModel):
    """Paginated list of cars."""

    items: list[CarResponse]
    total: int
    page: int
    page_size: int


class CarCatalogEntry(BaseModel):
    """Car catalog entry for search results."""

    make: str
    model: str
    year: int
    body_types: list[str] = Field(default_factory=list)

# Auth Request/Response Models
# Pydantic v2 schemas for authentication endpoints

"""
Authentication request and response Pydantic models.

Defines schemas for SMS request/verify, token refresh, logout,
user profile, and password management endpoints.
"""

from __future__ import annotations

import re
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator

# E.164 phone number regex
_PHONE_RE = re.compile(r"^\+[1-9]\d{10,14}$")


# ── Request schemas ──────────────────────────────────────────────


class PhoneRequest(BaseModel):
    """Request body containing a phone number."""

    phone: str = Field(..., description="Phone number in E.164 format (e.g. +79991234567)")

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        """Validate that phone number is in E.164 format."""
        if not _PHONE_RE.match(value):
            raise ValueError(
                f"Invalid phone format: {value!r}. Must be E.164 (e.g. +79991234567)."
            )
        return value


class SmsVerifyRequest(BaseModel):
    """SMS verification request."""

    phone: str = Field(..., description="Phone number in E.164 format")
    code: str = Field(..., description="6-digit verification code sent via SMS")

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        if not _PHONE_RE.match(value):
            raise ValueError("Invalid phone format. Must be E.164.")
        return value

    @field_validator("code")
    @classmethod
    def validate_code(cls, value: str) -> str:
        if not value.isdigit() or len(value) != 6:
            raise ValueError("Code must be exactly 6 digits.")
        return value


class PasswordSetRequest(BaseModel):
    """Request body for setting a user password.

    FIX (Retro 2.16): Password complexity validation — must contain
    at least one uppercase, one lowercase, one digit, and one special char.
    """

    password: str = Field(
        ...,
        min_length=8,
        max_length=128,
        description="New password (min 8 chars, 1 upper, 1 lower, 1 digit, 1 special)",
    )

    @field_validator("password")
    @classmethod
    def validate_password_complexity(cls, value: str) -> str:
        """Enforce password complexity: uppercase, lowercase, digit, special char."""
        if not re.search(r"[A-ZАЯЁ]", value):
            raise ValueError("Password must contain at least one uppercase letter.")
        if not re.search(r"[a-zа-яё]", value):
            raise ValueError("Password must contain at least one lowercase letter.")
        if not re.search(r"\d", value):
            raise ValueError("Password must contain at least one digit.")
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>_\-+=\[\]\\;'/`~]", value):
            raise ValueError("Password must contain at least one special character.")
        return value


class PasswordVerifyRequest(BaseModel):
    """Request body for verifying a password (used alongside SMS code)."""

    password: str = Field(..., min_length=8, max_length=128)


class ProfileUpdateRequest(BaseModel):
    """Request body for updating user profile fields."""

    display_name: Optional[str] = Field(None, min_length=1, max_length=128)
    # Extensible: additional fields can be added here in future sprints


class TokenRefreshRequest(BaseModel):
    """Request body for token refresh.

    FIX (ARCH-BACKEND-006): Added idempotency_key to prevent
    duplicate refreshes from mobile client thundering herd.
    """

    refresh_token: str = Field(..., description="Current refresh JWT token")
    idempotency_key: Optional[str] = Field(
        None,
        description="Idempotency key to deduplicate concurrent refresh requests",
    )


class LogoutRequest(BaseModel):
    """Request body for logout (revoke refresh token).

    FIX (ARCH-BACKEND-005): Removed refresh_token from logout body —
    the refresh token is extracted from the Bearer access token's payload.
    The client no longer needs to know/hold the refresh token for logout.
    """

    pass  # No body fields — refresh token derived from Bearer token


# ── Response schemas ─────────────────────────────────────────────


class TokenResponse(BaseModel):
    """JWT token pair response.

    FIX (ARCH-BACKEND-004): Added user_id to match API contract.
    FIX (2.3-03): token_type is lowercase 'bearer' per spec enum.
    """

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds until access token expiry
    user_id: Optional[str] = Field(None, description="User UUID (included for client-side caching)")


class SmsRequestResponse(BaseModel):
    """Response after SMS code is requested (matches API contract 01-API-Contract.yaml)."""

    message: str = "SMS-код отправлен"
    code_expires_in_seconds: int = 300


class RateLimitResponse(BaseModel):
    """Response when SMS rate limit is exceeded."""

    message: str = "Превышен лимит запросов. Попробуйте позже."
    retry_after: int = 300  # seconds


class UserProfileResponse(BaseModel):
    """User profile read from /me endpoint."""

    id: str
    phone: str  # masked
    has_password: bool
    has_biometric: bool
    created_at: datetime
    car_count: int
    diagnosis_count: int
    is_locked: bool
    locked_until: Optional[datetime] = None
    is_suspended: bool
    suspended_reason: Optional[str] = None


class MeResponse(BaseModel):
    """Alias for UserProfileResponse used on /auth/me and /users/me."""

    id: str
    phone: str
    has_password: bool
    has_biometric: bool
    created_at: datetime
    car_count: int
    diagnosis_count: int
    is_locked: bool
    locked_until: Optional[datetime] = None
    is_suspended: bool
    suspended_reason: Optional[str] = None


# Re-export so consumers don't need to know the internal name
UserResponse = UserProfileResponse

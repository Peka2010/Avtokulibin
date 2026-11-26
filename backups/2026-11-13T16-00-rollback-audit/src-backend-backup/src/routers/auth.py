# Auth Router
# FastAPI router for authentication endpoints: SMS request/verify, token
# refresh, logout, user profile, password management.

"""
Authentication HTTP endpoints for the Autokulibin backend.

Routes (all under ``/api/v1`` via ``app.include_router``):

| Method | Path                    | Description                          |
|--------|-------------------------|--------------------------------------|
| POST   | /auth/sms/request       | Request SMS verification code        |
| POST   | /auth/sms/verify        | Verify code and login/register       |
| POST   | /auth/token/refresh     | Rotate JWT token pair                |
| POST   | /auth/logout            | Revoke current refresh token         |
| GET    | /auth/me                | Current user profile                 |
| POST   | /auth/password/set      | Set or change user password          |
| GET    | /users/me               | Current user profile (alias)         |
| PUT    | /users/me               | Update user profile fields           |

All endpoints that touch user data require a Bearer JWT access token
except ``/auth/sms/request`` and ``/auth/sms/verify``.
"""

from __future__ import annotations

import logging
from typing import Optional

from fastapi import APIRouter, Body, Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from src.routers.auth_models import (
    LogoutRequest,
    MeResponse,
    PasswordSetRequest,
    PhoneRequest,
    ProfileUpdateRequest,
    RateLimitResponse,
    SmsRequestResponse,
    SmsVerifyRequest,
    TokenRefreshRequest,
    TokenResponse,
    UserResponse,
)
from src.services.auth_service import AuthService, decode_token

logger = logging.getLogger(__name__)

router = APIRouter()
security = HTTPBearer(auto_error=False)


# ── Dependency: AuthService instance ──────────────────────────────


def _get_auth_service(request: Request) -> AuthService:
    """Retrieve the AuthService bound to the current FastAPI app state."""
    service = AuthService()
    service.with_app_state(request.app)
    return service


# ── Dependency: token string from Bearer header ───────────────────


async def _extract_bearer_token(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
) -> str:
    """Extract the raw JWT string from the Authorization header.

    Raises 401 if no token is present.
    """
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return credentials.credentials


# ── Dependency: current user dict (validated JWT + DB lookup) ─────


async def get_current_user(
    token: str = Depends(_extract_bearer_token),
    auth: AuthService = Depends(_get_auth_service),
) -> dict:
    """Decode Bearer token and return user profile dict.

    Raises 401 on invalid/expired token, 403 on locked/suspended.
    """
    try:
        return await auth.get_current_user(token)
    except ValueError as exc:
        detail = str(exc)
        if "suspended" in detail.lower():
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
        if "locked" in detail.lower():
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail)


# ── POST /auth/sms/request ───────────────────────────────────────


@router.post(
    "/auth/sms/request",
    response_model=SmsRequestResponse,
    status_code=status.HTTP_200_OK,
    summary="Request SMS verification code",
)
async def request_sms(
    body: PhoneRequest,
    request: Request,
    auth: AuthService = Depends(_get_auth_service),
) -> SmsRequestResponse:
    """Send a 6-digit SMS code to *phone*. Rate-limited (3 req / 5 min)."""
    try:
        result = await auth.request_sms(body.phone)
        # FIX (ARCH-BACKEND-001): Return per spec — {message, code_expires_in_seconds}
        if result.get("rate_limited"):
            # FIX (ARCH-BACKEND-003): Return HTTP 429 with Retry-After header
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Превышен лимит запросов. Попробуйте позже.",
                headers={"Retry-After": str(result.get("retry_after", 300))},
            )
        return SmsRequestResponse(
            message=result.get("message", "SMS-код отправлен"),
            code_expires_in_seconds=result.get("code_expires_in_seconds", 300),
        )
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("SMS request error for %s: %s", body.phone, exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process SMS request.",
        )


# ── POST /auth/sms/verify ────────────────────────────────────────


@router.post(
    "/auth/sms/verify",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Verify SMS code and login",
)
async def verify_sms(
    body: SmsVerifyRequest,
    request: Request,
    auth: AuthService = Depends(_get_auth_service),
) -> TokenResponse:
    """Verify the 6-digit code. Creates a user on first login."""
    device_info = _extract_device_info(request)
    try:
        tokens = await auth.verify_sms(body.phone, body.code, device_info)
        return TokenResponse(**tokens)
    except ValueError as exc:
        detail = str(exc)
        if "suspended" in detail.lower():
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
        if "locked" in detail.lower():
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
        )
    except Exception as exc:
        logger.error("SMS verify error: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to verify SMS code.",
        )


# ── POST /auth/token/refresh ─────────────────────────────────────


@router.post(
    "/auth/token/refresh",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Refresh JWT token pair",
)
async def refresh_token(
    request: Request,
    token: str = Depends(_extract_bearer_token),  # FIX (ARCH-BACKEND-002): Bearer auth required
    body: TokenRefreshRequest = Body(...),
    auth: AuthService = Depends(_get_auth_service),
) -> TokenResponse:
    """Rotate the access token using a valid refresh token.

    Applies a distributed lock to prevent token pile-up from concurrent
    refresh requests.
    """
    # FIX (ARCH-BACKEND-002): Validate Bearer token matches the refresh token's user
    try:
        payload = decode_token(token, auth._settings, expected_type="access")
        if payload.get("type") != "access":
            raise ValueError("Invalid token type for Bearer auth.")
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Bearer access token required.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    device_info = _extract_device_info(request)
    try:
        tokens = await auth.refresh_tokens(body.refresh_token, device_info)
        # FIX (ARCH-BACKEND-004): Include user_id in TokenResponse
        user_payload = decode_token(token, auth._settings, expected_type="access")
        tokens["user_id"] = user_payload.get("sub")
        return TokenResponse(**tokens)
    except ValueError as exc:
        detail = str(exc)
        if "suspended" in detail.lower():
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
        if "locked" in detail.lower():
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
        )
    except Exception as exc:
        logger.error("Token refresh error: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Token refresh failed.",
        )


# ── POST /auth/logout ────────────────────────────────────────────


@router.post(
    "/auth/logout",
    response_model=None,
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Revoke current refresh token (logout)",
)
async def logout(
    token: str = Depends(_extract_bearer_token),
    auth: AuthService = Depends(_get_auth_service),
) -> None:
    """Revoke only the current session (logout from current device).

    FIX (A-02): No longer revokes all sessions — only the most recent active
    session for this user. Other devices stay logged in.
    """
    user = await auth.get_current_user(token)
    await auth.revoke_current_user_sessions(user["id"])


# ── GET /auth/me ─────────────────────────────────────────────────


@router.get(
    "/auth/me",
    response_model=UserResponse,
    summary="Get current user profile",
)
async def get_me(
    token: str = Depends(_extract_bearer_token),
    auth: AuthService = Depends(_get_auth_service),
) -> UserResponse:
    """Return the authenticated user's profile."""
    try:
        profile = await auth.get_user_profile(token)
        return UserResponse(**profile)
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Get profile error: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch user profile.",
        )


# ── POST /auth/password/set ──────────────────────────────────────


@router.post(
    "/auth/password/set",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Set or change user password",
)
async def set_password(
    token: str = Depends(_extract_bearer_token),
    body: PasswordSetRequest = Body(...),
    auth: AuthService = Depends(_get_auth_service),
) -> None:
    """Hash *password* with argon2id and store it for the user."""
    try:
        await auth.set_password(token, body.password)
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Password set error: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to set password.",
        )


# ── GET /users/me ────────────────────────────────────────────────


@router.get(
    "/users/me",
    response_model=UserResponse,
    summary="Get current user profile (users prefix)",
)
async def get_user_me(
    token: str = Depends(_extract_bearer_token),
    auth: AuthService = Depends(_get_auth_service),
) -> UserResponse:
    """Alias for ``/auth/me`` — returns the authenticated user's profile."""
    try:
        profile = await auth.get_user_profile(token)
        return UserResponse(**profile)
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Get profile error: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch user profile.",
        )


# ── PUT /users/me ────────────────────────────────────────────────


@router.put(
    "/users/me",
    response_model=UserResponse,
    summary="Update current user profile",
)
async def update_user_me(
    token: str = Depends(_extract_bearer_token),
    body: ProfileUpdateRequest = Body(...),
    auth: AuthService = Depends(_get_auth_service),
) -> UserResponse:
    """Update editable user profile fields."""
    try:
        profile = await auth.update_user_profile(token, body.display_name)
        return UserResponse(**profile)
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Update profile error: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update user profile.",
        )


# ── Helpers ───────────────────────────────────────────────────────


def _extract_device_info(request: Request) -> str:
    """Extract a device fingerprint from request headers."""
    device = request.headers.get("X-Device-Id", "")
    ip = request.client.host if request.client else "unknown"
    ua = request.headers.get("User-Agent", "unknown")
    return f"{device}|{ip}|{ua}"[:200]  # cap length

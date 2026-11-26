"""Shared Auth Utilities — DRY authentication for routers.

Exports:
    - security: HTTPBearer instance (auto_error=False for optional auth)
    - require_auth: FastAPI dependency that extracts and validates Bearer token
    - get_user_from_token: Decodes JWT payload → {"id": str, "role": str}
    - require_admin: FastAPI dependency that requires user role == "admin"

Replaces duplicated _extract_bearer_token / _decode_user_from_token
from individual routers (parts, techcards, billing, collections).

TD-03: Shared auth module extraction
"""

from __future__ import annotations

from typing import Optional

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from src.core.config import settings as app_settings

# Singleton — shared across all routers
security = HTTPBearer(auto_error=False)


async def require_auth(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
) -> str:
    """
    FastAPI dependency that extracts and validates Bearer JWT token.

    Returns the raw token string (caller must decode if needed).
    Raises 401 if no token provided or token is invalid/expired.

    Usage:
        @router.get("/endpoint")
        async def my_endpoint(token: str = Depends(require_auth)):
            ...
    """
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return credentials.credentials


def get_user_from_token(token: str) -> dict:
    """
    Decode JWT access token and return user payload.

    Args:
        token: Raw Bearer token string

    Returns:
        Dict with "id" (str) and "role" (str, defaults to "user")

    Raises:
        HTTPException(401) if token is invalid, expired, or wrong type
    """
    try:
        payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
        if payload.get("type") != "access":
            raise ValueError("Invalid token type.")
        return {"id": payload["sub"], "role": payload.get("role", "user")}
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
            headers={"WWW-Authenticate": "Bearer"},
        )


def require_admin(token: str = Depends(require_auth)) -> dict:
    """
    FastAPI dependency that requires admin role.

    Returns the user payload dict.
    Raises 403 if user is not admin.

    Usage:
        @router.post("/admin/endpoint")
        async def admin_endpoint(user: dict = Depends(require_admin)):
            ...
    """
    user = get_user_from_token(token)
    if user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required.",
        )
    return user

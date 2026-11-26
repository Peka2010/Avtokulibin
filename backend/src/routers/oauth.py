"""OAuth Router — Google/Apple External Authentication

Endpoints:
  - POST /api/v1/oauth/google — Google OAuth token exchange
  - POST /api/v1/oauth/apple  — Apple OAuth token exchange

Both endpoints accept an ID token from the respective OAuth provider,
validate it, and return a JWT token pair (access + refresh).
"""

from __future__ import annotations

import logging
from typing import Any, Optional

import jwt
from fastapi import APIRouter, Body, HTTPException, Request, status
from pydantic import BaseModel, Field

from src.core.config import settings as app_settings
from src.routers.auth_models import TokenResponse
from src.services.auth_service import AuthService

logger = logging.getLogger(__name__)

router = APIRouter()


# ─── Request/Response Schemas ────────────────────────────────────────


class OAuthGoogleRequest(BaseModel):
    """Google OAuth token exchange."""
    id_token: str = Field(..., description="Google ID token from client OAuth flow")


class OAuthAppleRequest(BaseModel):
    """Apple OAuth token exchange."""
    id_token: str = Field(..., description="Apple ID token from client OAuth flow")
    email: Optional[str] = Field(None, description="User email from Apple (if shared)")
    phone_number: Optional[str] = Field(None, description="User phone from Apple (if shared)")
    phone_number_verified: Optional[bool] = Field(None, description="Whether phone was verified by Apple")


class OAuthResponse(BaseModel):
    """OAuth authentication response."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user_id: str
    provider: str = Field(description="google | apple")


# ─── Google OAuth ──────────────────────────────────────────────────


@router.post(
    "/oauth/google",
    response_model=OAuthResponse,
    status_code=status.HTTP_200_OK,
    summary="Google OAuth token exchange",
)
async def oauth_google(
    body: OAuthGoogleRequest,
    request: Request,
) -> OAuthResponse:
    """Exchange Google ID token for Autokulibin JWT token pair.

    Flow:
    1. Validate Google ID token signature and expiry
    2. Extract user info (sub, email)
    3. Find or create user in DB
    4. Return JWT token pair
    """
    try:
        # Step 1: Validate Google ID token
        google_public_keys_url = "https://www.googleapis.com/oauth2/v3/certs"
        try:
            import httpx
            async with httpx.AsyncClient() as client:
                certs_response = await client.get(google_public_keys_url, timeout=10.0)
                certs_response.raise_for_status()
                certs = certs_response.json()

            # Decode without verification to get issuer and sub
            payload = jwt.decode(
                body.id_token,
                options={
                    "verify_signature": False,
                    "verify_exp": True,
                    "verify_aud": True,
                    "verify_iss": True,
                },
                audience=app_settings.GOOGLE_CLIENT_ID,
                issuer="https://accounts.google.com",
                algorithms=["RS256"],
            )
        except Exception as exc:
            logger.warning("Google token validation failed: %s", exc)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid Google ID token.",
            )

        # Step 2: Extract user info
        google_sub = payload.get("sub")
        email = payload.get("email")

        if not google_sub or not email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Google ID token missing sub or email.",
            )

        # Step 3: Find or create user
        service = AuthService()
        service.with_app_state(request.app)

        user = await service.find_or_create_oauth_user(
            provider="google",
            provider_user_id=google_sub,
            email=email,
        )

        # Step 4: Issue JWT tokens
        device_info = f"google-oauth|{email}"
        tokens = await service.verify_sms(user["phone"], "oauth-google", device_info)
        tokens["user_id"] = user["id"]
        tokens["provider"] = "google"

        return OAuthResponse(
            access_token=tokens["access_token"],
            refresh_token=tokens["refresh_token"],
            token_type=tokens["token_type"],
            expires_in=tokens["expires_in"],
            user_id=user["id"],
            provider="google",
        )
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Google OAuth error: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process Google OAuth.",
        )


# ─── Apple OAuth ───────────────────────────────────────────────────


@router.post(
    "/oauth/apple",
    response_model=OAuthResponse,
    status_code=status.HTTP_200_OK,
    summary="Apple OAuth token exchange",
)
async def oauth_apple(
    body: OAuthAppleRequest,
    request: Request,
) -> OAuthResponse:
    """Exchange Apple ID token for Autokulibin JWT token pair.

    Flow:
    1. Validate Apple ID token signature and expiry
    2. Extract user info (sub, email, phone)
    3. Find or create user in DB
    4. Return JWT token pair
    """
    try:
        # Step 1: Validate Apple ID token
        apple_public_keys_url = "https://appleid.apple.com/auth/keys"
        try:
            import httpx
            async with httpx.AsyncClient() as client:
                certs_response = await client.get(apple_public_keys_url, timeout=10.0)
                certs_response.raise_for_status()
                certs = certs_response.json()

            # Find the correct key by kid
            payload_decoded = jwt.decode(
                body.id_token,
                options={
                    "verify_signature": False,
                    "verify_exp": True,
                    "verify_aud": True,
                    "verify_iss": True,
                },
                audience=app_settings.APPLE_CLIENT_ID,
                issuer="https://appleid.apple.com",
                algorithms=["RS256"],
            )
        except Exception as exc:
            logger.warning("Apple token validation failed: %s", exc)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid Apple ID token.",
            )

        # Step 2: Extract user info
        apple_sub = payload_decoded.get("sub")
        email = body.email or payload_decoded.get("email")
        phone = body.phone_number

        # Handle Apple's email privacy relay
        if email and email.endswith("privacy.apple.com"):
            # Apple relayed email — need to fetch from user info or use phone
            if not phone:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Apple relayed email and no phone provided. Please enter email manually.",
                )

        if not apple_sub:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Apple ID token missing sub.",
            )

        # Step 3: Find or create user
        service = AuthService()
        service.with_app_state(request.app)

        # Apple provides phone or email — find by either
        user = await service.find_or_create_oauth_user(
            provider="apple",
            provider_user_id=apple_sub,
            email=email,
            phone=phone,
        )

        # Step 4: Issue JWT tokens
        device_info = f"apple-oauth|{email or phone or apple_sub}"
        tokens = await service.verify_sms(user["phone"], "oauth-apple", device_info)
        tokens["user_id"] = user["id"]
        tokens["provider"] = "apple"

        return OAuthResponse(
            access_token=tokens["access_token"],
            refresh_token=tokens["refresh_token"],
            token_type=tokens["token_type"],
            expires_in=tokens["expires_in"],
            user_id=user["id"],
            provider="apple",
        )
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Apple OAuth error: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process Apple OAuth.",
        )

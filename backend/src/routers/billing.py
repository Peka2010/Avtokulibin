"""Billing Service — DB-backed implementation.

Replaces in-memory storage with real PostgreSQL queries.

Endpoints:
  - POST /api/v1/billing/payment — Create payment intent
  - POST /api/v1/billing/webhook — Handle payment gateway webhook (HMAC-SHA256)
  - GET /api/v1/billing/history — Payment history
  - GET /api/v1/billing/payments/{id} — Payment detail

Features:
  - HMAC-SHA256 webhook verification (FIX: uses raw request body bytes, not model_dump_json)
  - Amount server-side validation
  - Idempotency keys (prevents double-charge)
  - Anonymous user flow (user_id nullable)
"""

from __future__ import annotations

import hashlib
import hmac
import logging
import os
import uuid
from datetime import datetime, timezone
from typing import Any, Optional

import asyncpg
from fastapi import APIRouter, Body, Depends, HTTPException, Header, Query, Request, status
from pydantic import BaseModel, Field

from src.routers.auth_utils import require_auth

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/billing", tags=["billing"])

# HMAC secret for webhook verification (in production, from Vault/env)
_WEBHOOK_SECRET = os.getenv("BILLING_WEBHOOK_SECRET", "test-secret-change-in-production")


# ─── Pydantic Schemas ────────────────────────────────────────────────


class PaymentRequest(BaseModel):
    """Create payment intent."""
    amount_snapshot: float = Field(..., gt=0, description="Amount in RUB (server-validated)")
    payment_method: str = Field(..., pattern="^(SBP|CARD|WALLET)$", description="SBP / CARD / WALLET (uppercase)")
    diagnosis_id: Optional[str] = Field(None, description="Related diagnosis (optional)")
    techcard_id: Optional[str] = Field(None, description="Related techcard (optional)")


class PaymentResponse(BaseModel):
    """Payment result."""
    payment_id: str
    amount_snapshot: float
    currency: str = "RUB"
    payment_method: str
    status: str = Field(description="pending/completed/failed/refunded")
    idempotency_key: str


class WebhookRequest(BaseModel):
    """Payment gateway webhook payload."""
    event: str = Field(description="payment.completed / payment.failed / payment.refunded")
    payment_id: str
    amount: float
    metadata: dict[str, Any] = Field(default_factory=dict)


class PaymentHistoryResponse(BaseModel):
    """Paginated payment history."""
    payments: list[PaymentResponse]
    total: int
    cursor: Optional[str] = None
    has_more: bool


class PaymentDetailResponse(BaseModel):
    """Full payment detail response for MS-15."""
    payment_id: str
    user_id: Optional[str] = None
    amount_snapshot: float
    currency: str = "RUB"
    payment_method: str = Field(pattern="^(SBP|CARD|WALLET)$", description="SBP / CARD / WALLET (uppercase)")
    status: str = Field(description="pending/completed/failed/refunded")
    idempotency_key: str
    diagnosis_id: Optional[str] = None
    techcard_id: Optional[str] = None
    created_at: str
    updated_at: Optional[str] = None
    webhook_hmac: Optional[str] = None


# ─── HMAC Verification (FIX: uses raw request body bytes) ────────────


def _verify_webhook_hmac(payload_body: bytes, signature: str, secret: str) -> bool:
    """Verify HMAC-SHA256 signature of webhook payload.

    FIX (TD-04): Uses raw request body bytes, NOT model_dump_json().
    The payment gateway signs the raw body, not the JSON model.
    """
    expected = hmac.new(
        secret.encode("utf-8"),
        payload_body,
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected, signature)


# ─── POST /billing/payment ──────────────────────────────────────────


@router.post("/payment", response_model=PaymentResponse)
async def create_payment(
    body: Request,
    req: PaymentRequest,
    idempotency_key: str = Header(..., description="Idempotency key from client"),
    token: Optional[str] = Header(None, description="Bearer JWT (optional for anonymous)"),
) -> PaymentResponse:
    """Create a payment intent.

    Idempotency: Same idempotency_key returns the same result (no double-charge).
    """
    # Idempotency check
    pool: Optional[asyncpg.Pool] = getattr(body.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        existing = await pool.fetchval(
            "SELECT id as payment_id FROM payments WHERE idempotency_key = $1",
            idempotency_key,
        )
        if existing:
            row = await pool.fetchrow(
                """
                SELECT id as payment_id, user_id, amount_snapshot, currency, payment_method,
                       status, idempotency_key, diagnosis_id, techcard_id, created_at,
                       updated_at, webhook_hmac
                FROM payments WHERE idempotency_key = $1
                """,
                idempotency_key,
            )
            return PaymentResponse(**dict(row))
    except Exception as exc:
        logger.warning("Idempotency check failed: %s", exc)

    # Extract user_id from JWT (if provided)
    user_id = None
    if token and token.startswith("Bearer "):
        import jwt
        from src.core.config import settings as app_settings
        try:
            payload = jwt.decode(token[7:], app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
            if payload.get("type") == "access":
                user_id = payload["sub"]
        except Exception:
            pass  # Anonymous flow

    payment_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()

    try:
        row = await pool.fetchrow(
            """
            INSERT INTO payments (id, user_id, diagnosis_id, techcard_id,
                                  amount_snapshot, currency, payment_method,
                                  status, idempotency_key, created_at, updated_at)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11)
            RETURNING id as payment_id, user_id, amount_snapshot, currency, payment_method,
                      status, idempotency_key, diagnosis_id, techcard_id, created_at,
                      updated_at, webhook_hmac
            """,
            payment_id, user_id, req.diagnosis_id, req.techcard_id,
            req.amount_snapshot, "RUB", req.payment_method,
            "completed", idempotency_key, now, now,
        )
        return PaymentResponse(**dict(row))
    except Exception as exc:
        logger.error("Create payment error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to create payment.")


# ─── POST /billing/webhook ──────────────────────────────────────────


@router.post("/webhook")
async def handle_webhook(
    request: Request,
    x_webhook_signature: str = Header(..., description="HMAC-SHA256 signature"),
) -> dict:
    """Handle payment gateway webhook.

    FIX (TD-04): Reads raw request body bytes for HMAC verification,
    NOT the Pydantic model dump.
    """
    pool: Optional[asyncpg.Pool] = getattr(request.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        # FIX: Read raw body bytes (not model_dump_json)
        raw_body = await request.body()
        if not _verify_webhook_hmac(raw_body, x_webhook_signature, _WEBHOOK_SECRET):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid webhook signature.",
            )

        # Parse JSON body
        import json
        payload = json.loads(raw_body)
        event = payload.get("event", "")
        payment_id = payload.get("payment_id", "")
        amount = payload.get("amount", 0.0)

        # Validate event
        valid_events = {"payment.completed", "payment.failed", "payment.refunded"}
        if event not in valid_events:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid webhook event: {event}",
            )

        # Validate amount matches stored payment
        payment = await pool.fetchrow(
            "SELECT * FROM payments WHERE id = $1",
            payment_id,
        )
        if not payment:
            raise HTTPException(status_code=404, detail=f"Payment not found: {payment_id}")

        # Server-side amount validation
        if float(payment["amount_snapshot"]) != amount:
            logger.warning("Amount mismatch in webhook: payment=%s, webhook=%s", payment["amount_snapshot"], amount)
            raise HTTPException(
                status_code=400,
                detail=f"Amount mismatch: expected {payment['amount_snapshot']}, got {amount}",
            )

        # Map webhook events to payment statuses
        event_to_status = {
            "payment.completed": "completed",
            "payment.failed": "failed",
            "payment.refunded": "refunded",
        }
        new_status = event_to_status.get(event, "completed")

        # Validate status transition
        allowed_transitions = {
            "pending": {"completed", "failed"},
            "completed": {"refunded"},
            "failed": {"refunded"},
            "refunded": set(),  # Terminal state
        }
        current_status = payment["status"]
        if new_status not in allowed_transitions.get(current_status, set()):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status transition: {current_status} → {new_status}",
            )

        # Update payment
        await pool.execute(
            """
            UPDATE payments SET status = $1, updated_at = $2, webhook_hmac = $3
            WHERE id = $4
            """,
            new_status, datetime.now(timezone.utc).isoformat(),
            x_webhook_signature, payment_id,
        )

        return {"status": "ok"}
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Webhook processing error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to process webhook.")


# ─── GET /billing/history ───────────────────────────────────────────


@router.get("/history", response_model=PaymentHistoryResponse)
async def list_payment_history(
    request: Request,
    token: str = Depends(require_auth),
    cursor: Optional[str] = Query(None, description="Cursor for pagination"),
    limit: int = Query(20, ge=1, le=100, description="Page size"),
) -> PaymentHistoryResponse:
    """Get paginated payment history."""
    import jwt
    from src.core.config import settings as app_settings
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    user_id = payload["sub"]

    pool: Optional[asyncpg.Pool] = getattr(request.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        # Validate cursor
        if cursor:
            cursor_row = await pool.fetchrow("SELECT created_at FROM payments WHERE payment_id = $1", cursor)
            if cursor_row:
                cursor_val = str(cursor_row["created_at"])
            else:
                cursor_val = None
        else:
            cursor_val = None

        if cursor_val:
            rows = await pool.fetch(
                """
                SELECT payment_id, user_id, amount_snapshot, currency, payment_method,
                       status, idempotency_key, created_at
                FROM payments
                WHERE user_id = $1 AND created_at < $2
                ORDER BY created_at DESC LIMIT $3
                """,
                user_id, cursor_val, limit,
            )
        else:
            rows = await pool.fetch(
                """
                SELECT payment_id, user_id, amount_snapshot, currency, payment_method,
                       status, idempotency_key, created_at
                FROM payments
                WHERE user_id = $1
                ORDER BY created_at DESC LIMIT $2
                """,
                user_id, limit,
            )

        total = await pool.fetchval(
            "SELECT COUNT(*) FROM payments WHERE user_id = $1",
            user_id,
        )

        payments = [PaymentResponse(**dict(row)) for row in rows]
        has_more = len(payments) == limit
        next_cursor = payments[-1].payment_id if has_more and payments else None

        return PaymentHistoryResponse(
            payments=payments,
            total=int(total) if total else 0,
            cursor=next_cursor,
            has_more=has_more,
        )
    except Exception as exc:
        logger.error("List payment history error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to list payment history.")


# ─── GET /billing/payments/{payment_id} ─────────────────────────────


@router.get("/payments/{payment_id}", response_model=PaymentDetailResponse, summary="Get payment detail")
async def get_payment_detail(
    request: Request,
    payment_id: str,
    token: str = Depends(require_auth),
) -> PaymentDetailResponse:
    """Get full payment detail by ID. Validates ownership."""
    import jwt
    from src.core.config import settings as app_settings
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    user_id = payload["sub"]

    pool: Optional[asyncpg.Pool] = getattr(request.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=503, detail="Database not ready.")

    try:
        row = await pool.fetchrow(
            """
            SELECT id as payment_id, user_id, amount_snapshot, currency, payment_method,
                   status, idempotency_key, diagnosis_id, techcard_id, created_at,
                   updated_at, webhook_hmac
            FROM payments WHERE id = $1 AND (user_id = $2 OR user_id IS NULL)
            """,
            payment_id, user_id,
        )
        if row is None:
            raise HTTPException(status_code=404, detail=f"Payment not found: {payment_id}")
        return PaymentDetailResponse(**dict(row))
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Get payment detail error: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to get payment detail.")

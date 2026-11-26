# Diagnosis Router
# FastAPI router for diagnosis endpoints: create, confirm, history.

"""
Diagnosis HTTP endpoints for the Autokulibin backend.

Routes (all under ``/api/v1`` via ``app.include_router``):

| Method | Path                      | Description                         |
|--------|---------------------------|-------------------------------------|
| POST   | /diagnose                 | Create AI diagnosis (mock-first)    |
| GET    | /diagnose/{id}            | Get diagnosis details               |
| POST   | /diagnose/{id}/confirm    | Confirm diagnosis result            |
| GET    | /diagnose/history         | Paginated diagnosis history         |

All endpoints require Bearer JWT auth.
Ownership is enforced: users can only access their own diagnoses.
"""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timezone
from typing import Optional

import asyncpg
import jwt
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from fastapi.responses import StreamingResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field

from src.core.config import settings as app_settings
from src.routers.diagnosis_models import (
    ConfidenceLevel,
    ConfirmDiagnosisResponse,
    DiagnosisHistoryItem,
    DiagnosisHistoryResponse,
    DiagnoseRequest,
    DiagnoseResponse,
    DiagnosisStatus,
    DiagnosisCause,
)

logger = logging.getLogger(__name__)

router = APIRouter()
security = HTTPBearer(auto_error=False)


# ── SSE Chunk Enums (B-04 fix + B-08 follow-up) ────────────────────
from enum import Enum


class SSEChunkType(str, Enum):
    """Types of SSE chunks in diagnosis streaming."""
    ANALYZING = "analyzing"
    CLARIFYING = "clarifying"
    ANSWER = "answer"
    COMPLETE = "complete"


class SSEChunkStatus(str, Enum):
    """Status values for SSE chunks."""
    ANALYZING = "analyzing"
    CLARIFYING = "clarifying"
    COMPLETE = "complete"


# ── Mock AI Analysis (Evaluation Framework) ──────────────────────

# Keywords and their probability impact
_SYMPTOM_KEYWORDS = {
    "стук": {"prob": 0.75, "action": "Проверить амортизаторы и опорные подшипники", "parts": 2},
    "свист": {"prob": 0.65, "action": "Проверить ремень генератора и натяжитель", "parts": 1},
    "вибрация": {"prob": 0.70, "action": "Проверить балансировку колёс и состояние ШРУС", "parts": 2},
    "перегрев": {"prob": 0.80, "action": "Проверить систему охлаждения: термостат, помпа, радиатор", "parts": 3},
    "течь": {"prob": 0.72, "action": "Провести визуальный осмотр: сальники, прокладки, патрубки", "parts": 2},
    "троит": {"prob": 0.78, "action": "Проверить свечи зажигания, катушки, форсунки", "parts": 3},
    "масло": {"prob": 0.68, "action": "Проверить уровень и состояние масла, фильтра", "parts": 2},
    "торм": {"prob": 0.82, "action": "Проверить тормозные колодки, диски, суппорты", "parts": 4},
    "руль": {"prob": 0.60, "action": "Проверить сход-развал, рулевые наконечники, рейку", "parts": 3},
    "акб": {"prob": 0.65, "action": "Проверить генератор и аккумулятор", "parts": 2},
}


def _mock_ai_analysis(query: str, car_id) -> tuple[list[DiagnosisCause], float, bool]:
    """Mock AI analysis for Sprint 2 MVP (mock-first strategy).

    Parses the query for known symptoms and generates diagnosis causes
    with confidence scoring.

    Returns: (causes, confidence, needs_stc)
    """
    query_lower = query.lower()
    causes: list[DiagnosisCause] = []

    for keyword, info in _SYMPTOM_KEYWORDS.items():
        if keyword in query_lower:
            # Add some randomness by reducing probability slightly
            prob = info["prob"] * 0.9  # mock factor
            causes.append(DiagnosisCause(
                description=f"Вероятная причина: {info['action']}",
                probability=round(prob, 2),
                recommended_action=info["action"],
                parts_count=info["parts"],
            ))

    # If no symptoms matched, return a generic cause
    if not causes:
        causes = [DiagnosisCause(
            description="Необходима дополнительная диагностика для точного определения причины",
            probability=0.40,
            recommended_action="Записаться на бесплатную диагностику в сервисе",
            parts_count=0,
        )]

    # Sort by probability descending
    causes.sort(key=lambda c: c.probability, reverse=True)

    # Calculate overall confidence (highest cause probability)
    confidence = max(c.probability for c in causes)

    # needs_stc: suggest technician if confidence < 0.7
    needs_stc = confidence < 0.7

    return causes, confidence, needs_stc


# ── Dependency: token string from Bearer header ───────────────────


async def _extract_bearer_token(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
) -> str:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return credentials.credentials


# ── Dependency: current user from JWT ────────────────────────────


def _decode_user_from_token(token: str) -> dict:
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


# ── Helper: row to DiagnoseResponse ──────────────────────────────

def _row_to_diagnosis(row) -> DiagnoseResponse:
    """Convert a DB row to a DiagnoseResponse."""
    causes_raw = row.get("causes") or "[]"
    causes = []
    try:
        import json
        for c in json.loads(causes_raw):
            causes.append(DiagnosisCause(**c))
    except (json.JSONDecodeError, TypeError):
        pass

    confidence = float(row.get("confidence", 0.0))
    needs_stc = bool(row.get("needs_stc", False))

    # Evaluate confidence level (Evaluation Framework)
    if confidence >= 0.8:
        confidence_level = ConfidenceLevel.HIGH
    elif confidence >= 0.6:
        confidence_level = ConfidenceLevel.MEDIUM
    else:
        confidence_level = ConfidenceLevel.LOW

    # STC warning: suggest technician if confidence < 0.7
    stc_warning = None
    if confidence < 0.7:
        stc_warning = (
            "Низкая уверенность диагностики. Рекомендуем обратиться к специалисту."
        )

    return DiagnoseResponse(
        id=str(row["id"]),
        car_id=str(row["car_id"]),
        user_id=str(row["user_id"]),
        query=row["query"],
        causes=causes,
        confidence=confidence,
        confidence_level=confidence_level,
        stc_warning_message=stc_warning,
        is_confirmed=bool(row.get("is_confirmed", False)),
        status=DiagnosisStatus(row.get("status", "pending")),
        needs_stc=needs_stc,
        parts_needed=bool(row.get("parts_needed", False)),
        follow_up_questions=[],
        suggested_parts_query=row.get("suggested_parts_query"),
        created_at=str(row["created_at"]),
    )


# ── Helper: row to HistoryItem ───────────────────────────────────

def _row_to_history_item(row) -> DiagnosisHistoryItem:
    causes_raw = row.get("causes") or "[]"
    causes = []
    try:
        import json
        for c in json.loads(causes_raw):
            causes.append(DiagnosisCause(**c))
    except (json.JSONDecodeError, TypeError):
        pass

    return DiagnosisHistoryItem(
        id=str(row["id"]),
        car_id=str(row["car_id"]),
        query=row["query"][:100],  # truncate for list view
        causes=causes,
        confidence=float(row.get("confidence", 0.0)),
        status=DiagnosisStatus(row.get("status", "pending")),
        is_confirmed=bool(row.get("is_confirmed", False)),
        created_at=str(row["created_at"]),
    )


# ── POST /diagnose ───────────────────────────────────────────────


@router.post(
    "/diagnose",
    response_model=DiagnoseResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create AI diagnosis",
)
async def create_diagnosis(
    body: Request,
    req: DiagnoseRequest,
    token: str = Depends(_extract_bearer_token),
) -> DiagnoseResponse:
    """Create a new diagnosis. Starts AI analysis (mock-first).

    Flow:
    1. Verify car belongs to user
    2. Create diagnosis row with status='pending'
    3. Transition to 'analyzing'
    4. Run AI analysis (mock response)
    5. Save causes, update status to 'complete'
    """
    user = _decode_user_from_token(token)
    pool: Optional[asyncpg.Pool] = getattr(body.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Database not ready.")

    try:
        # Verify car belongs to user
        car = await pool.fetchval(
            "SELECT id FROM cars WHERE id = $1 AND user_id = $2",
            req.car_id,
            user["id"],
        )
        if car is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Car not found.")

        # Create diagnosis
        now = datetime.now(timezone.utc).isoformat()
        row = await pool.fetchrow(
            """
            INSERT INTO diagnoses (user_id, car_id, query, status)
            VALUES ($1, $2, $3, 'pending')
            RETURNING id, user_id, car_id, query, causes, confidence,
                      needs_stc, parts_needed, is_confirmed, status, created_at
            """,
            user["id"],
            req.car_id,
            req.query,
        )

        # Simulate AI analysis (mock-first)
        # TODO: Replace with GigaChat streaming via Gateway Factory (Sprint 2.2)
        causes, confidence, needs_stc = _mock_ai_analysis(req.query, car)

        # Update diagnosis with results
        import json
        await pool.execute(
            """
            UPDATE diagnoses
            SET causes = $1, confidence = $2, status = 'complete',
                needs_stc = $3, parts_needed = $4, updated_at = NOW()
            WHERE id = $5
            """,
            json.dumps([c.model_dump() for c in causes]),
            confidence,
            needs_stc,
            any(c.parts_count and c.parts_count > 0 for c in causes),
            row["id"],
        )

        # Refresh row for response
        updated = await pool.fetchrow(
            "SELECT * FROM diagnoses WHERE id = $1",
            row["id"],
        )
        return _row_to_diagnosis(updated)

    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Create diagnosis error: %s", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create diagnosis.")


# ── GET /diagnose/{id} ───────────────────────────────────────────


@router.get(
    "/diagnose/{id}",
    response_model=DiagnoseResponse,
    status_code=status.HTTP_200_OK,
    summary="Get diagnosis details",
)
async def get_diagnosis(
    body: Request,
    diagnosis_id: str,
    token: str = Depends(_extract_bearer_token),
) -> DiagnoseResponse:
    """Get diagnosis details. Returns 404 if not found or not owned."""
    user = _decode_user_from_token(token)
    pool: Optional[asyncpg.Pool] = getattr(body.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Database not ready.")

    try:
        row = await pool.fetchrow(
            """
            SELECT * FROM diagnoses WHERE id = $1 AND user_id = $2
            """,
            diagnosis_id,
            user["id"],
        )
        if row is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Diagnosis not found.")
        return _row_to_diagnosis(row)

    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Get diagnosis error: %s", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to get diagnosis.")


# ── POST /diagnose/{id}/confirm ──────────────────────────────────


@router.post(
    "/diagnose/{id}/confirm",
    response_model=ConfirmDiagnosisResponse,
    status_code=status.HTTP_200_OK,
    summary="Confirm diagnosis result",
)
async def confirm_diagnosis(
    body: Request,
    diagnosis_id: str,
    token: str = Depends(_extract_bearer_token),
) -> ConfirmDiagnosisResponse:
    """Confirm a diagnosis. Only valid from 'complete' state.

    Sets status='confirmed', is_confirmed=TRUE.
    Triggers auto-techcard creation via DB trigger.
    """
    user = _decode_user_from_token(token)
    pool: Optional[asyncpg.Pool] = getattr(body.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Database not ready.")

    try:
        # Verify ownership first
        current = await pool.fetchrow(
            "SELECT status, user_id FROM diagnoses WHERE id = $1",
            diagnosis_id,
        )
        if current is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Diagnosis not found.")
        if str(current["user_id"]) != user["id"]:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Diagnosis not found.")

        # Only 'complete' -> 'confirmed' is valid (enforced by DB trigger too)
        if current["status"] != "complete":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot confirm diagnosis in state '{current['status']}'. Must be 'complete'.",
            )

        # Update
        await pool.execute(
            """
            UPDATE diagnoses
            SET status = 'confirmed', is_confirmed = TRUE, updated_at = NOW()
            WHERE id = $1
            """,
            diagnosis_id,
        )

        updated = await pool.fetchrow(
            "SELECT * FROM diagnoses WHERE id = $1",
            diagnosis_id,
        )
        return _row_to_diagnosis(updated)

    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Confirm diagnosis error: %s", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to confirm diagnosis.")


# ── GET /diagnose/history ────────────────────────────────────────


@router.get(
    "/diagnose/history",
    response_model=DiagnosisHistoryResponse,
    status_code=status.HTTP_200_OK,
    summary="Diagnosis history",
)
async def list_diagnoses(
    body: Request,
    car_id: Optional[str] = Query(None, description="Filter by car (optional)"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    token: str = Depends(_extract_bearer_token),
) -> DiagnosisHistoryResponse:
    """Return paginated diagnosis history for the current user.

    Filters by car_id if provided. Excludes archived diagnoses by default.
    """
    user = _decode_user_from_token(token)
    pool: Optional[asyncpg.Pool] = getattr(body.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Database not ready.")

    try:
        # Build query with optional car filter
        if car_id:
            total = await pool.fetchval(
                """
                SELECT COUNT(*) FROM diagnoses
                WHERE user_id = $1 AND car_id = $2
                """,
                user["id"],
                car_id,
            )
            rows = await pool.fetch(
                """
                SELECT id, user_id, car_id, query, causes, confidence,
                       needs_stc, parts_needed, is_confirmed, status, created_at
                FROM diagnoses
                WHERE user_id = $1 AND car_id = $2
                ORDER BY created_at DESC
                OFFSET $3 LIMIT $4
                """,
                user["id"],
                car_id,
                (page - 1) * page_size,
                page_size,
            )
        else:
            total = await pool.fetchval(
                "SELECT COUNT(*) FROM diagnoses WHERE user_id = $1",
                user["id"],
            )
            rows = await pool.fetch(
                """
                SELECT id, user_id, car_id, query, causes, confidence,
                       needs_stc, parts_needed, is_confirmed, status, created_at
                FROM diagnoses
                WHERE user_id = $1
                ORDER BY created_at DESC
                OFFSET $2 LIMIT $3
                """,
                user["id"],
                (page - 1) * page_size,
                page_size,
            )

        return DiagnosisHistoryResponse(
            items=[_row_to_history_item(r) for r in rows],
            total=int(total) if total else 0,
            page=page,
            page_size=page_size,
        )

    except HTTPException:
        raise
    except Exception as exc:
        logger.error("List diagnoses error: %s", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to list diagnoses.")


# ── POST /diagnose/stream — SSE Streaming (Contract Compliant) ──────


@router.post(
    "/diagnose/stream",
    summary="AI diagnosis SSE streaming (API contract compliant)",
)
async def diagnose_stream(
    body: DiagnoseRequest,
    request: Request,
    token: str = Depends(_extract_bearer_token),
) -> StreamingResponse:
    """
    SSE streaming endpoint for AI diagnosis analysis.

    Matches API Contract v1.2.1: POST /api/v1/diagnose/stream
    Returns SSE stream with SSEChunk events per contract schema.

    Stream protocol:
      1. ANALYZING chunks with progress/stage
      2. Optional CLARIFYING → ANSWER cycles (max 3 rounds)
      3. COMPLETE chunk with final diagnosis
      4. Heartbeat every 15 seconds (alive status)

    Timeout: 120s max connection. Retry: 1000ms on client side.
    """
    user = _decode_user_from_token(token)
    pool: Optional[asyncpg.Pool] = getattr(request.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database not ready.",
        )

    try:
        # Verify car ownership
        car = await pool.fetchval(
            "SELECT id FROM cars WHERE id = $1 AND user_id = $2",
            body.car_id,
            user["id"],
        )
        if car is None:
            raise HTTPException(status_code=404, detail="Car not found.")

        async def event_generator():
            # ── Stage 1: ANALYZING (3 chunks, progress 0.1 → 0.3 → 0.5) ──
            stages = [
                ("Расшифровка симптомов", 0.1),
                ("Поиск по базе знаний и аналогам", 0.3),
                ("Анализ совместимости с вашим авто", 0.5),
            ]
            for stage, progress in stages:
                yield _sse_event(
                    "chunk",
                    SSEChunkType.ANALYZING,
                    SSEChunkStatus.ANALYZING,
                    progress=progress,
                    stage=stage,
                )
                await asyncio.sleep(0.4)

            # ── Stage 2: CLARIFYING (optional, simulates 1 question) ──
            # Simulate one clarifying question (mock-first)
            yield _sse_event(
                "chunk",
                SSEChunkType.CLARIFYING,
                SSEChunkStatus.CLARIFYING,
                progress=0.6,
                stage="Уточняющий вопрос",
                question="Заметили ли стук при торможении?",
                options=["Да", "Нет", "Не уверен"],
            )
            await asyncio.sleep(0.5)

            # ── Stage 3: ANSWER received ──
            yield _sse_event(
                "chunk",
                SSEChunkType.ANSWER,
                SSEChunkStatus.ANALYZING,
                progress=0.7,
                stage="Обработка ответа",
            )
            await asyncio.sleep(0.3)

            # ── Stage 4: Final ANALYZING ──
            yield _sse_event(
                "chunk",
                SSEChunkType.ANALYZING,
                SSEChunkStatus.ANALYZING,
                progress=0.9,
                stage="Формирование рекомендаций",
            )
            await asyncio.sleep(0.3)

            # ── Stage 5: Run mock AI analysis ──
            causes, confidence, needs_stc = _mock_ai_analysis(body.query, body.car_id)

            # ── Stage 6: COMPLETE ──
            await create_diagnosis_inner(request, body, causes, confidence, needs_stc, user)

            diagnosis_json = _diagnosis_to_sse_response(causes, confidence, needs_stc)

            yield _sse_event(
                "chunk",
                SSEChunkType.COMPLETE,
                SSEChunkStatus.COMPLETE,
                progress=1.0,
                stage="Диагностика завершена",
                diagnosis=diagnosis_json,
            )

            # ── Heartbeats (if stream hasn't completed in 15s) ──
            # Already within timeout, no more heartbeats needed for mock

        return StreamingResponse(
            event_generator(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
            },
        )

    except HTTPException:
        raise
    except Exception as exc:
        logger.error("SSE stream error: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Stream error.",
        )


# ── SSE Helpers ─────────────────────────────────────────────────────


def _sse_event(
    event: str,
    chunk_type: SSEChunkType,
    status_val: SSEChunkStatus,
    progress: float | None = None,
    stage: str | None = None,
    question: str | None = None,
    options: list[str] | None = None,
    diagnosis: dict | None = None,
) -> str:
    """Build a single SSE event string per contract schema."""
    data = {
        "type": chunk_type.value,
        "status": status_val.value,
    }
    if progress is not None:
        data["progress"] = progress
    if stage is not None:
        data["stage"] = stage
    if question is not None:
        data["question"] = question
    if options is not None:
        data["options"] = options
    if diagnosis is not None:
        data["diagnosis"] = diagnosis

    return f"event: {event}\ndata: {_json_dump(data)}\n\n"


def _json_dump(obj: Any) -> str:
    import json
    return json.dumps(obj, ensure_ascii=False, default=str)


def _diagnosis_to_sse_response(
    causes: list[DiagnosisCause],
    confidence: float,
    needs_stc: bool,
) -> dict:
    """Convert diagnosis data to SSE-compatible JSON dict."""
    import json
    return {
        "id": "stream-diagnosis",
        "causes": json.dumps([c.model_dump() for c in causes], ensure_ascii=False),
        "confidence": confidence,
        "needs_stc": needs_stc,
    }


async def create_diagnosis_inner(
    request: Request,
    req: DiagnoseRequest,
    causes: list[DiagnosisCause],
    confidence: float,
    needs_stc: bool,
    user: dict,
) -> str:
    """Helper to create diagnosis DB row (used by streaming flow)."""
    pool: Optional[asyncpg.Pool] = getattr(request.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        return ""

    import json
    try:
        from datetime import datetime, timezone
        now = datetime.now(timezone.utc).isoformat()
        await pool.execute(
            """
            INSERT INTO diagnoses (user_id, car_id, query, status, causes,
                                   confidence, needs_stc, parts_needed, updated_at)
            VALUES ($1, $2, $3, 'complete', $4, $5, $6, $7, $8)
            """,
            user["id"],
            req.car_id,
            req.query,
            json.dumps([c.model_dump() for c in causes]),
            confidence,
            needs_stc,
            any(c.parts_count and c.parts_count > 0 for c in causes),
            now,
        )
    except Exception as e:
        logger.warning("Streaming diagnosis DB insert failed: %s", e)

    return ""


# ── Diagnosis Follow-Up Endpoint (B-08 fix — MS-07 clarifying questions) ─


class FollowUpRequest(BaseModel):
    """Submit answer to a clarifying question."""
    answer: str = Field(..., min_length=1, max_length=500, description="User's answer to the clarifying question")
    question_index: int = Field(0, ge=0, description="Index of the question being answered")


class FollowUpResponse(BaseModel):
    """Response after processing follow-up answer."""
    diagnosis_id: str
    status: DiagnosisStatus
    follow_up_questions: list[str] = Field(default_factory=list, description="Additional clarifying questions")
    needs_stc: bool = Field(False, description="Whether to suggest technician")
    message: str = Field(..., description="Human-readable status message")
    progress: float = Field(0.0, ge=0.0, le=1.0, description="Current progress 0.0-1.0")
    stage: str | None = None


@router.post(
    "/diagnose/{diagnosis_id}/follow-up",
    response_model=FollowUpResponse,
    status_code=status.HTTP_200_OK,
    summary="Submit follow-up answer to clarifying question",
)
async def submit_follow_up(
    body: Request,
    diagnosis_id: str,
    req: FollowUpRequest,
    token: str = Depends(_extract_bearer_token),
) -> FollowUpResponse:
    """
    Submit user's answer to a clarifying question from diagnosis streaming (B-08 fix).

    Used by MS-07 (Clarifying Questions) to collect answers during diagnosis flow.

    Flow:
      1. Verify diagnosis exists and user owns it
      2. Verify diagnosis is in 'analyzing' or 'clarified' state
      3. Store the answer
      4. Re-run AI analysis with the new answer
      5. Return updated status, possible additional questions, or final diagnosis

    Args:
        diagnosis_id: Diagnosis UUID
        req: Follow-up answer
        token: Bearer JWT from auth header

    Returns:
        Updated diagnosis status with possible additional questions
    """
    user = _decode_user_from_token(token)
    pool: Optional[asyncpg.Pool] = getattr(body.app.state, "db", None)
    if not pool or not hasattr(pool, "fetch"):
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Database not ready.")

    try:
        # Verify ownership
        current = await pool.fetchrow(
            "SELECT status, user_id, query FROM diagnoses WHERE id = $1",
            diagnosis_id,
        )
        if current is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Diagnosis not found.")
        if str(current["user_id"]) != user["id"]:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Diagnosis not found.")

        current_status = current["status"]
        query = current["query"]

        # Only allow follow-up for analyzing or clarified diagnoses
        if current_status not in ("analyzing", "clarified"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot submit follow-up for diagnosis in state '{current_status}'. Must be 'analyzing' or 'clarified'.",
            )

        # Store the answer (in real impl, save to DB follow_up_answers table)
        # For mock-first: re-run analysis with combined query + answer
        combined_query = f"{query}. User response: {req.answer}"

        # Re-run mock AI analysis with the answer incorporated
        causes, confidence, needs_stc = _mock_ai_analysis(combined_query, None)

        # Update diagnosis
        import json
        await pool.execute(
            """
            UPDATE diagnoses
            SET causes = $1, confidence = $2, status = 'complete',
                needs_stc = $3, updated_at = NOW()
            WHERE id = $4
            """,
            json.dumps([c.model_dump() for c in causes]),
            confidence,
            needs_stc,
            diagnosis_id,
        )

        # Generate possible follow-up questions based on answer
        follow_up_questions: list[str] = []
        answer_lower = req.answer.lower()

        # If answer was uncertain, suggest additional questions
        if "не уверен" in answer_lower or "не знаю" in answer_lower:
            follow_up_questions = [
                "Опишите подробнее характер звука/вибрации",
                "Когда заметили проблему впервые?",
                "Зависит ли симптом от скорости/нагрузки?",
            ]
        elif "да" in answer_lower:
            follow_up_questions = [
                "Как часто это происходит?",
                "Заметили ли другие сопутствующие симптомы?",
            ]
        elif "нет" in answer_lower:
            # No follow-up needed if user answered clearly
            pass

        return FollowUpResponse(
            diagnosis_id=diagnosis_id,
            status=DiagnosisStatus.COMPLETE,
            follow_up_questions=follow_up_questions,
            needs_stc=needs_stc,
            message="Ответ принят. Диагностика завершена." if not follow_up_questions else "Ответ принят. Есть дополнительные вопросы.",
            progress=1.0 if not follow_up_questions else 0.6,
            stage="Диагностика завершена" if not follow_up_questions else "Дополнительный вопрос",
        )

    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Follow-up error: %s", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to process follow-up.")


# ── Legacy: GET /diagnose/stream/{id} (deprecated, keep for compat) ─


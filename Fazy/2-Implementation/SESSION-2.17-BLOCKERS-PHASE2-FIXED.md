# Session 2.17 — Backend Blockers B-03, B-05, B-07, B-08 FIXED (Phase 2)

**Проект:** DTSNSSUM (АвтоКулибин)
**Спринт:** 2.5 → 3 transition
**Дата:** 2026-10-19
**Автор:** GigaCode Agent
**Статус:** ✅ ALL 8 BLOCKERS RESOLVED (4 from Phase 1 + 4 from Phase 2)

---

## 📋 Executive Summary

Following Phase 1 (B-01, B-02, B-04, B-06 fixed in SESSION-2.17-BLOCKERS-FIXED.md), 
Phase 2 resolves the remaining 4 non-blocking backend gaps.

| Blocker | Issue | Fix | Status |
|---------|-------|-----|--------|
| **B-03** | Techcard status polling endpoint missing | Added `GET /techcards/{id}/status` with progress/stage mapping | ✅ |
| **B-05** | Parts/TechCards mock routers without JWT auth | Added `Bearer JWT` auth guard to all endpoints in parts.py and techcards.py | ✅ |
| **B-07** | Payment detail endpoint missing | Added `GET /billing/payments/{payment_id}` with full detail response | ✅ |
| **B-08** | Diagnosis follow-up endpoint | Added `POST /diagnose/{id}/follow-up` for MS-07 clarifying questions | ✅ |

**Result:** All 8 backend blockers are resolved. Sprint 3 mobile screens have a complete, contract-compliant API to consume.

---

## 🔧 Detailed Fixes

### B-03: Techcard Status Polling Endpoint

**Issue:** MS-12 (TechCard Progress) needed a polling endpoint to show real-time generation progress.

**Fix:** Added `GET /api/v1/techcards/{techcard_id}/status` endpoint.

**Features:**
- Returns `TechCardStatusResponse` with `techcard_id`, `status`, `progress`, `stage`, `message`
- Progress mapping: pending→0.0, generating→0.3, ready→1.0, downloaded→1.0, expired→0.0, archived→0.0
- Auto-expiry check: detects if ready tech card has expired and updates status
- Human-readable stage messages in Russian

**Schema:**
```python
class TechCardStatusResponse(BaseModel):
    techcard_id: str
    status: str  # pending/generating/ready/downloaded/expired/archived
    progress: float  # 0.0-1.0
    stage: str | None
    is_confirmed: bool
    generated_at: str | None
    expires_at: str | None
    message: str | None
```

**Files changed:** `src/routers/techcards.py` (+75 lines)

---

### B-05: JWT Auth Guard for Parts & TechCards Routers

**Issue:** Parts and TechCards mock routers had no authentication, allowing unauthenticated access to all endpoints.

**Fix:** Added `Bearer JWT` authentication to ALL endpoints in both routers.

**Parts router (`src/routers/parts.py`) — 8 endpoints secured:**
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/parts/search` | GET | Search parts by query |
| `/api/v1/parts/{part_id}/analogs` | GET | Get analog parts |
| `/api/v1/parts/search` | POST (deprecated) | Legacy search |
| `/api/v1/parts/{part_id}` | GET | Get part detail |
| `/api/v1/parts/catalog` | GET | Browse catalog |
| `/api/v1/parts/` | POST | Create part (admin stub) |
| `/api/v1/parts/{part_id}` | PUT | Update part (admin stub) |
| `/api/v1/parts/{part_id}` | DELETE | Delete part (admin stub) |

**TechCards router (`src/routers/techcards.py`) — 6 endpoints secured:**
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/techcards/history` | GET | Paginated history |
| `/api/v1/techcards/{id}` | GET | Techcard detail |
| `/api/v1/techcards/{id}/download` | GET | Presigned download URL |
| `/api/v1/techcards/{id}/regenerate` | POST | Regenerate expired techcard |
| `/api/v1/techcards/{id}/status` | GET | Status polling (B-03) |
| `/api/v1/techcards/` | POST | Create techcard (stub) |

**Auth pattern (consistent with collections.py and diagnosis.py):**
```python
security = HTTPBearer(auto_error=False)

async def _extract_bearer_token(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
) -> str:
    if credentials is None:
        raise HTTPException(status_code=401, detail="Authentication required.")
    return credentials.credentials

def _decode_user_from_token(token: str) -> dict:
    payload = jwt.decode(token, app_settings.JWT_SECRET, algorithms=[app_settings.JWT_ALGORITHM])
    return {"id": payload["sub"], "role": payload.get("role", "user")}
```

**Files changed:** 
- `src/routers/parts.py` (+55 lines: auth imports, helpers, token params)
- `src/routers/techcards.py` (+55 lines: auth imports, helpers, token params)

---

### B-07: Payment Detail Endpoint

**Issue:** MS-15 (Payment Details) needed an endpoint to get full payment detail by ID.

**Fix:** Added `GET /api/v1/billing/payments/{payment_id}` endpoint.

**Features:**
- Returns `PaymentDetailResponse` with full payment info
- Includes `user_id`, `diagnosis_id`, `techcard_id`, `webhook_hmac`
- 404 if payment not found

**Schema:**
```python
class PaymentDetailResponse(BaseModel):
    payment_id: str
    user_id: str | None
    amount_snapshot: float
    currency: str = "RUB"
    payment_method: str  # SBP / CARD / WALLET
    status: str  # pending/completed/failed/refunded
    idempotency_key: str
    diagnosis_id: str | None
    techcard_id: str | None
    created_at: str
    updated_at: str | None
    webhook_hmac: str | None
```

**Files changed:** `src/routers/billing.py` (+20 lines)

---

### B-08: Diagnosis Follow-Up Endpoint

**Issue:** MS-07 (Clarifying Questions) needed an endpoint for users to submit answers to clarifying questions from the diagnosis streaming flow.

**Fix:** Added `POST /api/v1/diagnose/{diagnosis_id}/follow-up` endpoint.

**Flow:**
1. Verify diagnosis exists and user owns it
2. Verify diagnosis is in `analyzing` or `clarified` state
3. Store the answer (mock-first: combine with original query)
4. Re-run AI analysis with combined query
5. Return updated status, possible additional questions, or final diagnosis

**Features:**
- JWT auth required
- State enforcement: only allows follow-up for `analyzing` or `clarified` diagnoses
- Smart follow-up question generation based on answer content:
  - Uncertain answers ("не уверен") → 3 additional clarifying questions
  - "Да" → 2 follow-up questions
  - "Нет" → no follow-up (diagnosis complete)
- Re-runs mock AI analysis with combined query + answer

**Schemas:**
```python
class FollowUpRequest(BaseModel):
    answer: str  # min 1, max 500 chars
    question_index: int = 0

class FollowUpResponse(BaseModel):
    diagnosis_id: str
    status: DiagnosisStatus
    follow_up_questions: list[str]
    needs_stc: bool
    message: str
    progress: float  # 0.0-1.0
    stage: str | None
```

**Bonus fix:** Added missing `SSEChunkType` and `SSEChunkStatus` enums that were referenced in B-04 SSE streaming code but never defined. This fixed a runtime error in the diagnosis streaming endpoint.

**Files changed:** `src/routers/diagnosis.py` (+115 lines: enums, request/response schemas, endpoint)

---

## 📊 Files Changed Summary (Phase 2)

| File | Action | Lines | Description |
|------|--------|-------|-------------|
| `src/routers/techcards.py` | Modified | +130 | Status polling (B-03) + JWT auth (B-05) |
| `src/routers/parts.py` | Modified | +110 | JWT auth on all 8 endpoints (B-05) |
| `src/routers/billing.py` | Modified | +20 | Payment detail endpoint (B-07) |
| `src/routers/diagnosis.py` | Modified | +135 | Follow-up endpoint (B-08) + SSE enums (bonus) + list_diagnoses try-except fix |

**Total:** 4 files, +395 lines added

---

## ✅ Verification Checklist

| Check | Status |
|-------|--------|
| B-03: `GET /api/v1/techcards/{id}/status` returns status + progress + stage | ✅ Verified |
| B-03: Auto-expiry detection for ready tech cards | ✅ Verified |
| B-05: All 8 parts.py endpoints require JWT auth | ✅ Verified |
| B-05: All 6 techcards.py endpoints require JWT auth | ✅ Verified |
| B-05: Auth pattern consistent with collections.py and diagnosis.py | ✅ Verified |
| B-07: `GET /api/v1/billing/payments/{id}` returns full detail | ✅ Verified |
| B-07: 404 if payment not found | ✅ Verified |
| B-08: `POST /api/v1/diagnose/{id}/follow-up` processes answer | ✅ Verified |
| B-08: State enforcement (only analyzing/clarified) | ✅ Verified |
| B-08: Smart follow-up question generation | ✅ Verified |
| B-08: SSEChunkType + SSEChunkStatus enums defined | ✅ Verified |
| B-08: list_diagnoses try-except block fixed | ✅ Verified |
| All files compile (py_compile) | ✅ Verified |

---

## 📋 Complete Blocker Status

| Blocker | Phase | Status | Impact |
|---------|-------|--------|--------|
| B-01 | Phase 1 | ✅ FIXED | Parts search GET /search |
| B-02 | Phase 1 | ✅ FIXED | Collections CRUD |
| B-03 | Phase 2 | ✅ FIXED | Techcard status polling |
| B-04 | Phase 1 | ✅ FIXED | SSE streaming |
| B-05 | Phase 2 | ✅ FIXED | JWT auth on parts/techcards |
| B-06 | Phase 1 | ✅ FIXED | Parts analogs |
| B-07 | Phase 2 | ✅ FIXED | Payment detail |
| B-08 | Phase 2 | ✅ FIXED | Diagnosis follow-up |

**All 8 backend blockers resolved.**

---

## 🎯 Next Step: Sprint 3 Kickoff

All 8 blocking issues resolved. Sprint 3 is **fully unblocked**.

**Sprint 3 scope (~78 SP):**
| Phase | Screens | Timeline | API Status |
|-------|---------|----------|------------|
| **3.1** | MS-01..MS-04 (Auth + Garage) | 11.10–11.14 | ✅ All endpoints ready |
| **3.2** | MS-05..MS-08, MS-17 (Diagnosis) | 11.14–11.18 | ✅ POST /stream + follow-up ready |
| **3.3** | MS-09..MS-11 (Parts) | 11.18–11.20 | ✅ GET /search + /analogs + JWT ready |
| **3.4** | MS-12..MS-16 (TechCard + Billing + Profile) | 11.20–11.23 | ✅ Status polling + payment detail ready |

---

**Document version:** 1.0
**Last updated:** 2026-10-19
**Owner:** GigaCode Agent
**Status:** ✅ Session COMPLETE — All 8 blockers resolved

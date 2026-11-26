# Cross-Code-Review: Sprint 2.5 Blockers Phase 2 Fix

**Date:** 2026-10-19
**Scope:** B-03, B-05, B-07, B-08 fixes
**Files:** `techcards.py`, `parts.py`, `billing.py`, `diagnosis.py`
**Reviewer:** GigaCode Agent (automated cross-review)

---

## Findings

### Critical

**1. [billing.py:310] B-07 payment detail endpoint — no user ownership enforcement**

`GET /billing/payments/{payment_id}` authenticates the user (it's under `/billing` prefix which is registered with JWT-protected endpoints from `/api/v1`), but does NOT check that the requested payment belongs to the current user. Any authenticated user can enumerate or access another user's payment details by guessing `payment_id`.

The `_PAYMENTS_DB` stores `user_id` per payment, but `get_payment_detail()` never checks it:

```python
@router.get("/payments/{payment_id}", response_model=PaymentDetailResponse)
async def get_payment_detail(payment_id: str):
    if payment_id not in _PAYMENTS_DB:
        raise HTTPException(status_code=404, ...)
    payment = _PAYMENTS_DB[payment_id]
    return PaymentDetailResponse(**payment)  # ← No ownership check
```

**Impact:** PII leak — any user can view another user's `diagnosis_id`, `techcard_id`, and `amount_snapshot`.
**Fix direction:** Add `_extract_bearer_token` dependency, decode `user`, and check `payment["user_id"] == user["id"]` before returning.

---

**2. [billing.py:34] Webhook HMAC secret — not covered by production validation**

`_WEBHOOK_SECRET` defaults to `"test-secret-change-in-production"` and is NOT included in `_validate_secrets()` in `config.py`. The validation function checks `JWT_SECRET`, `PIE_CRYPTO_KEY`, `HEALTH_TOKEN` — but not `BILLING_WEBHOOK_SECRET`.

**Impact:** In production, HMAC verification silently uses the test secret, meaning any client can forge valid webhook signatures.
**Fix direction:** Add `BILLING_WEBHOOK_SECRET` to the `_validate_secrets()` dev-default check list.

---

**3. [billing.py:217] HMAC verification in `handle_webhook` is dead code**

The `_verify_webhook_hmac()` function is defined but never called. `handle_webhook` receives `x_webhook_signature` in the header but does not verify it against the payload. The comment `# Verify HMAC signature` is followed by `import fastapi` and `# For mock: skip` — the HMAC check is completely bypassed.

Additionally, `hmac.new()` on line 122 is a **Python 2 pattern** — in Python 3 the correct call is `hmac.new()` which actually works, but the variable naming `expected = hmac.new(...)` shadows the `hmac` module name which is poor practice.

**Impact:** Payment webhooks cannot be verified. Any attacker can trigger status transitions (completed/failed/refunded) by POSTing to `/webhook`.
**Fix direction:** Implement actual HMAC verification using raw request body bytes. Remove the dead `import fastapi` stub.

---

### High

**4. [parts.py, techcards.py, diagnosis.py, collections.py] Auth function duplication**

`_extract_bearer_token()` and `_decode_user_from_token()` are duplicated verbatim in 4 files:
- `collections.py` (lines 84-107)
- `parts.py` (lines 114-137)
- `techcards.py` (lines 96-119)
- `diagnosis.py` (lines 134-157)

**Impact:** If auth logic changes (e.g., token refresh, additional payload claims), all 4 files must be updated. Any divergence creates inconsistent security behavior.
**Fix direction:** Extract to `src/core/auth.py` or `src/routers/auth_utils.py` as a shared dependency.

---

**5. [parts.py:630-670] Admin-only endpoints (create/update/delete parts) — no role enforcement**

The 3 stub admin endpoints require JWT auth but do not check `user["role"] == "admin"`. Any authenticated user can call `POST /parts/`, `PUT /parts/{id}`, `DELETE /parts/{id}`.

**Impact:** No protection against casual tampering with the parts catalog.
**Fix direction:** Add role check: `if user.get("role") != "admin": raise HTTPException(403)`.

---

### Medium

**6. [techcards.py:200-220] In-memory DB mutation during paginated reads (race condition)**

`list_techcard_history()` mutates `_TECHCARDS_DB` status during a read-only pagination operation:

```python
for tc in page:
    tc["status"] = "expired"  # Mutates global state
for tc in page:
    _TECHCARDS_DB[tc["techcard_id"]]["status"] = tc["status"]
```

In an async context with multiple concurrent requests, this can cause TOCTOU races where two requests read the same status, then both write back — one overwriting the other's intermediate update.

**Impact:** Under load, status changes may be lost or incorrectly applied.
**Fix direction:** For mock-first: add a threading lock or use `asyncio.Lock`. For production: this is in-memory, so the entire mock pattern needs replacement.

---

**7. [diagnosis.py:751-754] Follow-up endpoint accepts `car_id=None` in `_mock_ai_analysis()`**

`_mock_ai_analysis()` internally uses `car_id` in its signature but the mock implementation doesn't use it (it only parses the query string for keywords). The follow-up endpoint passes `None` for `car_id`:

```python
causes, confidence, needs_stc = _mock_ai_analysis(combined_query, None)
```

This works by accident but breaks if `_mock_ai_analysis` starts using `car_id`.

**Impact:** Low — currently harmless, but creates a latent bug if the mock is replaced.
**Fix direction:** Update `_mock_ai_analysis` signature to `car_id: str | None = None` and add a guard if car_id is used in a real implementation.

---

### Low

**8. [parts.py, techcards.py, diagnosis.py] Hardcoded Russian strings in SSE events**

SSE streaming endpoint (`diagnose.py`) has hardcoded Russian stage names, questions, and options:
- `"Расшифровка симптомов"`, `"Заметили ли стук при торможении?"`, `["Да", "Нет", "Не уверен"]`

No i18n mechanism exists. If the app needs English or other languages, these must be refactored.

**Impact:** N/A for current scope (Russian-only app), but adds future refactoring cost.

---

9. **[diagnosis.py:735] `import json` inside `_row_to_diagnosis` and `_row_to_history_item`**

`import json` is called inside two frequently-called helper functions. While Python caches imports, this is a code smell that indicates the import should be at the module level.

**Fix direction:** Already imported at module level (line 7). The inline imports are redundant.

---

10. **[billing.py:300-325] No test coverage for new B-07 endpoint**

`get_payment_detail()` is a new endpoint that returns PII data. No tests exist for this endpoint or for the auth-gated endpoints in parts.py and techcards.py.

**Fix direction:** Add tests for 403 (unauthenticated) and 404 (not found) scenarios.

---

## Open Questions

1. **Is the `/billing` prefix registered separately?** `app.py` registers `billing.router` with `prefix="/api/v1/billing"`. This means the payment detail endpoint is at `/api/v1/billing/payments/{id}` — separate from `/api/v1/` auth middleware. Is there any implicit auth on `/api/v1/billing` paths, or is B-07's lack of auth the only gate?

2. **What's the expected JWT payload shape?** `_decode_user_from_token` checks `payload["sub"]` and `payload.get("role")`. Where are tokens issued, and is `role` always present? What happens with third-party OAuth tokens that may not have a `role` claim?

3. **Is there a rate limit on the follow-up endpoint?** Users can spam `POST /diagnose/{id}/follow-up` with arbitrary answers, each triggering a full mock AI re-analysis. Is there abuse potential?

---

## Summary

**Overall Risk: Medium-High**

The phase 2 fixes are functionally correct for their primary purpose — all 4 blockers (B-03, B-05, B-07, B-08) add the required endpoints and auth scaffolding. However, **B-07 is a data leak risk** because it returns PII without user ownership validation. The webhook HMAC gap and auth function duplication are pre-existing issues that the review surfaced but were not introduced by this session.

**Positive notes:**
- JWT auth pattern is consistent across all 4 files
- 401 responses include `WWW-Authenticate: Bearer` header (RFC-compliant)
- Follow-up endpoint correctly enforces diagnosis state machine (`analyzing` / `clarified` only)
- Tech card status polling has sensible progress mappings
- All files compile successfully

---

## Tests

- **Observed tests:** None examined in this review scope.
- **Missing:** Tests for B-03 (status polling), B-05 (auth rejections), B-07 (payment detail + ownership), B-08 (follow-up flow).
- **Recommendation:** Add fastapi test client tests for each new endpoint covering: 401 (no token), 404 (not found), and 200 (happy path).

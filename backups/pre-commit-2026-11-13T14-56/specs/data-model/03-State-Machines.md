---
spec: state-machines
version: "2.0.0"
status: approved
owner: Architect Agent
approved_by: Product Owner
approved_date: "2026-11-13"
last_updated: "2026-11-13"
scope:
  - diagnosis
  - techcard
  - payment
  - collection
related_tasks:
  - BE-015
  - FE-21-01
related_tests:
  - src/backend/tests/test_state_transitions.py
related_specs:
  - specs/api/01-API-Contract.yaml
  - specs/data-model/02-Data-Model.md
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "Initial migration from Fazy/1-Design/03-State-Machines.md to Open-Spec structure."
  - date: "2026-11-13"
    version: "2.0.0"
    description: "G-01 fix: expand Diagnosis 4→7, Techcard 2→7, Payment 4→5, Collection 0→3 states to match DB (M011, M012, M007, M005)."
---

# State Machines — AutoKulibin

> **Source:** Migrated from `Fazy/1-Design/03-State-Machines.md`
> **Status:** `approved` (frozen per RULE-4)
> **G-01 fix (2026-11-13):** All state machines aligned with DB ENUM types from M011, M012, M007, M005.

---

## Diagnosis State Machine (7 states)

**DB ENUM:** `diagnosis_status` — M011  
**Constraint:** `chk_diagnoses_status_values` (CHECK in M003, enforced in M011)

```
[pending]
   │
   ▼
[analyzing] ←─────────────────┐
   │                           │
   ▼                           │ (retry_count < 3)
[complete] ────────────────────┘
   │
   ├──▶ [confirmed]   (is_confirmed = TRUE)
   ├──▶ [clarified]   (AI asks follow-up questions)
   ├──▶ [failed]      (AI max retries exhausted)
   └──▶ [archived]    (user archives)
```

| Transition | Trigger | Guard | Action |
|------------|---------|-------|--------|
| pending → analyzing | user starts diagnosis | car_id present, user authenticated | AI begins conversation via GigaChat SSE |
| analyzing → complete | AI generates causes | confidence >= 0.0, causes array not empty | Create Techcard entity (optional) |
| analyzing → failed | AI error or retry exhausted | retry_count >= 3 | Notify user, allow retry if retry_count < 3 |
| analyzing → analyzing | retry | retry_count < 3 | Re-send query to GigaChat |
| complete → confirmed | user confirms diagnosis | confidence >= threshold, is_confirmed = TRUE | Auto-populate techcard_id (trigger) |
| complete → clarified | AI needs clarification | confidence < threshold OR ambiguous causes | Send follow-up questions via SSE |
| clarified → analyzing | user responds to clarification | response valid (10-2000 chars) | Re-run AI with additional context |
| complete → archived | user archives | — | Move to history, partial index |
| confirmed → archived | user archives confirmed | — | Move to history |

**Key constraints:**
- `chk_diagnoses_query_length`: 10-2000 chars
- `chk_diagnoses_confidence_range`: 0.0-1.0
- `chk_diagnoses_retry_count`: 0-3
- `chk_diagnosis_status_is_confirmed`: (status='confirmed' AND is_confirmed=TRUE) OR (status!='confirmed' AND is_confirmed=FALSE)

---

## Techcard State Machine (7 states)

**DB ENUM:** `techcard_status` — M012  
**Constraint:** `idx_techcards_status` (partial index on ready/generating/pending)

```
[pending]
   │
   ▼
[generating]
   │
   ├──▶ [ready] ──▶ [downloaded] ──▶ [archived]
   │
   ├──▶ [failed] ──▶ [archived]
   │
   └──▶ [expired] ──▶ [archived]
```

| Transition | Trigger | Guard | Action |
|------------|---------|-------|--------|
| pending → generating | techcard generation requested | diagnosis_id or car_id present, diagnosis.confirmed | Start DOCX generation via Report Designer |
| generating → ready | DOCX generated successfully | docx_url present, docx_url_expires_at set (7d TTL) | Make techcard available for viewing |
| generating → failed | DOCX generation error | — | Notify user, allow regeneration |
| ready → downloaded | user downloads DOCX | docx_url not expired (docx_url_expires_at > NOW) | Increment download_count, set docx_url to null |
| ready → expired | docx_url expires | docx_url_expires_at < NOW AND download_count = 0 | Mark as expired |
| ready → archived | user archives | — | Move to history |
| failed → generating | user retries generation | diagnosis.confirmed = TRUE | Re-initiate DOCX generation |
| expired → generating | user retries after expiry | diagnosis.confirmed = TRUE | Re-initiate DOCX generation |
| any → archived | user archives | — | Move to history |

**Key constraints:**
- `docx_url_expires_at`: TTL 7 days from generation
- `download_count`: incremented on each DOCX download
- Partial index on `status IN ('ready', 'generating', 'pending')`

---

## Payment State Machine (5 states)

**DB CHECK:** `chk_payments_status` — M007  
**Constraint:** `payment_method IN ('SBP', 'card', 'wallet')`

```
[pending]
   │
   ├──▶ [processing]   (gateway initiated)
   │      │
   │      ├──▶ [paid] ──▶ [refunded]
   │      │
   │      └──▶ [failed]
   │
   └──▶ [failed]      (direct failure, no processing)
```

| Transition | Trigger | Guard | Action |
|------------|---------|-------|--------|
| pending → processing | user initiates payment | amount_snapshot > 0, payment_method valid | Create transaction_id, call payment gateway |
| pending → failed | payment rejected before processing | amount > 0, gateway returns decline | Notify user, allow retry |
| processing → paid | gateway callback success | status=success, transaction_id valid | Set paid_at, create Payment entity |
| processing → failed | gateway callback failure | status=failed, reason provided | Notify user with reason |
| paid → refunded | user refund request | PO/SberPay approval | Process refund via gateway, set status=refunded |

**Key constraints:**
- `amount_snapshot > 0`: immutable historical record (CF-28)
- `amount > 0`: current amount (may differ for refunds)
- `payment_method IN ('SBP', 'card', 'wallet')`

---

## Collection State Machine (3 states)

**DB:** M005 — `collections` table with soft-delete (no explicit status column)  
**Enforced via:** `is_deleted` boolean (soft delete pattern) + `car_id` FK

```
[draft]
   │
   ▼
[saved]
   │
   ├──▶ [shared]   (share link generated)
   │
   └──▶ [deleted]  (soft delete, is_deleted = TRUE)
```

| Transition | Trigger | Guard | Action |
|------------|---------|-------|--------|
| draft → saved | user clicks save | name valid (3-100 chars), user authenticated | Persist collection with car_id (optional) |
| saved → shared | user shares | — | Generate share link (UUID token) |
| saved → deleted | user deletes | — | Set is_deleted = TRUE (soft delete) |
| deleted → saved | user restores | — | Set is_deleted = FALSE |

**Note:** Collection state is NOT enforced via DB ENUM (M005). It uses soft-delete pattern (`is_deleted`). Full state enforcement via DB type is deferred to Sprint 22 (G-15 PATCH + restore endpoints).

---

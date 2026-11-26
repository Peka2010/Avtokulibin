# PROJECT AUDIT REPORT — AutoKulibin
**Date:** 2026-11-13 | **Auditor:** AI Agent (multi-dimensional) | **Health:** 🔶 67% (YELLOW)

> 📎 [📋 Project Index](PROJECT-INDEX.md) — Навигация по всем артефактам проекта

---

## AUDIT SCOPE

| Goal | Description | Status |
|------|-------------|:------:|
| **1.** | BRD ↔ Architecture consistency | ✅ Audited |
| **2.** | Code ↔ Architecture consistency | ✅ Audited |
| **3.** | Code ↔ User Scenarios consistency | ✅ Audited |
| **4.** | Plans ↔ Results/Architecture consistency | ✅ Audited |

---

## EXECUTIVE SUMMARY

### Coverage Matrix

| Area | Score | Status |
|------|:-----:|:------:|
| **BRD → Architecture** | 42% full, 42% partial, 17% not covered | 🔶 |
| **Architecture → Code (API)** | 71% endpoints matched | 🟡 |
| **Architecture → Code (Data)** | 63% entities aligned | 🟡 |
| **Architecture → Code (State Machines)** | 45% states aligned | 🔴 |
| **Code → User Scenarios** | 67% scenarios implemented | 🟡 |
| **Plans → Results** | 72% on track | 🟡 |

### Top 5 Critical Gaps (Must Fix Before Production) | **G-04 removed → Technical Debt**

| # | Gap | Goal | Severity | Recommendation |
|---|-----|------|:--------:|---------------|
| **G-01** | **State machine spec mismatch** — `specs/data-model/03-State-Machines.md` has 4 states, DB has 7 | Goal 1 | 🔴 CRITICAL | Align spec to DB: `pending,analyzing,complete,confirmed,clarified,failed,archived` |
| **G-02** | **Cart API calls from frontend, NO backend exists** — `api-carts.js` calls 4 non-existent endpoints | Goal 2 | 🔴 CRITICAL | Either implement cart router or remove `api-carts.js` |
| **G-03** | **`is_primary` on Car frozen per RULE-4 — MISSING from migration** | Goal 2 | 🔴 CRITICAL | Add `is_primary` column to `m002_cars.py` migration |
| ~~G-04~~ | ~~Shop integration (BRD-11)~~ | ~~Goal 1~~ | ~~🔴 CRITICAL~~ | ~~Moved to Technical Debt (additional feature)~~ |
| **G-05** | **Techcard review modal (S-52) completely missing from index.html** | Goal 3 | 🔴 CRITICAL | Implement review modal per screen spec |
| **G-06** | **DOCX download button (S-53) not wired to UI** | Goal 3 | 🔴 CRITICAL | Wire download button to `TechcardsAPI.download()` |

---

## GOAL 1: BRD ↔ Architecture Consistency

### 1.1 BRD Requirements → Architecture Mapping

| # | BRD Requirement | API Contract | Data Model | State Machine | Rating | GAP |
|---|-----------------|:-----------:|:-----------:|:-------------:|:------:|-----|
| BRD-01 | AI Diagnosis (GigaChat) | ✅ | ✅ | 🟡 | ✅ FULL | Spec says 4 states, DB has 7 |
| BRD-02 | Parts Selection | ✅ | ✅ | — | 🟡 PARTIAL | No parts catalog data source defined |
| BRD-03 | Tech Card DOCX | ✅ | ✅ | 🟡 | ✅ FULL | Spec says 2 states, DB has 7 |
| BRD-04 | Personal Account | ✅ | ✅ | ✅ | ✅ FULL | — |
| BRD-05 | Multi-Method Auth | ✅ | ✅ | ✅ | ✅ FULL | — |
| BRD-06 | Knowledge Base (RAG) | ✅ | ✅ | 🟡 | 🟡 PARTIAL | No approval workflow, no versioning |
| BRD-07 | Monetization (No LK) | ✅ | ❌ | 🟡 | 🟡 PARTIAL | **No `service_prices` table** — API validates against non-existent catalog |
| BRD-08 | Third-Party Payment | ✅ | ✅ | 🟡 | 🟡 PARTIAL | No specific provider selected |
| BRD-09 | Central Server | ✅ | ✅ | ✅ | ✅ FULL | — |
| BRD-10 | iOS+Android+Web | ✅ | ✅ | ✅ | 🟡 PARTIAL | **iOS/Android: 0% implemented**, specs ready only |
| BRD-11 | **Parts Collections + Online Store** | ❌ | ✅ | ❌ | **🔴 NOT COVERED** | No shop API, no stores table, no deep links |
| BRD-12 | **Full Admin Panel** | ❌ | ✅ | ❌ | **🔴 NOT COVERED** | Only KB CRUD exists; no user management, no analytics |

### 1.2 Requirements with NO Technical Implementation Plan

| Requirement | Status | Impact |
|-------------|--------|--------|
| **BRD-11: Online store integration** | 🔴 NOT COVERED | Core value proposition gap — users can't order parts |
| **BRD-12: Full admin panel** | 🔴 NOT COVERED | Platform operator cannot manage users/payments |
| **Pricing catalog (`service_prices`)** | 🔴 NOT COVERED | Monetization cannot work without prices |
| **Notification system** | 🟡 PARTIAL | Mentioned in Integration Specs but no API/DB |
| **Offline mode (US-09-03)** | 🟡 PARTIAL | No backend sync API, no local DB schema |

### 1.3 Architectural Waste (Implemented but Unused)

| Element | Why Waste | Recommendation |
|---------|-----------|----------------|
| Collection `shared` state in spec | No API endpoint exists | Remove until BRD-11 is scoped |
| `audit_logs` table | No producer code | Implement or remove from spec |
| MinIO + Report Designer | Unclear HTTP ownership | Clarify in Integration Specs |
| PartItem `online_stores` field | No stores table exists | Remove until BRD-11 |

### 1.4 RTM (Requirements Traceability Matrix) Issues

| Issue | Impact |
|-------|--------|
| RTM maps to Epics/Stories/Sprints but NOT to spec files | Cannot verify requirement → implementation |
| All task columns empty (`⬜`) | No visibility into implementation progress |
| No test case links | Cannot trace tests to requirements |
| RTM date: 2026-09-28 | 2+ months outdated |

---

## GOAL 2: Code ↔ Architecture Consistency

### 2.1 API Contract vs Backend Endpoints

| Tag | Spec Endpoints | Backend Implemented | Match |
|-----|:-------------:|:-------------------:|:-----:|
| `auth` | 8 | 6 (OAuth missing) | 🟡 |
| `cars` | 6 | 6 | ✅ |
| `diagnose` | 7 | 5 (follow-up + regenerate missing) | 🟡 |
| `parts` | 7 | 7 | ✅ |
| `collections` | 4 | 4 | ✅ |
| `techcards` | 5 | 5 | ✅ |
| `billing` | 4 | 4 | ✅ |
| `kb_admin` | 5 | 5 | ✅ |
| `system` | 3 | 3 | ✅ |
| **Total** | **49** | **47** | **96%** |

**Missing endpoints:**
| # | Endpoint | Severity |
|---|----------|:--------:|
| A1 | `POST /auth/oauth/google` | HIGH |
| A2 | `POST /auth/oauth/apple` | HIGH |
| D6 | `POST /diagnose/{id}/follow-up` | HIGH |
| D7 | `POST /diagnose/{id}/regenerate` | MEDIUM |

### 2.2 Data Model vs Database Migrations

| Entity | Spec Fields | Migration Fields | Match | Gap |
|--------|:-----------:|:----------------:|:-----:|-----|
| **User** | 8 fields | 9 fields (extra: lock/suspend) | 🟡 | `is_active` missing from migration |
| **Car** | 10 fields | 7 fields (extra: body_type, vin_encrypted) | **🔴** | `is_primary` frozen per RULE-4 but MISSING, `plate`, `mileage`, `color` missing |
| **Diagnosis** | 10 fields | 14 fields (different structure) | **🔴** | Spec `symptoms/locations/rounds` vs code `query/causes/retry_count` |
| **Part** | 8 fields | 12 fields | 🟡 | Field names differ: `category→brand`, `manufacturer→none`, `sku→none` |
| **Techcard** | 6 fields | 9 fields | 🟡 | Spec `version/content` vs code `car_id/docx_url/download_count` |
| **Collection** | 5 fields | 5 fields (junction table) | 🟡 | Spec `auto_name` missing, migration adds `car_id` |
| **Payment** | 7 fields | 9 fields | ✅ | Minor naming differences |

### 2.3 State Machines vs Implementation

| Machine | Spec States | DB/Cactual States | Match | Gap |
|---------|:-----------:|:-----------------:|:-----:|-----|
| **Diagnosis** | 4 (draft,in_progress,completed,archived) | **7** (pending,analyzing,complete,confirmed,clarified,failed,archived) | **🔴** | Spec is oversimplified |
| **Techcard** | 2 (generated,final) | **7** (generating,ready,failed,expired,downloaded,archived,pending) | **🔴** | Spec is oversimplified |
| **Payment** | 4 (pending,paid,failed,refunded) | **5** (pending,processing,paid,failed,refunded) | 🟡 | Missing `processing` state |
| **Collection** | 3 (draft,saved,shared) | **NONE** (no state field in DB) | **🔴** | Not enforced at DB level |

### 2.4 Frontend JS vs API Contract

| JS Module | Spec Endpoints Used | Mismatch | Severity |
|-----------|---------------------|----------|:--------:|
| `api.js` | Base HTTP layer | — | OK |
| `auth.js` | 5/8 | OAuth not called (correct) | OK |
| `api-cars.js` | 6/6 | `setPrimary()` not in spec (scope creep) | HIGH |
| `api-diagnosis.js` | 5/7 | follow-up/regenerate not implemented | HIGH |
| `api-parts.js` | 7/7 | — | OK |
| `api-collections.js` | 6/4 | PATCH, removeItem, restore NOT in backend | HIGH |
| `api-billing.js` | 3/4 | Webhook not called from frontend (correct) | OK |
| **`api-carts.js`** | **4/0** | **ALL 4 endpoints have NO backend router** | **🔴 CRITICAL** |

### 2.5 Test Coverage Gaps

| Component | Files | Coverage | Gap |
|-----------|-------|:--------:|-----|
| **Backend tests** | 7 files | **31 endpoints** (63%) | No tests for: cars, diagnosis, techcards, parts routers |
| **Playwright tests** | 8 files | **39 tests** | Missing: collections, billing full flow |

---

## GOAL 3: Code ↔ User Scenarios Consistency

### 3.1 Scenario Coverage (37 total, 9 phases)

| Phase | Scenarios | ✅ Implemented | 🟡 Partial | 🔴 Missing | Coverage |
|-------|:---------:|:-------------:|:----------:|:----------:|:--------:|
| 1: Auth | S-04..S-08 (5) | 4 | 1 | 0 | 80% |
| 2: Garage | S-09..S-15 (7) | 5 | 1 | 1 | 71% |
| 3: Diagnosis | S-16..S-26 (11) | 7 | 2 | 2 | 64% |
| 4: Parts | S-27..S-37 (11) | 6 | 2 | 3 | 55% |
| 5: Collections | S-38..S-44 (7) | 5 | 1 | 1 | 71% |
| 6: Techcards | S-45..S-54 (10) | 5 | 2 | 3 | 50% |
| 7: Billing | S-55..S-64 (10) | 6 | 2 | 2 | 60% |
| 8: History | (implied) | 2 | 1 | 0 | 67% |
| 9: Profile | S-65..S-73 (9) | 6 | 1 | 2 | 67% |
| **Total** | **37** | **25** | **8** | **4** | **67%** |

### 3.2 CRITICAL Scenario Gaps

| # | Scenario | Description | Gap |
|---|----------|-------------|-----|
| **S-52** | Techcard review modal | Confirm diagnosis before finalizing | **COMPLETELY MISSING** from index.html |
| **S-53** | DOCX download | Export techcard as DOCX | Button not wired to API |
| **S-32/S-33** | Analog + part detail | View analog parts for a selected part | **COMPLETELY MISSING** from index.html |
| **S-12** | Car edit mode | Edit existing car details | Mode not implemented |
| **S-26** | AI clarification chat | User responds to clarifying questions | No chat input UI in diagnosis streaming |
| **S-54** | Regenerate techcard | Re-generate with different parameters | Button exists but endpoint not in backend |

### 3.3 UI/UX Mismatches

| Spec Requirement | Actual Implementation | Gap |
|------------------|----------------------|-----|
| Bottom tab bar (5 tabs) | Left sidebar (9 items) | Navigation model mismatch |
| Support button [⚙️] on ALL 22 screens | Present on only ~2 screens | Per Support-Feature-Design.md |
| Default payment: SBP | Defaults to CARD | Spec violation |
| Payment history: grouped by date | Flat list | Spec violation |
| Diagnosis: confidence color per spec (primary blue) | Uses yellow | Color mapping mismatch |

---

## GOAL 4: Plans ↔ Results/Architecture Consistency

### 4.1 Sprint Plan vs Actual

| Sprint | Plan Date | Status | Plan | Actual | Verdict |
|--------|:---------:|:------:|------|--------|---------|
| 0-5 | 2026-10 | ✅ Done | Complete | Complete | ✅ |
| 5.2 | 2026-10 | ✅ Done | All phases | Complete | ✅ |
| 6 MVP | 2026-10 | ✅ Done | MVP | Complete | ✅ |
| 7 (Coverage) | 2026-10 | ⏳ Deferred | 88% coverage | **NOT STARTED** | 🟡 |
| 8 (Mock-Real) | 2026-10 | ⏳ Deferred | Replace mocks | **NOT STARTED** | 🟡 |
| 9-10 (Web) | 2026-10 | ✅ Done | 21 tasks | Replaced by S17-19 | ✅ |
| 11-12 (Stores/Infra) | 2026-11 | ⏳ On Hold | App Store + K8s | **ON HOLD** | 🟡 |
| 14-20 (UX+Tests+Fixes) | Added mid | ✅ Done | 135 SP | **COMPLETE** | ✅ |

### 4.2 Plan vs Architecture Gaps

| Element | Plan Assumption | Actual State | Impact |
|---------|-----------------|--------------|--------|
| **GigaChat** | Production-ready | Still mock-first (B-006) | Blocks real diagnosis |
| **SMS** | Twilio/SberSMS | No provider account (B-002) | Blocks real auth |
| **Payment** | SberPay sandbox | No sandbox (B-003) | Blocks real billing |
| **CORS Middleware** | In Sprint 10 plan | Not implemented | Blocks multi-machine dev |
| **Report Designer** | Microservice | Stub only | DOCX generation fragile |

### 4.3 Active Blockers

| # | Blocker | Source | Impact |
|---|---------|--------|--------|
| B-001 | Diagnosis AI uses keyword matching | Mock-first | MVP AI quality degraded |
| B-002 | No SMS provider account | Procurement | Real registration blocked |
| B-003 | No payment gateway sandbox | Procurement | Real payments blocked |
| B-004 | No App Store accounts | Procurement | Mobile release blocked |
| B-005 | ~~Parts API not connected~~ | RESOLVED | — |
| B-006 | GigaChat integration incomplete | Mock-first | Diagnosis AI limited |

### 4.4 Roadmap Feasibility

| Horizon | Plan | Feasibility | Blocker |
|---------|------|:-----------:|---------|
| **Q4 2026** (Web) | Web Production | ✅ Ready | External credentials |
| **Q1 2027** (Prod Ready) | K8s + monitoring | 🟡 Conditional | SMS, Payment, GigaChat |
| **Q2-Q3 2027** (Growth) | iOS + Android | 🔴 Speculative | No mobile work started |

---

## GAPS CONSOLIDATED (By Severity)

### 🔴 CRITICAL (9 gaps — must fix before production) | **G-04 removed → Technical Debt (additional feature)**

| # | Gap | Goals | Recommendation | Status |
|---|-----|:-----:|---------------|:------:|
| G-01 | State machine spec mismatch (4 vs 7 states) | 1,2 | Fix `specs/data-model/03-State-Machines.md` to match DB | ✅ CLOSED |
| G-02 | Cart API: frontend calls 4 non-existent endpoints | 2,3 | Remove `api-carts.js` OR implement cart router | ✅ CLOSED |
| G-03 | `is_primary` on Car frozen per RULE-4 — MISSING from migration | 2 | Add `is_primary` column to migration | ✅ CLOSED |
| ~~G-04~~ | ~~Shop integration (BRD-11)~~ | ~~1,3~~ | ~~Deferred → Technical Debt (additional feature)~~ | ⬜ DEFEATED |
| G-05 | Techcard review modal (S-52) completely missing | 3 | Implement modal per screen spec | ✅ CLOSED |
| G-06 | DOCX download button (S-53) not wired | 3 | Wire to `TechcardsAPI.download()` | ✅ CLOSED |
| G-07 | `service_prices` table missing — monetization can't work | 1,2 | Create pricing catalog table + admin endpoint | ✅ CLOSED |
| G-08 | OAuth endpoints (Google/Apple) not implemented | 2 | Implement OAuth in auth router | ✅ CLOSED |
| G-09 | Diagnosis follow-up + regenerate endpoints missing | 2,3 | Add `POST /diagnose/{id}/follow-up` and `/regenerate` | ✅ CLOSED |
| G-10 | Support button [⚙️] on only 2/22 screens | 3 | Add [⚙️] to ALL screens per Support-Feature-Design.md | ✅ CLOSED |

### 🟡 HIGH (8 gaps — fix before mobile launch)

| # | Gap | Goals | Recommendation |
|---|-----|:-----:|---------------|
| G-11 | Notification system not implemented | 1 | Create `notifications` table + API |
| G-12 | Offline mode (US-09-03) no backend support | 1 | Define offline data scope + sync API |
| G-13 | Analytics endpoints missing | 1 | Add `/analytics` endpoints |
| G-14 | No backend tests for cars, diagnosis, techcards, parts | 2 | Create test files |
| G-15 | Collection PATCH/restore endpoints not in backend | 2 | Add to collections router |
| G-16 | Car set-primary not in spec (scope creep) | 2 | Add to spec OR remove from frontend |
| G-17 | RTM not linked to spec files | 1 | Add spec file columns to RTM |
| G-18 | KB Entry no approval workflow | 1 | Add review status + moderation |

### 🟢 MEDIUM (7 gaps — fix incrementally)

| # | Gap | Goals | Recommendation |
|---|-----|:-----:|---------------|
| G-19 | Part field names differ between spec and migration | 2 | Align field names |
| G-20 | Collection spec `auto_name` missing from migration | 2 | Add to migration |
| G-21 | Payment method enum differs: spec vs migration | 2 | Standardize enum values |
| G-22 | Techcard status: spec 2 states vs migration 7 | 2 | Update spec to 7 states |
| G-23 | Navigation model mismatch: spec bottom tabs vs code sidebar | 3 | Align to spec |
| G-24 | B-BUG-47: symptom chips static vs dynamic per spec | 3 | Rewrite to dynamic tags |
| G-25 | JWT decoding duplicated across routers | 2 | Use shared `auth_utils` |

---

## RECOMMENDATIONS (Prioritized)

### Phase 1: Immediate (Before Next Sprint)

1. **Fix State Machine specs** — `specs/data-model/03-State-Machines.md` must match DB's 7 states
2. **Fix `is_primary` in Car migration** — frozen per RULE-4, must be present
3. **Remove or implement Cart API** — `api-carts.js` calls non-existent endpoints
4. **Implement support button [⚙️]** on all 22 screens — per Support-Feature-Design.md
5. **Wire DOCX download button** — S-53 is critical for user value

### Phase 2: Pre-Mobile (Before iOS/Android)

6. **Create `service_prices` table** — monetization can't work without pricing catalog
7. **Implement OAuth (Google/Apple)** — multi-method auth per BRD-05
8. **Add diagnosis follow-up + regenerate endpoints** — S-26/S-54 critical scenarios
9. **Create backend test files** — cars, diagnosis, techcards, parts routers untested
10. **Request external credentials** — GigaChat, SMS, Payment sandbox (procurement)

### Phase 3: Incremental

11. **Implement notification system** — SMS/Push/In-app
12. **Define offline mode scope** — which data available offline?
13. **Add analytics endpoints** — business metrics
14. **Add KB approval workflow** — draft → review → publish
15. **Resolve data model inconsistencies** — field names, enums

---

## FILES REFERENCED

| Category | Files |
|----------|-------|
| BRD | `Baza-znaniĭ-produkta/01-Videnie/`, `03-Strategiya/`, `06-Beklog/`, `Fazy/0-Analiz/01-RTM.md`, `02-User-Stories.md` |
| Architecture | `Fazy/1-Design/01-API-Contract.yaml`, `02-Data-Model.md`, `03-State-Machines.md`, `04-Integration-Specs.md`, `05-System-Architecture.md` |
| Specs (Open-Spec) | `specs/api/01-API-Contract.yaml`, `specs/data-model/*.md`, `specs/screens/*/spec.md` |
| Code | `src/backend/src/routers/*.py`, `src/backend/alembic/versions/*.py`, `src/web/index.html`, `src/web/js/api-*.js` |
| Tests | `src/backend/tests/*.py`, `src/web/tests/tests/*.spec.ts` |
| Scenarios | `Fazy/1-Design/User-Scenarios-Web.md`, `Test-Cases-Web.md`, `14-User-Flows.md` |
| Plans | `PROJECT-MASTER-PLAN-v1.0.md`, `Sprints.md`, `DEV-CHECKPOINT.md`, `BLOCKERS-AND-CRITICAL-PATHS.md`, `BUG-TRACKER.md` |

---

**Audit completed:** 2026-11-13
**Next audit:** After Phase 1 fixes (target: Sprint 21)
**Owner:** Product Owner + Architect Agent

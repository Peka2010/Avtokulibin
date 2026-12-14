# Architectural Control — Sprint 0 + Sprint 1

**Дата:** 2026-09-29
**Спринты:** Sprint 0 (Foundation) + Sprint 1 (Auth + Mobile)
**Аудитор:** Architect Agent (automated + manual review)
**Статус:** 🔴 CRITICAL — 65 findings, 20 P0 BLOCKING

---

## 📊 Executive Summary

| Layer | Findings | P0 | P1 | P2 | P3 | In Control |
|-------|----------|----|----|----|----|------------|
| **Backend API** | 9 | 3 | 3 | 1 | 2 | 9/9 (100%) |
| **Data Model** | 25 | 5 | 14 | 4 | 2 | 25/25 (100%) |
| **State Machines** | 17 | 5 | 6 | 3 | 2 | 17/17 (100%) |
| **Infrastructure** | 14 | 2 | 5 | 4 | 3 | 14/14 (100%) |
| **Total** | **65** | **15** | **28** | **12** | **9** | **65/65 (100%)** |

### Critical Finding

**Only 2 of 13 migrations exist.** M011 and M012 perform ENUM migration on tables that don't exist in any migration file. M001-M010 (base tables) are entirely missing — 0 CREATE TABLE statements in any migration.

---

## 🔴 P0 BLOCKING Findings (Must fix before any new feature work)

### Backend API (3)

| # | ID | Gap | Impact |
|---|----|-----|--------|
| 1 | ARCH-BACKEND-001 | SMS request returns `{sent, rate_limited}` instead of `{message, code_expires_in_seconds}` per spec | Client can't display SMS confirmation or countdown timer |
| 2 | ARCH-BACKEND-002 | Token refresh endpoint missing Bearer auth enforcement | Auth bypass — anyone can replay refresh tokens |
| 3 | ARCH-BACKEND-003 | Rate limit returns HTTP 200 instead of 429 with Retry-After header | No client-side backoff, no gateway enforcement |

### Data Model (5)

| # | ID | Gap | Impact |
|---|----|-----|--------|
| 4 | ARCH-DATA-001 | No base tables created in any migration (M001-M010 missing) | Zero persistent storage — app can't store anything |
| 5 | ARCH-DATA-002 | pgcrypto extension NOT created | 152-ФЗ PII encryption not available |
| 6 | ARCH-DATA-003 | pgvector extension NOT created | Knowledge base with semantic search unavailable |
| 7 | ARCH-DATA-004 | pg_trgm extension NOT created | Phone number partial search impossible |
| 8 | ARCH-DATA-005 | encrypt_pii/decrypt_pii SQL functions missing | Database-level PII encryption unavailable |

### State Machines (5)

| # | ID | Gap | Impact |
|---|----|-----|--------|
| 9 | ARCH-STATE-001 | Diagnosis retry `failed → pending` blocked by trigger | Retry mechanism completely broken |
| 10 | ARCH-STATE-009 | Auth sessions table/ENUM NOT created | Session management non-functional |
| 11 | ARCH-STATE-011 | Payments table/ENUM NOT created | Payment processing non-functional |
| 12 | ARCH-STATE-013 | KbEntry table NOT created | Knowledge base/RAG non-functional |
| 13 | ARCH-STATE-014 | is_locked/locked_until/is_suspended columns missing from migration | Account lockout feature non-functional |

### Infrastructure (2)

| # | ID | Gap | Impact |
|---|----|-----|--------|
| 14 | ARCH-INFRA-001 | Report Designer service missing from Helm (C4 diagram component) | DOCX generation can't be deployed |
| 15 | ARCH-INFRA-002 | Gateway Factory pattern (ABC + mock impl) NOT implemented | Integration with GigaChat/SMS/Payment not structured |

---

## 🟡 P1 HIGH Findings (Must fix before production)

### Backend API (3)

| # | ID | Gap |
|---|----|-----|
| 16 | ARCH-BACKEND-004 | TokenResponse missing user_id field per spec |
| 17 | ARCH-BACKEND-005 | POST /auth/logout requires body (refresh_token) — spec says no body |
| 18 | ARCH-BACKEND-006 | TokenRefreshRequest missing idempotency_key per CF-05 |

### Data Model (14)

| # | ID | Gap |
|---|----|-----|
| 19 | ARCH-DATA-006 | users table entirely missing |
| 20 | ARCH-DATA-007 | auth_sessions table entirely missing |
| 21 | ARCH-DATA-008 | cars table entirely missing |
| 22 | ARCH-DATA-009 | collections/collection_parts tables missing |
| 23 | ARCH-DATA-010 | payments table entirely missing |
| 24 | ARCH-DATA-011 | service_prices table missing |
| 25 | ARCH-DATA-012 | audit_log table missing |
| 26 | ARCH-DATA-013 | kb_entries table entirely missing |
| 27 | ARCH-DATA-014 | diagnosis_kb_refs table missing |
| 28 | ARCH-DATA-015 | CHECK constraints on query/confidence/causes missing |
| 29 | ARCH-DATA-016 | techcards base table missing (M012 alters non-existent table) |
| 30 | ARCH-DATA-017 | techcard_parts table missing |
| 31 | ARCH-DATA-018 | 17+ indexes from spec not created |
| 32 | ARCH-DATA-019 | trg_check_diagnosis_probabilities, trg_users_updated_at triggers missing |

### State Machines (6)

| # | ID | Gap |
|---|----|-----|
| 33 | ARCH-STATE-002 | Diagnosis `pending → failed` allowed but not spec-defined |
| 34 | ARCH-STATE-004 | `is_confirmed` reset may block `confirmed → archived` |
| 35 | ARCH-STATE-007 | No TechCard transition validation trigger (unlike Diagnosis) |
| 36 | ARCH-STATE-010 | Auth Session transitions not DB-enforced |
| 37 | ARCH-STATE-012 | Payments `idempotency_key` UNIQUE missing from DDL |
| 38 | ARCH-STATE-017 | TechCard `ready → downloaded` transition not DB-enforced |

### Infrastructure (5)

| # | ID | Gap |
|---|----|-----|
| 39 | ARCH-INFRA-003 | NetworkPolicy templates not created (values defines it, template missing) |
| 40 | ARCH-INFRA-004 | Report Designer Helm templates missing |
| 41 | ARCH-INFRA-005 | Gateway Factory pattern not implemented |
| 42 | ARCH-INFRA-006 | Redis missing `--maxmemory-policy allkeys-lru` in args |
| 43 | ARCH-INFRA-007 | Prometheus scrape target for backend metrics missing |

---

## 🟢 P2 Medium Findings (Fix when possible)

### Data Model (4)

| # | ID | Gap |
|---|----|-----|
| 44 | ARCH-DATA-020 | Missing FK constraints on diagnoses (user_id, car_id) |
| 45 | ARCH-DATA-021 | Missing FK on techcards.diagnosis_id RESTRICT |
| 46 | ARCH-DATA-022 | M011 adds non-spec constraint `chk_diagnosis_status_is_confirmed` |
| 47 | ARCH-DATA-023 | 40+ COMMENT ON statements missing |

### State Machines (3)

| # | ID | Gap |
|---|----|-----|
| 48 | ARCH-STATE-005 | Archived transitions blocked (correct per spec) |
| 49 | ARCH-STATE-006 | Auto-creation trigger fires on ANY confirmed update |
| 50 | ARCH-STATE-015 | No DB enforcement of User lifecycle (Verified → Active) |

### Infrastructure (4)

| # | ID | Gap |
|---|----|-----|
| 51 | ARCH-INFRA-008 | MinIO replicas=4 but single-node mode |
| 52 | ARCH-INFRA-009 | IFT/prod values Go template syntax errors |
| 53 | ARCH-INFRA-010 | `.Values.backend.env` can override secret-based env vars |
| 54 | ARCH-INFRA-011 | Redis probes don't check password/db |

### Backend API (1)

| # | ID | Gap |
|---|----|-----|
| 55 | ARCH-BACKEND-007 | TokenResponse `token_type` case mismatch (Bearer vs bearer) |

---

## 🔵 P3 Low Findings (Cosmetic/Documentation)

### Data Model (2)

| # | ID | Gap |
|---|----|-----|
| 56 | ARCH-DATA-024 | M011 `update_updated_at_column()` without IF NOT EXISTS |
| 57 | ARCH-DATA-025 | M001-M010 referenced in spec but don't exist |

### State Machines (2)

| # | ID | Gap |
|---|----|-----|
| 58 | ARCH-STATE-003 | Diagnosis confirmed transitions correct (no bug, clarification) |
| 59 | ARCH-STATE-016 | `updated_at` fires on ALL updates (expected) |

### Infrastructure (3)

| # | ID | Gap |
|---|----|-----|
| 60 | ARCH-INFRA-012 | Pipeline no `helm template` dry-run before lint |
| 61 | ARCH-INFRA-013 | Redis probes don't check specific database |
| 62 | ARCH-INFRA-014 | No NetworkPolicy template despite values flag |

### Backend API (2)

| # | ID | Gap |
|---|----|-----|
| 63 | ARCH-BACKEND-008 | Error format uses FastAPI default `{detail}` instead of spec `{code, message}` |
| 64 | ARCH-BACKEND-009 | Health endpoint doesn't match HealthResponse schema |

---

## 📋 Sprint 2 Architecture Remediation Tasks

### Priority 1: P0 BLOCKING (Must fix before any new feature work)

| # | Task | Tags | Source | Description |
|---|------|------|--------|-------------|
| **2.A-01** | **Create base tables M001-M010** | `[P0]` `[INFRA]` | ARCH-DATA-001 | Create migrations for all 13 tables: users, auth_sessions, cars, diagnoses, kb_entries, techcards, collections, payments, diagnosis_kb_refs, audit_log, service_prices |
| **2.A-02** | **Create extensions M000** | `[P0]` `[INFRA]` | ARCH-DATA-002, 003, 004 | CREATE EXTENSION pgcrypto, pgvector, pg_trgm in migration 000 |
| **2.A-03** | **Fix Diagnosis retry trigger** | `[P0]` `[MVP]` | ARCH-STATE-001 | Add `failed → pending` transition to trigger (retry_count < 3 guard) |
| **2.A-04** | **Add is_locked columns to migration** | `[P0]` `[MVP]` | ARCH-STATE-014 | Add ALTER TABLE ADD COLUMN for is_locked, locked_until, is_suspended, suspended_reason |
| **2.A-05** | **Create Report Designer Helm** | `[P0]` `[INFRA]` | ARCH-INFRA-001 | Add templates for Report Designer DOCX service |
| **2.A-06** | **Implement Gateway Factory** | `[P0]` `[MVP]` | ARCH-INFRA-002 | Create ABCs for AIModel, SMSGateway, PaymentGateway with mock impl |
| **2.A-07** | **Fix SMS request response schema** | `[P0]` `[MVP]` | ARCH-BACKEND-001 | Return `{message, code_expires_in_seconds}` per spec |
| **2.A-08** | **Enforce Bearer auth on refresh** | `[P0]` `[SEC]` | ARCH-BACKEND-002 | Add Depends(get_current_user) or equivalent Bearer guard |
| **2.A-09** | **Fix rate limit 429 response** | `[P0]` `[MVP]` | ARCH-BACKEND-003 | Return HTTP 429 with Retry-After header |

### Priority 2: P1 HIGH (Before production)

| # | Task | Tags | Source | Description |
|---|------|------|--------|-------------|
| **2.A-10** | **Add TechCard transition trigger** | `[P1]` `[MVP]` | ARCH-STATE-007 | Create validate_techcard_transition() trigger like Diagnosis |
| **2.A-11** | **Fix missing indexes** | `[P1]` `[INFRA]` | ARCH-DATA-018 | Create all 17+ indexes from spec |
| **2.A-12** | **Add missing CHECK constraints** | `[P1]` `[MVP]` | ARCH-DATA-015 | query length, confidence range, causes array length |
| **2.A-13** | **Fix API response schema issues** | `[P1]` `[MVP]` | ARCH-BACKEND-004, 005, 006 | Add user_id, remove logout body, add idempotency_key |
| **2.A-14** | **Create NetworkPolicy templates** | `[P1]` `[INFRA]` | ARCH-INFRA-003 | Block direct PG access, enforce PgBouncer-only |
| **2.A-15** | **Fix PgBouncer probe port** | `[P1]` `[INFRA]` | Architecture Audit | Probe should use port 6432 not 5432 |
| **2.A-16** | **Fix Diagnosis trigger `pending → failed`** | `[P1]` `[MVP]` | ARCH-STATE-002 | Remove non-spec transition or add to spec |
| **2.A-17** | **Fix is_confirmed archival** | `[P1]` `[MVP]` | ARCH-STATE-004 | Ensure is_confirmed reset before archived transition |

### Priority 3: P2 Medium (Fix when possible)

| # | Task | Tags | Source | Description |
|---|------|------|--------|-------------|
| **2.A-18** | **Fix Redis maxmemory policy** | `[P2]` `[INFRA]` | ARCH-INFRA-006 | Add `--maxmemory-policy allkeys-lru` |
| **2.A-19** | **Add Prometheus scrape** | `[P2]` `[INFRA]` | ARCH-INFRA-007 | Configure Prometheus to scrape /metrics |
| **2.A-20** | **Add COMMENT ON statements** | `[P2]` `[MVP]` | ARCH-DATA-023 | Add 40+ documentation comments |
| **2.A-21** | **Fix token_type case** | `[P2]` `[MVP]` | ARCH-BACKEND-007 | Return lowercase `bearer` per spec enum |
| **2.A-22** | **Fix MinIO replicas** | `[P2]` `[INFRA]` | ARCH-INFRA-008 | Set default to 1 for single-node mode |
| **2.A-23** | **Fix IFT/prod Go templates** | `[P2]` `[INFRA]` | ARCH-INFRA-009 | `.Values.chart.appVersion` → `.Chart.AppVersion` |

### Priority 4: P3 Low (When time permits)

| # | Task | Tags | Source | Description |
|---|------|------|--------|-------------|
| **2.A-24** | **Fix HealthResponse schema** | `[P3]` `[MVP]` | ARCH-BACKEND-009 | Add uptime_seconds, database, gigachat fields |
| **2.A-25** | **Fix error format** | `[P3]` `[MVP]` | ARCH-BACKEND-008 | Use spec `{code, message}` format |

---

## 📈 Architectural Debt Summary

| Category | Count | Status |
|----------|-------|--------|
| **Missing migrations** | 10 (M001-M010) | 🔴 Blocker |
| **Missing extensions** | 3 (pgcrypto, pgvector, pg_trgm) | 🔴 Blocker |
| **Missing tables** | 13 (all tables) | 🔴 Blocker |
| **Missing triggers** | 3+ (users, probabilities) | 🟡 High |
| **Missing indexes** | 17+ | 🟡 High |
| **API schema mismatches** | 5 | 🟡 High |
| **State machine gaps** | 6 | 🟡 High |
| **Infrastructure gaps** | 4 | 🟡 High |
| **Cosmetic/non-blocking** | 14 | 🔵 Low |
| **Total architectural debt** | **65** | |

---

## 🔄 Process Improvement

### Root Cause: Migration chain incompleteness

**Problem:** M011 and M012 were created as "incremental" migrations without the base tables (M001-M010) existing. The migration chain assumes tables exist but they were never materialized.

**Root cause:** Sprint 0 focused on infrastructure (Helm, CI/CD) and Sprint 1 focused on auth code. No agent created the base database migrations. The Data Model spec defines 13 tables across M001-M012 but only M011-M012 were implemented.

**Fix:** Sprint 2 must create M000-M010 first. M011-M012 will still apply correctly because:
- M011 has `down_revision = None` — it will need to be updated to chain from M010
- M012 has `down_revision = 'm011...'` — correct chain
- Both M011 and M012 perform ALTER TABLE operations which require the base table

### Root Cause: API Contract not validated against implementation

**Problem:** API response schemas, status codes, and auth enforcement don't match the OpenAPI spec.

**Root cause:** No architectural validation step between spec creation and implementation. The API Contract was created in Sprint 0 (Design phase) but never re-validated against Sprint 1 code.

**Fix:** Add Architecture Audit as a mandatory step after each implementation sprint.

### Root Cause: State machine triggers created without full lifecycle testing

**Problem:** Diagnosis trigger blocks the retry transition it was supposed to enable.

**Root cause:** The trigger was implemented based on a partial understanding of the state machine. The `failed → pending` transition was not included in the implementation.

**Fix:** State machine triggers must be tested against ALL transitions defined in the spec before merging.

---

## 📋 Action Items

| # | Action | Owner | Deadline |
|---|--------|-------|----------|
| 1 | Create M000-M010 migrations (base tables) | Architect Agent | Sprint 2, Week 1 |
| 2 | Fix Diagnosis retry trigger (ARCH-STATE-001) | Backend Agent | Sprint 2, Week 1 |
| 3 | Fix API response schemas (ARCH-BACKEND-001, 002, 003) | Backend Agent | Sprint 2, Week 1 |
| 4 | Create Report Designer Helm templates | DevOps Agent | Sprint 2, Week 2 |
| 5 | Implement Gateway Factory pattern | Backend Agent | Sprint 2, Week 2 |
| 6 | Create NetworkPolicy templates | DevOps Agent | Sprint 2, Week 2 |
| 7 | Add TechCard transition validation trigger | Backend Agent | Sprint 2, Week 2 |
| 8 | Create all 17+ missing indexes | Backend Agent | Sprint 2, Week 2 |

---

## 📊 Sprint 2.1 Plan (Architecture Remediation)

**Total SP for architecture fixes: ~45 (estimated)**

| Phase | Tasks | SP | Timeline |
|-------|-------|----|----------|
| **Phase 1: Critical Fixes (Week 1)** | M000-M010 migrations, fix triggers, fix API schemas | 25 | Sprint 2.1 |
| **Phase 2: Infrastructure (Week 2)** | Report Designer, NetworkPolicies, Gateway Factory, indexes | 20 | Sprint 2.1 |
| **Phase 3: P1/HIGH (Week 3)** | Remaining P1 fixes, P2 medium fixes | 20 | Sprint 2.1 |
| **Phase 4: Original Sprint 2 (Week 4)** | AI Diagnosis, SSE, Mobile screens | 60 | Sprint 2.2 |
| **Phase 5: Tech Debt (Week 5-6)** | P2/P3 remaining, cleanup | 30 | Sprint 2.2 |

**Sprint 2 total revised: 175 SP (135 original + 40 architecture remediation)**

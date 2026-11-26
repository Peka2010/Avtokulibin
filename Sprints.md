# Sprints and Tasks — DTSNSSUM (АвтоКулибин)

**Дата:** 2026-11-05 (updated)
**Версия:** 6.0 (Web P0 Re-Plan + 205 SP Sprint Distribution)
**Статус:** ✅ Sprint 0-2.5 — COMPLETED | ✅ **Sprint 5.2 ALL PHASES — COMPLETE** | ✅ **Sprint 6 MVP — COMPLETE** | ✅ **Session 39-40 — Mobile Buildable + Web Prototype**
**МVP Target:** 2027-03-01 (revised from 2027-01-04 — Web P0 shift)
**Full Release:** 2027-03-15 (revised from 2027-02-15)

---

## 🔴 PRIORITY UPDATE (2026-11-05) — Session 40 Web Prototype

> **Session 39 (2026-11-05):** Mobile projects BUILDABLE (Xcode + Gradle). 22 files created.
> **Session 40 (2026-11-05):** Web Prototype READY (12 screens SPA + 2 standalone). 10 files created.
> 
> **Priority Re-Structure:**
> | Приоритет | Задача | Спринт | Статус |
> |-----------|--------|:------:|:------:|
> | 🔴 P0 | Web Demo / Pitch Engine | Sprint 9 | **ACTIVE** |
> | 🔴 P0 | Web Production | Sprint 10 | **ACTIVE** |
> | 🟡 P1 | Backend Coverage 77.8% → 88% | Sprint 7 | **DEFERRED** |
> | 🟡 P1 | Mock→Real (GigaChat, SMS, Payments) | Sprint 8 | **DEFERRED** |
> | 🟢 P2 | Mobile App Stores | Sprint 11+ | **ON HOLD** |
> | 🟢 P2 | Infra (SberCloud, CI/CD) | Sprint 12+ | **ON HOLD** |
> 
> **205 SP Remaining Work — Distributed across 7 sprints (26-30 SP each):**
> - Web Demo: 42 SP (Sprint 7-8)
> - Mock→Real: 108 SP (Sprint 8-11)
> - Backend Coverage: 30 SP (Sprint 7-8)
> - Post-MVP: 25 SP (Sprint 12-13)
> 
> **Детальное распределение:** `SPRINT-BACKLOG-FINAL.md`
> **Детальный аудит:** `SPRINT-REMAINING-AUDIT.md`

---

## 📌 Executive Summary

| Metric | Plan v2.2 | Gap Analysis v3.0 | Plan v5.1 | **Plan v6.0 (Web P0)** | Delta |
|--------|-----------|-------------------|-----------|------------------------|-------|
| **Total Sprints** | 8 | 10 (0,0.5,1,2,2.5,3-9) | 11 (0-9 + 5.2) | **13 (0-6 + 5.2 + 7-13)** | +5 |
| **Total Tasks** | 79 | ~115 | ~140 | **~180** (incl. Web 10 + Mock→Real 28) | +40 |
| **Total Story Points** | 684 | ~614 | ~712 | **~917** (680 base + 205 remaining) | +205 |
| **Remaining Work** | — | — | — | **205 SP** (7 sprints) | NEW |
| **Sprint 0** | ✅ 100% | ✅ 100% | ✅ COMPLETE | ✅ COMPLETE | — |
| **Sprint 1** | ✅ 92% | ✅ 92% | ✅ COMPLETE | ✅ COMPLETE | — |
| **Sprint 2** | ⬜ 0% | 🟡 ~80% P0/P1 | ✅ COMPLETE | ✅ COMPLETE | — |
| **Sprint 2.5** | N/A | Gate | ✅ COMPLETE | ✅ COMPLETE | — |
| **Sprint 3-6** | ⬜ | ⬜ | ✅ COMPLETE (code) | ✅ COMPLETE | — |
| **Session 39** | N/A | N/A | N/A | ✅ Mobile Buildable | NEW |
| **Session 40** | N/A | N/A | N/A | ✅ Web Prototype | NEW |
| **Sprint 7** | Coverage P0 | Coverage P1 | Coverage P1 | 🟡 DEFERRED (after Web) | SHIFTED |
| **Sprint 8** | Fake→Real P0 | Fake→Real P2 | Fake→Real P2 | 🟡 DEFERRED (after Web) | SHIFTED |
| **Sprint 9** | Advanced | Web Demo | Web Demo | 🔴 **ACTIVE — Web Demo** | PROMOTED |
| **Sprint 10** | — | Web Production | Web Production | 🔴 **ACTIVE — Web Prod** | NEW |
| **Sprint 11** | — | Mobile Stores | Buffer | 🟢 Buffer | NEW |
| **Sprint 12** | — | Infra | Buffer | 🟢 Buffer | NEW |
| **Sprint 13** | — | — | — | 🟢 Release | NEW |
| **MVP Date** | 12.21 | 12.07 | 01.04 | **03.01** (Web P0 shift) | +47 days |

---

## 🔴 Gap Analysis — Plan vs Reality

### Что не соответствует плану (выявлено 2026-10-02)

| # | Расхождение | План | Реальность | Impact |
|---|-------------|------|------------|--------|
| **G-01** | Parts Catalog DB | Только stub router | Нет DB таблицы (m015) + сервис | 🔴 HIGH — блокирует MVP |
| **G-02** | Report Designer | Helm templates | Нет FastAPI сервиса | 🔴 HIGH — блокирует DOCX |
| **G-03** | Mobile Screens | ~15 экранов | Только навигация + дизайн-токены | 🔴 HIGH — 25 экранов нереализованы |
| **G-04** | Offline Cache | Core Data + Room | Не начато | 🟡 MEDIUM — не MVP-critical |
| **G-05** | GigaChat Production | Sprint 6 | Mock-only diagnosis | 🟡 MEDIUM — качество diagnosis |
| **G-06** | Unit Tests | Coverage ≥80% | Только auth (3 файла) | 🟡 MEDIUM — risk quality |
| **G-07** | SSE Streaming | Wires to diagnosis | SSEManager есть, не в diagnosis router | 🟡 MEDIUM — UX |
| **G-08** | TechCard State Machine | TBD | DB schema есть, router stub | 🟡 MEDIUM — блокирует DOCX flow |
| **G-09** | Billing/Payments | TBD | Gateway ABC + mock есть, router stub | 🟡 MEDIUM — монетизация |
| **G-10** | Indexes (17+) | M008 migration | M008 существует, проверить apply | 🟢 LOW — миграция есть |

### Корневые причины (Root Causes)

| RC | Причина | Lesson |
|----|---------|--------|
| **RC-1** | Parts catalog не был в migrations | Backlog tasks need DB schema verification |
| **RC-2** | Report Designer — это отдельный microservice | Не "backend task", а "service task" |
| **RC-3** | Mobile screens оценены как "views" | Нужно считать screen count × complexity |
| **RC-4** | GigaChat prod отложен на Sprint 6 | Critical dependency должен быть раньше |
| **RC-5** | "Stub router" != "implemented" | Task status criteria need clearer definition |

---

## 📌 Легенда

| Тег | Значение |
|-----|----------|
| `[P0]` | Критично (блокирует релиз) |
| `[P1]` | Высокий приоритет (исправить до начала спринта) |
| `[P2]` | Средний приоритет |
| `[P3]` | Низкий приоритет |
| `[SEC]` | Security finding |
| `[MVP]` | Core MVP feature |
| `[INFRA]` | Infrastructure / DevOps |
| `[MOB]` | Mobile (iOS / Android) |
| `[AI]` | AI/ML feature |
| `[QA]` | Quality Assurance |

---

## Sprint 0: Foundation & Infrastructure
**Timeline:** 09.29 → 10.12 | **SP:** 89 | **Status:** ✅ COMPLETED

| # | Task | Tags | Status | Description |
|---|------|------|--------|-------------|
| 0.1 | CI/CD Pipeline | `[P0]` `[INFRA]` | ✅ | GitHub Actions: lint → build → unit test → SAST → Snyk → image push → Helm deploy |
| 0.2 | Helm Chart Structure | `[P0]` `[INFRA]` | ✅ | Full chart: `helm/autokulibin/` with values/dev.yaml, ift.yaml, prod.yaml |
| 0.3 | SecurityContext + Non-root Policy | `[P0]` `[INFRA]` | ✅ | `runAsNonRoot: true`, `readOnlyRootFilesystem: true` |
| 0.4 | Vault Integration Plan | `[P0]` `[SEC]` | ✅ | Deploy Vault in dev, K8s auth, service policies |
| 0.5 | Base infrastructure scaffold | `[MVP]` `[INFRA]` | ✅ | FastAPI, PostgreSQL 15 + pgvector + pgcrypto, Redis 7, PgBouncer, MinIO |
| 0.6 | Health probes + PDBs | `[MVP]` `[INFRA]` | ✅ | Liveness/Readiness for all services |
| 0.7 | Ingress TLS + Security Headers | `[P1]` `[INFRA]` | ✅ | cert-manager, TLS 1.2+, HSTS |
| 0.8 | PG Provider Setup | `[P1]` `[INFRA]` | ✅ | Dev: self-hosted PG via Helm |
| 0.9 | FastAPI Lifespan | `[P2]` `[INFRA]` | ✅ | `@asynccontextmanager` with DB pool init, Redis connection |
| 0.10 | M011: Diagnosis State Enforcement | `[P1]` `[MVP]` | ✅ | `trg_diagnosis_transition` trigger |
| 0.11 | M012: TechCard ENUM Migration | `[P1]` `[MVP]` | ✅ | `techcard_status` ENUM |
| 0.12 | M010: pgvector dimension migration plan | `[P2]` `[INFRA]` | ✅ | Migration procedure with rollback |
| 0.13 | Backup strategy | `[MVP]` | ✅ | CronJob, WAL archiving, S3 sync |
| 0.14 | DR Plan testing | `[MVP]` | ✅ | PITR procedures |
| 0.15 | Redis HA Migration Plan | `[P2]` `[INFRA]` | ✅ | Phase 1: Sentinel, Phase 2: Cluster |
| 0.16 | Environment Variables + ConfigMaps | `[MVP]` | ✅ | K8s ConfigMaps |
| 0.17 | Prometheus + Grafana initial setup | `[MVP]` | ✅ | Metrics endpoint, scrape configs |

---

## Sprint 1: Auth + Users + Mobile Foundation
**Timeline:** 10.13 → 10.26 | **SP:** 155 | **Status:** ✅ COMPLETED (2 deferred)

| # | Task | Tags | Status | Description |
|---|------|------|--------|-------------|
| 1.1 | Register/Login flows (Backend) | `[MVP]` | ✅ | SMS auth (request/verify), JWT token pair |
| 1.2 | Token Refresh Concurrency (Backend) | `[P1]` `[MVP]` | ✅ | Idempotency key, request deduplication |
| 1.3 | Mobile: Token Refresher (iOS + Android) | `[P1]` `[MOB]` | ✅ | iOS: NSLock-based, Android: SharedFlow-based |
| 1.4 | Cars CRUD (Backend) | `[MVP]` | ✅ | Create, list, update, delete with ownership |
| 1.5 | User profile management (Backend) | `[MVP]` | ✅ | Password hash, biometric flag, lock/suspension |
| 1.6 | Account Lock/Suspension (Backend) | `[P1]` `[SEC]` | ✅ | 5 failed attempts → lock 30min |
| 1.7 | Mobile: Navigation Architecture | `[P1]` `[MOB]` | ✅ | iOS: NavigationStack + TabView, Android: Navigation Compose |
| 1.8 | Mobile: Component Library Setup | `[P1]` `[MOB]` | ✅ | Design tokens (30+ colors, typography, spacing) |
| 1.9 | Auth session cleanup (Backend) | `[MVP]` | ✅ | Cron job for expired/revoked sessions |
| 1.10 | Unit tests for auth | `[MVP]` | ✅ | Coverage for auth module |
| 1.11–1.24 | Infrastructure fixes (14 tasks) | Various | ✅ | Helm fixes, CI, security hardening |

---

## Sprint 2: Diagnosis + AI — Gap Remediation
**Timeline:** 10.27 → 11.09 | **SP:** 65 (revised from 135) | **Status:** 🟡 In Progress

> **v3.0 Update (2026-10-02):** Sprint 2 truncated to critical gap-remediation only. 
> P0/P1 architecture fixes (15 tasks) — ✅ COMPLETED in sessions 2.8–2.12.
> Remaining tasks focus on MVP-blocking gaps: streaming wiring, parts catalog, tech card service, billing, report designer, and critical tests.
> 
> Deferred to Sprint 3+: mobile screens (2.5, 2.6), offline cache (2.7, 2.8), deep link components (2.12), pull-to-refresh (2.13), state machine (2.4), evaluation framework (2.10).

### Sprint 2.1 — Critical Backend Gaps

| # | Task | Tags | Status | Description | Est. SP |
|---|------|------|--------|-------------|---------|
| **2.1-01** | Wire SSE to diagnosis flow | `[P0]` `[MVP]` | ✅ | `GET /diagnose/stream/{id}` endpoint implemented. SSE protocol: heartbeat (15s), retry (exponential backoff 1-30s), timeout (120s). StreamingResponse wired with proper headers (no-cache, keep-alive, no nginx buffering). | 8 |
| **2.1-02** | m015: Parts Catalog DB schema | `[P0]` `[MVP]` | ✅ | `src/backend/alembic/versions/m015_parts_catalog.py` created. CREATE TABLE `parts` with all constraints, GIN index on compatibility_json, brand/article indexes, auto-update trigger. | 5 |
| **2.1-03** | Parts Service — full implementation | `[P0]` `[MVP]` | ✅ | Full router replaces stub: POST /parts/search (keyword + brand + car_ids compatibility filter, scoring algorithm, analog detection), GET /parts/{id}, GET /parts/catalog (cursor-based pagination). Mock-first with 3 sample parts. | 13 |
| **2.1-04** | TechCard Service — full implementation | `[P0]` `[MVP]` | ✅ | Full router replaces stub: GET /techcards/{id}, GET /techcards/history (paginated + car_id filter, expired state check), GET /techcards/{id}/download (presigned URL tracking), POST /techcards/{id}/regenerate (expired flow). Mock-first with 2 sample techcards. | 8 |
| **2.1-05** | Billing/Payments — full implementation | `[P1]` `[MVP]` | ✅ | Full router replaces stub: POST /billing/payment (idempotency key dedup, amount_snapshot validation, anonymous user flow), POST /billing/webhook (HMAC-SHA256 verification skeleton), GET /billing/history (cursor-based). Mock-first with 1 sample payment. | 8 |
| **2.1-06** | Report Designer Service | `[P1]` `[MVP]` | New FastAPI service. DOCX template rendering (python-docx), MinIO presigned URL generation (7d TTL), integration with TechCard service. Helm template already exists. | 13 |
| **2.1-07** | Integration tests (diagnosis + cars + auth) | `[P1]` `[MVP]` | Extend test suite beyond auth. Diagnosis flow E2E with mock GigaChat, Cars CRUD tests, Auth edge cases. Target coverage ≥60% for backend. | 5 |
| **2.1-08** | Fix remaining P2/P3 items | `[P2]` | TokenResponse token_type case, HealthResponse schema, error format `{code, message}` | 3 |
| **Subtotal** | | | | **63 SP** |

### Sprint 2.2 — Deferred Features (moved to Sprint 3+)

| # | Original Task | Reason for Deferral | New Sprint |
|---|---------------|---------------------|------------|
| 2.4 | Diagnosis State Machine | DB trigger already valid (M009), router-level checks exist | Sprint 3 |
| 2.5–2.6 | Mobile Diagnosis Screens | Mobile screens batch — all grouped in Sprint 3 | Sprint 4 |
| 2.7–2.8 | Offline Cache (iOS + Android) | Complex — Core Data + Room + sync | Sprint 5 |
| 2.9 | Diagnosis History | Part of diagnosis service (2.1-03 concept) | Sprint 3 |
| 2.10 | Evaluation Framework | Part of GigaChat integration | Sprint 5 |
| 2.12 | SMS Code Input Component | Polish, not MVP-critical | Sprint 5 |
| 2.13 | Pull-to-Refresh | Polish, not MVP-critical | Sprint 5 |

---

## Sprint 2.5: Design Approval + Data Attributes (MANDATORY Gate) — ✅ COMPLETE
**Timeline:** 2026-10-19 → 2026-10-19 | **SP:** 56 | **Status:** ✅ **COMPLETE** — All 20/20 tasks approved, 9/9 SberTrack tickets APPROVED

> **COMPLETE (2026-10-19):** Human PO approved all 17 screen designs, 19 states, 10 entity attribute specs, client-server mapping, and all 5 business logic flows.
> **Approval record:** `Fazy/2-Implementation/2.5-Design-Approval/APPROVAL-RECORD.md`
> **Execution tracker:** `Fazy/2-Implementation/2.5-Design-Approval/SPRINT-2.5-EXECUTION-TRACKER.md`
> **Gate status:** ✅ PASS — Sprint 3 (Mobile Screens) may begin.
> **Purpose:** Утвердить все UI дизайны экранов и определить атрибуты данных + бизнес-логику.
> **Deliverables:** DESIGN-REVIEW-PROTOTYPE-v3.0.html, DESIGN-SPRINT-REVIEW.md, DATA-ATTRIBUTES-SPEC.md, BUSINESS-LOGIC-SIGNOFF.md + 5 team docs

### 2.5.1: UI Design Approval — 17 MVP Screens

> **Input:** Current ASCII wireframes from `15-Screen-Specifications.md`, user flows from `14-User-Flows.md`, design tokens from `12-Design-Tokens.md`.
> **Output:** Approved hi-fi designs for all 17 screens (iOS SwiftUI + Android Compose specs).
> **Approval:** Human PO must review and sign off each screen layout, UX flow, and interaction model.

| # | Task | Tags | Description | Screens | SP |
|---|------|------|-------------|---------|-----|
| **2.5-01** | **Design Sprint Setup** | `[P0]` `[DESIGN]` | Prepare review materials: assemble all 17 screen wireframes into single review deck. Include ASCII specs + design tokens + user flows for each screen. | — | 3 |
| **2.5-02** | **Auth Flow — Design Approval** | `[P0]` `[DESIGN]` | Review and approve 3 screens: Login (SMS Request), SMS Code Input, Add/Edit Car. Validate: E.164 format validation UI, SMS auto-detect, rate-limit countdown, car catalog search (make→model→year), manual entry validation. | MS-01, MS-02, MS-04 | 3 |
| **2.5-03** | **My Cars — Design Approval** | `[P0]` `[DESIGN]` | Review and approve 1 screen: My Cars List. Validate: empty state, pull-to-refresh, swipe-to-delete, add car FAB, car card layout, offline indicator. | MS-03 | 2 |
| **2.5-04** | **Diagnosis Flow — Design Approval** | `[P0]` `[DESIGN]` | Review and approve 5 screens: Diagnosis Start, Diagnosis Input, Diagnosis Streaming (SSE), Diagnosis Result, Diagnosis History. Validate: symptom chips, SSE streaming UI, confidence color coding (≥0.8 green, 0.6-0.8 yellow, <0.6 red), STC warning banner, clarifying questions chat, pagination. | MS-05, MS-06, MS-07, MS-08, MS-17 | 5 |
| **2.5-05** | **Parts Flow — Design Approval** | `[P0]` `[DESIGN]` | Review and approve 3 screens: Parts Search, Part Detail + Analogs, Collections. Validate: search/filter UI, compatibility score, analog comparison table, collection form, pull-to-refresh. | MS-09, MS-10, MS-11 | 4 |
| **2.5-06** | **TechCard + Billing — Design Approval** | `[P0]` `[DESIGN]` | Review and approve 4 screens: TechCard List, TechCard View + Download, Payment Flow, Payment Success/Fail. Validate: download badge, DOCX preview, payment method selection (SBP/card), QR code, Apple Pay/Google Pay points. | MS-12, MS-13, MS-14, MS-15 | 4 |
| **2.5-07** | **Profile + Global — Design Approval** | `[P0]` `[DESIGN]` | Review and approve 2 screens: Profile/Settings, global bottom navigation. Validate: profile fields, biometric toggle, logout flow, 5-tab nav states, badge counts. | MS-16, Nav | 2 |
| **2.5-08** | **Empty/Error/Loading States — Design Approval** | `[P1]` `[DESIGN]` | Review and approve all 19 state screens: 6 empty, 6 error, 7 loading. Validate: network error recovery, rate-limit countdown, skeleton screens, retry flows. | All screens | 3 |
| **Subtotal** | | | | **17 screens + 19 states** | **26 SP** |

### 2.5.2: Data Attributes Definition — All Entities

> **Input:** OpenAPI contract `01-API-Contract.yaml`, Data Model `02-Data-Model.md`, migrations m000-m014.
> **Output:** Complete attribute dictionary for every entity: field name, type, size, validation, storage location, usage logic, encryption requirements.
> **Approval:** Human PO signs off on every entity's attribute set and business logic.

| # | Task | Tags | Description | SP |
|---|------|------|-------------|-----|
| **2.5-09** | **Users Entity — Full Attribute Spec** | `[P0]` `[DATA]` | ALL attributes: phone (pgcrypto AES-256), display_name (validated, no HTML), avatar_url, is_locked/locked_until/is_suspended/suspended_reason, created_at/updated_at, password_hash (argon2id), biometric_flag. Storage: DB encrypted. Client cache: phone (masked), display_name. Validation: E.164, HTML strip. Logic: lock after 5 fails → 30min, suspension requires admin reason. | 2 |
| **2.5-10** | **AuthSessions Entity — Full Attribute Spec** | `[P0]` `[DATA]` | ALL attributes: session_id (uuid PK), user_id (FK), refresh_token_hash (SHA-256), access_token_expiry, refresh_token_expiry, ip_address, user_agent, status (active/revoked/expired), created_at. Logic: SETNX dedup for concurrent refresh, revocation on logout, cleanup cron. | 2 |
| **2.5-11** | **Cars Entity — Full Attribute Spec** | `[P0]` `[DATA]` | ALL attributes: car_id, user_id (FK), make (indexed), model (indexed), year, vin (pgcrypto encrypted, partial unique), color, trim, attachment_photo_url, is_primary. Logic: ownership validation, VIN encryption at rest, catalog sync via make→model→year, soft delete. Client cache: make, model, year, color (no VIN plaintext). | 2 |
| **2.5-12** | **Diagnoses Entity — Full Attribute Spec** | `[P0]` `[DATA]` | ALL attributes: diagnosis_id, user_id (FK), car_id (FK), query_text (10-2000), status (ENUM: pending/analyzing/complete/confirmed/clarified/failed/archived), confidence (DECIMAL 0-1), confidence_level (HIGH/MEDIUM/LOW), needs_stc (BOOLEAN, auto <0.7), result_summary (JSON), causes (JSON ARRAY: name/description/probability/confidence), retry_count (<3), created_at/updated_at. Logic: state machine via trigger, confidence→STC warning, confirm, archive, paginated history with car_id filter. Client cache: query_text, status, confidence_level, result_summary, causes (24h TTL). | 3 |
| **2.5-13** | **TechCards Entity — Full Attribute Spec** | `[P0]` `[DATA]` | ALL attributes: techcard_id, user_id (FK), car_id (FK), diagnosis_id (FK), status (ENUM: pending/generating/ready/downloaded/expired/archived), docx_url (presigned, 7d TTL), docx_url_expires_at, is_confirmed, parts_list (JSON ARRAY), generated_at, downloaded_at. Logic: auto-creation on diagnosis confirmed, validate_techcard_transition trigger, is_confirmed reset on archive, presigned URL expiry + regenerate. Client cache: status, parts_list, generated_at (24h TTL). | 3 |
| **2.5-14** | **Parts Entity — Full Attribute Spec** | `[P0]` `[DATA]` | ALL attributes: part_id, brand (indexed), article (indexed, unique per brand), name, description, compatibility_json (GIN indexed: car_ids/makes/models/years), price (DECIMAL), original_price (DECIMAL), availability (ENUM: IN_STOCK/LOW/OUT_OF_STOCK), is_active. Logic: POST /parts/search (keyword + brand + compatibility), compatibility scoring, analog detection, cursor-based pagination. Client cache: name, article, brand, price, availability (30min TTL). | 3 |
| **2.5-15** | **Collections Entity — Full Attribute Spec** | `[P0]` `[DATA]` | ALL attributes: collection_id, user_id (FK), name, description, items (JSON ARRAY: {type: diagnosis/part/techcard, id}), created_at/updated_at. Logic: owner-only CRUD, sync (last-write-wins), offline-first storage, TTL 1h. Client cache: name, description, items, created_at. | 2 |
| **2.5-16** | **Payments Entity — Full Attribute Spec** | `[P0]` `[DATA]` | ALL attributes: payment_id, user_id (FK, nullable), diagnosis_id (FK, nullable), techcard_id (FK, nullable), amount_snapshot (DECIMAL, server-validated), currency (RUB), payment_method (ENUM: SBP/CARD/WALLET), status (ENUM: pending/completed/failed/refunded), idempotency_key (UNIQUE), webhook_hmac. Logic: HMAC-SHA256 webhook verification, amount server-side validation, idempotency, anonymous user flow, refund. Client cache: status, amount_snapshot, payment_method (persistent). | 3 |
| **2.5-17** | **KnowledgeBase Entity — Full Attribute Spec** | `[P0]` `[DATA]` | ALL attributes: entry_id, title, content, category (ENUM: diagnosis_guide/parts_catalog/repair_manual/troubleshooting), car_compatibility_json (GIN indexed), embedding (VECTOR(1536) for pgvector), relevance_score, status (draft/published/archived/deleted), created_by, created_at/updated_at. Logic: admin CRUD, pgvector IVFFlat indexing, RAG search ≥ 0.7, Redis cache 30min TTL. | 2 |
| **2.5-18** | **Client-Side Cache Attribute Spec** | `[P1]` `[DATA]` | ALL attributes for cached entities: CachedCar (full, persistent), CachedDiagnosis (query_text, status, confidence_level, causes, result_summary; 24h TTL), CachedCollection (name, description, items; 1h TTL), CachedTechCard (status, parts_list, generated_at; 24h TTL), CachedPart (name, article, brand, price, availability; 30min TTL). Sync strategy: last-write-wins. Conflict resolution: server wins on timestamp mismatch. Dirty flags for pending sync. Business logic: offline-first access, background sync (WorkManager iOS / WorkManager Android), stale cache UI indicators, retry queue. | 3 |
| **Subtotal** | | | | **10 entity + cache specs** | **25 SP** |

### 2.5.3: Business Logic Sign-Off

> **Input:** All entity attribute specs from 2.5-09 through 2.5-18.
> **Output:** Approved business logic document for every entity, confirming client-server attribute mapping.

| # | Task | Tags | Description | SP |
|---|------|------|-------------|-----|
| **2.5-19** | **Client-Server Mapping Review** | `[P0]` `[LOGIC]` | Review and sign off on EVERY attribute's storage and usage: which fields stored in DB, which in client cache, which in Redis, which encrypted. **Critical:** confirm no sensitive data (phone plaintext, VIN plaintext, raw refresh tokens) stored unencrypted on device. | 2 |
| **2.5-20** | **Business Logic Flow Sign-Off** | `[P0]` `[LOGIC]` | Review and sign off on ALL business logic flows: auth flow (lock/suspension after 5 fails), diagnosis flow (state machine, confidence→STC), parts flow (compatibility scoring, analog detection), payment flow (idempotency, HMAC-SHA256), tech card flow (auto-creation, archival). Validate offline behavior for each flow. | 3 |
| **Subtotal** | | | | | **5 SP** |

### **Sprint 2.5 Summary**

| Phase | Tasks | SP | Gate |
|-------|-------|-----|------|
| UI Design Approval | 2.5-01 through 2.5-08 | 26 | ✅ Human PO signs off all 17 screens + 19 states |
| Data Attributes | 2.5-09 through 2.5-18 | 25 | ✅ Human PO signs off all 10 entity specs |
| Business Logic | 2.5-19 through 2.5-20 | 5 | ✅ Human PO signs off client-server mapping |
| **Total** | **20 tasks** | **56 SP** | **MANDATORY GATE** |

> **Gate Criteria (all must pass before Sprint 3 can start):**
> 1. [ ] All 17 MVP screen designs approved by Human PO
> 2. [ ] All 19 empty/error/loading states approved
> 3. [ ] All 9 entity attribute specs completed and approved
> 4. [ ] Client-server attribute mapping reviewed (no PII unencrypted on device)
> 5. [ ] Business logic flows signed off for all entities
> 6. [ ] Offline cache attribute spec approved (TTLs, sync strategy, conflict resolution)

---

## Sprint 3: Mobile Core Screens
**Timeline:** 2026-11-10 → 2026-11-23 | **SP:** 67 (revised ~78) | **Status:** 🟡 READY — Sprint 2.5 APPROVED, All 4 Backend Blockers FIXED

> **Session 2.17 Update (2026-10-19):** All 4 Sprint 3 blockers resolved:
> - ✅ **B-01:** Parts search `GET /api/v1/parts/search` (contract-compliant with query params)
> - ✅ **B-02:** Collections CRUD (4 endpoints: list, create, get, delete)
> - ✅ **B-04:** SSE streaming `POST /api/v1/diagnose/stream` (SSEChunk schema per contract)
> - ✅ **B-06:** Parts analogs `GET /api/v1/parts/{id}/analogs`
> 
> **Execution tracker:** `Fazy/2-Implementation/SPRINT-3-EXECUTION-TRACKER.md`
> **Blocker details:** `Fazy/2-Implementation/SESSION-2.17-BLOCKERS-FIXED.md`

> **v3.0 Update:** All mobile screens consolidated into single sprint.
> ⚠️ **NEW DEPENDENCY:** Cannot start until Sprint 2.5 (Design Approval + Data Attributes) is COMPLETE.
> All designs and attribute specs MUST be signed off by Human PO before implementation begins.

### MVP Screen Inventory

| # | Screen | iOS | Android | SP |
|---|--------|-----|---------|-----|
| MS-01 | **Login (SMS Request)** | SwiftUI view | Compose screen | 3 |
| MS-02 | **Login (SMS Code Input)** | 6-digit input | AutoFill integration | 3 |
| MS-03 | **My Cars List** | List + pull-to-refresh | LazyColumn + swipeRefresh | 5 |
| MS-04 | **Add/Edit Car** | Form + validation | Form + validation | 5 |
| MS-05 | **Diagnosis Start (car select)** | Navigation + car cards | Navigation + car cards | 3 |
| MS-06 | **Diagnosis Input (symptoms)** | TextField + symptom chips | TextField + chips | 5 |
| MS-07 | **Diagnosis Streaming (SSE)** | SSE client + streaming UI | SSE client + streaming UI | 8 |
| MS-08 | **Diagnosis Result** | Results list + confidence | Results list + confidence | 5 |
| MS-09 | **Parts Search** | Search + filters + results | Search + filters + results | 8 |
| MS-10 | **Part Detail + Analogs** | Detail view + analogs list | Detail view + analogs | 5 |
| MS-11 | **Collections** | Create + list collections | Create + list collections | 5 |
| MS-12 | **TechCard List** | List of tech cards | List of tech cards | 3 |
| MS-13 | **TechCard View + Download** | Preview + DOCX download | Preview + DOCX download | 5 |
| MS-14 | **Payment Flow** | SBP QR + card input | SBP QR + card input | 8 |
| MS-15 | **Payment Success/Fail** | Result screens | Result screens | 3 |
| MS-16 | **Profile / Settings** | Profile edit + logout | Profile edit + logout | 3 |
| MS-17 | **Diagnosis History** | Paginated list + car filter | Paginated list + car filter | 3 |
| **Subtotal** | | | | **67 SP** |

### Dependencies per sub-sprint

> ⚠️ **NEW (2026-10-02):** Before any mobile screens can be implemented, all designs and data attributes MUST be approved by Human PO.
> Sprint 3 now depends on Sprint 2.5 completion (Design Approval + Data Attributes).

| Sub-sprint | Screens | API Dependency | Timeline |
|------------|---------|----------------|----------|
| **3.1** | MS-01, MS-02, MS-03, MS-04 | Auth ✅, Cars ✅ | 11.10–11.14 |
| **3.2** | MS-05, MS-06, MS-07, MS-08, MS-17 | Diagnosis + SSE | 11.14–11.18 |
| **3.3** | MS-09, MS-10, MS-11 | Parts API | 11.18–11.20 |
| **3.4** | MS-12, MS-13, MS-14, MS-15, MS-16 | TechCards + Billing | 11.20–11.23 |

---

## Sprint 4: Offline + Advanced AI
**Timeline:** 11.24 → 12.07 | **SP:** 47 | **Status:** ⬜ Pending — 4 sessions planned (≤16 SP each)

> **Session plan:** `Fazy/2-Implementation/SPRINT-4-SESSIONS-BREAKDOWN.md`
> **Sprint 3 status:** ✅ COMPLETE — all 20 iOS + 20 Android screens implemented

### Sprint 4 Sessions (4 чата, ≤16 SP each)

| Session | Scope | SP | Files | Status |
|---------|-------|:--:|-------|:------:|
| **4.1** | Offline iOS — Core Data (PersistentStore, 5× CachedEntity, OfflineStore, OfflineSync) | 8 | 8 new | ⬜ PLANNED |
| **4.2** | Offline Android (Room DB: 5× Entity, DAO, Repository, Worker) + KB Backend CRUD | 13 | 8 new + 2 new backend | ⬜ PLANNED |
| **4.3** | GigaChat Production (client, factory, eval, tests) + Anti-injection guardrails | 15 | 6 new + 1 new test | ⬜ PLANNED |
| **4.4** | pgvector indexing (M016) + RAG search + Redis cache + Sprint 4 docs | 11 | 5 new + 1 new test | ⬜ PLANNED |

### Sprint 4 Tasks Detail

| # | Task | Tags | Description | SP |
|---|------|------|-------------|-----|
| 4.1 | Offline Cache — iOS (Core Data) | `[P1]` `[MOB]` | Cars, Diagnosis, Collections, TechCard, Parts — Core Data stack, 5 entities, OfflineStore + OfflineSync | 8 |
| 4.2a | Offline Cache — Android (Room DB) | `[P1]` `[MOB]` | Same schema as iOS. Room entities, DAOs, OfflineRepository, WorkManager sync | 8 |
| 4.2b | KB entry CRUD (Backend) | `[MVP]` | Admin CRUD for knowledge base entries (draft/published/archived workflow) | 5 |
| 4.3a | GigaChat Production integration | `[AI]` `[P0]` | Switch from mock to real GigaChat. Factory pattern, retry, eval framework | 10 |
| 4.3b | Anti-injection guardrails | `[SEC]` `[AI]` | Prompt templates, input sanitization, KB entry moderation | 5 |
| 4.4 | pgvector indexing + RAG search + Redis cache | `[AI]` `[INFRA]` | M016 migration (IVFFlat), POST /kb/search (cosine ≥ 0.7), Redis cache 30min TTL | 11 |
| **Subtotal** | | | | **47 SP** |

---

## Sprint 5: QA + Security + Tech Debt Remediation
**Timeline:** 12.08 → 12.21 | **SP:** 60 (30 original + 30 new tech debt) | **Status:** ⬜ Pending
**Критическое обновление (2026-10-21):** Cross-code-review выявил 13 Critical + 20 High issues. Sprint 5 расширен для включения устранения P0/P1 tech debt перед QA-фазами.

> **Детальный аудит:** `CROSS-CODE-REVIEW-2026-10-21.md` (64 finding, 141 файлов)
> **Ключевые находки:** Миграции m015/m016 не применяются (revision commented out), HMAC-верификация вебхуков сломана, iOS TokenRefresher шлёт access token вместо refresh, Android Hilt не инициализирован, JSON-сериализация через `toString()`

### Sprint 5.0 — P0/P1 Tech Debt Remediation

| # | Task | Tags | Description | SP |
|---|------|------|-------------|:--:|
| **5.0-01** | Fix migrations chain (m015/m016 revision) | `[P0]` `[INFRA]` | Раскомментировать `revision` и `down_revision` в m015. Исправить m014 duplicate constraints (убрать дубли из m003 или m014). Verify: `alembic upgrade head` проходит | 2 |
| **5.0-02** | Fix billing HMAC raw body verification | `[P0]` `[SEC]` | Заменить `request_body.model_dump_json()` на `await request.body()` для HMAC-SHA256 верификации. Без этого вебхуки платёжного провайдера всегда отвергаются | 3 |
| **5.0-03** | Add auth guard to billing history endpoint | `[P0]` `[SEC]` | Добавить `token = Depends(require_auth)` на `GET /billing/history` — в данный момент любой неавторизованный пользователь читает все платежи | 1 |
| **5.0-04** | Fix iOS TokenRefresher — use refreshToken field | `[P0]` `[MOB]` | `TokenRefresher.swift:132` — заменить `stored.accessToken` на `stored.refreshToken`. Без этого refresh-токены никогда не обновляются | 2 |
| **5.0-05** | Initialize Android Hilt DI container | `[P0]` `[MOB]` | Добавить `@HiltAndroidApp` в App.kt, создать Hilt modules для ApiClient, TokenStore, AppDatabase, ViewModels. Без этого Android-приложение не запускается | 5 |
| **5.0-06** | Fix Android JSON serialization — Moshi/Gson | `[P0]` `[MOB]` | Заменить `it.toString()` на Moshi adapter. Все POST-запросы отбрасываются бэкендом с 422. Добавить `moshi` dependency | 3 |
| **5.0-07** | Fix encryption service type signature | `[P0]` `[BACKEND]` | `encrypt()` принимает `str`, но вызывается с `bytes`. Привести к единому типу (recommend: `Union[str, bytes]`) | 1 |
| **5.0-08** | Switch Redis client to async | `[P0]` `[BACKEND]` | `redis.py` создаёт sync `redis.Redis()`, но вызывает `await self._client.eval()`. Заменить на `redis.asyncio.Redis()` | 2 |
| **5.0-09** | Fix CARD vs card enum case mismatch | `[P1]` `[BACKEND]` | CHECK constraint `m007` использует `'card'` (lowercase), billing.py mock использует `"CARD"` (uppercase). Привести к единому регистру | 1 |
| **5.0-10** | Align sanitizer MIN_QUERY_LENGTH with DB CHECK | `[P2]` `[BACKEND]` | `sanitizer.py:21` MIN=5, но `m014` CHECK >= 10. Запрос 5-9 символов проходит валидацию, падает на INSERT | 1 |
| **Subtotal** | | | | **30 SP** |

### Sprint 5.1 — QA (original tasks, unchanged)

| # | Task | Tags | Description | SP |
|---|------|------|-------------|:--:|
| **5.1-01** | API pytest suite (all routers) | `[MVP]` `[QA]` | Parts, TechCard, Billing, Diagnosis integration tests. Target coverage ≥60% | 5 |
| **5.1-02** | UI Tests — iOS (UITests) | `[MVP]` `[QA]` | Auth flow, Diagnosis flow, Parts search, Payment flow | 5 |
| **5.1-03** | UI Tests — Android (Instrumentation) | `[MVP]` `[QA]` | Same coverage as iOS | 5 |
| **5.1-04** | Performance tests | `[P1]` `[QA]` | Load testing (500 concurrent API), API latency benchmarks (p95 ≤ 500ms) | 5 |
| **5.1-05** | Security audit (OWASP ZAP) | `[SEC]` `[QA]` | OWASP ZAP scan, dependency audit (bandit, safety — сделать blocking) | 3 |
| **5.1-06** | Image scanning policy | `[SEC]` `[INFRA]` | Trivy CI gate — fail on critical/high CVEs | 2 |
| **5.1-07** | CI fixes: safety blocking + helm strict | `[SEC]` `[INFRA]` | Убрать `|| true` из safety check, добавить `--strict` к helm template | 2 |
| **5.1-08** | Documentation | `[MVP]` | API docs (OpenAPI auto-docs), deployment runbooks, admin guides | 2 |
| **Subtotal** | | | | **30 SP** |

### Sprint 5.2 — Deferred Tech Debt (Sprint 6+)

> **⚠️ SPRINT 5.2 PHASE A COMPLETE (2026-10-22):** Tasks 5.2-01 through 5.2-03 completed. Remaining 17 tasks deferred to Phase B (Backend AI) + Phase C (Mobile Hardening).

| # | Task | Tags | Description | SP | Status |
|---|------|------|-------------|:--:|:------:|
| **5.2-01** | Replace in-memory stores with real DB queries | `[P1]` `[BACKEND]` | parts.py, techcards.py, billing.py, collections.py, kb_entries.py — заменить 5 in-memory dict на DB queries. ~500 lines changed | 13 | ✅ **COMPLETE** |
| **5.2-02** | Fix logout — single-session revoke | `[P1]` `[BACKEND]` | `revoke_all_user_sessions` → single session revoke. UX defect: logout с устройства выходит со всех | 2 | ✅ **COMPLETE** |
| **5.2-03** | Fix diagnosis.py sync pool.execute → async | `[P1]` `[BACKEND]` | `pool.execute()` blocking в async context. Заменить на `await pool.execute()` | 2 | ✅ **COMPLETE** |
| **5.2-04** | RAG search — DB connection pooling | `[P1]` `[BACKEND]` | Каждый вызов создаёт новый DatabaseManager. Внедрить DI или singleton | 3 | ⬜ Phase B |
| **5.2-05** | Fix SQL injection in RAG search car_ids | `[P1]` `[SEC]` | Строковая интерполяция car_ids в SQL. Использовать параметризованные запросы | 2 | ⬜ Phase B |
| **5.2-06** | Wire redis_kb_cache to rag_search | `[P1]` `[BACKEND]` | redis_kb_cache.py полностью stubbed. Подключить к service layer | 3 | ⬜ Phase B |
| **5.2-07** | GigaChat client lifecycle management | `[P2]` `[BACKEND]` | httpx.AsyncClient не закрывается на shutdown. Добавить lifespan hook | 1 | ⬜ Phase B |
| **5.2-08** | Fix prompt injection false positive | `[P2]` `[BACKEND]` | `(?i)pretend\s+you\s+are` — ложное срабатывание на легитимные запросы | 1 | ⬜ Phase B |
| **5.2-09** | Consolidate duplicate CarItem (iOS + Android) | `[P2]` `[MOB]` | iOS: 2 определения (year Int vs String). Android: 2 определения. Вынести в shared module | 2 | ⬜ Phase C |
| **5.2-10** | Fix iOS DiagnosisViewModel struct mutation | `[P2]` `[MOB]` | `result?.isConfirmed = true` — struct mutation теряется. Сделать DiagnosisResult class или update via computed property | 2 | ⬜ Phase C |
| **5.2-11** | Fix iOS PersistentStore mainContext | `[P2]` `[MOB]` | `newBackgroundContext()` → `viewContext`. Background context для UI = race conditions | 2 | ⬜ Phase C |
| **5.2-12** | Fix OfflineSync merge to mainContext | `[P2]` `[MOB]` | Background sync сохраняет в backgroundContext, mainContext не видит изменения | 2 | ⬜ Phase C |
| **5.2-13** | Implement real NetworkMonitor | `[P2]` `[MOB]` | Сейчас always true. Подключить iOS NetworkExtension + Android NetworkCallback | 3 | ⬜ Phase C |
| **5.2-14** | Wire Collections screens to API | `[P2]` `[MOB]` | 100% stub на обеих платформах. Подключить GET/POST/DELETE collections | 3 | ⬜ Phase C |
| **5.2-15** | Wire Profile name update to API | `[P2]` `[MOB]` | Local-only stub. Добавить PUT /auth/me call | 2 | ⬜ Phase C |
| **5.2-16** | Add SSE reconnection handling | `[P2]` `[MOB]` | iOS SSEClient не обрабатывает disconnect и retry field | 2 | ⬜ Phase C |
| **5.2-17** | Add Room migration paths | `[P2]` `[MOB]` | `fallbackToDestructiveMigration()` = data loss on every schema change. Добавить flyway-подобные migration | 3 | ⬜ Phase C |
| **5.2-18** | Refactor Android App.kt + DiagnosisViewModel | `[P2]` `[MOB]` | App.kt 350 lines → split into modules. DiagnosisViewModel 600+ lines → split by feature | 5 | ⬜ Phase C |
| **5.2-19** | Fix Android TokenRefresher isRefreshing race | `[P2]` `[MOB]` | TOCTOU race — чтение/запись без Mutex | 2 | ⬜ Phase C |
| **5.2-20** | Create conftest.py + fix contradictory tests | `[P2]` `[QA]` | Центральные fixtures. Исправить test_phase2_endpoints.py противоречивые ассерты | 3 | ⬜ Phase C |
| **Subtotal** | | | | **66 SP** | |

---

## Sprint 6: MVP Release
**Timeline:** 12.22 → 01.04 | **SP:** 25 | **Status:** ⬜ Pending

| # | Task | Tags | Description | SP |
|---|------|------|-------------|-----|
| 6.1 | Pre-Release Checklist | `[P0]` | Final verification: all QG passed, zero critical/high bugs, coverage ≥60% | 3 |
| 6.2 | Production Deploy — canary | `[P0]` `[INFRA]` | Deploy to YC K8s: 10% → 50% → 100%. Error rate < 1%, p95 < 500ms | 8 |
| 6.3 | Monitoring Baseline | `[P1]` `[INFRA]` | Prometheus + Grafana dashboards, alerting rules, KPI baselines | 5 |
| 6.4 | App Store Prep (iOS) | `[MVP]` | Screenshots, descriptions, review submission | 3 |
| 6.5 | App Store Prep (Android) | `[MVP]` | Google Play listing, internal testing track | 3 |
| 6.6 | 152-ФЗ Compliance Check | `[SEC]` | Final PII compliance verification (pgcrypto encryption, data handling) | 2 |
| **Subtotal** | | | | **24 SP** |

> **🎯 MVP RELEASE TARGET: 2026-12-07 (canary) / 2027-01-04 (full)**

---

## Sprint 7: Post-MVP Enhancements
**Timeline:** 01.05 → 01.18 | **SP:** 25 | **Status:** ⬜ Pending

| # | Task | Tags | Description | SP |
|---|------|------|-------------|-----|
| 7.1 | Post-launch monitoring | `[INFRA]` | Alert rules refinement, incident response runbooks | 5 |
| 7.2 | User feedback collection | `[MVP]` | Analytics integration, crash reporting (Firebase/Sentry), feature flags | 5 |
| 7.3 | Redis Sentinel HA | `[INFRA]` | Deploy Redis Sentinel StatefulSet (3 replicas), auto-failover ~30s | 5 |
| 7.4 | MinIO production setup | `[INFRA]` | Erasure coding, lifecycle policy, backup cronjob | 3 |
| 7.5 | HPA tuning | `[INFRA]` | Memory target 65%, CPU HPA at 70% | 2 |
| 7.6 | Vault cluster provisioning | `[SEC]` | Deploy Vault, K8s auth, service policies | 3 |
| 7.7 | KB scale (500+ entries) | `[AI]` | Performance testing, pgvector optimization | 2 |
| **Subtotal** | | | | **25 SP** |

---

## Sprint 8: Full AI + Post-MVP Features
**Timeline:** 01.19 → 02.01 | **SP:** 35 | **Status:** ⬜ Pending

| # | Task | Tags | Description | SP |
|---|------|------|-------------|-----|
| 8.1 | 5 Domain Agents | `[AI]` | Diagnostician, PartsExpert, TechCard, LibsManager, Billing coordination | 10 |
| 8.2 | Prompt Engineering | `[AI]` | System prompts, eval framework, quality metrics | 8 |
| 8.3 | Community features | `[MVP]` | Reviews, ratings, social features | 8 |
| 8.4 | OAuth Integration | `[MVP]` | Google OAuth + Apple ID, account linking | 5 |
| 8.5 | Post-MVP planning | `[P0]` `[PM]` | Growth features, Admin Panel scope, pricing model | 4 |
| **Subtotal** | | | | **35 SP** |

---

## Sprint 9: Advanced Features (Optional)
**Timeline:** 02.02 → 02.15 | **SP:** 20 | **Status:** ⬜ Pending

| # | Task | Tags | Description | SP |
|---|------|------|-------------|-----|
| 9.1 | Video diagnosis | `[MVP]` `[AI]` | Video-based diagnostic input, how-to guides | 8 |
| 9.2 | Voice input/output | `[MVP]` `[AI]` | Voice commands, TTS for responses | 8 |
| 9.3 | Analytics dashboard | `[MVP]` | Advanced analytics, cohort analysis, funnels | 4 |
| **Subtotal** | | | | **20 SP** |

---

## 📊 Summary — Plan v6.0 (Web P0 Re-Plan)

| Sprint | SP | Timeline | Status | MVP-Blocker? |
|--------|-----|----------|--------|--------------|
| **0** | 89 | 09.29 → 10.12 | ✅ COMPLETED | — |
| **1** | 155 | 10.13 → 10.26 | ✅ COMPLETED | — |
| **2** | 65 | 10.27 → 11.09 | ✅ COMPLETED | ✅ Critical gaps only |
| **2.5** | 56 | 11.02 → 11.09 | ✅ COMPLETE | ✅ MANDATORY GATE passed |
| **3** | 67 | 11.10 → 11.23 | ✅ COMPLETE (code) | ✅ Mobile screens done |
| **4** | 47 | 11.24 → 12.07 | ✅ COMPLETE (code) | ✅ Offline + AI done |
| **5** | 60 | 12.08 → 12.21 | ✅ COMPLETE (code) | ✅ QA + Security done |
| **5.2** | 66 | 01.04 → 01.25 | ✅ ALL PHASES COMPLETE | ✅ Phase A/B/C done |
| **6** | 25 | 12.22 → 01.04 | ✅ COMPLETE (code) | ✅ MVP Release done |
| **Session 39** | — | 2026-11-05 | ✅ COMPLETE | Mobile Buildable |
| **Session 40** | — | 2026-11-05 | ✅ COMPLETE | Web Prototype |
| **7** | 27 | 11.10 → 11.23 | ⬜ PLANNED | Web Foundation + Auth Tests |
| **8** | 30 | 11.24 → 12.07 | ⬜ PLANNED | Deploy CDN + GigaChat + SMS |
| **9** | 30 | 12.08 → 12.21 | ⬜ PLANNED | Parts API + Payment Gateway |
| **10** | 26 | 12.22 → 01.04 | ⬜ PLANNED | AI Agents + Notifications |
| **11** | 30 | 01.05 → 01.18 | ⬜ PLANNED | Admin + OAuth + Recommendations |
| **12** | 27 | 01.19 → 01.31 | ⬜ PLANNED | Community + i18n + Buffer |
| **13** | 25 | 02.01 → 02.14 | ⬜ PLANNED | Release + Production Deploy |
| **Base Completed** | **680** | 09.29 → 01.25 | ✅ | — |
| **Remaining** | **205** | 11.10 → 02.14 | ⬜ | **7 sprints** |
| **TOTAL** | **885** | 09.29 → 02.14 | | |

> **v6.0 Update (2026-11-05):**
> - Session 39: Mobile projects BUILDABLE (Xcode + Gradle)
> - Session 40: Web Prototype READY (12 screens SPA)
> - Priority re-structure: Web P0 (Sprint 9-10 promoted), Coverage/Mock→Real deferred
> - 205 SP distributed across Sprint 7-13 (26-30 SP each)
> - MVP Date shifted to 2027-03-01 (Web P0 requires production web app first)
>
> **Детальное распределение:** `SPRINT-BACKLOG-FINAL.md`
> **Детальный аудит:** `SPRINT-REMAINING-AUDIT.md`

---

## 🗺️ Revised Timeline Visualization — v6.0

```
COMPLETED (Base 680 SP):
Sprint 0  ████████████  09.29 → 10.12   Foundation + CI/CD (✅ COMPLETED)
Sprint 1  ████████████  10.13 → 10.26   Auth + Mobile Foundation (✅ COMPLETED)
Sprint 2  ████████████  10.27 → 11.09   Backend Gap Remediation (✅ COMPLETED)
Sprint 2.5 ██████████  11.02 → 11.09   Design Approval + Data Attributes (✅ COMPLETE)
Sprint 3  ████████████  11.10 → 11.23   Mobile Screens (✅ COMPLETE)
Sprint 4  ████████████  11.24 → 12.07   Offline + Advanced AI (✅ COMPLETE)
Sprint 5  ████████████  12.08 → 12.21   QA + Security + Tech Debt (✅ COMPLETE)
Sprint 5.2████████████  01.04 → 01.25   Deferred Tech Debt (✅ ALL PHASES COMPLETE)
Sprint 6  ████████████  12.22 → 01.04   MVP Release (✅ COMPLETE)
Session 39                    2026-11-05  Mobile Buildable (✅ COMPLETE)
Session 40                    2026-11-05  Web Prototype (✅ COMPLETE)

REMAINING (205 SP — 7 sprints, 26-30 SP each):
Sprint 7  ████████░░  11.10 → 11.23   Web Foundation + Auth Tests (27 SP)
Sprint 8  █████████░  11.24 → 12.07   Deploy CDN + GigaChat + SMS (30 SP)
Sprint 9  █████████░  12.08 → 12.21   Parts API + Payment Gateway (30 SP)
Sprint 10 ███████░░░  12.22 → 01.04   AI Agents + Notifications (26 SP)
Sprint 11 █████████░  01.05 → 01.18   Admin + OAuth + Recs (30 SP)
Sprint 12 ████████░░  01.19 → 01.31   Community + i18n + Buffer (27 SP)
Sprint 13 ███████░░░  02.01 → 02.14   Release + Production Deploy (25 SP)

Full Timeline:
09.29 → 10.12 │ Sprint 0 (Foundation)           ✅
10.13 → 10.26 │ Sprint 1 (Auth + Mobile)        ✅
10.27 → 11.09 │ Sprint 2 (Backend APIs)         ✅
11.02 → 11.09 │ Sprint 2.5 (Design + Data)      ✅
11.10 → 11.23 │ Sprint 3 (Mobile Screens)       ✅ + Sprint 7 (Web Found.)
11.24 → 12.07 │ Sprint 4 (Offline + AI)         ✅ + Sprint 8 (Deploy + Giga)
12.08 → 12.21 │ Sprint 5 (QA + Security)        ✅ + Sprint 9 (Parts + Pay)
12.22 → 01.04 │ Sprint 6 (MVP Release)          ✅ + Sprint 10 (AI + Notif)
01.04 → 01.25 │ Sprint 5.2 (Deferred Tech)      ✅ + Sprint 11 (Admin + OAuth)
01.19 → 01.31 │ Sprint 12 (Community + i18n)    ✅
02.01 → 02.14 │ Sprint 13 (Release)             ⬜
                02.15 → 03.01 │ MVP Release Target
```

---

## 📋 Priority Rules (updated v3.0)

1. **P0 blocking issues** → Sprint N+1 (mandatory)
2. **MVP features** → Must complete before Sprint 6
3. **Mobile screens** → Parallel iOS + Android, same API
4. **AI features** → GigaChat prod before QA (Sprint 4)
5. **Offline cache** → After mobile screens work online-first
6. **Post-MVP** → Only after MVP release

---

## 🔑 Key Changes from v2.2 → v3.0 (with Sprint 2.5)

| Aspect | v2.2 | v3.0+2.5 | Rationale |
|--------|------|----------|-----------|
| MVP Date | 12.21 | 12.07 | Compressed by parallelizing |
| Full Release | 01.24 | 02.15 | More realistic post-MVP |
| Sprint 2 SP | 135 | 65 | Truncated to critical gaps |
| Sprint 2.5 | N/A | **56 SP** — NEW | **Design approval + data attributes MANDATORY GATE** |
| Mobile Scheduling | Spread S2-S4 | All in Sprint 3 | Better parallelism |
| GigaChat Prod | Sprint 6 | Sprint 4 | Earlier validation |
| Report Designer | Not separate | Sprint 2 task | Identified as blocker |
| Parts Catalog | Assumed DB exists | New migration + service | Root cause G-01 |
| QA Integration | Sprint 6 only | Sprint 5 | Earlier security |
| Unit Tests | Every Sprint | Sprint 5 consolidated | Less overhead |

---

## 📝 Task Dependencies (Critical Path)

```
Sprint 0 (Foundation)
    ↓
Sprint 1 (Auth + Mobile Scaffold)
    ↓
Sprint 2 (Backend APIs: Parts, TechCard, Billing, Report Designer, SSE)
    ↓
Sprint 2.5 (Design Approval + Data Attributes) ← MANDATORY GATE
    ↓
Sprint 3 (Mobile: Login → Cars → Diagnosis → Parts → TechCards → Billing)
    ↓
Sprint 4 (Offline Cache + GigaChat Prod + RAG)
    ↓
Sprint 5 (QA: API tests, UI tests, perf, security)
    ↓
Sprint 6 (MVP Release: Deploy + Monitoring + App Store)
```

> **Critical path:** Sprint 0 → Sprint 1 → Sprint 2 → **Sprint 2.5** → Sprint 3 → Sprint 4 → Sprint 5 → Sprint 6
> **Blocking:** Sprint 2.5 is the GATE — Sprint 3 cannot start until all 6 gate criteria pass.
> **Parallel:** Sprint 3.1 (basic screens) can start as soon as Sprint 2.5 gate is cleared and Sprint 2.1 APIs are ready.

---

## 🔑 Key Changes from v3.0 → v6.0 (Web P0 Re-Plan)

| Aspect | v3.0+2.5 | v5.1 | **v6.0 (Web P0)** | Rationale |
|--------|----------|------|-------------------|-----------|
| MVP Date | 12.07 | 01.04 | **03.01** | Web P0 requires production web app first |
| Full Release | 02.15 | 02.15 | **03.15** | Post-MVP features added |
| Web Priority | Not defined | Not defined | **🔴 P0** | Investors need demo ASAP |
| Web Demo SP | N/A | 20 (Sprint 9) | **42 SP** (Sprint 7-8 split) | Real API connections, deploy, demo script |
| Web Production SP | N/A | 40 (Sprint 10) | **Included in 205 SP** | Sprint 9-10 from new plan |
| Coverage Target | 75% | 75% | **88%** | Post-Session 34: 77.8% → 88% |
| Sprint 7-8 | Coverage + Fake→Real | Coverage + Fake→Real | **DEFERRED (after Web)** | Web P0 first |
| New Sprints | 0-9 (10) | 0-9 + 5.2 (11) | **0-13 (14)** | +3 sprints for Web + Mock→Real |
| Remaining Work | — | — | **205 SP** (7 sprints) | Web Demo 42 + Mock→Real 108 + Coverage 30 + Post-MVP 25 |
| Session 39 | N/A | N/A | **Mobile Buildable** | Xcode + Gradle projects created |
| Session 40 | N/A | N/A | **Web Prototype** | 12-screen SPA + 2 standalone pages |

---

## 📝 Critical Path — v6.0

```
COMPLETED BASE (680 SP):
Sprint 0 (Foundation)
    ↓
Sprint 1 (Auth + Mobile Scaffold)
    ↓
Sprint 2 (Backend APIs)
    ↓
Sprint 2.5 (Design Approval) ← MANDATORY GATE ✅ PASED
    ↓
Sprint 3 (Mobile Screens) ✅
    ↓
Sprint 4 (Offline + AI) ✅
    ↓
Sprint 5 (QA + Security) ✅
    ↓
Sprint 6 (MVP Release) ✅

REMAINING PATH (205 SP — 7 sprints):
Sprint 7 (Web Foundation) → Sprint 8 (Deploy + GigaChat + SMS)
    ↓
Sprint 9 (Parts API + Payment Gateway) → Sprint 10 (AI Agents + Notifications)
    ↓
Sprint 11 (Admin + OAuth + Recommendations) → Sprint 12 (Community + i18n)
    ↓
Sprint 13 (Release + Production Deploy) → MVP 03.01
```

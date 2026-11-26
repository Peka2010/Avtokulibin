# Blockers & Critical Paths Registry — АвтоКулибин

**Дата:** 2026-11-05
**Версия:** 2.0 (обновлён для Web P0 Re-Plan v6.0)
**Owner:** PM Agent
**Связанные документы:** `SPRINT-BACKLOG-FINAL.md`, `SPRINT-REMAINING-AUDIT.md`, `FAKE-REGISTRY.md`, `DEV-CHECKPOINT.md`

> 📎 [📋 Project Index](PROJECT-INDEX.md) — Навигация по всем артефактам проекта

---

## Executive Summary

| Метрика | Значение |
|---------|----------|
| **Total Active Blockers** | **12** (4 Critical, 5 High, 3 Medium) |
| **New from Analysis** | **7** (vs 5 pre-existing) |
| **Resolved in Analysis** | **3** (B-OLD-01 through B-OLD-03) |
| **Critical Path Sprint Count** | **13** (Sprint 7 → Sprint 19 for MVP 03.01) |
| **Critical SP on Path** | **205** (remaining) |
| **Blockers on Critical Path** | **6** (B-001, B-002, B-004, B-006, B-009, B-012) |

---

## 1. Critical Paths — v6.0

### Primary Critical Path (Web P0 → MVP 03.01)

```
Sprint 0 → Sprint 6: COMPLETED (base 680 SP, all done)
    ↓
Sprint 7 (27 SP): Web Auth/Garage/Diagnosis APIs + Coverage Tests
    ↓
Sprint 8 (30 SP): CDN Deploy + GigaChat Production + SMS Provider
    ↓
Sprint 9 (30 SP): Web Parts/Collections/Billing APIs + Payment Gateway
    ↓
Sprint 10 (26 SP): AI Multi-agent + KB + Notifications
    ↓
Sprint 11 (30 SP): Admin Panel + OAuth + Recommendations
    ↓
Sprint 12 (27 SP): Community + i18n + Buffer
    ↓
Sprint 13 (25 SP): Security Audit + Performance + Prod Deploy → MVP 03.01
```

**Duration:** 7 sprints × ~2 weeks = **14 weeks** (2026-11-10 → 2027-02-14)
**Total Critical SP:** 205 (100% of remaining work is on critical path)
**Earliest MVP:** 2027-03-01 (MVP Release Target)

### Secondary Critical Path (Mobile Stores → App Store 2027-Q2)

```
... → Sprint 11 (OAuth + Recommendations)
    ↓ (depends on: Sprint 11 App + Store accounts)
Sprint 14 (20 SP): iOS App Store Submission
    ↓ (depends on: App Store review, Android QA)
Sprint 15 (20 SP): Google Play Submission
    ↓
Sprint 16 (15 SP): Store Approval + Launch → Q2 2027 Target
```

**Status:** 🟢 **ON HOLD** — not started (Sprint 14+), blocked by App Store account creation
**Impact:** Non-MVP — launches after MVP

### Tertiary Critical Path (Infrastructure → SberCloud Production)

```
... → Sprint 8 (GigaChat production)
    ↓ (depends on: SberCloud credentials, Terraform config)
Sprint 13: SberCloud K8s production deployment
    ↓
Sprint 13: CI/CD pipeline for web + mobile
```

**Status:** 🟡 **IN PROGRESS** — Helm charts ready, CI/CD pipeline non-blocking
**Impact:** Medium — blocks production deployment, not web demo

---

## 2. Blocker Registry — Active

### 🔴 CRITICAL (Blocks MVP Release)

| ID | Блокер | Зависимые задачи | Статус | Owner | Спринт | Обновлено |
|----|--------|------------------|:------:|:-----:|:------:|:----------|
| **B-001** | **Diagnosis AI: keyword matching → GigaChat production** | Sprint 8 (M-01: GigaChat Production, 8 SP), Sprint 10 (M-08: AI Multi-agent, 8 SP) | 🔴 **BLOCKED** | AI + Backend | Sprint 8 | 2026-11-05 |
| **B-002** | **SMS Provider: no production account** | Sprint 8 (M-02: SMS Provider, 8 SP) | 🔴 **BLOCKED** | Backend + DevOps | Sprint 8 | 2026-11-05 |
| **B-003** | **Payment Gateway: no Sberbank Acquiring sandbox** | Sprint 9 (M-04: Payment Gateway, 10 SP) | 🔴 **BLOCKED** | Backend + PM | Sprint 9 | 2026-11-05 |
| **B-004** | **Mobile Store Accounts: Apple + Google Developer not created** | Sprint 14+ (iOS App Store, Google Play) | 🔴 **BLOCKED** | PM | Sprint 14+ | 2026-11-05 |

### 🟠 HIGH (Blocks Commercial Release)

| ID | Блокер | Зависимые задачи | Статус | Owner | Спринт | Обновлено |
|----|--------|------------------|:------:|:-----:|:------:|:----------|
| **B-005** | **Web Prototype not connected to real backend** | Sprint 7 (W-01: Web Auth, 5 SP; W-02: Garage, 5 SP; W-03: Diagnosis, 8 SP) | 🟡 **W-01/W-02 COMPLETE** — Auth API + Garage API wired (2026-11-05). Remaining: W-03 (SSE), W-04 (Parts), W-05 (Collections), W-06 (Billing) | Frontend + Backend | Sprint 7-9 | **2026-11-05** |
| **B-006** | **GigaChat API credentials not provisioned** (SberCloud account) | Sprint 8 (M-01, C-03), Sprint 10 (M-08) | 🟠 **BLOCKED** | DevOps + AI | Sprint 8 | 2026-11-05 |
| **B-007** | **Backend test coverage: 77.8% → 88% target** (17% gap) | Sprint 7 (C-01: auth_service, 8 SP; C-02: techcards, 6 SP) | 🟠 **IN PROGRESS** | QA | Sprint 7-8 | 2026-11-05 |
| **B-008** | **Android App.kt: 498 lines, needs splitting** (Sprint 5.2 Phase C deferred) | Sprint 11 (cleanup), Sprint 13 (production QA) | 🟠 **DEFERRED** | Android | Sprint 11+ | 2026-11-05 |
| **B-009** | **iOS/Android Billing: mock success, not real API** (F-009) | Sprint 9 (W-06: Web Billing, 5 SP), Sprint 11 (F-009 mobile fix) | 🟠 **PARTIALLY BLOCKED** | Mobile + Backend | Sprint 9+ | 2026-11-05 |

### 🟡 MEDIUM (Limits UX / Non-MVP)

| ID | Блокер | Зависимые задачи | Статус | Owner | Спринт | Обновлено |
|----|--------|------------------|:------:|:-----:|:------:|:----------|
| **B-010** | **Offline Sync: not functional** (F-013: OfflineSyncWorker placeholder) | Sprint 9-10 (collections sync), Sprint 11 (final offline QA) | 🟡 **DEFERRED** | Mobile | Sprint 9-10 | 2026-11-05 |
| **B-011** | **Collections UI: mock data** (F-012 iOS, F-013 Android) | Sprint 9 (W-05: Web Collections, 3 SP), Sprint 11 (mobile fix) | 🟡 **PARTIALLY RESOLVED** (Web done in S9) | Mobile | Sprint 9-11 | 2026-11-05 |
| **B-012** | **SberCloud infrastructure: no production K8s cluster** | Sprint 13 (production deploy), Sprint 14+ (monitoring) | 🟡 **PLANNED** | DevOps | Sprint 13 | 2026-11-05 |

---

## 3. Resolved Blockers (Historical)

| ID | Блокер | Решён в | Дата | Решение |
|----|--------|---------|:----:|---------|
| B-OLD-01 | Parts GET /api/v1/parts/search (B-01) | Sprint 2.17 | 2026-10-19 | GET endpoint wired with query params per contract |
| B-OLD-02 | Collections CRUD endpoints (B-02) | Sprint 2.17 | 2026-10-19 | 4 endpoints: list, create, get, delete |
| B-OLD-03 | SSE POST streaming (B-04) | Sprint 2.17 | 2026-10-19 | SSEChunk schema wired |
| B-OLD-04 | Parts analogs endpoint (B-06) | Sprint 2.17 | 2026-10-19 | GET /parts/{id}/analogs implemented |
| B-OLD-05 | Parts prefix /api/v1 (B-03) | Sprint 33 | 2026-10-28 | Prefix fixed from /api/v1/parts → /api/v1 |
| B-OLD-06 | Route collisions (B-04) | Sprint 33 | 2026-10-28 | Static/dynamic ordering audit across 50 routes |
| B-OLD-07 | iOS PersistentStore mainContext (B-05) | Session 39 | 2026-11-05 | Xcode project generated with proper configs |
| B-OLD-08 | Android Hilt DI (B-06) | Session 39 | 2026-11-05 | build.gradle.kts with Hilt 2.52 |
| B-OLD-09 | Web Auth API (W-01) | Session 41 | 2026-11-05 | api.js, auth.js — real SMS→JWT flow, auto-refresh on 401 |
| B-OLD-10 | Web Garage API (W-02) | Session 41 | 2026-11-05 | api-cars.js — real CRUD (list/create/delete), dynamic car cards |
| B-OLD-11 | CORS config (dev) | Session 41 | 2026-11-05 | config.py updated: localhost:3000, localhost:5500, 127.0.0.1:5500 |

---

## 4. Dependency Map — Sprint 7-13

### Sprint 7 Dependencies

```
Sprint 7 (27 SP)
    │
    ├── [✅ DONE] Backend API 39 endpoints (Sessions 0-40)
    ├── [✅ DONE] Auth API (Session 1)
    ├── [✅ DONE] SSE streaming (Session 24)
    ├── [✅ DONE] Design tokens (Session 40)
    ├── [✅ DONE] CORS config (Session 41)
    ├── [✅ DONE] Web Auth API (W-01) — Session 41: real SMS→JWT + auto-refresh
    ├── [✅ DONE] Web Garage API (W-02) — Session 41: real CRUD + dynamic cards
    ├── [⬜] Web Diagnosis SSE (W-03) — needs: GigaChat sandbox (B-006)
    ├── [⬜] Coverage tests: auth_service.py (C-01) — no external deps
    ├── [⬜] Coverage tests: techcards.py (C-02) — no external deps
    │
    └── [CRITICAL PATH] → Sprint 8 depends on: W-09 (CDN deploy) + W-03 (SSE)
```

### Sprint 8 Dependencies

```
Sprint 8 (30 SP)
    │
    ├── [🟡 BLOCKED] GigaChat credentials — B-006
    ├── [🟡 BLOCKED] SMS provider account — B-002
    ├── [⬜] CDN deployment (W-09) — requires: Sprint 7 web foundation
    ├── [⬜] Coverage tests: gigachat.py (C-03) — requires: Sprint 7 C-01 done
    ├── [⬜] Coverage tests: redis_kb_cache.py (C-04) — no external deps
    └── [⬜] Coverage tests: image_scanning.py (C-05) — no external deps
```

### Sprint 9 Dependencies

```
Sprint 9 (30 SP)
    │
    ├── [🟡 BLOCKED] Payment gateway sandbox — B-003
    ├── [⬜] MinIO production — B-012 (SberCloud infra)
    ├── [⬜] Web Parts/Collections/Billing APIs — requires: Sprint 7-8 web foundation
    ├── [⬜] Payment Gateway integration — requires: Sberbank sandbox
    ├── [⬜] Report Designer (python-docx) — no external deps
    ├── [⬜] Redis Cache real connection — requires: Redis server (Docker Compose or K8s)
    └── [⬜] MinIO Storage — requires: SberCloud setup
```

### Sprint 10-13 Dependencies

```
Sprint 10 (26 SP)
    ├── [⬜] AI Multi-agent — requires: Sprint 8 GigaChat production (M-01)
    ├── [⬜] Knowledge Base — requires: KB entries created (can use mock as interim)
    ├── [⬜] Email Notifications — requires: SMTP credentials
    ├── [⬜] Push Notifications — requires: Firebase account
    └── [🟡 PLANNED] Analytics — requires: Firebase setup

Sprint 11 (30 SP)
    ├── [⬜] OAuth — requires: Google Cloud + Apple Developer account
    ├── [⬜] Admin Panel — requires: backend admin endpoints
    └── [⬜] Recommendations — requires: user data (post-launch)

Sprint 12 (27 SP)
    ├── [⬜] Community Forum — requires: user base (post-launch)
    ├── [⬜] i18n — no external deps
    └── [⬜] Rating System — requires: user data

Sprint 13 (25 SP)
    ├── [🟡 PLANNED] SberCloud K8s production — B-012
    ├── [⬜] CI/CD for production — requires: SberCloud access
    └── [⬜] Security audit — no external deps
```

---

## 5. Updated Risk Register — Additions & Changes

### New Risks (post-Session 40 analysis)

| ID | Риск | Вероятность | Воздействие | Score | Стратегия | Митигация | Owner | Статус |
|----|------|-------------|-------------|-------|-----------|-----------|-------|--------|
| **R-32** | **Mobile Sprint 3 only 64% complete (Plans say 100%, reality 64%)** | L | M | **Medium** | Митигировать | Sprint 3-6 code marked "COMPLETE" but actual screen wiring incomplete. Sprint 9 (W-04/05/06) covers the gap for Web. | PM + QA | **NEW** |
| **R-33** | **Web Prototype connects to mock data (not real API)** | M | M | **Medium** | Митигировать | Session 40 created prototype, but all 12 screens use in-memory mock data. Sprint 7 W-01/W-02/W-03 fixes this. | Frontend | **NEW** |
| **R-34** | **Helm charts never tested on SberCloud** | H | H | **High** | Митигировать | Infrastructure deployed to Docker Compose only. SberCloud K8s not validated. Sprint 13: dry-run on staging. | DevOps | **NEW** |
| **R-35** | **Mock-first strategy created false confidence in completion** | M | H | **High** | Митигировать | FAKE-REGISTRY.md shows 28 mocks, 0 replaced. Sprint 7-8: track mock replacement rate. | PM + AI | **NEW** |
| **R-36** | **App Store accounts creation takes 2-4 weeks** | H | M | **Medium** | Митигировать | B-004. Register Apple Developer ($99/yr) and Google Play ($25 one-time) immediately if budget approved. | PM | **NEW** |
| **R-37** | **Sberbank Acquiring approval for sandbox takes 2-6 weeks** | M | H | **Medium** | Митигировать | B-003. Submit application early. Alternative: YooKassa sandbox as fallback. | PM + Backend | **NEW** |
| **R-38** | **GigaChat SberCloud endpoint latency higher than mock (50ms → 2-10s)** | M | M | **Medium** | Митигировать | Sprint 7-8: monitoring. If > 3s streaming response. If > 10s: caching + queue. | AI + DevOps | **EXISTING** (R-29 upgraded) |

### Upgraded Risks

| ID | Было | Стало | Причина |
|----|------|-------|---------|
| **R-29** (was M×M=Medium) | GigaChat latency > mock | **M×H=High** | Diagnosis is the core product feature, latency directly impacts MVP value |
| **R-08** (was M×H=High) | AI accuracy < 85% | **H×H=High** | Diagnosis AI (F-001, F-002, F-003) still keyword matching, no progress toward GigaChat |
| **R-31** (was M×M=Medium) | Team relies on mock | **M×H=High** | Sprint 3-6 marked complete, but 64% of screens are mock data — false completion signal |

### Downgraded Risks

| ID | Было | Стало | Причина |
|----|------|-------|---------|
| **R-19** (was L) | App Store iOS rejection | **M** | App Store account not even created — timing risk increased |
| **R-20** (was L) | Google Play rejection | **M** | Same reason |

---

## 6. Risk Register Summary (Updated)

| Score | Count | Risks |
|-------|-------|-------|
| **Critical** | 0 | — |
| **High** | 8 | R-03, R-05, R-08↑, R-14, R-21, R-27, R-30, R-34, R-35 |
| **Medium** | 14 | R-04, R-06, R-07, R-09, R-10, R-11, R-12, R-15, R-16, R-17, R-22, R-29↑, R-32, R-33, R-36, R-37 |
| **Low** | 6 | R-01, R-02, R-13, R-18, R-25, R-26 |

**Total Risks:** 38 (+7 new, 2 upgraded)
**Critical + High:** 8 (was 6)
**Medium:** 16 (was 14)
**Low:** 6 (was 8)

---

## 7. Mock Object Status — Post-Session 40 Update

| Status | Count | Details |
|--------|:-----:|---------|
| 🔴 ACTIVE (Critical) | 4 | F-001, F-002, F-003, F-004 |
| 🟠 ACTIVE (High) | 6 | F-005, F-006, F-007, F-008, F-009, F-010 |
| 🟡 ACTIVE (Medium) | 6 | F-011, F-012, F-013, F-014, F-015, F-016 |
| 🟢 ACTIVE (Low) | 12 | F-017, F-018, F-019, F-020, F-021, F-022, F-023, F-024, F-025, F-026, F-027, F-028 |
| ✅ REPLACED | 0 | **None replaced since registry creation** |
| **Total** | **28** | **0% replaced** |

> **Note:** Session 39 generated Mobile Buildable artifacts (Xcode project, Gradle files), but no mock objects were replaced. FAKE-REGISTRY.md Replacement Log only documents infrastructure improvements, not mock replacements.

---

## 8. Go / No-Go Criteria — Per Sprint

| Спринт | Go Criteria | No-Go Triggers |
|--------|-------------|----------------|
| **Sprint 7** | All 5 tasks pass AC | Coverage < 80% regression |
| **Sprint 8** | Web deployed to CDN + GigaChat/SMS sandbox tested | GigaChat latency > 5s, SMS sandbox fails |
| **Sprint 9** | Web all APIs wired + Payment gateway sandbox tested | Payment gateway rejected |
| **Sprint 10** | AI multi-agent working + Notifications functional | Firebase rejected (data residency) |
| **Sprint 11** | Admin panel + OAuth functional | OAuth rejected (Apple/Google) |
| **Sprint 12** | Community + i18n functional | — |
| **Sprint 13** | All security findings patched + p95 < 500ms | Security critical/high findings remain |

---

## 9. Escalation Rules

| Priority | Escalation Path | SLA |
|----------|-----------------|-----|
| **Critical (B-001 to B-004)** | AI Agent → PM Agent → Human PO | 48 hours to resolve or accept risk |
| **High (B-005 to B-009)** | AI Agent → Architect → PM Agent | 1 sprint to resolve or accept risk |
| **Medium (B-010 to B-012)** | AI Agent → PM Agent | 2 sprints to resolve or accept risk |
| **New Blocker** | Detected → Logged in this registry → Escalated per above | Same day |

### Escalation Triggers

| Trigger | Action |
|---------|--------|
| Critical blocker active > 48 hours | PM → Human PO decision required |
| High blocker active > 1 sprint | Architect → re-plan sprint scope |
| Medium blocker active > 2 sprints | PM → defer to buffer sprint |
| New blocker discovered | Log immediately, assess impact on critical path |

---

## 10. File Index

| Документ | Путь | Связь |
|----------|------|-------|
| **Этот документ** | `BLOCKERS-AND-CRITICAL-PATHS.md` | Centralized registry |
| **Sprint Backlog Final** | `SPRINT-BACKLOG-FINAL.md` | Sprint distribution, dependency map |
| **Remaining Work Audit** | `SPRINT-REMAINING-AUDIT.md` | 205 SP breakdown |
| **Fake Registry** | `Фазы/2-Implementation/FAKE-REGISTRY.md` | Mock objects, blocker matrix |
| **Risk Register** | `05-Risk-Register.md` | 38 risks (updated) |
| **Checkpoint** | `DEV-CHECKPOINT.md` | Session tracking, status |
| **Sprints** | `Sprints.md` | Sprint definitions, timeline v6.0 |
| **Escalation Matrix** | `MKTG/ESCALATION-MATRIX.md` | Escalation rules |
| **Cross-Track Dependencies** | `shared/CROSS-TRACK-DEPENDENCIES.md` | MKTG ↔ DEV track deps |

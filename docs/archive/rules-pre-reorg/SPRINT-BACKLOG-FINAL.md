# Sprint Backlog — Final Distribution (257 SP, 10 Sprints, 26-30 SP each)

**Дата:** 2026-11-09 (revised 2026-11-09 UI Test Fix)
**Проект:** DTSNSSUM — АвтоКулибин
**Текущая сессия:** Session 47 + **Session 47b UI Test Audit COMPLETE**
**Архитектура:** v15.0 (SberCloud K8s + iOS + Android + Web)
**Приоритеты:** 🔴 P0: Web Demo/Pitch → UX Design (Missing Screens) → **UI Test Fix & Coverage** → Web Production | 🟡 P1: Backend Coverage | 🟢 P2: Post-MVP

---

## Executive Summary

| Параметр | Значение |
|----------|----------|
| **Total Remaining Work** | **257 SP** |
| **Sprints Required** | **10** (Sprint 7 → Sprint 16) |
| **SP per Sprint** | **26-30 SP** (target 29 average) |
| **Tracks** | **6** (Web Demo, UX Design, **UI Test Fix**, Mock→Real, Coverage, Post-MVP) |
| **Critical Path** | Web Demo → Web Production → UX Design → **UI Test Fix** → Mock→Real → Coverage → Post-MVP |
| **MVP Release Target** | 2027-03-21 (revised 2026-11-09: +2 weeks for UX gap closure + **UI Test audit**) |

### Distribution by Track

| Track | SP | % | Sprints | Priority |
|-------|:--:|:--:|---------|----------|
| Web Demo / Pitch Engine | 42 | 16% | Sprint 7-8 (split) | 🔴 P0 |
| **UX Design: Missing Screens** | **26** | **10%** | **Sprint 14-15** | **🔴 P0** |
| **UI Test Fix & Coverage** | **26** | **10%** | **Sprint 16 (NEW)** | **🔴 P0** |
| Mock→Real (GigaChat, SMS, Payments) | 108 | 42% | Sprint 9-11 (split) | 🔴 P0 (deferred) |
| Backend Coverage 77.8% → 88% | 30 | 12% | Sprint 7-8 (split) | 🟡 P1 |
| Post-MVP Enhancements | 25 | 10% | Sprint 12-13 | 🟢 P2 |

---

## Sprint 7 — Web Foundation + Auth Tests

**Timeline:** 2026-11-10 → 2026-11-23
**Total:** 27 SP
**Track:** Web Demo (P0) + Coverage (P1)

| # | Task | ID | SP | Описание |
|---|------|-----|:--:|----------|
| 1 | Web: Real Auth API Connection | `W-01` | 5 | Подключить login/SMS/verify к реальному backend API (`/api/v1/auth/*`). JWT storage. Auto-refresh on 401. |
| 2 | Web: Real Garage API | `W-02` | 5 | Подключить garage list/add к `/api/v1/cars/*`. CRUD: list, create, delete, set primary. |
| 3 | Web: Real Diagnosis Flow + SSE | `W-03` | 8 | Подключить diagnosis start/input/streaming/result к backend. Реальный SSE через EventSource. |
| 4 | Coverage: auth_service.py | `C-01` | 8 | Mock token operations, key rotation, concurrent refresh. Target: 52% → 85%. |
| 5 | Coverage: techcards.py | `C-02` | 6 | State transitions, DOCX generation, presigned URL flow. Target: 65% → 90%. |

**Acceptance Criteria:**
- [ ] Web: login → garage → diagnosis all work with real API
- [ ] Web: SSE streaming returns real diagnosis (mock AI still OK for now)
- [ ] Tests: `auth_service.py` coverage ≥ 85%, `techcards.py` ≥ 90%
- [ ] Zero test regressions

---

## Sprint 8 — Deployment + Infra Coverage + SMS Real

**Timeline:** 2026-11-24 → 2026-12-07
**Total:** 30 SP
**Track:** Web Demo (P0) + Coverage (P1) + Mock→Real (M-03)

| # | Task | ID | SP | Описание |
|---|------|-----|:--:|----------|
| 1 | Web: Deploy to CDN | `W-09` | 3 | Static site deployment to SberCloud OBS. Custom domain, HTTPS, caching. |
| 2 | Web: Responsive Polish + Dark Mode | `W-08` | 4 | Mobile-first responsive (phone/tablet/desktop). Dark mode toggle. |
| 3 | Web: Demo Script | `W-10` | 5 | Investor demo script: 5-min walkthrough (login→diagnosis→parts→payment). |
| 4 | Coverage: gigachat.py | `C-03` | 6 | Retry logic, rate limiting, error handling, eval scoring. Target: 62% → 88%. |
| 5 | Mock→Real: Rate Limiting | `M-03` | 3 | Real Redis-based rate limiter per IP/user. Sliding window algorithm. |
| 6 | Mock→Real: GigaChat Production | `M-01` | 8 | Replace mock AI with real GigaChat. Factory pattern, retry (3x), rate limit. |
| 7 | Mock→Real: SMS Provider | `M-02` | 8 | Replace mock SMS with real provider. Template registration, error handling. |
| 8 | Coverage: redis_kb_cache.py | `C-04` | 5 | Cache hit/miss, invalidation, TTL edge cases. Target: 0% → 80%. |
| 9 | Coverage: image_scanning.py | `C-05` | 3 | Trivy scan wrapper, policy enforcement, report generation. Target: 40% → 80%. |

**Acceptance Criteria:**
- [ ] Web deployed to CDN, accessible via custom domain
- [ ] Demo script tested successfully (investor-ready)
- [ ] GigaChat real API connected with retry handling
- [ ] SMS real provider wired (test with sandbox first)
- [ ] Coverage: gigachat.py ≥ 88%, redis_kb_cache.py ≥ 80%

---

## Sprint 9 — Parts API + AI Agents

**Timeline:** 2026-12-08 → 2026-12-21
**Total:** 30 SP
**Track:** Web Demo (P0) + Mock→Real (M-04 → M-05)

| # | Task | ID | SP | Описание |
|---|------|-----|:--:|----------|
| 1 | Web: Real Parts API | `W-04` | 5 | Подключить parts search/detail/analogs к `/api/v1/parts/*`. Real filtering. |
| 2 | Web: Real Collections API | `W-05` | 3 | Подключить collections CRUD к `/api/v1/collections/*`. |
| 3 | Web: Real TechCards + Billing API | `W-06` | 5 | Подключить techcards download + billing payment. Real webhook simulation. |
| 4 | Mock→Real: Payment Gateway | `M-04` | 10 | Sberbank Acquiring / SBP integration. Webhook HMAC, idempotency, refund. |
| 5 | Mock→Real: Report Designer | `M-05` | 13 | Real DOCX rendering. python-docx + template. Presigned URL (MinIO). |
| 6 | Mock→Real: Redis Cache | `M-06` | 5 | Real Redis connection + cache invalidation. TTL management. |
| 7 | Mock→Real: MinIO Storage | `M-07` | 4 | Real S3-compatible storage. Presigned URLs, lifecycle policies. |
| 8 | Coverage: integration tests | `C-06` | 2 | Cross-module: auth → diagnosis → parts → billing. E2E API tests. |

**Acceptance Criteria:**
- [ ] Web: all parts, collections, techcards, billing screens use real API
- [ ] Payment gateway integration tested end-to-end (sandbox)
- [ ] Report Designer generates real DOCX from diagnosis template
- [ ] MinIO storage working for file uploads/downloads
- [ ] Coverage: integration tests pass green

---

## Sprint 10 — AI Enhancement + Notifications

**Timeline:** 2026-12-22 → 2027-01-04
**Total:** 26 SP
**Track:** Mock→Real (M-08 → M-14)

| # | Task | ID | SP | Описание |
|---|------|-----|:--:|----------|
| 1 | Mock→Real: AI Analysis (multi-agent) | `M-08` | 8 | Real domain routing: diagnostician → parts → techcard. Coordination. |
| 2 | Mock→Real: Knowledge Base | `M-09` | 7 | Admin CRUD + 50+ real KB entries. pgvector search + relevance. |
| 3 | Mock→Real: Fraud Detection | `M-10` | 7 | Rule-based fraud: rapid payments, account takeovers, anomaly scoring. |
| 4 | Mock→Real: Email Notifications | `M-12` | 5 | SMTP integration. Transactional emails (password reset, payment, diagnosis). |
| 5 | Mock→Real: Push Notifications | `M-13` | 5 | FCM integration. Push for diagnosis ready, payment status. |
| 6 | Mock→Real: Analytics | `M-14` | 6 | Firebase Analytics + Sentry crash reporting. Event tracking. |
| 7 | Mock→Real: Recommendation Engine | `M-11` | 6 | Collaborative filtering + popularity-based recommendations. |

> **Note:** 7 tasks but only 6 slots — `M-11` (Recommendation Engine, 6 SP) is nice-to-have.
> If Sprint 10 stays at exactly 26 SP, `M-11` is deferred to Sprint 11+ buffer.
> Actual Sprint 10: M-08 (8) + M-09 (7) + M-10 (7) + M-12 (5) + M-13 (5) = 32 SP — **too high**.
> 
> **Adjusted Sprint 10 (26 SP):** M-08 (8) + M-09 (7) + M-12 (5) + M-13 (5) + M-10 (1 partial) = 26
> **OR simply:** M-08 (8) + M-09 (7) + M-10 (7) + M-12 (4) = 26 SP (partial email task)

**Adjusted Plan — Sprint 10 (26 SP):**

| # | Task | ID | SP | Описание |
|---|------|-----|:--:|----------|
| 1 | AI Analysis (multi-agent) | `M-08` | 8 | Real domain routing: diagnostician → parts → techcard. |
| 2 | Knowledge Base + pgvector | `M-09` | 7 | Admin CRUD + 50+ real KB entries. pgvector search. |
| 3 | Email Notifications | `M-12` | 5 | SMTP integration. Transactional emails. |
| 4 | Push Notifications | `M-13` | 5 | FCM integration. Push for diagnosis/payment status. |
| 5 | Fraud Detection (partial) | `M-10` | 1 | Rule-based fraud detection scaffolding. |

**Adjusted Total:** 26 SP ✅

**Acceptance Criteria:**
- [ ] AI uses real multi-agent coordination (not mock)
- [ ] Knowledge Base has 50+ real entries with pgvector search
- [ ] Email notifications sending (password reset, payment, diagnosis ready)
- [ ] Push notifications functional (FCM)

---

## Sprint 11 — Web Admin + Polish + Ratings

**Timeline:** 2027-01-05 → 2027-01-18
**Total:** 30 SP
**Track:** Web Demo (P0) + Post-MVP (P2)

| # | Task | ID | SP | Описание |
|---|------|-----|:--:|----------|
| 1 | Web: Admin Panel (view-only) | `W-07` | 4 | Read-only admin dashboard: user count, diagnosis count, revenue stats. |
| 2 | Web: Parts Detail Screen Polish | — | 3 | Refine parts detail page UI/UX. Compatibility score visualization. |
| 3 | Web: Payment Result Screen Polish | — | 3 | Refine payment result page. Receipt download, share functionality. |
| 4 | Mock→Real: Recommendation Engine | `M-11` | 6 | Collaborative filtering + popularity-based recommendations. |
| 5 | Mock→Real: Admin Panel (real) | `M-18` | 10 | Full admin dashboard: users, diagnostics, revenue, settings. |
| 6 | Post-MVP: OAuth Integration | `PM-01` | 6 | Google OAuth 2.0 + Apple Sign-In. Account linking. |
| 7 | Post-MVP: Rating System | `PM-02` | 5 | User reviews, star ratings for mechanics, parts, diagnoses. |
| 8 | Post-MVP: Community Forum | `PM-03` | 6 | Threads, posts, moderation. Basic forum functionality. |

**Total:** 4 + 3 + 3 + 6 + 10 + 6 + 5 + 6 = **43 SP** — **too high**.

**Adjusted Sprint 11 (30 SP):**

| # | Task | ID | SP | Описание |
|---|------|-----|:--:|----------|
| 1 | Web: Admin Panel (view-only) | `W-07` | 4 | Read-only admin dashboard: user count, diagnosis count, revenue. |
| 2 | Web: Parts Detail Polish | — | 3 | Refine parts detail page UI/UX. |
| 3 | Web: Payment Result Polish | — | 3 | Refine payment result page. Receipt download. |
| 4 | Mock→Real: Recommendation Engine | `M-11` | 6 | Collaborative filtering + popularity-based recommendations. |
| 5 | Mock→Real: Admin Panel (real) | `M-18` | 10 | Full admin dashboard: users, diagnostics, revenue, settings. |
| 6 | Post-MVP: OAuth Integration | `PM-01` | 4 | Google OAuth 2.0 + Apple Sign-In. |

**Total:** 4 + 3 + 3 + 6 + 10 + 4 = **30 SP** ✅

**Acceptance Criteria:**
- [ ] Web admin panel functional (view-only metrics)
- [ ] Recommendation engine producing results
- [ ] Real admin dashboard accessible
- [ ] OAuth login working (Google + Apple)

---

## Sprint 12 — Community + i18n + Buffer

**Timeline:** 2027-01-19 → 2027-01-31
**Total:** 27 SP
**Track:** Post-MVP (P2) + Buffer

| # | Task | ID | SP | Описание |
|---|------|-----|:--:|----------|
| 1 | Post-MVP: Rating System | `PM-02` | 5 | User reviews, star ratings. |
| 2 | Post-MVP: Community Forum | `PM-03` | 6 | Threads, posts, moderation. |
| 3 | Post-MVP: Multi-language | `PM-04` | 4 | i18n framework (RU/EN). Translation management. |
| 4 | Buffer: Analytics finalization | `M-14` | 6 | Complete Firebase Analytics setup. Event tracking refinement. |
| 5 | Buffer: Push Notifications tuning | `M-13` | 5 | Push notification reliability, deep linking from push. |
| 6 | Buffer: Recommendation Engine tuning | `M-11` | 1 | Additional testing and tuning for recommendations. |

> **Note:** 5 + 6 + 4 + 6 + 5 + 1 = **27 SP** ✅

**Acceptance Criteria:**
- [ ] Community forum functional (create threads, post, moderate)
- [ ] Rating system operational (submit reviews, view averages)
- [ ] i18n framework working (RU/EN switch)
- [ ] Analytics events tracking user behavior
- [ ] Push notifications reliable with deep linking

---

## Sprint 13 — Final Polish + Release Prep

**Timeline:** 2027-02-01 → 2027-02-14
**Total:** 25 SP
**Track:** Buffer + Release

| # | Task | ID | SP | Описание |
|---|------|-----|:--:|----------|
| 1 | Security audit final pass | — | 5 | OWASP ZAP re-scan, dependency audit, patch remaining findings. |
| 2 | Performance optimization | — | 5 | API latency benchmarking (p95 ≤ 500ms). DB index tuning. |
| 3 | Documentation finalization | — | 4 | API docs, deployment runbooks, user guides. |
| 4 | Release candidate build | — | 5 | Final QA pass, bug bash, release notes. |
| 5 | Production deploy (canary) | — | 6 | Deploy to SberCloud K8s: 10% → 50% → 100%. |

**Total:** 5 + 5 + 4 + 5 + 6 = **25 SP** ✅

**Acceptance Criteria:**
- [ ] Zero critical/high security findings
- [ ] p95 latency ≤ 500ms for all API endpoints
- [ ] All documentation updated and published
- [ ] Release candidate passes full QA suite
- [ ] Production deployed (canary → full)

---

## Critical Path Visualization

```
Sprint 7                    Sprint 8                    Sprint 9
┌─────────────────────────┐ ┌─────────────────────────┐ ┌─────────────────────────┐
│ W-01: Web Auth API      │ │ W-09: Deploy CDN        │ │ W-04: Web Parts API     │
│ W-02: Web Garage API    │ │ W-08: Responsive Polish │ │ W-05: Web Collections   │
│ W-03: Web Diagnosis SSE │ │ W-10: Demo Script       │ │ W-06: Web TechCards+Bill│
│ C-01: Auth Tests        │ │ C-03: GigaChat Tests    │ │ M-04: Payment Gateway   │
│ C-02: Techcards Tests   │ │ M-03: Rate Limiting     │ │ M-05: Report Designer   │
└─────────────────────────┘ │ M-01: GigaChat Real     │ │ M-06: Redis Cache       │
                             │ M-02: SMS Provider      │ │ M-07: MinIO Storage     │
                             └─────────────────────────┘ └─────────────────────────┘
                                     │                            │
                                     v                            v
Sprint 10                   Sprint 11                   Sprint 12
┌─────────────────────────┐ ┌─────────────────────────┐ ┌─────────────────────────┐
│ M-08: AI Multi-agent    │ │ W-07: Web Admin Panel   │ │ PM-02: Rating System    │
│ M-09: KB + pgvector     │ │ W-04b: Parts Polish     │ │ PM-03: Community Forum  │
│ M-12: Email Notif.      │ │ W-06b: Payment Polish   │ │ PM-04: Multi-language   │
│ M-13: Push Notifications│ │ M-11: Recommendation    │ │ Buffer tasks            │
│ M-10: Fraud (partial)   │ │ M-18: Real Admin Panel  │ └─────────────────────────┘
└─────────────────────────┘ │ PM-01: OAuth            │            │
                             └─────────────────────────┘            v
                                                                    ┌─────────────────────────┐
Sprint 13                   Sprint 14                   Sprint 15              Sprint 16
┌─────────────────────────┐ ┌─────────────────────────┐ ┌─────────────────────────┐ ┌─────────────────────────┐
│ Security Final Audit    │ │ D-MISS-01: S-35 (Cart)  │ │ D-MISS-04: S-44       │ │ T-01: Fix TC-02 (S-04)  │
│ Performance Optimiz.    │ │ D-MISS-02: S-37 (Save)  │ │ D-MISS-06: S-64       │ │ T-02: CartPage PO (S-35)│
│ Documentation           │ │ D-MISS-03: S-41 (Detail)│ │ D-MISS-07: S-63       │ │ T-03: TechCardPage PO   │
│ Release Candidate       │ │ D-MISS-05: S-54 (Regen) │ │ D-MISS-08: S-73       │ │ T-04..T-12: Coverage    │
│ Production Deploy       │ │ (13 SP)                 │ │ D-MISS-09: S-61       │ │ (26 SP)                 │
└─────────────────────────┘ │                         │ │ (13 SP)                 │ └─────────────────────────┘
                            │ Sprint 15 COMPLETE      └─────────────────────────┘            │
                            └──────────────────────────────────────────────────────────────┘
                                                                                             │
                                                                                             v
                                                                                   Sprint 16 COMPLETE
                                                                                   All 37 scenarios tested
```
```

---

## Dependency Map

```
Sprint 7 (Web Foundation)
    │
    ├── Требует: Backend API ready (✅ 39 endpoints from Sessions 0-40)
    ├── Требует: Auth API working (✅ SMS + JWT from Session 1)
    ├── Требует: SSE streaming working (✅ diagnosis streaming from Session 24)
    │
    ├── Параллельно: C-01, C-02 (Coverage tests — no external deps)
    │
    └── Результат: Core web flows working with real API

Sprint 8 (Deploy + GigaChat + SMS)
    │
    ├── Требует: Sprint 7 web foundation (✅)
    ├── Требует: GigaChat API credentials (🟡 Need SberCloud setup)
    ├── Требует: SMS provider account (🟡 Need provider registration)
    │
    └── Результат: Web deployed to CDN, GigaChat/SMS production wired

Sprint 9 (Payment + Report + Parts Web)
    │
    ├── Требует: Sprint 8 deploy (✅)
    ├── Требует: Payment gateway integration (🟡 Sberbank approval)
    ├── Требует: MinIO production (🟡 SberCloud setup)
    │
    └── Результат: All web screens production-ready, payments working

Sprint 10 (AI + Notifications)
    │
    ├── Требует: Sprint 9 KB entries (for pgvector search)
    ├── Требует: Firebase accounts (for Analytics + Push)
    │
    └── Результат: AI production, notifications functional

Sprint 11 (Admin + Recommendations + OAuth)
    │
    ├── Требует: Sprint 10 analytics events
    ├── Требует: OAuth provider registrations (Google + Apple Developer)
    │
    └── Результат: Admin panel, OAuth login, recommendations

Sprint 12 (Community + i18n)
    │
    ├── Требует: Sprint 11 user base (for forum activity)
    │
    └── Результат: Community features, i18n framework

Sprint 13 (Release)
    │
    ├── Требует: All previous sprints complete
    │
    └── Результат: Production deployment

Sprint 16 (UI Test Fix & Coverage)
    │
    ├── Требует: Sprint 7-15 screen specs COMPLETE (✅ 22 screens v2.0)
    ├── Требует: Screen Forms Spec v2.0 (merged from Sprint 14/15)
    ├── Требует: Existing Playwright scaffold (6 test files, 8 POs)
    │
    └── Результат: 37/37 сценариев покрыты тестами, 10/22 POs
```

---

## Risk Mitigation per Sprint

| Спринт | Риск | Mitigation |
|--------|------|------------|
| **Sprint 7** | SSE not working with real backend | Fallback to polling, log errors |
| **Sprint 8** | GigaChat API rate limits | Implement circuit breaker, cache responses |
| **Sprint 8** | SMS provider approval delays | Use sandbox/testing mode first |
| **Sprint 9** | Payment gateway integration blocked | Start with webhook simulation, integrate real later |
| **Sprint 10** | Firebase setup compliance | Pre-check SberCloud data residency requirements |
| **Sprint 11** | OAuth provider rejection | Register early, prepare alternative (phone OTP) |
| **Sprint 13** | Production deployment compliance | Pre-review with SberCloud security team |
| **Sprint 14** | Designer Agent incomplete specs | Quality Gate: wireframe + fields + validation + states + transitions |
| **Sprint 15** | Overlap with existing screens 5.x | D-MISS-01/03 are NEW screens, not duplicates of 5.1/5.2/5.3 |
| **Sprint 16** | **Low UI test coverage (0/9 Sprint 14-15 screens fully tested)** | **26 SP audit-driven test fix plan created** |

---

## Sprint 16 — UI Test Fix & Coverage (26 SP)

**Дата:** 2026-11-09 (NEW — after UI Test Audit Session 47b)
**Цель:** Исправить критические ошибки тестов и создать недостащее покрытие для Sprint 14/15 экранов.
**Источник задачи:** UI Test Audit (2026-11-09) — 37 сценариев vs Screen Forms v2.0

**Аудит показал:**
- 37/37 сценариев → 22 экрана покрыты спецификацией ✅
- **0/9** Sprint 14/15 экранов полностью покрыты тестами ❌
- **6/9** Sprint 14/15 экранов не имеют тестов вообще
- **TC-02** тестирует неправильный путь (invalid JWT вместо valid auto-login)

| # | Задача | ID | Спринт(ы) | SP | Описание |
|---|--------|-----|-----------|:--:|----------|
| 1 | Исправить TC-02 (S-04 Auto-login) | `T-01` | S16 | 2 | **CRITICAL:** Тестирует ошибку вместо авто-входа. Валидный JWT → dashboard visible, login NOT visible |
| 2 | Создать CartPage PO | `T-02` | S16 | 4 | **NEW PO:** updateQty(), expectTotalPrice(), clickShare(), clickSupportMenu(cardIndex), expectEmpty() — S-35, S-36 |
| 3 | Создать TechCardPage PO | `T-03` | S16 | 4 | **NEW PO:** generateFromDiagnosis(), regenerate(), expectVersion(), expectProgress(), downloadDocx() — S-50..S-54 |
| 4 | Fix CollectionsPage.deleteCollection() | `T-04` | S16 | 2 | **BUG:** PO ищет модалку, но Spec S-44 говорит "NO modal, toast undo". Убрать модалку, добавить toast |
| 5 | Add S-37 save collection tests | `T-05` | S16 | 2 | Auto-name `[ДД.ММ]`, duplicate validation, composition review |
| 6 | Add S-26 clarification dialogue tests | `T-06` | S16 | 2 | sendClarificationAnswer(), expectClarifyingRound(), expectAiMessage() |
| 7 | Add S-63 payment result tests | `T-07` | S16 | 2 | Success/error layout: primary+secondary+tertiary buttons |
| 8 | Add S-64 grouped history tests | `T-08` | S16 | 2 | Date grouping, receipt download (success only), retry (failed only) |
| 9 | Add S-73 filter panel tests | `T-09` | S16 | 2 | Expanded panel, chip badges, sort options |
| 10 | Add S-21/23 tag chips + S-27/28/29 | `T-10` | S16 | 2 | Symptom/location tags, confidence badges, result actions (Достаточно/Недостаточно/Дальше) |
| 11 | Add S-61 default method + S-41 detail | `T-11` | S16 | 2 | СБП default, inline rename, remove item from collection |
| 12 | New test files structure | `T-12` | S16 | 2 | cart.spec.ts, techcard.spec.ts, payment.spec.ts |

**Total:** 2 + 4 + 4 + 2 + 2 + 2 + 2 + 2 + 2 + 2 + 2 + 2 = **26 SP** ✅
**Executor:** QA/Developer Agent
**Status:** ⏳ Ожидает утверждения

### Coverage Impact (Post Sprint 16)

| Метрика | Before S16 | After S16 |
|---------|:----------:|:---------:|
| Сценариев полностью покрыто | 0/37 | ~15-18/37 |
| Sprint 14/15 экранов покрыто | 0/9 | ~6-7/9 |
| Page Objects | 7/22 | 10/22 |
| Test files | 6 | 9 (+3 new) |

---

## Sprint 14 — UX Design: Core Cart & TechCard (13 SP)

**Дата:** 2026-11-09
**Цель:** Спроектировать критические экраны корзины и пересоздания техкарты.
**Источник задачи:** `Fazy/1-Design/Screen-Forms-Missing-Specs.md`
**Детальный план:** `SPRINT-MISSING-SCREENS-PLAN.md`

| # | Задача | ID | Сценарий | SP | Описание |
|---|--------|-----|----------|:--:|----------|
| 1 | Просмотр подборки (Корзина) | D-MISS-01 | S-35 | 4 | Сводка выбранных запчастей с [+]/[-] qty, итог, кнопки «Сохранить» / «Продолжить» |
| 2 | Сохранение подборки | D-MISS-02 | S-37 | 3 | Модалка подтверждения: имя подборки, выбор авто, состав, валидация |
| 3 | Просмотр подборки (Детали) | D-MISS-03 | S-41 | 4 | Детальная страница сохранённой подборки: список запчастей, удаление |
| 4 | Повторная генерация техкарты | D-MISS-05 | S-54 | 2 | Кнопка «Сгенерировать заново», модалка подтверждения, spinner генерации |

**Total:** 4 + 3 + 4 + 2 = **13 SP** ✅
**Executor:** Designer Agent
**Status:** ⏳ Ожидает запуска Designer Agent

---

## Sprint 15 — UX Design: Deletion, Payments, Filters (13 SP)

**Дата:** 2026-11-09
**Цель:** Спроектировать оставшиеся экраны: удаление подборок, историю платежей, фильтры.
**Источник задачи:** `Fazy/1-Design/Screen-Forms-Missing-Specs.md`
**Детальный план:** `SPRINT-MISSING-SCREENS-PLAN.md`

| # | Задача | ID | Сценарий | SP | Описание |
|---|--------|-----|----------|:--:|----------|
| 1 | Удаление подборки | D-MISS-04 | S-44 | 2 | Модалка подтверждения + swipe-to-delete на карточке Экрана 5.1 |
| 2 | История платежей | D-MISS-06 | S-64 | 4 | Список платежей с датами, суммами, статусами, кнопка retry |
| 3 | Возврат в магазин | D-MISS-07 | S-63 | 2 | Кнопка «🏪 Вернуться в каталог» на Экране 7.2 (успех + ошибка) |
| 4 | Фильтрация истории | D-MISS-08 | S-73 | 3 | Expanded filter panel: автомобиль, статус, период, сортировка |
| 5 | Выбор метода оплаты | D-MISS-09 | S-61 | 2 | Radio button selection (SBP/карта/Apple Pay) на Экране 7.1 |

**Total:** 2 + 4 + 2 + 3 + 2 = **13 SP** ✅
**Executor:** Designer Agent
**Status:** ⏳ Ожидает Sprint 14

---

## Definition of Done (per Sprint)

- [ ] All tasks in sprint backlog completed
- [ ] Zero test regressions (595+ passing tests maintained)
- [ ] Coverage target met or maintained (≥ 77.8%)
- [ ] Code reviewed (peer review or AI review)
- [ ] Documentation updated (API docs, changelog)
- [ ] Deployed to staging environment
- [ ] Stakeholder demo completed

---

## File Index

| Документ | Путь | Назначение |
|----------|------|------------|
| **Этот документ** | `SPRINT-BACKLOG-FINAL.md` | Точное распределение 257 SP по спринтам 7-16 |
| **UX Design Missing Screens** | `SPRINT-MISSING-SCREENS-PLAN.md` | Детальный план Sprint 14-15 (26 SP, 9 задач D-MISS) |
| **UI Test Audit** | `Fazy/1-Design/UI-Test-Audit-Report.md` (NEW) | 37 сценариев vs Screen Forms v2.0, покрытие, gaps |
| **Аудит оставшихся задач** | `SPRINT-REMAINING-AUDIT.md` | Детальная инвентаризация всех 257 SP по категориям |
| **Registry Mock Objects** | `Fazy/2-Implementation/FAKE-REGISTRY.md` | Инвентарь 28 mock объектов (F-001 → F-028) |
| **Web Roadmap** | `ROADMAP-WEB-VERSION.md` | Web production plan (Sprint 9-10 из старого плана) |
| **Checkpoint** | `DEV-CHECKPOINT.md` | Полное состояние проекта (v15.0) |
| **Sprints** | `Sprints.md` | Базовый sprint backlog (v5.1, needs update) |

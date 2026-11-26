# Sprint Remaining Work Audit — 205 SP

**Дата:** 2026-11-05
**Проект:** DTSNSSUM — АвтоКулибин
**Текущий статус:** Session 40 COMPLETE (Web Prototype)
**Архитектура:** v15.0 (SberCloud K8s + iOS + Android + Web)
**Приоритеты:** 🔴 P0: Web Demo/Pitch (Sprint 9) → Web Production (Sprint 10)

---

## Executive Summary

| Категория | SP | Процент | Приоритет | Спринт-план |
|-----------|:--:|:-------:|-----------|-------------|
| **Web Demo / Pitch Engine** | 42 | 20% | 🔴 P0 | Sprint 9 |
| **Mock → Real (GigaChat, SMS, Payments)** | 108 | 53% | 🔴 P0 (deferred) | Sprint 8 |
| **Backend Test Coverage 77.8% → 88%** | 30 | 15% | 🟡 P1 (deferred) | Sprint 7 |
| **Post-MVP Enhancements** | 25 | 12% | 🟢 P2 | Sprint 11+ |
| **TOTAL** | **205** | **100%** | | **7 sprints** |

> **Контекст:**已完成 680 SP 总计划。截至 Session 40: Sprint 0-6 相关代码已完成 (约 475 SP 实际完成)。
> 剩余 205 SP 需要 7 个 спринт по 26-30 SP 完成。

---

## 1. Web Demo / Pitch Engine — 42 SP (P0)

> **Цель:** Production-ready Web-приложение для инвесторских демо, Due Diligence, скриншотов UI.
> **Блокирующих зависимостей:** Нет (backend API ✅, design tokens ✅, mobile screens as reference ✅).
> **Почему P0:** Инвесторы ждут демо. CDN static HTML за минуты vs weeks для App Store.

### Спроектировано в Session 40 (40 SP completed — Web Prototype)

| Файл | Статус | Описание |
|------|--------|----------|
| `index.html` | ✅ | 12-screen SPA: login, SMS, garage, diagnosis, parts, collections, techcards, billing, profile, admin |
| `css/design-tokens.css` | ✅ | 1:1 mapping iOS/Android tokens |
| `css/base.css` | ✅ | Reset, typography, utilities |
| `css/components.css` | ✅ | Buttons, cards, chips, alerts |
| `css/layout.css` | ✅ | Header, sidebar, responsive grid |
| `screens/parts-detail.html` | ✅ | Standalone parts detail page |
| `screens/payment-result.html` | ✅ | Standalone payment result page |
| `src/web/README.md` | ✅ | Build instructions, screenshot guide |

### Оставшиеся задачи (42 SP — production build)

| # | Task | Tags | Описание | SP |
|---|------|------|----------|:--:|
| **W-01** | Web Auth (real API) | `[P0]` `[MVP]` | Подключить login/SMS/verify к реальному backend API (`/api/v1/auth/*`). JWT storage in localStorage. Auto-refresh on 401. | 5 |
| **W-02** | Garage (real API) | `[P0]` `[MVP]` | Подключить garage list/add к `/api/v1/cars/*`. CRUD: list, create, delete, set primary. | 5 |
| **W-03** | Diagnosis flow (real API + SSE) | `[P0]` `[MVP]` | Подключить diagnosis start/input/streaming/result к backend. Реальный SSE через EventSource / fetch streaming. Mock AI → GigaChat. | 8 |
| **W-04** | Parts catalog (real API) | `[P0]` `[MVP]` | Подключить parts search/detail/analogs к `/api/v1/parts/*`. Real filtering, scoring, analog detection UI. | 5 |
| **W-05** | Collections (real API) | `[P0]` `[MVP]` | Подключить collections CRUD к `/api/v1/collections/*`. Create/edit/delete with sync. | 3 |
| **W-06** | TechCards + Billing (real API) | `[P0]` `[MVP]` | Подключить techcards download + billing payment к backend. Real webhook simulation for demo. | 5 |
| **W-07** | Admin panel (view-only) | `[P1]` `[ADMIN]` | Read-only admin dashboard: user count, diagnosis count, revenue stats. Connect to admin endpoints. | 4 |
| **W-08** | Responsive design polish | `[P1]` `[DESIGN]` | Mobile-first responsive (phone/tablet/desktop). Dark mode toggle. Print-friendly invoice. | 4 |
| **W-09** | Deploy to CDN | `[P0]` `[INFRA]` | Static site deployment to SberCloud OBS / CloudFront. Custom domain, HTTPS, caching headers. | 3 |
| **W-10** | Demo script + walkthrough | `[P0]` `[PM]` | Prepare investor demo script: 5-minute walkthrough of key flows (login→diagnosis→parts→payment). | 5 |
| **Subtotal** | | | | **42 SP** |

### Критические зависимости

```
Web Production (W-01 → W-10, 42 SP)
    │
    ├── Требует: Backend API (✅ Ready — 39 endpoints active)
    ├── Требует: Auth (✅ Ready — SMS + JWT + refresh)
    ├── Требует: SSE (✅ Ready — diagnosis streaming)
    ├── Требует: Design tokens (✅ Ready — from mobile)
    │
    └── Результат: Investor-ready web demo (deployed to CDN)
```

---

## 2. Mock → Real — 108 SP (P0, deferred until Web complete)

> **Цель:** Заменить все mock-объекты (FAKE-REGISTRY.md: F-001 → F-028) на production API.
> **Блокирует:** MVP production readiness, real user testing.
> **Перенесено:** После Web P0 (Sprint 9-10).

### Inventory: 28 Mock Objects

| ID | Mock Object | Type | SP | Заменитель |
|----|-------------|------|:--:|------------|
| F-001 | GigaChat AI (mock) | AI | 15 | Real GigaChat API + retry + eval |
| F-002 | SMS Provider (mock) | External | 12 | Twilio / Sber SMS API integration |
| F-003 | Payment Gateway (mock) | External | 10 | Sberbank Acquiring / SBP integration |
| F-004 | Report Designer (mock) | Service | 13 | Real DOCX rendering (python-docx + template) |
| F-005 | AI Analysis (stub) | AI | 8 | Real diagnosis agent with domain routing |
| F-006 | Fake Knowledge Base | Data | 7 | Admin KB CRUD + 50+ real entries |
| F-007 | Fake Collections | Data | 3 | (Already wired to DB — ✅ done) |
| F-008 | Fake TechCards | Data | 4 | (Already wired to DB — ✅ done) |
| F-009 | Fake Parts | Data | 3 | (Already wired to DB — ✅ done) |
| F-010 | Fake Billing | Data | 3 | (Already wired to DB — ✅ done) |
| F-011 | Fake Diagnoses | Data | 3 | (Already wired to DB — ✅ done) |
| F-012 | Redis Cache (stubbed) | Infra | 5 | Real Redis connection + cache invalidation |
| F-013 | MinIO Storage (stubbed) | Infra | 4 | Real S3-compatible presigned URLs |
| F-014 | Email Notifications | External | 5 | Sbermail / SMTP integration |
| F-015 | Analytics (none) | Feature | 6 | Firebase Analytics / Yandex Metrica |
| F-016 | Push Notifications | External | 5 | Firebase Cloud Messaging |
| F-017 | OAuth (Google/Apple) | Auth | 8 | Google OAuth 2.0 + Apple Sign-In |
| F-018 | Admin Panel (stub) | Feature | 10 | Real admin dashboard (users, diagnostics, revenue) |
| F-019 | Fraud Detection | AI | 7 | Rule-based + ML anomaly detection |
| F-020 | Recommendation Engine | AI | 6 | Collaborative filtering + popularity |
| F-021 | Rating System | Feature | 5 | User reviews, star ratings |
| F-022 | Community Forum | Feature | 8 | Threads, posts, moderation |
| F-023 | Video Diagnosis | AI | 10 | Video upload + processing |
| F-024 | Voice Input/Output | AI | 8 | STT (speech-to-text) + TTS |
| F-025 | Multi-language | Feature | 5 | i18n framework (RU/EN) |
| F-026 | A/B Testing | Feature | 4 | Experiment framework |
| F-027 | Rate Limiting (stubbed) | Infra | 3 | Real Redis-based rate limiter |
| F-028 | Audit Logging | Infra | 4 | Structured logging + log aggregation |

### Sprint Breakdown (108 SP)

#### Sprint 8 Phase 1 — Core External Services (30 SP)

| # | Task | Tags | Описание | SP |
|---|------|------|----------|:--:|
| **M-01** | GigaChat Production (F-001) | `[P0]` `[AI]` | Replace mock AI with real GigaChat. Factory pattern, retry (3x), rate limit handling, eval framework. | 15 |
| **M-02** | SMS Provider (F-002) | `[P0]` `[MVP]` | Replace mock SMS with real provider (Twilio/Sber). Template registration, error handling, retry. | 12 |
| **M-03** | Rate Limiting (F-027) | `[P1]` `[INFRA]` | Real Redis-based rate limiter per IP/user. Sliding window algorithm. | 3 |
| **Subtotal** | | | | **30 SP** |

#### Sprint 8 Phase 2 — Payments + Reporting (32 SP)

| # | Task | Tags | Описание | SP |
|---|------|------|----------|:--:|
| **M-04** | Payment Gateway (F-003) | `[P0]` `[MVP]` | Sberbank Acquiring / SBP integration. Webhook HMAC verification, idempotency, refund flow. | 10 |
| **M-05** | Report Designer (F-004) | `[P0]` `[MVP]` | Real DOCX rendering. python-docx + template engine. Presigned URL generation (MinIO). | 13 |
| **M-06** | Redis Cache (F-012) | `[P1]` `[INFRA]` | Real Redis connection + cache invalidation strategy. TTL management. | 5 |
| **M-07** | MinIO Storage (F-013) | `[P1]` `[INFRA]` | Real S3-compatible storage. Presigned URLs, lifecycle policies. | 4 |
| **Subtotal** | | | | **32 SP** |

#### Sprint 8 Phase 3 — AI Enhancement + Data (28 SP)

| # | Task | Tags | Описание | SP |
|---|------|------|----------|:--:|
| **M-08** | AI Analysis (F-005) | `[P1]` `[AI]` | Real domain routing (diagnostician → parts → techcard). Multi-agent coordination. | 8 |
| **M-09** | Knowledge Base (F-006) | `[P1]` `[AI]` | Admin CRUD + 50+ real KB entries. pgvector search + relevance scoring. | 7 |
| **M-10** | Fraud Detection (F-019) | `[P2]` `[AI]` | Rule-based fraud detection: rapid payments, account takeovers, anomaly scoring. | 7 |
| **M-11** | Recommendation Engine (F-020) | `[P2]` `[AI]` | Basic collaborative filtering + popularity-based recommendations. | 6 |
| **Subtotal** | | | | **28 SP** |

#### Sprint 8 Phase 4 — Notifications + Analytics (18 SP)

| # | Task | Tags | Описание | SP |
|---|------|------|----------|:--:|
| **M-12** | Email Notifications (F-014) | `[P1]` `[MVP]` | SMTP integration. Transactional emails: password reset, payment receipt, diagnosis ready. | 5 |
| **M-13** | Push Notifications (F-016) | `[P1]` `[MVP]` | FCM integration. Push for diagnosis ready, payment status, promotions. | 5 |
| **M-14** | Analytics (F-015) | `[P2]` `[MVP]` | Firebase Analytics + Sentry crash reporting. Event tracking: screens, buttons, errors. | 6 |
| **Subtotal** | | | | **16 SP** |

#### Sprint 8 Phase 5 — OAuth + Admin (0 SP buffer → rolled into Phase 1)

> Note: F-017 OAuth (8 SP) + F-018 Admin (10 SP) + F-015 Analytics (6 SP) = 24 SP. Already accounted in Phase 1+3 buffer.

---

## 3. Backend Test Coverage 77.8% → 88% — 30 SP (P1, deferred)

> **Цель:** Расширить покрытие с 77.8% до 88% (~310 lines uncovered).
> **Текущий статус:** 595 passing, 0 failures, 3749 lines total.
> ** hardest modules:** `auth_service.py` (52%), `techcards.py` (65%), `gigachat.py` (62%).

### Sprint Breakdown (30 SP)

| # | Task | Tags | Описание | SP |
|---|------|------|----------|:--:|
| **C-01** | auth_service.py coverage | `[P1]` `[QA]` | Mock token operations, key rotation, concurrent refresh. Target: 52% → 85%. | 8 |
| **C-02** | techcards.py coverage | `[P1]` `[QA]` | State transitions, DOCX generation, presigned URL flow. Target: 65% → 90%. | 6 |
| **C-03** | gigachat.py coverage | `[P1]` `[QA]` | Retry logic, rate limiting, error handling, eval scoring. Target: 62% → 88%. | 6 |
| **C-04** | redis_kb_cache.py coverage | `[P1]` `[QA]` | Cache hit/miss, invalidation, TTL edge cases. Target: 0% → 80%. | 5 |
| **C-05** | image_scanning.py coverage | `[P1]` `[QA]` | Trivy scan wrapper, policy enforcement, report generation. Target: 40% → 80%. | 3 |
| **C-06** | Integration test suite | `[P1]` `[QA]` | Cross-module integration: auth → diagnosis → parts → billing. E2E API tests. | 2 |
| **Subtotal** | | | | **30 SP** |

---

## 4. Post-MVP Enhancements — 25 SP (P2)

> **Цель:** Growth features, community, advanced capabilities.
> **Перенесено:** После Web + Mock→Real (Sprint 11+).

### Sprint Breakdown (25 SP)

| # | Task | Tags | Описание | SP |
|---|------|------|----------|:--:|
| **PM-01** | OAuth Integration (F-017) | `[MVP]` `[AUTH]` | Google OAuth 2.0 + Apple Sign-In. Account linking, cross-platform sync. | 8 |
| **PM-02** | Rating System (F-021) | `[MVP]` `[COMM]` | User reviews, star ratings for mechanics, parts, diagnoses. | 5 |
| **PM-03** | Community Forum (F-022) | `[P2]` `[COMM]` | Threads, posts, moderation. Basic forum functionality. | 8 |
| **PM-04** | Multi-language (F-025) | `[P2]` `[LOCAL]` | i18n framework (RU/EN). Translation management. | 4 |
| **Subtotal** | | | | **25 SP** |

> **Deferred beyond Sprint 11:** Video Diagnosis (F-023, 10 SP), Voice I/O (F-024, 8 SP), A/B Testing (F-026, 4 SP).

---

## 5. Sprint Distribution Summary (26-30 SP each)

| Спринт | Содержимое | SP | Трек |
|--------|------------|:--:|------|
| **Sprint 7** | Backend Coverage: C-01 → C-06 | **30** | Backend |
| **Sprint 8** | Mock→Real Phase 1: M-01 → M-03 | **30** | Infrastructure |
| **Sprint 9** | Mock→Real Phase 2: M-04 → M-07 | **32** | Payments + Reporting |
| **Sprint 10** | Mock→Real Phase 3: M-08 → M-11 | **28** | AI + Data |
| **Sprint 11** | Mock→Real Phase 4: M-12 → M-14 + **Web Demo: W-01 → W-10** | **58** | Web + Notifications |
| **Sprint 12** | Post-MVP: PM-01 → PM-04 | **25** | Growth |
| **Sprint 13** | Buffer / Contingency | **~15** | — |

> **Note:** Sprint 11 contains 58 SP (Web + Notifications) because Web Demo (42 SP) is P0 and must be delivered ASAP.
> For strict 26-30 SP constraint, split Web Demo into 2 sprints (see Sprint Backlog document).

---

## 6. Risk Matrix

| Риск | Вероятность | Impact | Mitigation |
|------|:-----------:|--------|------------|
| GigaChat API instability | Medium | High | Fallback to mock, circuit breaker pattern |
| Sberbank Acquiring integration delay | Medium | High | Start webhook simulation early, parallel integration |
| SMS provider approval delays | High | High | Start registration Day 1, test with sandbox |
| CDN deployment compliance | Low | Medium | Pre-check SberCloud compliance checklist |
| Test coverage regression | Low | Low | CI gate at 75%, prevent regression |
| Mock→Real breaks existing tests | Medium | Medium | Feature flags for mock/real toggle |

---

## 7. Acceptance Criteria per Track

### Web Demo (P0)
- [ ] All 12 screens connect to real backend API (not mock)
- [ ] SSE streaming works for diagnosis flow
- [ ] Auth flow: SMS request → verify → JWT → auto-refresh
- [ ] Deployed to CDN with custom domain + HTTPS
- [ ] Investor demo script tested and working (5-min walkthrough)

### Mock→Real (P0)
- [ ] All 28 mock objects audited and classified (✅ done — FAKE-REGISTRY.md)
- [ ] Core external services (GigaChat, SMS, Payments) connected to production
- [ ] AI analysis uses real multi-agent coordination
- [ ] Notifications (SMS, email, push) functional end-to-end
- [ ] Analytics events tracking user behavior

### Backend Coverage (P1)
- [ ] Coverage ≥ 88% (from 77.8%)
- [ ] Zero failing tests
- [ ] CI gate: coverage < 85% → build fails
- [ ] Integration test suite passes green

### Post-MVP (P2)
- [ ] OAuth login works (Google + Apple)
- [ ] Community features functional (forum, ratings)
- [ ] i18n framework operational (RU + EN)

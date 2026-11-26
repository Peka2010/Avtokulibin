# 🌐 Web Version — Roadmap & Implementation Plan

**Дата создания:** 2026-11-05
**Версия:** 2.0
**Проект:** DTSNSSUM — AI-агент «Автоконсультант АвтоКулибин»
**Фаза:** 2.0 (Implementation)
**Архитектура:** v14.5 → v15.0 (Multi-platform: iOS + Android + Web)
**Приоритет:** 🔴 **P0 — КРИТИЧЕСКИЙ** (обновлено 2026-11-05)
**Статус:** ✅ **ACTIVE** — Sprint 9 kickoff, Web Production mode приоритет выше всех

---

## 1. Назначение и цели

Web-версия АвтоКулибин служит **двум стратегическим целям**:

| Цель | Описание | Приоритет | Статус |
|------|----------|:---------:|--------|
| **A. Production Web App** | Альтернативный клиентский интерфейс для пользователей (вместо/параллельно с мобильными приложениями). Работает в браузере, не требует установки. | 🔴 P0 | **ACTIVE** — Sprint 10 |
| **B. Demo/Pitch Engine** | Демонстрационная модель для показа бизнес-логики инвесторам, участникам Due Diligence, лицам, принимающим решения. Источник скриншотов UI для investor deck, business case, LPTD-материалов. | 🔴 P0 | **ACTIVE** — Sprint 9 (текущий) |

### Ключевые свойства

| Свойство | Demo-режим | Production-режим |
|----------|-----------|------------------|
| Данные | Mock-first (жестко заданные) | Real API (FastAPI backend) |
| Auth | Skip / pre-filled | Full SMS auth + JWT |
| SSE Streaming | Simulated | Real SSE from backend |
| Payments | Fake flow | Real SBP/Card gateway |
| Hosting | Static files (S3, GitHub Pages, любой CDN) | Same domain as mobile apps |
| CI/CD | Manual push to static hosting | GitHub Actions → static build |

---

## 2. Архитектурное решение

### Tech Stack

```
┌──────────────────────────────────────────────────────┐
│                  Web Frontend                         │
│                                                      │
│  HTML5 (static) + CSS3 (variables from Design Tokens)│
│  Vanilla JavaScript (ES2022, no framework)           │
│  Mock data layer (JSON fixtures)                     │
│  Mock SSE client (simulated streaming)               │
│                                                      │
│  → Demo mode: all data from mock fixtures            │
│  → Prod mode: all requests to /api/v1/ FastAPI       │
│                                                      │
│  No build step. No npm. No React/Vue.                │
│  Simple. Portable. Investor-ready.                   │
└──────────────────────────────────────────────────────┘
         │
         │ HTTP/HTTPS
         ▼
┌──────────────────────────────────────────────────────┐
│                  FastAPI Backend                      │
│                                                      │
│  /api/v1/ ... (39 endpoints from OpenAPI spec)       │
│  SSE streaming for diagnosis                         │
│  JWT auth (SMS → token)                              │
│                                                      │
│  Backend status: ✅ Ready (Sprint 5.2 complete)      │
└──────────────────────────────────────────────────────┘
```

**Почему Vanilla JS + HTML5 (без React/Vue):**
1. **Zero dependency** — нет `npm install`, `node_modules`, `build step`
2. **One file deploy** — zip архив на любой CDN
3. **Полный контроль над UI** — pixel-perfect соответствие дизайн-токенам
4. **Быстрый для демо** — инвесторы не должны видеть "spinner" при загрузке фреймворка
5. **Масштабируемо** — в production можно добавить fetch() к реальному API, структура позволяет

### Directory Structure

```
src/web/
├── index.html                    ← Главная страница (SPA-like routing via JS)
├── css/
│   ├── design-tokens.css         ← CSS variables из 12-Design-Tokens.md
│   ├── base.css                  ← Reset, global styles
│   ├── components.css            ← Reusable components (buttons, cards, badges)
│   ├── layout.css                ← Header, sidebar, main content areas
│   └── screens.css               ← Screen-specific overrides
├── js/
│   ├── app.js                    ← Router, auth state, navigation
│   ├── api.js                    ← Fetch wrapper (mock ↔ prod toggle)
│   ├── mock-data.js              ← All mock fixtures (JSON-like objects)
│   ├── auth.js                   ← Login, SMS verify, token management
│   ├── diagnosis.js              ← SSE streaming simulation / real SSE
│   ├── components.js             ← Dynamic UI component renderers
│   └── screens.js                ← Screen-specific render functions
├── screens/
│   ├── login.html                ← Login screen (standalone for screenshots)
│   ├── sms-verify.html           ← SMS verification screen
│   ├── garage-list.html          ← My cars list
│   ├── garage-add.html           ← Add/edit car
│   ├── diagnosis-start.html      ← Diagnosis start (car select)
│   ├── diagnosis-input.html      ← Symptom input
│   ├── diagnosis-streaming.html  ← SSE streaming progress
│   ├── diagnosis-result.html     ← Diagnosis result with confidence
│   ├── diagnosis-history.html    ← History of past diagnoses
│   ├── parts-search.html         ← Parts search + filters
│   ├── parts-detail.html         ← Part detail + analogs
│   ├── collections.html          ← Collections list + create
│   ├── techcard-list.html        ← Tech cards list
│   ├── techcard-detail.html      ← Tech card detail (DOCX preview)
│   ├── payment-flow.html         ← Payment form (SBP/card)
│   ├── payment-result.html       ← Payment success/fail
│   ├── profile.html              ← User profile + settings
│   └── admin.html                ← Admin panel (KB entries)
├── assets/
│   ├── icons/                    ← SVG icons matching iOS/Android system images
│   ├── logos/                    ← AutoKulibin logo
│   └── screenshots-ready/        ← Pre-rendered screenshots for investor deck
├── docs/
│   ├── SCREENSHOT-GUIDE.md       ← How to capture screenshots
│   ├── DEPLOYMENT.md             ← How to deploy to CDN
│   └── ADMIN-GUIDE.md            ← How to use demo mode
└── README.md                     ← Web version overview
```

---

## 3. User Roles & Permissions

### Role Matrix

| Role | URL Access | Auth Required | Features |
|------|-----------|:-------------:|----------|
| **Anonymous** | `/login`, `/sms-verify`, `/parts/search`, `/parts/{id}` | ❌ | Parts catalog search, Part detail view |
| **Registered User** | All except `/admin/*` | ✅ (JWT) | Full app: garage, diagnosis, history, collections, profile, billing |
| **Admin** | `/admin/*` + all user routes | ✅ (Admin JWT) | KB entries CRUD, parts CRUD, user management |
| **Demo Viewer** | `/login` (skip auth) | ❌ | All screens pre-loaded with mock data |

### Permission Flow

```
1. Visitor lands on /
   → If logged in: redirect to /dashboard (garage list)
   → If not: show /login (or auto-skip for demo)

2. Login via SMS
   → POST /api/v1/auth/sms/request
   → POST /api/v1/auth/sms/verify → JWT
   → Store JWT in localStorage (or skip in demo)

3. Navigation
   → /dashboard → garage list (GET /api/v1/cars)
   → /diagnosis/new → diagnosis start
   → /diagnosis/stream → SSE streaming
   → /parts/search → parts catalog
   → /collections → collections CRUD
   → /techcards → tech cards
   → /billing → payment flow
   → /profile → user profile
   → /admin → KB admin panel (admin only)
```

---

## 4. Screen-to-Page Mapping (17 screens × 2 platforms → 18 web pages)

### Auth (2 pages)

| # | Screen | Web Page | URL | Features |
|---|--------|----------|-----|----------|
| W-01 | MS-01 Login | `screens/login.html` | `/login` | Phone input (E.164), rate-limit countdown, send code button |
| W-02 | MS-02 SMS Code | `screens/sms-verify.html` | `/sms-verify` | 6-digit input, AutoFill UX, countdown, attempt counter |

### Garage (2 pages)

| # | Screen | Web Page | URL | Features |
|---|--------|----------|-----|----------|
| W-03 | MS-03 Garage List | `screens/garage-list.html` | `/dashboard` | Car cards grid, pull-to-refresh → click refresh, delete with confirm, FAB add |
| W-04 | MS-04 Add/Edit Car | `screens/garage-add.html` | `/cars/add` | Dual input: catalog search (make→model→year) + manual form |

### Diagnosis (5 pages)

| # | Screen | Web Page | URL | Features |
|---|--------|----------|-----|----------|
| W-05 | MS-05 Diagnosis Start | `screens/diagnosis-start.html` | `/diagnosis/new` | Car selection cards, quick-symptom chips |
| W-06 | MS-06 Diagnosis Input | `screens/diagnosis-input.html` | `/diagnosis/input` | Symptom chips, free-text, smart suggestions (4+ chars) |
| W-07 | MS-07 Streaming | `screens/diagnosis-streaming.html` | `/diagnosis/stream/:id` | SSE connection, progress bar, streaming text, clarifying Q&A chat |
| W-08 | MS-08 Result | `screens/diagnosis-result.html` | `/diagnosis/:id` | Causes list with confidence colors, STC warning, confirm button, parts needed |
| W-09 | MS-17 History | `screens/diagnosis-history.html` | `/diagnosis/history` | Paginated list, car_id filter, empty state |

### Parts (3 pages)

| # | Screen | Web Page | URL | Features |
|---|--------|----------|-----|----------|
| W-10 | MS-09 Search | `screens/parts-search.html` | `/parts` | Search bar + filter chips, pagination, compatibility score display |
| W-11 | MS-10 Detail | `screens/parts-detail.html` | `/parts/:id` | Part info, price/original, compatibility, analogs comparison table |
| W-12 | MS-11 Collections | `screens/collections.html` | `/collections` | Create form, collections list, add items (from diagnosis/parts/techcard) |

### TechCards + Billing + Profile (5 pages)

| # | Screen | Web Page | URL | Features |
|---|--------|----------|-----|----------|
| W-13 | MS-12 List | `screens/techcard-list.html` | `/techcards` | List, search, dual view (HTML expand + download) |
| W-14 | MS-13 Detail | `screens/techcard-detail.html` | `/techcards/:id` | DOCX preview (embedded), download/print, presigned URL |
| W-15 | MS-14 Payment | `screens/payment-flow.html` | `/billing/pay` | SBP QR code display, card input form, method selection |
| W-16 | MS-15 Result | `screens/payment-result.html` | `/billing/result/:id` | Success/fail states, payment details |
| W-17 | MS-16 Profile | `screens/profile.html` | `/profile` | Profile fields, Garage link, logout |

### Admin (1 page — admin only)

| # | Screen | Web Page | URL | Features |
|---|--------|----------|-----|----------|
| W-18 | — | `screens/admin.html` | `/admin` | KB entries CRUD list, create/edit forms, search/filter |

**Total: 18 web pages** (vs 20 mobile screens — no separate "diagnosis history" tab, merged into diagnosis section)

---

## 5. Sprint Plan

### Sprint 9 — Web Demo + Pitch Engine (**P0 — ACTIVE**)

> **Приоритет выше всех задач проекта.** Sprint 7 (Backend Coverage) и Sprint 8 (Fake→Real) перенесены после Sprint 9.

| Phase | Tasks | SP | Output |
|-------|-------|:--:|--------|
| **9.1: Foundation** | Create directory structure, design-tokens.css, base.css, components.css | 3 | CSS foundation matching iOS/Android design tokens |
| **9.2: Core Shell** | index.html with shell (header, sidebar, main), router.js, app.js | 5 | SPA shell with navigation between login → dashboard |
| **9.3: Auth Demo** | login.html, sms-verify.html, mock auth flow (no backend) | 3 | Login screens with mock SMS verification |
| **9.4: Garage Demo** | garage-list.html, garage-add.html, mock car data | 5 | Garage CRUD demo with mock data |
| **9.5: Diagnosis Demo** | diagnosis-start.html, diagnosis-input.html, diagnosis-streaming.html, diagnosis-result.html | 8 | Full diagnosis flow with mock AI and simulated SSE |
| **9.6: Parts Demo** | parts-search.html, parts-detail.html, collections.html | 5 | Parts catalog + collections CRUD demo |
| **9.7: TechCards + Billing** | techcard-list.html, techcard-detail.html, payment-flow.html, payment-result.html | 5 | Tech card viewing + mock payment flow |
| **9.8: Profile + Admin** | profile.html, admin.html | 3 | User profile + admin KB panel |
| **9.9: Demo Polish** | Asset icons, logo, responsive tweaks, screenshot-ready layouts | 3 | Investor-ready demo (1920×1080 screenshots) |
| **9.10: Docs** | SCREENSHOT-GUIDE.md, DEPLOYMENT.md, README.md | 2 | Documentation |

**Sprint 9 Total: 42 SP**
**Timeline:** ~3 weeks (2026-11-05 → 2026-11-26)
**Приоритет:** 🔴 **P0 — КРИТИЧЕСКИЙ** — выше Sprint 7 и Sprint 8
**Ресурсы:** Designer 30%, PM 50%, QA 20%, Backend 20% (частично)

### Sprint 10 — Production Web Integration (**P0 — ACTIVE**)

> **Следующий шаг после Sprint 9.** Полный переход на production API.

| Phase | Tasks | SP | Output |
|-------|-------|:--:|--------|
| **10.1: API Client** | js/api.js with real fetch() to /api/v1/, token management | 5 | Mock → prod toggle in api.js |
| **10.2: Real Auth** | Wire login to real SMS auth, JWT storage, auto-logout on expiry | 5 | Working login with real backend |
| **10.3: Real Garage** | Wire garage-list to GET /cars, garage-add to POST /cars | 3 | Live garage CRUD |
| **10.4: Real Diagnosis** | Wire diagnosis to POST /diagnose + real SSE streaming | 8 | Live diagnosis with real AI |
| **10.5: Real Parts** | Wire parts search to GET /parts/search, analogs to GET /parts/:id/analogs | 5 | Live parts catalog |
| **10.6: Real Payments** | Wire billing to POST /billing/payment + real webhook | 5 | Live payment flow |
| **10.7: Real Collections** | Wire collections to GET/POST/DELETE /collections | 3 | Live collections CRUD |
| **10.8: Real TechCards** | Wire techcards to GET /techcards + download presigned URLs | 3 | Live tech card viewing |
| **10.9: Responsive** | Full responsive design (mobile, tablet, desktop breakpoints) | 5 | Mobile-first responsive web |
| **10.10: CI/CD** | GitHub Actions for static build, deploy to S3/CDN | 3 | Automated deploy pipeline |

**Sprint 10 Total: 40 SP**
**Timeline:** ~3 weeks (2026-11-27 → 2026-12-17)
**Приоритет:** 🔴 **P0 — КРИТИЧЕСКИЙ** — production-ready web app
**Зависит от:** Sprint 9 Demo (✅), Backend API (✅ Ready), Sprint 8 (Mock→Real, ⚠️ Partially)

---

## 6. Testing Strategy

### Demo Mode Testing

| Test Type | Scope | Tool | Status |
|-----------|-------|------|--------|
| **Visual Regression** | All 18 screens at 1920×1080 | Manual comparison (no automated tool yet) | TBD |
| **Screenshot Capture** | Capture all screens for investor deck | `scripts/screenshot-capture.sh` (Puppeteer or manual) | TBD |
| **Navigation Flow** | Login → Garage → Diagnosis → Parts → Billing → Profile | Manual walkthrough | TBD |
| **Mock Data Integrity** | All fixtures render without JS errors | Browser DevTools console | TBD |

### Production Mode Testing

| Test Type | Scope | Tool | Target |
|-----------|-------|------|--------|
| **E2E Tests** | All user journeys with real API | Playwright (headless Chrome) | ≥ 90% pass rate |
| **API Integration** | All 39 endpoints wired correctly | Postman/Newman collection | 100% endpoint coverage |
| **Auth Flow** | SMS → JWT → refresh → logout | Manual + automated | No token leaks |
| **Responsive** | 320px → 4K breakpoints | Browser DevTools + responsive mode | All breakpoints pass |
| **Performance** | Lighthouse score ≥ 80 | Lighthouse CI | ≥ 80 Performance, ≥ 90 Accessibility |

---

## 7. Deployment Strategy

### Demo Deployment (Sprint 9)

```
Option A: Static files on SberCloud OBS (Russian hosting, 152-ФЗ compliant)
Option B: GitHub Pages (quick demo, not 152-ФЗ compliant)
Option C: Manual ZIP delivery for investor meetings
```

**Recommended: Option A** (SberCloud OBS — same cloud as backend)

```bash
# Deploy
aws s3 sync src/web/ s3://autokulibin-demo/ --delete
aws cloudfront create-invalidation --distribution-id $DIST_ID --paths "/*"

# Access
https://demo.autokulibin.ru
```

### Production Deployment (Sprint 10)

```
Same domain as mobile apps: https://autokulibin.ru/
Hosted on same SberCloud infrastructure
CI/CD via GitHub Actions:
  - Push to develop → auto-deploy to dev.autokulibin.ru
  - Push to main → auto-deploy to autokulibin.ru
```

---

## 8. Screenshot Capture Guide (for Investor Deck)

### Pre-rendered Screenshots Strategy

We will generate **pre-rendered screenshots** for:

| Screenshot | Screen | URL | Purpose |
|-----------|--------|-----|---------|
| 1 | Login | `/login` | Investor deck — "Easy registration" |
| 2 | Garage | `/dashboard` | Investor deck — "Vehicle management" |
| 3 | Diagnosis Input | `/diagnosis/input` | Investor deck — "AI-powered diagnosis" |
| 4 | Diagnosis Streaming | `/diagnosis/stream` | Investor deck — "Real-time AI analysis" |
| 5 | Diagnosis Result | `/diagnosis/result` | Investor deck — "Confidence scores, recommendations" |
| 6 | Parts Search | `/parts` | Investor deck — "Parts catalog with analogs" |
| 7 | Collections | `/collections` | Business case — "User-curated collections" |
| 8 | Tech Card | `/techcards/:id` | Business case — "DOCX generation" |
| 9 | Payment | `/billing/pay` | Business case — "Monetization flow" |
| 10 | Profile | `/profile` | Admin guide — "User settings" |

### Capture Process

```bash
# 1. Start web demo server
python -m http.server 8080 --directory src/web

# 2. Capture screenshots (Puppeteer script or manual)
# Each at 1920×1080, full page
# Save to src/web/assets/screenshots-ready/

# 3. Optimize for investor deck (compress, consistent naming)
```

**Naming convention:** `screenshot-01-login.png`, `screenshot-02-garage.png`, etc.

---

## 9. Risks & Mitigations

| Risk | Impact | Probability | Mitigation |
|------|--------|:-----------:|-----------|
| **Web P0 delays Sprint 7/8** | Medium | High | Backend team continues test fixes at 50% capacity while Web takes 50% |
| Web version competes with mobile apps for dev resources | High | Medium | Web uses 100% vanilla HTML/CSS/JS — no framework expertise needed |
| Static HTML cannot match native app complexity | Medium | Low | Web covers 95% of mobile features; edge cases (biometrics) not applicable on web |
| Investor demo mode requires constant updates as mobile evolves | Medium | High | Mock data is versioned; update mock data when API contracts change |
| Screenshot quality may look unprofessional | Low | Low | Use 1920×1080 fixed resolution, consistent mock data, consistent time/date |

---

## 10. Deferred Sprints (after Web)

Следующие спринты перенесены **после** Sprint 9-10 (Web):

| Спринт | Задача | Был приоритет | Стал приоритет | Статус |
|--------|--------|:-------------:|:--------------:|--------|
| **Sprint 7** | Backend test coverage 77.8% → 88% | 🔴 P0 | 🟡 P1 | **DEFERRED** — после Web |
| **Sprint 8** | Mock→Real (GigaChat, SMS, Payments) | 🔴 P0 | 🟡 P1 | **DEFERRED** — после Web |
| **Sprint 11+** | Mobile App Stores (Apple/Google) | 🟢 P2 | 🟢 P2 | **ON HOLD** — после Web |

---

## 11. Dependencies

| Dependency | Status | Notes |
|-----------|:------:|-------|
| Backend API (FastAPI) | ✅ Ready | 39 endpoints implemented, mock-first |
| Design Tokens | ✅ Ready | CSS variables defined in 12-Design-Tokens.md |
| Mobile App Screens | ✅ Ready | 20 screens (reference for web UI) |
| OpenAPI Spec | ✅ Ready | 01-API-Contract.yaml, 2123 lines |
| F-001/002/003 (Real AI) | 🔴 Not started | Mock-first — demo mode uses simulated AI |
| F-007 (Real SMS) | 🔴 Not started | Mock SMS for demo; real SMS for production |
| F-008 (Real Payment) | 🔴 Not started | Fake flow for demo; real gateway for production |

---

## 12. Success Criteria

### Demo Mode (Sprint 9)

- [ ] All 18 pages render in Chrome, Firefox, Safari (desktop)
- [ ] Navigation works (router) without page reloads
- [ ] All mock data renders without console errors
- [ ] 10 screenshots captured and optimized for investor deck
- [ ] Demo accessible via URL (no local server needed)

### Production Mode (Sprint 10)

- [ ] All 18 pages work with real API backend
- [ ] Auth flow: SMS → JWT → refresh → logout working
- [ ] SSE streaming works with real backend SSE endpoint
- [ ] Responsive design passes on 320px → 1920px
- [ ] Lighthouse score ≥ 80 (Performance), ≥ 90 (Accessibility)
- [ ] CI/CD deploys to CDN on merge to main

---

*Последнее обновление: 2026-11-05 (Sprint priorities updated — Web P0 ACTIVE)*
*Автор: GigaCode Agent*
*Следующая актуализация: после Sprint 9 kickoff*

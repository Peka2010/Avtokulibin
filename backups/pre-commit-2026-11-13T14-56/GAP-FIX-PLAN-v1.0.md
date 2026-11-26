# GAP FIX PLAN — Устранение разрывов аудита (PROJECT-AUDIT-2026-11-13)

**Дата:** 2026-11-13 | **Автор:** Architect Agent (AI)
**Источник:** PROJECT-AUDIT-2026-11-13.md | **BUG-TRACKER.md**
**Формат спринта:** ~26 SP (10 рабочих дней, команда +2)

---

## ЧАСТЬ 1: ОЦЕНКА СЛОЖНОСТИ ВСЕХ РАЗРЫВОВ

### 🔴 CRITICAL (10 разрывов)

| ID | Разрыв | Задачи | Файлы | Оценка | Обоснование |
|----|--------|--------|-------|:------:|-------------|
| **G-01** | State machine: spec 4 vs DB 7 states | 1. Update `specs/data-model/03-State-Machines.md` — expand Diagnosis (4→7), Techcard (2→7), Payment (4→5), Collection (add 0→3) | 1 spec file | **3 SP** | Документальное изменение + обновление frontmatter. Нет кода. |
| **G-02** | Cart API: frontend 4 endpoints без бэкенда | 1. Audit `api-carts.js` — определить использование<br>2. Remove `api-carts.js` ИЛИ create cart router | 1 frontend JS<br>или 1 router + tests | **5 SP** | Низкий риск: удаление файла — 2 SP. Создание cart — 8 SP. Выбрано удаление. |
| **G-03** | `is_primary` missing from migration | 1. Create migration (или обновить m018)<br>2. Update backend router | 1 migration + 1 router | **5 SP** | Migration + unique index + backend set_primary logic. SESSION 67 уже имеет m018 с is_primary, но нужно верифицировать compliance. |
| **G-04** | Shop integration (BRD-11): no stores | 1. Create `stores` table migration<br>2. Create `part_store_links` junction<br>3. Create store API endpoints (CRUD)<br>4. Update parts API with store links | 2 migrations + 1 router + 1 spec | **8 SP** | Full-stack: 2 таблицы, CRUD API, spec update, frontend wire |
| **G-05** | Techcard review modal (S-52) missing | 1. Create review modal HTML/CSS/JS per spec<br>2. Wire confirm/reject handlers<br>3. Add state transition API call | 1 screen (index.html modal) | **5 SP** | UI-only: modal, 2 handlers, 1 API call. Per SCREEN S-52 spec. |
| **G-06** | DOCX download button (S-53) not wired | 1. Wire download button to `TechcardsAPI.download()`<br>2. Add download progress UI | 1 screen button | **3 SP** | UI-only: button click → API call + download handler |
| **G-07** | `service_prices` table missing | 1. Create migration for `service_prices`<br>2. Create admin CRUD endpoints<br>3. Update pricing spec | 1 migration + 1 router + 1 spec | **5 SP** | Migration + CRUD API + spec update |
| **G-08** | OAuth (Google/Apple) missing | 1. Create OAuth callback endpoints (2 providers)<br>2. Update auth spec<br>3. Test OAuth flow | 1 router section + spec | **5 SP** | 2 endpoints, OAuth flow logic, spec update |
| **G-09** | Diagnosis follow-up/regenerate missing | 1. Add `POST /diagnose/{id}/follow-up`<br>2. Add `POST /diagnose/{id}/regenerate`<br>3. Wire frontend handlers<br>4. Update spec | 2 endpoints + 2 FE handlers + spec | **5 SP** | 2 new endpoints (diagnosis AI logic reuse), 2 FE handlers |
| **G-10** | Support button [⚙️] on 2/22 screens | 1. Create reusable support button component<br>2. Inject into all 22 screens | index.html + CSS component | **5 SP** | Component creation + 22 screen modifications (batch) |

**CRITICAL Subtotal: 49 SP | Avg per gap: 4.9 SP**

---

### 🟡 HIGH (8 разрывов)

| ID | Разрыв | Задачи | Файлы | Оценка | Обоснование |
|----|--------|--------|-------|:------:|-------------|
| **G-11** | Notification system not implemented | 1. Create `notifications` table migration<br>2. Create notification API (CRUD + send)<br>3. Update Integration Specs | 1 migration + 1 router + 1 spec | **8 SP** | Full-stack: table + CRUD API + spec update. Сложность — real-time delivery |
| **G-12** | Offline mode no backend support | 1. Define offline data scope (cars, diagnosis draft, parts cache)<br>2. Create sync API endpoints<br>3. Update Offline Sync Worker | 2 endpoints + 1 sync spec | **8 SP** | Architectural design + 2 endpoints + spec. Frontend sync logic deferred |
| **G-13** | Analytics endpoints missing | 1. Create `/analytics` endpoints (dashboard stats, usage metrics)<br>2. Update analytics spec | 1 router + 1 spec | **5 SP** | Read-only aggregation endpoints |
| **G-14** | No backend tests for 4 routers | 1. test_cars.py (6 endpoints)<br>2. test_diagnosis.py (7 endpoints)<br>3. test_techcards.py (5 endpoints)<br>4. test_parts.py (7 endpoints) | 4 test files | **8 SP** | 25 endpoints × ~5 tests each. Heavy but straightforward |
| **G-15** | Collection PATCH/restore missing | 1. Add PATCH to collections router<br>2. Add restore endpoint<br>3. Update spec | 1 router additions + spec | **3 SP** | 2 endpoints, collections logic is simple |
| **G-16** | Car set-primary not in spec (scope creep) | 1. Add `/cars/{id}/set-primary` to API spec | 1 spec file | **2 SP** | Spec-only change (code already exists from SESSION 67) |
| **G-17** | RTM not linked to spec files | 1. Add spec file columns to RTM<br>2. Link tasks to spec files | 1 RTM doc | **2 SP** | Documentation only |
| **G-18** | KB Entry no approval workflow | 1. Add review_status to KB Entry<br>2. Create moderation endpoints<br>3. Update KB spec | 1 migration + router + spec | **5 SP** | State machine for KB moderation |

**HIGH Subtotal: 44 SP | Avg per gap: 5.5 SP**

---

### 🟢 MEDIUM (7 разрывов)

| ID | Разрыв | Задачи | Файлы | Оценка | Обоснование |
|----|--------|--------|-------|:------:|-------------|
| **G-19** | Part field names differ | 1. Align Part migration fields to spec | 1 migration | **2 SP** | Field renaming in migration + model update |
| **G-20** | Collection spec `auto_name` missing from migration | 1. Add `auto_name` to collection migration | 1 migration | **2 SP** | Column addition |
| **G-21** | Payment method enum differs | 1. Standardize enum in migration + spec | 1 migration + 1 spec | **2 SP** | Enum fix |
| **G-22** | Techcard status: spec 2 vs migration 7 | 1. Update techcard spec to 7 states | 1 spec file | **2 SP** | Spec-only (G-01 already covers this pattern) |
| **G-23** | Navigation: spec bottom tabs vs code sidebar | 1. Redesign shell to bottom tabs per spec | index.html + CSS | **5 SP** | UI architectural change affecting all screens |
| **G-24** | Symptom chips static vs dynamic (B-BUG-47) | 1. Rewrite diagnosis-input with symptom_tags + location_tags<br>2. Wire to API POST | 1 screen rewrite + FE | **5 SP** | Major UI rewrite per spec |
| **G-25** | JWT decoding duplicated across routers | 1. Create shared `auth_utils.jwt_decode()`<br>2. Refactor 3 routers | 1 utils + 3 routers | **3 SP** | Refactoring, low risk |

**MEDIUM Subtotal: 23 SP | Avg per gap: 3.3 SP**

---

### 📊 ESTIMATION SUMMARY

| Severity | Gaps | Total SP | Avg | % of Total |
|----------|:----:|:--------:|:---:|:----------:|
| 🔴 CRITICAL | 10 | 49 | 4.9 | 47% |
| 🟡 HIGH | 8 | 44 | 5.5 | 42% |
| 🟢 MEDIUM | 7 | 23 | 3.3 | 22% |
| **TOTAL** | **25** | **116** | **4.6** | **100%** |

**Open bugs (B-BUG-41..48, 8 items):** +13 SP (mostly frontend, 2-3 SP each)

**GRAND TOTAL: ~129 SP → 5 спринтов по ~26 SP**

---

## ЧАСТЬ 2: ПЛАН СПРИНТОВ (Sprint 21–25)

### Sprint 21 — Foundation Fix (CRITICAL: Spec + Migration + Cleanup)

| # | Задача | SP | Тип | Зависимости |
|---|--------|:--:|-----|------------|
| **21.1** | G-01: Update State Machine specs (Diagnosis 4→7, Techcard 2→7, Payment 4→5, Collection 0→3) | 3 | Spec | None |
| **21.2** | G-03: Verify & align `is_primary` migration + set_primary compliance | 5 | Migration + Router | G-01 |
| **21.3** | G-02: Remove `api-carts.js` (no backend exists) | 2 | Frontend | None |
| **21.4** | G-16: Add set-primary to API spec (alignment) | 2 | Spec | G-03 |
| **21.5** | G-19: Align Part field names (migration → spec) | 2 | Migration | None |
| **21.6** | G-20: Add `auto_name` to collection migration | 2 | Migration | None |
| **21.7** | G-21: Standardize Payment method enum | 2 | Migration + Spec | None |
| **21.8** | G-22: Update Techcard spec to 7 states | 2 | Spec | G-01 |
| **21.9** | B-BUG-47: Rewrite diagnosis-input with symptom_tags + location_tags | 5 | Full-Stack | G-01 (spec ready) |

**Sprint 21: 25 SP | Duration: ~10 дней | Risk: LOW (mostly spec + migration)**

---

### Sprint 22 — Feature Gap Fill (CRITICAL: Shop + Prices + OAuth)

| # | Задача | SP | Тип | Зависимости |
|---|--------|:--:|-----|------------|
| **22.1** | G-07: Create `service_prices` table + admin CRUD | 5 | Full-Stack | None |
| **22.2** | G-04: Shop integration — `stores` table + `part_store_links` + API | 8 | Full-Stack | None |
| **22.3** | G-08: OAuth endpoints (Google + Apple) | 5 | Backend | None |
| **22.4** | G-18: KB approval workflow (review_status + moderation) | 5 | Full-Stack | None |
| **22.5** | G-15: Add Collection PATCH + restore endpoints | 3 | Backend | None |

**Sprint 22: 26 SP | Duration: ~10 дней | Risk: MEDIUM (new business logic)**

---

### Sprint 23 — UI Gap Fill (CRITICAL: Modal + Support + Download)

| # | Задача | SP | Тип | Зависимости |
|---|--------|:--:|-----|------------|
| **23.1** | G-05: Techcard review modal (S-52) per spec | 5 | Frontend | None |
| **23.2** | G-06: Wire DOCX download button | 3 | Frontend | None |
| **23.3** | G-10: Support button [⚙️] on all 22 screens | 5 | Frontend | None |
| **23.4** | G-23: Navigation shell — sidebar → bottom tabs | 5 | Frontend | G-10 |
| **23.5** | B-BUG-41..46: Dashboard bugs (engine field, error banner, color mapping, wording) | 3 | Frontend | None |
| **23.6** | B-BUG-48: Standardize diagnosis-result button sizes | 1 | Frontend | G-10 |
| **23.7** | B-BUG-14,18,17: Diagnosis chips + back nav + avatar fixes | 4 | Frontend | None |

**Sprint 23: 26 SP | Duration: ~10 дней | Risk: LOW (UI changes, no backend)**

---

### Sprint 24 — API Completeness (CRITICAL + HIGH)

| # | Задача | SP | Тип | Зависимости |
|---|--------|:--:|-----|------------|
| **24.1** | G-09: Diagnosis follow-up + regenerate endpoints | 5 | Backend | None |
| **24.2** | G-13: Analytics endpoints (dashboard stats, usage) | 5 | Backend | None |
| **24.3** | G-11: Notification system — table + API | 8 | Full-Stack | None |
| **24.4** | G-12: Offline mode — data scope + sync API | 5 | Full-Stack | None |
| **24.5** | G-25: Refactor duplicated JWT decoding | 3 | Refactor | None |

**Sprint 24: 26 SP | Duration: ~10 дней | Risk: MEDIUM (new architecture decisions)**

---

### Sprint 25 — Quality & Traceability (HIGH + MEDIUM)

| # | Задача | SP | Тип | Зависимости |
|---|--------|:--:|-----|------------|
| **25.1** | G-14: Backend tests for 4 routers (cars, diagnosis, techcards, parts) | 8 | QA | None |
| **25.2** | G-17: RTM spec file linking + task traceability | 2 | Docs | None |
| **25.3** | G-12: Offline sync frontend (IndexedDB + Service Worker) | 5 | Frontend | G-24.4 |
| **25.4** | G-23: Navigation shell polish (responsive, ARIA) | 3 | Frontend | G-23.4 |
| **25.5** | Integration testing (cross-platform) | 5 | QA | All above |
| **25.6** | Pre-production audit + final gap check | 3 | QA | All above |

**Sprint 25: 26 SP | Duration: ~10 дней | Risk: LOW (testing + polish)**

---

## ЧАСТЬ 3: ЗАВИСИМОСТИ И КРИТИЧЕСКИЙ ПУТЬ

```
Sprint 21 (Foundation)
    │
    ├── G-01 (State Machines) ──┐
    ├── G-03 (is_primary) ──────┼──→ Sprint 22 (Feature Gap Fill)
    ├── G-02 (Cart cleanup) ────┤         │
    └── B-BUG-47 (Diagnosis input) ──┘         │
                                               ├── G-04 (Shop) ────→ Sprint 25 (QA)
                                               │                  │
Sprint 23 (UI) ◄───────────────────────────────┤                  │
    │                                          │                  │
    ├── G-05 (Review modal) ───────────────────┘                  │
    ├── G-10 (Support button) ────────────────────────────────────┤
    └── G-23 (Bottom tabs) ───────────────────────────────────────┤
                                                                  │
Sprint 24 (API Completeness) ◄────────────────────────────────────┘
    │
    ├── G-09 (Diagnosis endpoints) ──┐
    ├── G-11 (Notifications) ────────┤
    └── G-12 (Offline sync) ─────────┘
```

**Критический путь:** Sprint 21 → Sprint 22 → Sprint 24 → Sprint 25 (26 SP per sprint, linear dependency)
**Параллельный путь:** Sprint 23 (UI) can run in parallel with Sprint 22

---

## ЧАСТЬ 4: РИСКИ И MITIGATION

| # | Риск | Impact | Mitigation |
|---|------|:------:|-----------|
| **R-1** | G-04 (Shop) requires business decisions (stores model, pricing) | Medium | PO decision required before Sprint 22 |
| **R-2** | G-08 (OAuth) requires external credentials (Google Cloud, Apple Dev) | Medium | Request credentials Sprint 21 (parallel) |
| **R-3** | G-10 (Support button on 22 screens) could introduce regressions | Low | Component-based approach, test 1 screen first |
| **R-4** | G-23 (Navigation change) affects ALL screens | High | Phase into Sprint 23, batch test |
| **R-5** | Sprint 21 spec changes affect Designer Agent handoff | Medium | Freeze specs after Sprint 21, notify all agents |

---

## ЧАСТЬ 5: ДОПОЛНИТЕЛЬНЫЕ ОТКРЫТЫЕ БАГИ (B-BUG-41..48)

| Bug | Sprint | SP | Примечание |
|-----|:------:|:--:|-----------|
| B-BUG-41: Missing engine field | 23 | 1 | Mock data fix |
| B-BUG-42: No error banner | 23 | 1 | FE error state |
| B-BUG-43: viewDiagnosis wrong nav | 23 | 1 | Router fix |
| B-BUG-44: Confidence color mapping | 23 | 1 | CSS fix |
| B-BUG-45: Missing section title | 23 | 1 | Text fix |
| B-BUG-46: Wording mismatch | 23 | 1 | Text fix |
| B-BUG-47: Diagnosis input rewrite | 21 | 5 | G-24 mapped |
| B-BUG-48: Button sizes | 23 | 1 | CSS fix |

**Total bugs: 13 SP (included in sprint estimates)**

---

*Автор: Architect Agent (AI)*
*Дата: 2026-11-13*
*Связанные: PROJECT-AUDIT-2026-11-13.md, BUG-TRACKER.md, open-spec.json, specs/data-model/03-State-Machines.md*

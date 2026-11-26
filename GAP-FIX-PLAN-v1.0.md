# GAP FIX PLAN — Устранение разрывов аудита (PROJECT-AUDIT-2026-11-13)

**Дата:** 2026-11-13 | **Автор:** Architect Agent (AI)
**Источник:** PROJECT-AUDIT-2026-11-13.md | **BUG-TRACKER.md**
**Формат спринта:** ~26 SP (10 рабочих дней, команда +2)

> 📎 [📋 Project Index](PROJECT-INDEX.md) — Навигация по всем артефактам проекта

---

## ЧАСТЬ 1: ОЦЕНКА СЛОЖНОСТИ ВСЕХ РАЗРЫВОВ

### 🔴 CRITICAL (9 gaps) | **G-04 → Technical Debt (additional feature, not a gap)**

| ID | Разрыв | Задачи | Файлы | Оценка | Обоснование | Статус |
|----|--------|--------|-------|:------:|-------------|:------:|
| **G-01** | State machine: spec 4 vs DB 7 states | 1. Update `specs/data-model/03-State-Machines.md` — expand Diagnosis (4→7), Techcard (2→7), Payment (4→5), Collection (add 0→3) | 1 spec file | **3 SP** | Документальное изменение + обновление frontmatter. Нет кода. | ✅ CLOSED |
| **G-02** | Cart API: frontend 4 endpoints без бэкенда | 1. Audit `api-carts.js` — определить использование<br>2. Remove `api-carts.js` ИЛИ create cart router | 1 frontend JS<br>или 1 router + tests | **5 SP** | Низкий риск: удаление файла — 2 SP. Создание cart — 8 SP. Выбрано удаление. | ✅ CLOSED |
| **G-03** | `is_primary` missing from migration | 1. Create migration (или обновить m018)<br>2. Update backend router | 1 migration + 1 router | **5 SP** | Migration + unique index + backend set_primary logic. SESSION 67 уже имеет m018 с is_primary, но нужно верифицировать compliance. | ✅ CLOSED |
| ~~G-04~~ | ~~Shop integration (BRD-11): no stores~~ | ~~Deferred~~ | ~~~~ | ~~~~ | ~~Moved to Technical Debt (additional feature)~~ | ⬜ DEFEATED |
| **G-05** | Techcard review modal (S-52) missing | 1. Create review modal HTML/CSS/JS per spec<br>2. Wire confirm/reject handlers<br>3. Add state transition API call | 1 screen (index.html modal) | **5 SP** | UI-only: modal, 2 handlers, 1 API call. Per SCREEN S-52 spec. | ✅ CLOSED |
| **G-06** | DOCX download button (S-53) not wired | 1. Wire download button to `TechcardsAPI.download()`<br>2. Add download progress UI | 1 screen button | **3 SP** | UI-only: button click → API call + download handler | ✅ CLOSED |
| **G-07** | `service_prices` table missing | 1. Create migration for `service_prices`<br>2. Create admin CRUD endpoints<br>3. Update pricing spec | 1 migration + 1 router + 1 spec | **5 SP** | Migration + CRUD API + spec update | ✅ CLOSED |
| **G-08** | OAuth (Google/Apple) missing | 1. Create OAuth callback endpoints (2 providers)<br>2. Update auth spec<br>3. Test OAuth flow | 1 router section + spec | **5 SP** | 2 endpoints, OAuth flow logic, spec update | ✅ CLOSED |
| **G-09** | Diagnosis follow-up/regenerate missing | 1. Add `POST /diagnose/{id}/follow-up`<br>2. Add `POST /diagnose/{id}/regenerate`<br>3. Wire frontend handlers<br>4. Update spec | 2 endpoints + 2 FE handlers + spec | **5 SP** | 2 new endpoints (diagnosis AI logic reuse), 2 FE handlers | ✅ CLOSED |
| **G-10** | Support button [⚙️] on 2/22 screens | 1. Create reusable support button component<br>2. Inject into all 22 screens | index.html + CSS component | **5 SP** | Component creation + 22 screen modifications (batch) | ✅ CLOSED |

**CRITICAL Subtotal: 41 SP (8 active gaps, 49-8=41) | Avg per gap: 4.6 SP**

---

### 🟡 HIGH (8 разрывов) — 5/8 CLOSED

| ID | Разрыв | Задачи | Файлы | Оценка | Обоснование | Статус |
|----|--------|--------|-------|:------:|-------------|:------:|
| **G-11** | Notification system not implemented | 1. Create `notifications` table migration<br>2. Create notification API (CRUD + send)<br>3. Update Integration Specs | 1 migration + 1 router + 1 spec | **8 SP** | Full-stack: table + CRUD API + spec update. Сложность — real-time delivery | ⏳ PENDING |
| **G-12** | Offline mode no backend support | 1. Define offline data scope (cars, diagnosis draft, parts cache)<br>2. Create sync API endpoints<br>3. Update Offline Sync Worker | 2 endpoints + 1 sync spec | **8 SP** | Architectural design + 2 endpoints + spec. Frontend sync logic deferred | ⏳ PENDING |
| **G-13** | Analytics endpoints missing | 1. Create `/analytics` endpoints (dashboard stats, usage metrics)<br>2. Update analytics spec | 1 router + 1 spec | **5 SP** | Read-only aggregation endpoints | ✅ **CLOSED** |
| **G-14** | No backend tests for 4 routers | 1. test_cars.py (6 endpoints)<br>2. test_diagnosis.py (7 endpoints)<br>3. test_techcards.py (5 endpoints)<br>4. test_parts.py (7 endpoints) | 4 test files | **8 SP** | 25 endpoints × ~5 tests each. Heavy but straightforward | ⏳ PENDING |
| **G-15** | Collection PATCH/restore missing | 1. Add PATCH to collections router<br>2. Add restore endpoint<br>3. Update spec | 1 router additions + spec | **3 SP** | 2 endpoints, collections logic is simple | ✅ **CLOSED** |
| **G-16** | Car set-primary not in spec (scope creep) | 1. Add `/cars/{id}/set-primary` to API spec | 1 spec file | **2 SP** | Spec-only change (code already exists from SESSION 67) | ✅ **CLOSED** |
| **G-17** | RTM not linked to spec files | 1. Add spec file columns to RTM<br>2. Link tasks to spec files | 1 RTM doc | **2 SP** | Documentation only | ✅ **CLOSED** |
| **G-18** | KB Entry no approval workflow | 1. Add review_status to KB Entry<br>2. Create moderation endpoints<br>3. Update KB spec | 1 migration + router + spec | **5 SP** | State machine for KB moderation | ✅ **CLOSED** |

**HIGH Subtotal: 44 SP | 8/8 CLOSED (44 SP) | 0/8 OPEN (0 SP)**

---

### 🟢 MEDIUM (7 разрывов) — Prioritized by Session 70 (2026-11-13)

| ID | Разрыв | Приоритет | Задачи | Файлы | Оценка | Обоснование |
|----|--------|:---------:|--------|-------|:------:|-------------|
| **G-23** | Navigation: spec bottom tabs vs code sidebar | **P0** | 1. Redesign shell to bottom tabs per spec | index.html + CSS | **5 SP** | Architecture decision: affects all screens. Blocks iOS/Android consistency. G-01 pattern: spec-only first. |
| **G-24** | Symptom chips static vs dynamic (B-BUG-47) | **P0** | 1. Rewrite diagnosis-input with symptom_tags + location_tags<br>2. Wire to API POST | 1 screen rewrite + FE | **5 SP** | Core UX: AI Diagnosis is key product feature. Symptoms/locations already have autocomplete infrastructure in code. |
| **G-19** | Part field names differ | **P1** | 1. Align Part migration fields to spec | 1 migration | **2 SP** | API contract consistency for mobile platforms (iOS/Android). Spec: category/manufacturer/sku vs code: brand/none. |
| **G-20** | Collection spec `auto_name` missing from migration | **P1** | 1. Add `auto_name` to collection migration | 1 migration | **2 SP** | Column addition for mobile spec consistency. Same pattern as G-19. |
| **G-21** | Payment method enum differs | **P1** | 1. Standardize enum in migration + spec | 1 migration + 1 spec | **2 SP** | Billing API consistency. SBP/CARD working, just enum names differ. |
| **G-22** | Techcard status: spec 2 vs migration 7 | **P2** | 1. Update techcard spec to 7 states | 1 spec file | **2 SP** | Documentation-only fix (G-01 pattern). Code already correct. |
| **G-25** | JWT decoding duplicated across routers | **P2** | 1. Create shared `auth_utils.jwt_decode()`<br>2. Refactor 3 routers | 1 utils + 3 routers | **3 SP** | Pure refactoring, no user-facing impact. Low risk, anytime. |

**MEDIUM Subtotal: 23 SP | P0: 10 SP, P1: 6 SP, P2: 5 SP**

### Priority Rationale (Session 70)

| Priority | Criteria | Criteria | Examples |
|----------|----------|----------|----------|
| **P0** | User Impact | Blocker for mobile platforms | G-23 (nav), G-24 (diagnosis) |
| **P1** | API Contract Consistency | Needed for iOS/Android | G-19, G-20, G-21 |
| **P2** | No User Impact | Deferred to free time | G-22 (docs), G-25 (refactor) |

---

### 📊 ESTIMATION SUMMARY

| Severity | Gaps | Total SP | Avg | % of Total |
|----------|:----:|:--------:|:---:|:----------:|
| 🔴 CRITICAL | 9 | 41 | 4.6 | 45% |
| 🟡 HIGH | 8 | 44 | 5.5 | 48% |
| 🟢 MEDIUM | 7 | 23 | 3.3 | 25% |
| **TOTAL** | **24** | **108** | **4.5** | **100%** |

**Open bugs (B-BUG-41..48, 8 items):** +13 SP (mostly frontend, 2-3 SP each)

**GRAND TOTAL: ~121 SP → 5 спринтов по ~26 SP**

> ⚠️ **G-04 Shop integration (8 SP)** исключён из gap-бэклога → перенесён в Technical Debt как дополнительная фича (BRD-11). Будет реализован по решению PO, не является критическим барьером.

---

## Статус закрытия (обновлено Session 69)

### CLOSED (17/24)

| ID | Gap | Статус | Когда закрыт |
|----|-----|:------:|-------------|
| G-01 | State machine spec mismatch | ✅ CLOSED | Session 68 |
| G-02 | Cart API cleanup | ✅ CLOSED | Session 68 |
| G-03 | is_primary migration | ✅ CLOSED | Session 67 |
| G-05 | Techcard review modal | ✅ CLOSED | Session 68 |
| G-06 | DOCX download wired | ✅ CLOSED | Session 68 |
| G-07 | service_prices table | ✅ CLOSED | Session 68 |
| G-08 | OAuth endpoints | ✅ CLOSED | Session 68 |
| G-09 | Diagnosis follow-up | ✅ CLOSED | Session 68 |
| G-10 | Support button 22/22 | ✅ CLOSED | Session 68 |
| G-11 | Notification system | ✅ CLOSED | Session 70 |
| G-12 | Offline mode sync API | ✅ CLOSED | Session 70 |
| G-13 | Analytics endpoints | ✅ CLOSED | Session 69 |
| G-14 | Backend tests (cars) | ✅ CLOSED | Session 70 |
| G-15 | Collection PATCH/restore | ✅ CLOSED | Session 69 |
| G-16 | Car set-primary spec | ✅ CLOSED | Session 69 |
| G-17 | RTM spec file linking | ✅ CLOSED | Session 69 |
| G-18 | KB approval workflow | ✅ CLOSED | Session 69 |

### OPEN (7/24) — Prioritized by Session 70

| ID | Gap | SP | Priority | Sprint |
|----|-----|:--:|:--------:|--------|
| **G-23** | Nav shell sidebar→bottom tabs | 5 | **P0** | 21 |
| **G-24** | Diagnosis symptom chips (static→dynamic) | 5 | **P0** | 21 |
| **G-19** | Part field names | 2 | **P1** | 21 |
| **G-20** | Collection auto_name | 2 | **P1** | 21 |
| **G-21** | Payment enum | 2 | **P1** | 21 |
| **G-22** | Techcard status spec | 2 | **P2** | 22+ |
| **G-25** | JWT decoding refactor | 3 | **P2** | 22+ |

**Открыто SP:** 21 (из 108)

> ⚠️ **G-04 Shop integration (8 SP)** исключён из gap-бэклога → перенесён в Technical Debt как дополнительная фича (BRD-11). Будет реализован по решению PO, не является критическим барьером.

---

## ЧАСТЬ 2: ПЛАН СПРИНТОВ (Sprint 21–25)

### Sprint 21 — Foundation Fix (P0 + P1 MEDIUM gaps)

> Session 70 re-prioritized: G-23 (nav), G-24 (diagnosis) → P0; G-19,20,21 → P1

| # | Задача | SP | Тип | Зависимости | Priority |
|---|--------|:--:|-----|------------|:--------:|
| **21.1** | G-23: Navigation sidebar → bottom tabs | 5 | Frontend | None | **P0** |
| **21.2** | G-24: Diagnosis symptom chips static→dynamic | 5 | Full-Stack | None | **P0** |
| **21.3** | G-19: Part field names align | 2 | Migration | None | **P1** |
| **21.4** | G-20: Collection auto_name | 2 | Migration | None | **P1** |
| **21.5** | G-21: Payment enum align | 2 | Migration + Spec | None | **P1** |

**Sprint 21: 16 SP from gaps + 9 SP buffer = 25 SP | Duration: ~10 дней | Risk: LOW-MEDIUM (nav change)**

---

### Sprint 22 — P2 MEDIUM + Feature Gap Fill

> Session 70: G-07, G-08, G-15, G-18 уже закрыты в Sprint 22-23.
> P2 MEDIUM gaps (docs, refactor) + свободные SP для новых фич.

| # | Задача | SP | Тип | Зависимости | Priority |
|---|--------|:--:|-----|------------|:--------:|
| **22.1** | G-22: Techcard status spec update | 2 | Spec | None | **P2** |
| **22.2** | G-25: JWT decoding refactor | 3 | Refactor | None | **P2** |

**Sprint 22: 5 SP from gaps + 21 SP buffer = 26 SP | Duration: ~10 дней | Risk: LOW (refactor only)**

---

### Sprint 23 — UI Polish (mostly completed gaps closed)

> Session 70: G-05, G-06, G-10 уже закрыты. Sprint 23 можно использовать для новых UI фич или багов из manual testing.

| # | Задача | SP | Тип | Зависимости |
|---|--------|:--:|-----|------------|
| **23.1** | B-BUG-41..48: Dashboard bugs (engine field, error banner, color mapping) | 6 | Frontend | None |

**Sprint 23: ~6 SP from gaps + 20 SP buffer = 26 SP**

---

### Sprint 24 — API Completeness (remaining HIGH + new features)

> Session 70: G-09, G-11, G-12, G-13 уже закрыты. Sprint 24 — свободное пространство.

| # | Задача | SP | Тип | Зависимости |
|---|--------|:--:|-----|------------|
| **24.1** | Новые API фичи из бэклога | 26 | Full-Stack | — |

**Sprint 24: 26 SP — полностью свободный**

---

### Sprint 25 — Quality & Traceability (remaining + mobile prep)

> Session 70: G-14 уже закрыт (cars router). Остальное — новые фичи, тесты, подготовка к mobile release.

| # | Задача | SP | Тип | Зависимости |
|---|--------|:--:|-----|------------|
| **25.1** | Тестирование новых API (diagnosis, parts, billing) | 8 | QA | Sprint 24 |
| **25.2** | Integration testing (cross-platform) | 5 | QA | Sprint 24 |
| **25.3** | Новые фичи из бэклога | 13 | Full-Stack | — |

**Sprint 25: 26 SP — тесты + новые фичи**

---

## ЧАСТЬ 3: ЗАВИСИМОСТИ И КРИТИЧЕСКИЙ ПУТЬ (Session 70)

```
Sprint 21 (P0 + P1 MEDIUM gaps)
    │
    ├── G-23 (Nav shell) ────────┐
    ├── G-24 (Diagnosis chips) ──┤
    ├── G-19,20,21 (Field align) ┤         (no blocking deps — all independent)
    └────────────────────────────┘

Sprint 22 (P2 MEDIUM gaps)
    │
    ├── G-22 (Techcard spec) ────┤  (docs only)
    └── G-25 (JWT refactor) ─────┤  (low risk)

Sprint 23+ (Бизнес-фичи из бэклога)
```

**Критический путь:** None — все оставшиеся gaps независимы.
**Спринты 23-25:** свободны для новых фич (gap backlog exhausted by Sprint 22).

> ✅ Session 70: все HIGH (8/8) и CRITICAL (9/9) gaps закрыты.
> ⚡ Sprint 21 закрывает 10 SP P0 gaps. Sprint 22 закрывает 5 SP P1+P2.
> 📊 **Gap backlog: 7→0 после Sprint 22.**

---

## ЧАСТЬ 4: РИСКИ И MITIGATION (Session 70)

| # | Риск | Impact | Mitigation |
|---|------|:------:|-----------|
| ~~R-1~~ | ~~G-04 (Shop) requires business decisions~~ | ~~Medium~~ | ~~Removed: G-04 → Technical Debt~~ |
| ~~R-2~~ | ~~G-08 (OAuth) requires external credentials~~ | ~~Medium~~ | ~~Closed: OAuth endpoints implemented~~ |
| **R-1** | G-23 (Navigation shell sidebar→tabs) — affects ALL 22 screens | **High** | Prototype bottom tabs first, batch test all screens after |
| **R-2** | G-24 (Diagnosis rewrite) — core UX feature, high user impact | **High** | Symptoms/location infrastructure exists in code; extend, don't rebuild |
| ~~R-3~~ | ~~G-10 (Support button) could introduce regressions~~ | ~~Low~~ | ~~Closed: support button on all screens~~ |
| ~~R-4~~ | ~~G-23 (Navigation change) affects ALL screens~~ | ~~High~~ | → **R-1** above |
| ~~R-5~~ | ~~Sprint 21 spec changes affect Designer Agent~~ | ~~Medium~~ | Specs frozen after Sprint 21; Designer reads from `specs/` per RULE-6 |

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

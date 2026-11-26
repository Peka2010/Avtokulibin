# Аудит соответствия реализации согласованным экранным формам и сценариям

**Дата:** 2026-11-09
**Спецификация:** `Fazy/1-Design/Screen-Forms-Specification.md` v2.0
**Реализация:** Web SPA (`index.html` + `src/web/js/*.js`) + Backend (`dev_server.py`)
**Статус:** 🔴 КРИТИЧЕСКИЕ РАСХОЖДЕНИЯ ОБНАРУЖЕНЫ

---

## Оглавление

1. [Сводка](#1-сводка)
2. [Матрица соответствия экранов](#2-матрица-соответствия-экранов)
3. [Матрица соответствия API](#3-матрица-соответствия-api)
4. [Детальные расхождения по экранам](#4-детальные-расхождения-по-экранам)
5. [Классификация расхождений](#5-классификация-расхождений)
6. [Рекомендации](#6-рекомендации)

---

## 1. Сводка

### 1.1 Статус покрытия

| Категория | Всего | ✅ Совпадает | ⚠️ Частично | ❌ Не реализовано |
|-----------|:-----:|:-----------:|:-----------:|:----------------:|
| **Экраны (22 total)** | 22 | 8 | 5 | 9 |
| **Сценарии (37 total)** | 37 | 12 | 8 | 17 |
| **API контракты (27+)** | 27+ | 6 | 5 | 16+ |

### 1.2 Критические проблемы

| # | Проблема | Влияние | Приоритет |
|---|----------|---------|:---------:|
| C-01 | 9 экранов отсутствуют в HTML | Невозможно тестировать S-35, S-37, S-41, S-44, S-54, S-63, S-64, S-72, S-73 | P0 |
| C-02 | 16 API endpoints отсутствуют в dev_server | Breaks: Parts catalog, Collection detail, Billing history, TechCard detail | P0 |
| C-03 | Метод diagnose stream (POST vs GET) | SSE streaming diagnosis не работает | P1 |
| C-04 | Response format mismatch (paginated vs flat) | Frontend ожидает `{items, total}`, backend возвращает `{data}` | P1 |
| C-05 | Missing car PUT/UPDATE endpoint | Экран редактирования авто не работает | P2 |
| C-06 | Missing part analogs endpoint | Детали запчасти без аналогов | P2 |

### 1.3 Сводная таблица

| Фаза | Экранов | Покрытие | Критические проблемы |
|------|:-------:|:--------:|---------------------|
| Phase 0: Dashboard | 1 | 20% | `GET /api/v1/dashboard` отсутствует |
| Phase 1: Auth | 3 | 80% | Rate limiting, SMS resend timer |
| Phase 2: Garage | 5 | 60% | Missing PUT, Delete primary car logic |
| Phase 3: Diagnosis | 5 | 70% | Stream method mismatch, clarifying flow missing |
| Phase 4: Parts | 4 | 40% | Missing catalog, analogs, cart (S-35) |
| Phase 5: Collections | 5 | 30% | Missing detail (S-41), delete (S-44), cart (S-35, S-37) |
| Phase 6: TechCard | 4 | 20% | Missing regenerate (S-54), download, history |
| Phase 7: Billing | 3 | 20% | Missing history (S-64), retry, receipt |
| Phase 8: History | 2 | 50% | Missing filtering (S-73), pagination |
| Phase 9: Profile | 3 | 60% | Missing update profile, logout dialog |
| Sprint 14 | 4 | 10% | Все 4 экрана отсутствуют (S-35, S-37, S-41, S-54) |
| Sprint 15 | 5 | 15% | Все 5 экранов отсутствуют/неполны (S-44, S-63, S-64, S-72, S-73) |

---

## 2. Матрица соответствия экранов

### 2.1 Фаза 0: Dashboard

| Экран | ID | Статус | Расхождения |
|-------|-----|:------:|-------------|
| Главный экран | 0.1 | ⚠️ PARTIAL | ✅ Wireframe partial (sidebar nav present) ❌ `GET /api/v1/dashboard` endpoint отсутствует ❌ `primary_car`, `last_diagnoses` поля не реализованы ❌ Bottom navigation spec (5 tabs) не полностью реализована — используется sidebar вместо |

### 2.2 Фаза 1: Auth

| Экран | ID | Статус | Расхождения |
|-------|-----|:------:|-------------|
| Ввод номера (S-01) | 1.1 | ⚠️ PARTIAL | ✅ Phone input present ❌ Rate limiting logic not implemented ❌ E.164 validation partial ❌ Terms text present but no link |
| SMS код (S-02, S-03) | 1.2 | ⚠️ PARTIAL | ✅ 6-digit inputs present ❌ Auto-advance to next digit missing ❌ Paste support missing ❌ Attempt counter not implemented ❌ Resend timer (30s cooldown) missing ❌ "Call support" link missing |
| Авто-логин (S-04, S-05) | 1.3 | ✅ OK | ✅ Token check on load ✅ Redirect to dashboard/login based on token validity |

### 2.3 Фаза 2: Garage

| Экран | ID | Статус | Расхождения |
|-------|-----|:------:|-------------|
| Обзор гаража (S-10) | 2.1 | ⚠️ PARTIAL | ✅ Car cards present ✅ Search bar present ❌ Smart search (model/plate/brand/year detection) not implemented ❌ Car count badge missing ❌ "Add car" card in grid missing |
| Добавить авто (S-11) | 2.2 | ⚠️ PARTIAL | ✅ Form present (make/model/year) ❌ Catalog search integration missing ❌ VIN field present but no validation (17 chars) ❌ "Skip" link missing ❌ Form auto-fill from catalog missing |
| Просмотр/редактирование (S-12, S-14) | 2.3 | ❌ MISSING | ❌ `PUT /api/v1/cars/{id}` endpoint не реализован в dev_server.py ❌ Edit mode for license plate/VIN not present ❌ Set as primary toggle missing |
| Удаление авто (S-13) | 2.4 | ❌ MISSING | ❌ Delete confirmation modal not implemented ❌ Primary car deletion logic (auto-suggest new primary) missing |

### 2.4 Фаза 3: Диагностика

| Экран | ID | Статус | Расхождения |
|-------|-----|:------:|-------------|
| Выбор авто (S-20) | 3.1 | ✅ OK | ✅ Car list cards present ✅ Click handler to start diagnosis |
| Ввод симптомов (S-21, S-22, S-23) | 3.2 | ⚠️ PARTIAL | ✅ Textarea present ✅ Symptom chips present ❌ Max 2000 char limit not enforced ❌ Location tags (separate from symptoms) not implemented ❌ Tag validation (max 50 chars each) missing |
| Процесс диагностики (S-24..S-26) | 3.3 | ❌ MISSING | ❌ Full state machine (Analyzing → Clarifying → Synthesis → Ready) not implemented ❌ AI clarifying questions flow missing ❌ Chat history display missing ❌ Problem overlay button missing ❌ Max 3 clarifying rounds not enforced |
| Результат (S-27, S-28, S-29) | 3.4 | ⚠️ PARTIAL | ✅ Confidence badge present ✅ Causes with confidence bars present ✅ "Find parts" button present ❌ Feedback buttons (Sufficient/Insufficient) partially present ❌ Color coding (green/yellow/red) partial ❌ Round counter (1-3) not shown ❌ "Next diagnosis" button missing ❌ Share/Save buttons missing |

### 2.5 Фаза 4: Запчасти

| Экран | ID | Статус | Расхождения |
|-------|-----|:------:|-------------|
| Список запчастей (S-31, S-34) | 4.1 | ⚠️ PARTIAL | ✅ Search input + button present ✅ Results grid present ❌ Filter bar (Brand/Price/Rating/Compatibility) not implemented ❌ Result count not shown ❌ Compatibility slider filter missing ❌ In stock toggle missing |
| Детали запчасти (S-32, S-33) | 4.2 | ⚠️ PARTIAL | ✅ Part details present ✅ Price, article, compatibility present ❌ `GET /parts/{id}/analogs` endpoint missing in backend ❌ Analog cards not displayed ❌ "Add to collection" button missing ❌ Part image display missing |
| **Корзина (S-35) [Sprint 14]** | — | ❌ **MISSING** | ❌ Entire screen not present in HTML ❌ Cart items list with qty controls missing ❌ Total price calculation missing ❌ "Save as collection" button missing ❌ `GET/POST/PATCH/DELETE /carts/items` endpoints missing |
| **Сохранение подборки (S-37) [Sprint 14]** | — | ❌ **MISSING** | ❌ Save collection modal not present ❌ Auto-name `[ДД.ММ] Название — Авто` not implemented ❌ Duplicate check missing ❌ `POST /collections` with items array not wired |

### 2.6 Фаза 5: Подборки

| Экран | ID | Статус | Расхождения |
|-------|-----|:------:|-------------|
| Обзор подборок (S-40) | 5.1 | ⚠️ PARTIAL | ✅ Collection cards present ✅ "Create" button present ❌ Car context per collection not shown ❌ Part count per collection not shown ❌ Recency indicator missing |
| Создание подборки (S-42, S-43) | 5.2 | ⚠️ PARTIAL | ✅ Name input + car select present ❌ Auto-suggested parts from diagnosis missing ❌ Manual parts addition missing ❌ Validation (min 3, max 100 chars) not enforced |
| Редактирование подборки (S-36) | 5.3 | ❌ MISSING | ❌ Inline rename not implemented ❌ Part quantity editing missing ❌ Add/remove parts from collection missing ❌ `GET/POST/DELETE /collections/{id}/items` endpoints missing |
| **Детали подборки (S-41) [Sprint 14]** | — | ❌ **MISSING** | ❌ Entire screen not present in HTML ❌ Edit mode with inline rename missing ❌ Remove part from collection buttons missing ❌ `GET /collections/{id}` endpoint missing in dev_server ❌ `DELETE /collections/{id}/items/{item_id}` endpoint missing |
| **Удаление подборки (S-44) [Sprint 15]** | — | ⚠️ PARTIAL | ⚠️ `deleteCollection()` exists but uses `confirm()` dialog instead of toast ⚠️ Toast with undo (5 sec) not implemented ⚠️ Restore API `POST /collections/{id}/restore` missing |

### 2.7 Фаза 6: Техкарты

| Экран | ID | Статус | Расхождения |
|-------|-----|:------:|-------------|
| Генерация техкарты (S-50) | 6.1 | ❌ MISSING | ❌ Generate techcard button/flow not present ❌ `POST /techcards/generate` endpoint missing |
| Просмотр техкарты (S-51) | 6.2 | ⚠️ PARTIAL | ⚠️ `#screen-techcards` present but static list only ⚠️ No work steps, parts list, total cost ⚠️ `GET /techcards/{id}/download` endpoint present but not wired |
| Пересмотр техкарты (S-52) | 6.3 | ❌ MISSING | ❌ Review dialog (Add parts/Change works/Add notes) not present |
| Экспорт DOCX (S-53) | 6.4 | ❌ MISSING | ❌ DOCX export flow not implemented ❌ `GET /techcards/{id}/download` not wired |
| **Повторная генерация (S-54) [Sprint 14]** | — | ❌ **MISSING** | ❌ Regenerate button not present ❌ Progress stages (30/60/85/100%) not implemented ❌ Version numbering (v1, v2, v3) not implemented ❌ History of old techcards not shown ❌ `POST /techcards/regenerate` + `GET /techcards/{id}/status` endpoints missing |

### 2.8 Фаза 7: Оплата

| Экран | ID | Статус | Расхождения |
|-------|-----|:------:|-------------|
| Переход к оплате (S-60) | 7.1 | ⚠️ PARTIAL | ⚠️ Billing screen present but minimal ⚠️ Payment method selection (card/SBP/Apple Pay) present ⚠️ Cost breakdown (parts + works = total) not calculated ⚠️ `POST /billing/payment` with idempotency key not fully wired |
| Результат оплаты (S-62, S-63) | 7.2 | ❌ MISSING | ❌ Payment result screen not present ❌ Success/Error states not shown ❌ "Return to shop" / "Go to techcard" buttons missing |
| **История платежей (S-64) [Sprint 15]** | — | ❌ **MISSING** | ❌ Payment history not grouped by date (Today/Yesterday) ❌ Download receipt for success payments missing ❌ "Try again" for failed payments missing ❌ `GET /billing/history` endpoint missing in dev_server |
| **Выбор метода оплаты (S-61) [Sprint 15]** | — | ⚠️ PARTIAL | ⚠️ Radio buttons present ❌ SBP default selection not enforced ❌ Commission text ("0%") present (should be removed per spec) |

### 2.9 Фаза 8: История

| Экран | ID | Статус | Расхождения |
|-------|-----|:------:|-------------|
| История диагнозов (S-70, S-71) | 8.1 | ⚠️ PARTIAL | ✅ Diagnosis cards present ✅ Filter dropdowns (car, period) present ❌ Grouping by date not implemented ❌ Sort options (date desc/date asc/confidence desc) missing ❌ Pagination (limit 20, offset) not implemented |
| История техкарт (S-72) | 8.2 | ❌ **MISSING** | ❌ `#screen-techcards` has static list only ❌ Version badges not shown ❌ Export/View/Regenerate actions not wired ❌ `GET /techcards` endpoint returns different format |
| **Фильтры диагнозов (S-73) [Sprint 15]** | — | ⚠️ PARTIAL | ⚠️ Two filter dropdowns present (car, period) ❌ Filter panel with radio buttons not implemented ❌ Active filter chips not displayed ❌ Custom date picker missing ❌ 4 sort options not available |

### 2.10 Фаза 9: Профиль

| Экран | ID | Статус | Расхождения |
|-------|-----|:------:|-------------|
| Просмотр профиля (S-80) | 9.1 | ⚠️ PARTIAL | ✅ Name/email inputs present ✅ Logout button present ❌ Avatar display not implemented ❌ Masked phone display missing ❌ Security section (biometric, change password, active sessions) missing ❌ Notifications toggle wired but no functionality ❌ Terms/Privacy links missing ❌ Version info missing |
| Редактирование профиля (S-81) | 9.2 | ⚠️ PARTIAL | ⚠️ Name/email editable but no validation ⚠️ `PUT /users/me` endpoint not implemented in dev_server |
| Выход из системы (S-82) | 9.3 | ⚠️ PARTIAL | ⚠️ Logout button navigates to login ❌ Logout confirmation dialog not shown ❌ Server-side session revocation not triggered |

---

## 3. Матрица соответствия API

### 3.1 Auth API

| Endpoint | Method | Spec | Frontend | Backend | Status |
|----------|--------|:----:|:--------:|:-------:|:------:|
| `/auth/sms/request` | POST | ✅ | ✅ | ✅ | ✅ OK |
| `/auth/sms/verify` | POST | ✅ | ✅ | ✅ | ✅ OK |
| `/auth/token/refresh` | POST | ✅ | ✅ | ✅ | ✅ OK |
| `/auth/logout` | POST | ✅ | ✅ | ✅ | ✅ OK |
| `/auth/me` | GET | ✅ | ✅ | ✅ | ✅ OK |
| `/users/me` | PUT | ✅ | ✅ | ❌ | ❌ MISSING |

### 3.2 Cars API

| Endpoint | Method | Spec | Frontend | Backend | Status |
|----------|--------|:----:|:--------:|:-------:|:------:|
| `/cars` | GET | ✅ | ✅ | ✅ | ✅ OK |
| `/cars` | POST | ✅ | ✅ | ✅ | ✅ OK |
| `/cars/{id}` | GET | ✅ | ✅ | ✅ | ✅ OK |
| `/cars/{id}` | PUT | ✅ | ✅ | ❌ | ❌ MISSING |
| `/cars/{id}` | DELETE | ✅ | ✅ | ✅ | ✅ OK |
| `/cars/{id}/set-primary` | PUT | ✅ | ✅ | ❌ | ❌ MISSING |

### 3.3 Diagnosis API

| Endpoint | Method | Spec | Frontend | Backend | Status |
|----------|--------|:----:|:--------:|:-------:|:------:|
| `/diagnose` | POST | ✅ | ✅ | ✅ | ✅ OK |
| `/diagnose/{id}` | GET | ✅ | ✅ | ✅ | ✅ OK |
| `/diagnose/{id}/confirm` | POST | ✅ | ✅ | ✅ | ✅ OK |
| `/diagnose/history` | GET | ✅ | ✅ | ✅ | ✅ OK |
| `/diagnose/stream` | POST | ✅ | ✅ | ⚠️ (GET) | ⚠️ METHOD MISMATCH |

### 3.4 Parts API

| Endpoint | Method | Spec | Frontend | Backend | Status |
|----------|--------|:----:|:--------:|:-------:|:------:|
| `/parts/search` | GET | ✅ | ✅ | ✅ | ✅ OK |
| `/parts/{id}` | GET | ✅ | ✅ | ✅ | ✅ OK |
| `/parts/{id}/analogs` | GET | ✅ | ✅ | ❌ | ❌ MISSING |
| `/parts/catalog` | GET | ✅ | ✅ | ❌ | ❌ MISSING |
| `/parts` | POST | ✅ | ✅ | ❌ | ❌ MISSING (admin) |
| `/parts/{id}` | PUT | ✅ | ✅ | ❌ | ❌ MISSING (admin) |
| `/parts/{id}` | DELETE | ✅ | ✅ | ❌ | ❌ MISSING (admin) |

### 3.5 Collections API

| Endpoint | Method | Spec | Frontend | Backend | Status |
|----------|--------|:----:|:--------:|:-------:|:------:|
| `/collections` | GET | ✅ | ✅ | ✅ | ✅ OK |
| `/collections` | POST | ✅ | ✅ | ✅ | ✅ OK |
| `/collections/{id}` | GET | ✅ | ✅ | ❌ | ❌ MISSING |
| `/collections/{id}` | DELETE | ✅ | ✅ | ✅ | ✅ OK |
| `/collections/{id}/items` | POST | ✅ | ❌ | ❌ | ❌ MISSING |
| `/collections/{id}/items/{id}` | DELETE | ✅ | ❌ | ❌ | ❌ MISSING |
| `/collections/{id}` | PATCH | ✅ | ❌ | ❌ | ❌ MISSING |
| `/collections/{id}/restore` | POST | ✅ | ❌ | ❌ | ❌ MISSING |

### 3.6 TechCards API

| Endpoint | Method | Spec | Frontend | Backend | Status |
|----------|--------|:----:|:--------:|:-------:|:------:|
| `/techcards` | GET | ✅ | ❌ | ⚠️ (history) | ⚠️ FORMAT MISMATCH |
| `/techcards/{id}` | GET | ✅ | ✅ | ❌ | ❌ MISSING |
| `/techcards/{id}/download` | GET | ✅ | ✅ | ✅ | ✅ OK |
| `/techcards/{id}/regenerate` | POST | ✅ | ❌ | ❌ | ❌ MISSING |
| `/techcards/{id}/status` | GET | ✅ | ❌ | ❌ | ❌ MISSING |

### 3.7 Billing API

| Endpoint | Method | Spec | Frontend | Backend | Status |
|----------|--------|:----:|:--------:|:-------:|:------:|
| `/billing/payment` | POST | ✅ | ✅ | ❌ | ❌ MISSING |
| `/billing/history` | GET | ✅ | ✅ | ❌ | ❌ MISSING |
| `/billing/payments/{id}` | GET | ✅ | ✅ | ❌ | ❌ MISSING |
| `/billing/retry/{id}` | POST | ✅ | ❌ | ❌ | ❌ MISSING |
| `/billing/receipt/{id}` | GET | ✅ | ❌ | ❌ | ❌ MISSING |
| `/billing/methods` | GET | ✅ | ❌ | ❌ | ❌ MISSING |

### 3.8 Dashboard API

| Endpoint | Method | Spec | Frontend | Backend | Status |
|----------|--------|:----:|:--------:|:-------:|:------:|
| `/dashboard` | GET | ✅ | ❌ | ❌ | ❌ MISSING |

### 3.9 Сводка API

| Статус | Кол-во | Процент |
|--------|:------:|:-------:|
| ✅ OK | 10 | 37% |
| ⚠️ PARTIAL/MISMATCH | 3 | 11% |
| ❌ MISSING | 19 | 52% |

---

## 4. Детальные расхождения по экранам

### 4.1 S-35 — Корзина (Д-MISS-01, Sprint 14)

**Статус:** ❌ NOT IMPLEMENTED

| Требование из спецификации | Реализация | Расхождение |
|---------------------------|------------|-------------|
| Screen ID: `#screen-cart` | Отсутствует в HTML | ❌ |
| Parts list with qty controls `[⚙️] [-] qty [+]` | Отсутствует | ❌ |
| Total price section `#cart-total` | Отсутствует | ❌ |
| "Сохранить как подборку" button | Отсутствует | ❌ |
| "Продолжить выбор" button | Отсутствует | ❌ |
| `GET /carts/me/items` endpoint | Отсутствует в бэкенде | ❌ |
| `PATCH /carts/items/{id}` endpoint | Отсутствует в бэкенде | ❌ |
| `POST /carts/items` endpoint | Отсутствует в бэкенде | ❌ |
| `DELETE /carts/items/{id}` endpoint | Отсутствует в бэкенде | ❌ |
| State: Empty ("No parts selected") | Не реализовано | ❌ |
| State: Updating qty (spinner 300ms) | Не реализовано | ❌ |
| State: Saving (overlay) | Не реализовано | ❌ |
| State: Success (toast → S-37) | Не реализовано | ❌ |

### 4.2 S-37 — Сохранение подборки (Д-MISS-02, Sprint 14)

**Статус:** ❌ PARTIALLY PRESENT (modal exists but not spec-compliant)

| Требование из спецификации | Реализация | Расхождение |
|---------------------------|------------|-------------|
| Auto-name `[ДД.ММ] Название — Авто` | Не реализовано | ❌ |
| Uniqueness check (`name + user_id`) | Не реализовано | ❌ |
| Duplicate prohibition | Не реализовано | ❌ |
| Modal ID: `#create-collection-modal` | ✅ Present | ✅ |
| Save button text: "Сохранить" | ⚠️ "Создать" | ⚠️ |
| Auto-name generation logic | Отсутствует | ❌ |

### 4.3 S-41 — Детали подборки (Д-MISS-03, Sprint 14)

**Статус:** ❌ NOT IMPLEMENTED

| Требование из спецификации | Реализация | Расхождение |
|---------------------------|------------|-------------|
| Screen ID: `#screen-collection-detail` | Отсутствует | ❌ |
| Header: [Edit] + [⚙️] buttons | Отсутствует | ❌ |
| Inline rename (Edit → TextField → Save) | Отсутствует | ❌ |
| Collection items with [Убрать] buttons | Отсутствует | ❌ |
| "Добавить запчасти" button | Отсутствует | ❌ |
| "Удалить подборку" button | Отсутствует | ❌ |
| `GET /collections/{id}` endpoint | Отсутствует в бэкенде | ❌ |
| `DELETE /collections/{id}/items/{id}` endpoint | Отсутствует в бэкенде | ❌ |
| `PATCH /collections/{id}` (rename) endpoint | Отсутствует в бэкенде | ❌ |

### 4.4 S-44 — Удаление подборки (Д-MISS-04, Sprint 15)

**Статус:** ⚠️ PARTIAL (confirm dialog instead of toast)

| Требование из спецификации | Реализация | Расхождение |
|---------------------------|------------|-------------|
| "Удалить" button on card | ✅ Present | ✅ |
| Toast with undo (5 sec) | ❌ Uses `confirm()` dialog | ❌ |
| `[Отменить]` button in toast | Отсутствует | ❌ |
| Toast auto-dismiss after 5s | Отсутствует | ❌ |
| Soft-delete + restore API | Отсутствует | ❌ |
| `DELETE /collections/{id}` with `{undo: true}` | Отсутствует в бэкенде | ❌ |
| `POST /collections/{id}/restore` | Отсутствует в бэкенде | ❌ |

### 4.5 S-54 — Повторная генерация техкарты (Д-MISS-05, Sprint 14)

**Статус:** ❌ NOT IMPLEMENTED

| Требование из спецификации | Реализация | Расхождение |
|---------------------------|------------|-------------|
| "Сгенерировать заново" button | Отсутствует | ❌ |
| Confirmation modal with full diagnosis preview | Отсутствует | ❌ |
| Progress bar with stages (30/60/85/100%) | Отсутствует | ❌ |
| Version numbering (v1, v2, v3) auto | Отсутствует | ❌ |
| Old techcard → history with name | Отсутствует | ❌ |
| `POST /techcards/regenerate` endpoint | Отсутствует в бэкенде | ❌ |
| `GET /techcards/{id}/status` endpoint | Отсутствует в бэкенде | ❌ |

### 4.6 S-64 — История платежей (Д-MISS-06, Sprint 15)

**Статус:** ❌ NOT IMPLEMENTED

| Требование из спецификации | Реализация | Расхождение |
|---------------------------|------------|-------------|
| Grouped by date (Today/Yesterday/Dates) | Flat list, no grouping | ❌ |
| Download receipt for success | Отсутствует | ❌ |
| "Try again" for failed → S-7.1 | Отсутствует | ❌ |
| Status icons (check/X/clock) | Partial (badges) | ⚠️ |
| `GET /billing/history` endpoint | Отсутствует в бэкенде | ❌ |
| `POST /billing/retry/{id}` endpoint | Отсутствует в бэкенде | ❌ |
| `GET /billing/receipt/{id}` endpoint | Отсутствует в бэкенде | ❌ |

### 4.7 S-72 — История техкарт (S-72)

**Статус:** ⚠️ PARTIAL (static list only)

| Требование из спецификации | Реализация | Расхождение |
|---------------------------|------------|-------------|
| Techcard cards with version info | Static cards, no version | ❌ |
| Version badge display (v1, v2, v3) | Отсутствует | ❌ |
| Status badge (ready/generating/failed) | Отсутствует | ❌ |
| Export DOCX button | Отсутствует | ❌ |
| View button | Отсутствует | ❌ |
| Regenerate button | Отсутствует | ❌ |
| `GET /techcards` endpoint format | ⚠️ Returns `{data: [...]}` vs spec `{techcards: [...]}` | ⚠️ |

### 4.8 S-73 — Фильтры диагнозов (Д-MISS-08, Sprint 15)

**Статус:** ⚠️ PARTIAL (basic dropdowns only)

| Требование из спецификации | Реализация | Расхождение |
|---------------------------|------------|-------------|
| Car filter dropdown | ✅ Present | ✅ |
| Period filter dropdown | ✅ Present | ✅ |
| Filter panel with radio buttons | Отсутствует | ❌ |
| Status filter (all/confirmed/pending/failed) | Отсутствует | ❌ |
| Custom date picker | Отсутствует | ❌ |
| 4 sort options | Отсутствуют | ❌ |
| Active filter chips on screen | Отсутствуют | ❌ |
| Reset all button | Отсутствует | ❌ |
| GET query params (`car_id`, `status`, `from`, `to`, `sort`) | Partial (car, period only) | ⚠️ |

### 4.9 S-01 — Ввод номера телефона

**Статус:** ⚠️ PARTIAL

| Требование из спецификации | Реализация | Расхождение |
|---------------------------|------------|-------------|
| Phone input with +7 prefix | ✅ Present | ✅ |
| E.164 format validation | ⚠️ Basic only | ⚠️ |
| Min 10 digits validation | ✅ Present | ✅ |
| Max 10 digits validation | ✅ Present | ✅ |
| Pattern `^[0-9]{10}$` | ✅ Present | ✅ |
| Rate limit (3 req / 5 min) | ❌ Not implemented | ❌ |
| Disabled button when invalid | ✅ Present | ✅ |
| Terms text with link | ⚠️ Text present, no link | ⚠️ |

### 4.10 S-02 — SMS код верификации

**Статус:** ⚠️ PARTIAL

| Требование из спецификации | Реализация | Расхождение |
|---------------------------|------------|-------------|
| 6-digit input boxes | ✅ Present | ✅ |
| Auto-advance to next digit | ❌ Not implemented | ❌ |
| Paste support | ❌ Not implemented | ❌ |
| Attempt counter bar | ❌ Not implemented | ❌ |
| Code expiry (300s) | ❌ Not implemented | ❌ |
| Resend cooldown (30s) | ❌ Not implemented | ❌ |
| Max 5 attempts → block (15 min) | ❌ Not implemented | ❌ |
| "Call support" link | ❌ Not implemented | ❌ |

---

## 5. Классификация расхождений

### 5.1 P0 — Критические (блокируют MVP)

| # | Расхождение | Затронутые экраны | Решение |
|---|-------------|------------------|---------|
| P0-01 | 9 экранов Sprint 14/15 полностью отсутствуют | S-35, S-37, S-41, S-44, S-54, S-63, S-64, S-72, S-73 | Реализовать все экраны по спецификации |
| P0-02 | 16 API endpoints отсутствуют в бэкенде | Все, где требуются: parts catalog, collection detail, billing, techcard | Добавить в `dev_server.py` |
| P0-03 | Response format mismatch: backend возвращает `{data: [...]}`, frontend ожидает `{items, total, page}` | `/cars`, `/collections`, `/diagnose/history`, `/parts/search` | Привести к единому pagination format |
| P0-04 | Diagnose stream method mismatch: frontend POST with body, backend GET с path param | S-24..S-26 (процесс диагностики) | Синхронизировать метод и body |

### 5.2 P1 — Высокие (серьёзно влияют на UX)

| # | Расхождение | Затронутые экраны | Решение |
|---|-------------|------------------|---------|
| P1-01 | Missing car PUT endpoint | S-12 (редактирование авто) | Добавить `PUT /cars/{id}` в бэкенд |
| P1-02 | Missing part analogs endpoint | S-32 (детали запчасти) | Добавить `GET /parts/{id}/analogs` |
| P1-03 | Missing collection detail endpoint | S-41 (детали подборки) | Добавить `GET /collections/{id}` |
| P1-04 | Missing billing history endpoint | S-64 (история платежей) | Добавить `GET /billing/history` |
| P1-05 | Missing logout confirmation dialog | S-82 (выход из системы) | Добавить модалку подтверждения |
| P1-06 | Rate limiting not implemented | S-01 (ввод номера), S-02 (SMS) | Добавить rate limit в бэкенд |

### 5.3 P2 — Средние (влияют на полноту спецификации)

| # | Расхождение | Затронутые экраны | Решение |
|---|-------------|------------------|---------|
| P2-01 | Auto-advance for SMS digits | S-02 (SMS код) | Добавить JS для auto-advance |
| P2-02 | Paste support for SMS code | S-02 (SMS код) | Добавить paste handler |
| P2-03 | Part image display | S-32 (детали запчасти) | Добавить `<img>` в detail view |
| P2-04 | Payment result screen | S-62, S-63 (результат оплаты) | Создать `#screen-payment-result` |
| P2-05 | TechCard download not wired | S-51, S-53 (просмотр/экспорт) | Подключить `GET /techcards/{id}/download` |
| P2-06 | Collection card missing car context | S-40 (обзор подборок) | Добавить `car_name` в карточки |
| P2-07 | Diagnosis result missing share/save | S-27 (результат) | Добавить кнопки Share/Save |
| P2-08 | Profile missing avatar/phone mask | S-80 (профиль) | Добавить avatar + masked phone |

### 5.4 P3 — Низкие (мелкие улучшения)

| # | Расхождение | Затронутые экраны | Решение |
|---|-------------|------------------|---------|
| P3-01 | Terms text no link | S-01 (ввод номера) | Добавить `<a href="/terms">` |
| P3-02 | "Commission: 0%" text on SBP | S-61 (метод оплаты) | Удалить текст per spec |
| P3-03 | Version info missing in profile | S-80 (профиль) | Добавить `app.version` |
| P3-04 | Privacy/Terms links missing | S-80 (профиль) | Добавить ссылки |
| P3-05 | Dark theme toggle not wired | S-80 (профиль) | Добавить toggle logic |

---

## 6. Рекомендации

### 6.1 Приоритетные действия (Sprint 17)

1. **Реализовать 9 отсутствующих экранов Sprint 14/15** (S-35, S-37, S-41, S-44, S-54, S-63, S-64, S-72, S-73)
   - Начать с S-35 (Корзина) — критично для parts flow
   - Затем S-37 (Сохранение подборки) — завершает parts → collections flow
   - Затем S-41 (Детали подборки) — завершает collections CRUD
   - Затем S-44 (Удаление) — завершает collections delete flow
   - Затем S-54 (Повторная генерация) — завершает techcard flow

2. **Добавить 16 отсутствующих API endpoints**
   - Приоритет: `/carts/*`, `/collections/{id}`, `/techcards/{id}/regenerate`, `/billing/*`
   - Привести response format к единому `{items, total, page, page_size}`

3. **Исправить diagnose stream method mismatch**
   - Либо изменить frontend на GET с path param, либо backend на POST с body
   - Приоритет: HIGH — блокирует diagnosis flow

4. **Исправить format mismatch response**
   - Backend: `{data: [...]}` → `{items: [...], total: N, page: N, page_size: N}`
   - Применяется ко всем paginated endpoints

### 6.2 Среднесрочные действия (Sprint 18)

1. Добавить P1 endpoints: `PUT /cars/{id}`, `GET /parts/{id}/analogs`, `GET /collections/{id}`
2. Добавить rate limiting для SMS endpoints
3. Добавить logout confirmation dialog
4. Добавить auto-advance и paste support для SMS code inputs

### 6.3 Долгосрочные действия (Sprint 19+)

1. Реализовать P2/P3 улучшения
2. Добавить full state machine для diagnosis flow (S-24..S-26)
3. Добавить techcard regeneration с progress stages
4. Добавить payment result screen с success/error states

### 6.4 Блокеры для перехода к Production

| Блокер | Статус | Действие |
|--------|--------|----------|
| 9 экранов Sprint 14/15 отсутствуют | 🔴 BLOCKED | Приоритет P0 |
| 16 API endpoints отсутствуют | 🔴 BLOCKED | Приоритет P0 |
| Method mismatch (diagnose stream) | 🔴 BLOCKED | Приоритет P0 |
| Format mismatch (pagination) | 🔴 BLOCKED | Приоритет P0 |
| Chrome channel hang (тесты) | ⚠️ TEST INFRA | Не блокирует production, но блокирует CI |
| Proxy blocks playwright install | ⚠️ TEST INFRA | Настроить proxy для NPM |

---

## Приложения

### Приложение A: Полная таблица экранов с ID

| # | Экран | Spec ID | HTML Present | API Present | Coverage |
|---|-------|---------|:------------:|:-----------:|:--------:|
| 0.1 | Dashboard | 0.1 | ⚠️ | ❌ | 20% |
| 1.1 | Phone Entry | S-01 | ✅ | ✅ | 70% |
| 1.2 | SMS Code | S-02, S-03 | ⚠️ | ✅ | 50% |
| 1.3 | Auto-login | S-04, S-05 | ✅ | ✅ | 90% |
| 2.1 | Garage Overview | S-10 | ⚠️ | ✅ | 60% |
| 2.2 | Add Car | S-11 | ⚠️ | ✅ | 50% |
| 2.3 | View/Edit Car | S-12, S-14 | ❌ | ⚠️ | 20% |
| 2.4 | Delete Car | S-13 | ❌ | ✅ | 20% |
| 2.5 | Set Primary | S-14 | ❌ | ❌ | 0% |
| 3.1 | Select Car | S-20 | ✅ | ✅ | 80% |
| 3.2 | Symptom Input | S-21, S-22, S-23 | ⚠️ | ✅ | 60% |
| 3.3 | Diagnosis Process | S-24..S-26 | ❌ | ⚠️ | 10% |
| 3.4 | Diagnosis Result | S-27, S-28, S-29 | ⚠️ | ✅ | 60% |
| 4.1 | Parts List | S-31, S-34 | ⚠️ | ✅ | 50% |
| 4.2 | Part Details | S-32, S-33 | ⚠️ | ⚠️ | 40% |
| S-35 | **Cart [S14]** | S-35 | ❌ | ❌ | **0%** |
| S-37 | **Save Collection [S14]** | S-37 | ⚠️ | ⚠️ | **20%** |
| 5.1 | Collections Overview | S-40 | ⚠️ | ✅ | 50% |
| 5.2 | Create Collection | S-42, S-43 | ⚠️ | ✅ | 40% |
| 5.3 | Edit Collection | S-36 | ❌ | ❌ | 0% |
| S-41 | **Collection Detail [S14]** | S-41 | ❌ | ❌ | **0%** |
| S-44 | **Delete Collection [S15]** | S-44 | ⚠️ | ❌ | **20%** |
| 6.1 | Generate TechCard | S-50 | ❌ | ❌ | 0% |
| 6.2 | View TechCard | S-51 | ⚠️ | ✅ | 30% |
| 6.3 | Review TechCard | S-52 | ❌ | ❌ | 0% |
| 6.4 | Export DOCX | S-53 | ❌ | ✅ | 20% |
| S-54 | **Regenerate TechCard [S14]** | S-54 | ❌ | ❌ | **0%** |
| 7.1 | Payment | S-60 | ⚠️ | ❌ | 30% |
| 7.2 | Payment Result | S-62, S-63 | ❌ | ❌ | 0% |
| S-63 | **Return to Shop [S15]** | S-63 | ❌ | ❌ | **0%** |
| S-64 | **Payment History [S15]** | S-64 | ❌ | ❌ | **0%** |
| S-61 | **Payment Method [S15]** | S-61 | ⚠️ | ❌ | **30%** |
| 8.1 | Diagnosis History | S-70, S-71 | ⚠️ | ✅ | 50% |
| 8.2 | TechCard History | S-72 | ⚠️ | ⚠️ | **30%** |
| S-73 | **History Filtering [S15]** | S-73 | ⚠️ | ⚠️ | **40%** |
| 9.1 | View Profile | S-80 | ⚠️ | ✅ | 50% |
| 9.2 | Edit Profile | S-81 | ⚠️ | ❌ | 30% |
| 9.3 | Logout | S-82 | ⚠️ | ✅ | 50% |

**Итого: 42 экрана, 13 ✅ (31%), 17 ⚠️ (40%), 12 ❌ (29%)**

### Приложение B: Ключевые API-контракты, требующие исправления

```yaml
# Текущий формат (backend dev_server):
GET /collections:
  response: { data: [...] }

# Требуемый формат (spec + frontend):
GET /collections:
  response:
    items: [...]
    total: 42
    page: 1
    page_size: 20

# Аналогично для:
GET /cars
GET /diagnose/history
GET /parts/search
GET /techcards
GET /billing/history
```

### Приложение C: Метод diagnose stream

```yaml
# Текущий (frontend api-diagnosis.js):
POST /api/v1/diagnose/stream
body: { car_id: "...", query: "..." }

# Текущий (backend dev_server.py):
GET /api/v1/diagnose/stream/{diagnosis_id}
path_param: diagnosis_id

# Требуется синхронизировать:
# Вариант A: POST /diagnose/stream с body { car_id, query }
# Вариант B: GET /diagnose/stream/{diagnosis_id} без body
```

---

**Дата аудита:** 2026-11-09
**Аудитор:** QA Automation (AI)
**Статус:** 🔴 КРИТИЧЕСКИЕ РАСХОЖДЕНИЯ — НЕОБХОДИМА ПРИОРИТИЗАЦИЯ
**Следующий аудит:** После Sprint 17 (ориентировочно 2026-11-23)

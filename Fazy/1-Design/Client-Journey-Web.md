# Client Journey — АвтоКулибин Web

**Дата:** 2026-11-05
**Версия:** 1.0
**Платформа:** Web SPA (`src/web/index.html`)
**Основано на:** `14-User-Flows.md`, `09-Designer-Handoff.md`, `15-Screen-Specifications.md`, `DESIGN-SPRINT-REVIEW.md`

---

## 1. Обзор

Документ описывает 3 основных клиентских пути, реализованных в веб-интерфейсе.
Каждый путь — последовательность экранов → API-вызовов → переходов, привязанных к бизнес-логике.

### 1.1 Состояния сущностей (из State Machines)

| Сущность | Состояния | UI-триггер |
|----------|-----------|------------|
| **Auth** | inactive → requesting → verifying → active → expired → revoked | Логин/токен |
| **Car** | none → adding → listed | Garage form |
| **Diagnosis** | idle → pending → analyzing → complete → confirmed | Diagnose flow |
| **Part** | listed → selected → saved | Parts search |
| **Collection** | empty → creating → listed | Collections CRUD |
| **TechCard** | generating → ready → downloaded → expired | Generate → Download |
| **Payment** | idle → pending → completed/failed | Billing |

---

## 2. Journey 1: Регистрация → Гараж → Диагностика (Core MVP)

### 2.1 Диаграмма пути

```
[Start: index.html]
  │
  ▼
┌──────────────────────────────┐
│ MS-01: Ввод номера телефона  │ ← screen-login
│   • Phone: +7XXXXXXXXXX      │
│   • Button: "Отправить код"  │
└──────────┬───────────────────┘
           │ POST /auth/sms/request
           ▼
┌──────────────────────────────┐
│ MS-02: Ввод SMS-кода         │ ← screen-sms-verify
│   • 6 digits                 │
│   • Button: "Подтвердить"    │
└──────────┬───────────────────┘
           │ POST /auth/sms/verify → JWT
           ▼
┌──────────────────────────────┐
│ MS-03: Мои автомобили        │ ← screen-dashboard
│   • Список карточек авто     │
│   • Каждая карточка содержит:│
│     - Кнопка "Диагностика"   │
│     - Кнопка "Редактировать" │
│     - Кнопка "Удалить"       │ ← swipe-delete или иконка 🗑
│   • FAB: "Добавить авто"     │
└──────┬───────────┬───────────┘
       │           │
       │     ┌─────▼──────────┐
       │     │ MS-04: Добавить│
       │     │ авто           │ ← screen-garage-add
       │     │ • Make/Model/  │
       │     │   Year/VIN     │
       │     │ • Кнопка "Сохранить" │
       │     │ • Кнопка "Пропустить" │
       │     └─────┬──────────┘
       │           │ POST /cars
       │           ▼
       │     ┌────────────────┐
       │     │ Авто в списке  │ ← reload dashboard
       │     └────────────────┘
       │
       │   (из dashboard → tap "Диагностика")
       │
       ▼
┌──────────────────────────────┐
│ MS-05: Выбор авто            │ ← screen-diagnosis-start
│   • Список авто для выбора   │
│   • Select → "Далее"         │
└──────────┬───────────────────┘
           │ (car_id передан)
           ▼
┌──────────────────────────────┐
│ MS-06: Описание проблемы     │ ← screen-diagnosis-input
│   • Text input (~2000 chars) │
│   • Symptom chips (quick tags)│
│   • Button: "Диагностировать"│
└──────────┬───────────────────┘
           │ POST /diagnose → SSE stream
           ▼
┌──────────────────────────────┐
│ MS-07: SSE Streaming         │ ← screen-diagnosis-streaming
│   • Progress UI              │
│   • AI analyzing             │
└──────────┬───────────────────┘
           │ stream → parsed result
           ▼
┌──────────────────────────────┐
│ MS-08: Результат диагностики │ ← screen-diagnosis-result
│   • Causes (sorted by        │
│     confidence DESC)         │
│   • Confidence badges:       │
│     ≥0.8 → green             │
│     0.6-0.8 → yellow         │
│     <0.6 → red               │
│   • Actions:                 │
│     - "Сохранить"            │
│     - "Подобрать запчасти"   │ ← переход к J2
│     - "В историю"            │
│     - "Новая диагностика"    │
└──────────┬───────────────────┘
           │ POST /diagnose/{id}/confirm
           ▼
┌──────────────────────────────┐
│ MS-17: История диагнозов     │ ← screen-diagnosis-history
│   • Paginated list           │
│   • Filters: car, period     │
└──────────────────────────────┘
```

### 2.2 Детализация по экранам

| # | Экран | Route ID | API | Данные | Навигация |
|---|-------|----------|-----|--------|-----------|
| MS-01 | Ввод номера | `login` | `POST /auth/sms/request` | Статический form | → `sms-verify` |
| MS-02 | SMS-код | `sms-verify` | `POST /auth/sms/verify` | 6-digit input | → `dashboard` (on success) |
| MS-03 | Мои авто | `dashboard` | `GET /cars`, `DELETE /cars/{id}` | API-driven grid | → `garage-add`, → `diagnosis-start` |
| MS-04 | Добавить авто | `garage-add` | `POST /cars` | Form → JSON | → `dashboard` (reload) |
| MS-05 | Выбор авто | `diagnosis-start` | `GET /cars` | API-driven list | → `diagnosis-input` |
| MS-06 | Симптомы | `diagnosis-input` | `POST /diagnose` | Text + selected car | → `diagnosis-streaming` |
| MS-07 | SSE stream | `diagnosis-streaming` | SSE connection | Real-time chunks | → `diagnosis-result` (on complete) |
| MS-08 | Результат | `diagnosis-result` | `POST /diagnose/{id}/confirm` | Parsed SSE data | → `parts`, → `diagnosis-history` |
| MS-17 | История | `diagnosis-history` | `GET /diagnose/history` | Paginated list | → `diagnosis-start` |

### 2.3 Бизнес-правила

| Правило | Условие | Действие |
|---------|---------|----------|
| JWT auto-refresh | 401 на любой запрос | `POST /auth/token/refresh` → retry |
| SMS rate limit | 3 запроса / 5 мин | Disable button + countdown |
| Max 5 неверных SMS | Counter in response | Block 15 min |
| Confidence < 0.7 | diagnosis.result.cause.confidence | Warning banner, no tech card |
| Max 3 diagnosis rounds | AI clarification loop | Best-effort on round 3 |
| Delete car | User taps "Удалить" on card | `DELETE /cars/{id}` → confirm dialog → reload list |
| Max cars | 10 auto per user | UI shows "Максимум 10 авто" |

---

## 3. Journey 2: Результат → Запчасти → Техкарта

### 3.1 Диаграмма пути

```
[From J1: diagnosis-result screen]
  │
  │   (tap "Подобрать запчасти")
  │
  ▼
┌──────────────────────────────┐
│ MS-09: Поиск запчастей       │ ← screen-parts
│   • Search input             │
│   • Car filter (from result) │ ← context pass REQUIRED
│   • Filter chips (category)  │
│   • Parts results grid       │
└───────┬──────────────┬───────┘
        │              │
        │  (tap "Подробнее" on part)
        │
        ▼
┌──────────────────────────────┐
│ MS-10: Детали запчасти       │ ← parts-detail (inline in index.html)
│   • Name, brand, article     │
│   • Price, availability      │
│   • Compatibility %          │
│   • Analogs list             │
│   • Actions:                 │
│     - "Добавить в коллекцию" │ ← POST /collections
│     - "Купить"               │ ← redirect to billing
└───────┬──────────────┬───────┘
        │              │
        │     (tap "Добавить в коллекцию")
        │
        ▼
┌──────────────────────────────┐
│ MS-11: Коллекции             │ ← screen-collections
│   • List of saved collections│
│   • "Создать" (from parts)   │
│   • View / Delete            │
└──────────────────────────────┘

        │
        │  (tap "Купить" on part detail)
        │
        ▼
┌──────────────────────────────┐
│ MS-14: Оплата                │ ← screen-billing
│   • Amount (from part price) │ ← pre-filled
│   • Payment method (SBP/Card)│
│   • Button: "Оплатить"       │
└──────────┬───────────────────┘
           │ POST /billing/payment
           ▼
┌──────────────────────────────┐
│ MS-15: Результат оплаты      │ ← payment-result (inline)
│   • Success / Failed banner  │
│   • Payment detail           │
└──────────────────────────────┘
```

### 3.2 Детализация по экранам

| # | Экран | Route ID | API | Данные | Навигация |
|---|-------|----------|-----|--------|-----------|
| MS-09 | Поиск запчастей | `parts` | `GET /parts/search` | Query + car_id from J1 context | → `parts-detail` |
| MS-10 | Детали запчасти | `parts-detail` | `GET /parts/{id}`, `GET /parts/{id}/analogs` | Part data + analogs | → `collections`, → `billing` |
| MS-11 | Коллекции | `collections` | `GET/POST/DELETE /collections` | API-driven CRUD | → dashboard |
| MS-14 | Оплата | `billing` | `POST /billing/payment`, `GET /billing/history` | Amount from part | → payment-result |

### 3.3 Бизнес-правила

| Правило | Условие | Действие |
|---------|---------|----------|
| Context pass: J1→J2 | diagnosis.result contains query, car_id | Pre-fill parts search |
| Add to collection | Part selected, user clicks "В коллекцию" | Create collection OR add to existing |
| Buy part | User clicks "Купить" | Redirect to billing with amount pre-filled |
| Idempotency | Payment retry | Generate idempotency-key header |
| Payment methods | SBP / Card / Wallet | Radio buttons on billing screen |

---

## 4. Journey 3: Профиль + Навигация

### 4.1 Диаграмма пути

```
[From any screen, tap Profile in sidebar]
  │
  ▼
┌──────────────────────────────┐
│ MS-16: Профиль               │ ← screen-profile
│   • Display name             │
│   • Phone (masked)           │
│   • Save changes button      │
│   • Toggle: Notifications    │
│   • Toggle: Theme (future)   │
│   • "Выйти" button           │
└───────┬──────────────────────┘
        │
        │  (tap "Выйти")
        │
        ▼
┌──────────────────────────────┐
│ Logout                       │ ← screen-login
│   • Auth.logout() API call   │ ← revoke session
│   • Clear localStorage JWT   │
│   • Redirect to login        │
└──────────────────────────────┘
```

### 4.2 Детализация по экранам

| # | Экран | Route ID | API | Данные | Навигация |
|---|-------|----------|-----|--------|-----------|
| MS-16 | Профиль | `profile` | `GET/PUT /auth/me` | Form pre-filled from API | → `login` (on logout) |

### 4.3 Бизнес-правила

| Правило | Условие | Действие |
|---------|---------|----------|
| Auto-login | Has valid JWT in localStorage | Skip login → dashboard |
| Token expired | 401 + refresh fails | Clear tokens → login |
| Logout | User taps "Выйти" | `POST /auth/logout` + clear state |
| Profile save | User edits name, taps Save | `PUT /auth/me` → success toast |

---

## 5. Глобальная навигация

### 5.1 Боковое меню (sidebar)

| Элемент | Route | Screen | Описание |
|---------|-------|--------|----------|
| Мои авто | `dashboard` | `screen-dashboard` | Garage list |
| Диагностика | `diagnosis-start` | `screen-diagnosis-start` | Start new diagnosis |
| Запчасти | `parts` | `screen-parts` | Parts search |
| Коллекции | `collections` | `screen-collections` | Saved collections |
| Техкарты | `techcards` | `screen-techcards` | Tech card history |
| История | `diagnosis-history` | `screen-diagnosis-history` | Past diagnoses |
| Оплата | `billing` | `screen-billing` | Payment history |
| Профиль | `profile` | `screen-profile` | User settings |
| Админ | `admin` | `screen-admin` | KB management |

### 5.2 Заголовок (header — only when logged in)

| Элемент | Действие |
|---------|----------|
| Логотип → | `navigateTo('dashboard')` |
| Имя пользователя → | `navigateTo('profile')` |
| Кнопка "Выйти" | `Auth.logout()` + `navigateTo('login')` |

---

## 6. Связь экранов с дизайном

| Web Route | Design Screen | Design Doc | API Endpoint |
|-----------|--------------|------------|--------------|
| `login` | MS-01 | `15-Screen-Specifications.md` §1 | POST /auth/sms/request |
| `sms-verify` | MS-02 | `15-Screen-Specifications.md` §2 | POST /auth/sms/verify |
| `dashboard` | MS-03 | `15-Screen-Specifications.md` §4 | GET /cars |
| `garage-add` | MS-04 | `15-Screen-Specifications.md` §3 | POST /cars |
| `diagnosis-start` | MS-05 | `15-Screen-Specifications.md` §5 | GET /cars |
| `diagnosis-input` | MS-06 | `15-Screen-Specifications.md` §6 | POST /diagnose |
| `diagnosis-streaming` | MS-07 | `14-User-Flows.md` §1 | SSE stream |
| `diagnosis-result` | MS-08 | `15-Screen-Specifications.md` §8 | POST /diagnose/{id}/confirm |
| `diagnosis-history` | MS-17 | `15-Screen-Specifications.md` §9 | GET /diagnose/history |
| `parts` | MS-09 | `15-Screen-Specifications.md` §10 | GET /parts/search |
| `collections` | MS-11 | `15-Screen-Specifications.md` §11 | GET/POST/DELETE /collections |
| `techcards` | MS-12/13 | `15-Screen-Specifications.md` §12-13 | GET/POST /techcards |
| `billing` | MS-14/15 | `DESIGN-SPRINT-REVIEW.md` MS-14, MS-15 | POST /billing/payment |
| `profile` | MS-16 | `15-Screen-Specifications.md` §16 | GET/PUT /auth/me |
| `admin` | — | (Admin panel post-MVP) | — |

---

## 7. Разрывы между дизайном и реализацией

| Разрыв | Экран(ы) | Приоритет | Описание |
|--------|----------|----------|----------|
| **R-01** | dashboard → diagnosis-start | P0 | Нет pre-selection выбранного авто |
| **R-02** | diagnosis-result → parts | P0 | Нет передачи query + car_id в поиск |
| **R-03** | parts detail → buy | P0 | Кнопка "Купить" не работает |
| **R-04** | parts detail → collection | P1 | Кнопка "В коллекцию" не работает |
| **R-05** | techcards | P1 | 100% статика, нет API, нет кнопок |
| **R-06** | profile → save/logout | P1 | Save и logout не делают API-вызовы |
| **R-07** | admin | P2 | 100% статика |
| **R-08** | garage action buttons | P2 | Нет обработчиков на кнопках "Редактировать" и "Удалить" на карточках авто |

---

*Документ живёт в `Fazy/1-Design/` и синхронизируется с `index.html` при каждой реализации нового пути.*

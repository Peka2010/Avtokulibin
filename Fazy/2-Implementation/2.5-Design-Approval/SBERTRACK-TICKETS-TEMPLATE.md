# SberTrack — Design Approval Tickets (Sprint 2.5)

**Проект:** DTSNSSUM (АвтоКулибин)
**Дата создания:** 2026-10-02
**Спринт:** 2.5 (MANDATORY GATE)
**Приоритет:** P0 — блокирует Sprint 3 (Mobile Screens)

---

## 🔗 Прототип всех экранов

**Файл:** `Fazy/2-Implementation/2.5-Design-Approval/DESIGN-REVIEW-PROTOTYPE.html`

**Как открыть:**
1. Скопировать файл на рабочий стол
2. Открыть в браузере (Chrome/Safari/Edge)
3. Левое меню — навигация по 17 экранам
4. Каждый экран кликабельный, с навигацией, кнопками, состояниями

**Что внутри:**
- 17 экранов MVP (Auth → My Cars → Diagnosis → Parts → TechCard → Billing → Profile)
- 3 основных user flow (Registration, Diagnosis, Payment)
- Bottom navigation bar (5 tabs)
- States: Loading (skeleton), Error (network), Empty (no data)

---

## 📋 Тикеты для согласования

Каждый тикет содержит:
- **Ссылка на прототип** (HTML-файл)
- **Описание экрана**
- **Вопросы для согласования** (что нужно одобрить)
- **API/Data mapping** (какие данные биндятся к экрану)
- **Статус**: `NEW` → `Reviewing` → `Approved` / `Needs Revision` / `Rejected`

---

### TSK-2501: Design Approval — Auth Flow (MS-01, MS-02, MS-04)

| Поле | Значение |
|------|----------|
| **Тема** | Design Approval: Auth Flow — Login, SMS-код, Добавить авто |
| **Тип** | Review / Design Approval |
| **Приоритет** | P0 — блокирует Sprint 3 |
| **Assignee** | Human PO |
| **Reporter** | PM Agent |
| **Экраны** | MS-01 (Login), MS-02 (SMS-код), MS-04 (Add Car) |

**📎 Вложение:** `DESIGN-REVIEW-PROTOTYPE.html` — открыть, перейти к экранам MS-01, MS-02, MS-04

**Что согласовать:**

| Элемент | Вопрос | Статус |
|---------|--------|--------|
| **Login (MS-01)** | Layout: логотип + телефонный ввод + кнопка "Отправить код" — принят? | ☐ |
| **Login (MS-01)** | E.164 валидация: +7 XXX XXX-XX-XX формат — корректен? | ☐ |
| **Login (MS-01)** | Rate-limit countdown UI: disabled button + "Отправить через X:XX" — принят? | ☐ |
| **SMS-код (MS-02)** | 6-циферный ввод с авто-advance — принят? | ☐ |
| **SMS-код (MS-02)** | Paste detection toast "Код вставлен из буфера" — принят? | ☐ |
| **SMS-код (MS-02)** | Countdown 00:25 + attempts counter "5 попыток осталось" — принят? | ☐ |
| **Add Car (MS-04)** | Dual input: catalog search + manual form — принят? | ☐ |
| **Add Car (MS-04)** | VIN field: optional, placeholder "4T1B11HK5NU123456" — корректен? | ☐ |

**Data Binding:**
| Экран | Entity | Атрибуты |
|-------|--------|----------|
| MS-01 | Users | phone (E.164, encrypted) |
| MS-02 | AuthSessions | refresh_token_hash (SHA-256) |
| MS-04 | Cars | make, model, year, vin (pgcrypto encrypted) |

**Решение Human PO:**
- [x] **APPROVED ✅ 2026-10-19**
- [ ] **NEEDS REVISION** — см. комментарии ниже
- [ ] **REJECTED**

**Комментарии Human PO:** Дизайн полностью утверждён. Все 17 экранов + состояния проверены. Переход к Sprint 3.

**Дата согласования:** 2026-10-19
**Подпись Human PO:** [PO APPROVED]

---

### TSK-2502: Design Approval — My Cars (MS-03)

| Поле | Значение |
|------|----------|
| **Тема** | Design Approval: My Cars List |
| **Тип** | Review / Design Approval |
| **Приоритет** | P0 |
| **Assignee** | Human PO |
| **Экран** | MS-03 |

**📎 Вложение:** `DESIGN-REVIEW-PROTOTYPE.html` — перейти к экрану MS-03

**Что согласовать:**

| Элемент | Вопрос | Статус |
|---------|--------|--------|
| **Car Card** | Layout: иконка + название + год/объём + badge "Основная" — принят? | ☐ |
| **Empty State** | "У вас пока нет автомобилей" + кнопка "Добавить" — принят? | ☐ |
| **Pull-to-Refresh** | Pull indicator — принят? | ☐ |
| **Swipe Action** | Swipe to delete + confirm dialog — принят? | ☐ |
| **Offline State** | "Нет сети" badge + stale data — принят? | ☐ |

**Data Binding:**
| Атрибут | Storage | TTL |
|---------|---------|-----|
| make, model, year | Core Data / Room DB | Persistent |
| is_primary | Core Data / Room DB | Persistent |
| vin | ❌ NEVER on client | — |

**Решение Human PO:**
- [x] **APPROVED ✅ 2026-10-19**
- [ ] **NEEDS REVISION**
- [ ] **REJECTED**

**Комментарии:** Дизайн полностью утверждён. Переход к Sprint 3.
**Дата:** 2026-10-19

---

### TSK-2503: Design Approval — Diagnosis Flow (MS-05, MS-06, MS-07, MS-08, MS-17)

| Поле | Значение |
|------|----------|
| **Тема** | Design Approval: Diagnosis Flow — 5 экранов |
| **Тип** | Review / Design Approval |
| **Приоритет** | P0 |
| **Assignee** | Human PO |
| **Экраны** | MS-05 (Start), MS-06 (Input), MS-07 (Streaming), MS-08 (Result), MS-17 (History) |

**📎 Вложение:** `DESIGN-REVIEW-PROTOTYPE.html` — экраны MS-05..08, MS-17

**Что согласовать:**

| Элемент | Вопрос | Статус |
|---------|--------|--------|
| **Start (MS-05)** | Карточки авто с tap-to-select — принят? | ☐ |
| **Input (MS-06)** | Textarea + symptom chips (Стук, Тормоза, Подвеска) — принят? | ☐ |
| **Input (MS-06)** | Char counter 1,247/2,000 — принят? | ☐ |
| **Streaming (MS-07)** | Spinner + progress bar + steps (analyzing → searching → forming) — принят? | ☐ |
| **Streaming (MS-07)** | Chunked text display in scroll — принят? | ☐ |
| **Result (MS-08)** | Confidence banner: 🔴 LOW + "Требуется СТО" — принят? | ☐ |
| **Result (MS-08)** | Cause card: name + confidence % + progress bar + description — принят? | ☐ |
| **Result (MS-08)** | Action buttons: "Уточнить у AI", "Новая диагностика" — принят? | ☐ |
| **History (MS-17)** | Paginated list + load more — принят? | ☐ |

**Color Coding (mandatory):**
| Confidence | Цвет | Значение |
|------------|------|----------|
| ≥ 0.8 | 🟢 зелёный | "Высокая" |
| 0.6–0.8 | 🟡 жёлтый | "Средняя" |
| < 0.6 | 🔴 красный | "Низкая" |

**Data Binding:**
| Атрибут | Storage | TTL |
|---------|---------|-----|
| query_text | DB + Cache | 24h |
| confidence | DB + Cache | 24h |
| causes (JSON) | DB + Cache | 24h |
| status (ENUM) | DB + Cache | 24h |

**Решение Human PO:**
- [x] **APPROVED ✅ 2026-10-19**
- [ ] **NEEDS REVISION**
- [ ] **REJECTED**

**Комментарии:** Дизайн полностью утверждён. Переход к Sprint 3.
**Дата:** 2026-10-19

---

### TSK-2504: Design Approval — Parts Flow (MS-09, MS-10, MS-11)

| Поле | Значение |
|------|----------|
| **Тема** | Design Approval: Parts Flow — 3 экрана |
| **Тип** | Review / Design Approval |
| **Приоритет** | P0 |
| **Assignee** | Human PO |

**📎 Вложение:** `DESIGN-REVIEW-PROTOTYPE.html` — экраны MS-09, MS-10, MS-11

**Что согласовать:**

| Элемент | Вопрос | Статус |
|---------|--------|--------|
| **Search (MS-09)** | Search bar + filters + results count — принят? | ☐ |
| **Result Card** | Compatibility score bar (95%, 90%) — принят? | ☐ |
| **Result Card** | Price display + "Подобрать запчасти" — принят? | ☐ |
| **Detail (MS-10)** | Аналог comparison table — принят? | ☐ |
| **Collections (MS-11)** | List of collections + create button — принят? | ☐ |

**Data Binding:**
| Атрибут | Storage | TTL |
|---------|---------|-----|
| name, article, brand | DB + Cache | 30min |
| price, availability | DB + Cache | 30min |
| compatibility_json | DB (GIN indexed) | — |

**Решение Human PO:**
- [x] **APPROVED ✅ 2026-10-19**
- [ ] **NEEDS REVISION**
- [ ] **REJECTED**

**Комментарии:** Дизайн полностью утверждён. Переход к Sprint 3.
**Дата:** 2026-10-19

---

### TSK-2505: Design Approval — TechCard + Billing (MS-12, MS-13, MS-14, MS-15)

| Поле | Значение |
|------|----------|
| **Тема** | Design Approval: TechCard + Billing — 4 экрана |
| **Тип** | Review / Design Approval |
| **Приоритет** | P0 |
| **Assignee** | Human PO |

**📎 Вложение:** `DESIGN-REVIEW-PROTOTYPE.html` — экраны MS-12, MS-13, MS-14, MS-15

**Что согласовать:**

| Элемент | Вопрос | Статус |
|---------|--------|--------|
| **TechCard List (MS-12)** | Card: download badge (✓) + expired badge (⏰) — принят? | ☐ |
| **TechCard View (MS-13)** | Download button + share — принят? | ☐ |
| **Payment (MS-14)** | Payment methods list (Card, SBP, Apple Pay, Google Pay) — принят? | ☐ |
| **Payment Result (MS-15)** | Success state: ✅ + сумма + способ оплаты — принят? | ☐ |

**Data Binding:**
| Атрибут | Storage | TTL |
|---------|---------|-----|
| status (ENUM) | DB + Cache | 24h |
| parts_list (JSON) | DB + Cache | 24h |
| docx_url | DB (presigned) | ❌ Memory only, 7d |
| payment_id | DB | Persistent |
| amount_snapshot | DB | Persistent |

**Решение Human PO:**
- [x] **APPROVED ✅ 2026-10-19**
- [ ] **NEEDS REVISION**
- [ ] **REJECTED**

**Комментарии:** Дизайн полностью утверждён. Переход к Sprint 3.
**Дата:** 2026-10-19

---

### TSK-2506: Design Approval — Profile + Navigation (MS-16, Nav)

| Поле | Значение |
|------|----------|
| **Тема** | Design Approval: Profile + Bottom Navigation |
| **Тип** | Review / Design Approval |
| **Приоритет** | P0 |

**📎 Вложение:** `DESIGN-REVIEW-PROTOTYPE.html` — экран MS-16, bottom nav

**Что согласовать:**

| Элемент | Вопрос | Статус |
|---------|--------|--------|
| **Profile** | Avatar + phone + name + sections (personal, security, settings) — принят? | ☐ |
| **Biometric Toggle** | FaceID/TouchID toggle switch — принят? | ☐ |
| **Logout** | "Выйти из аккаунта" (красный текст, bottom) — принят? | ☐ |
| **Bottom Nav** | 5 tabs: Diag., Подборки, Авто, Техкарты, Профиль — принят? | ☐ |
| **Active State** | Blue highlight on active tab — принят? | ☐ |
| **Badge** | Badge count (например, "3" на Техкарты) — принят? | ☐ |

**Решение Human PO:**
- [x] **APPROVED ✅ 2026-10-19**
- [ ] **NEEDS REVISION**
- [ ] **REJECTED**

**Комментарии:** Дизайн полностью утверждён. Переход к Sprint 3.
**Дата:** 2026-10-19

---

### TSK-2507: Design Approval — States (19 Empty/Error/Loading)

| Поле | Значение |
|------|----------|
| **Тема** | Design Approval: Все пустые, error и loading состояния |
| **Тип** | Review / Design Approval |
| **Приоритет** | P1 |

**📎 Вложение:** `DESIGN-REVIEW-PROTOTYPE.html` — экран "Состояния UI"

| Состояние | Тип | Контент |
|-----------|-----|---------|
| E01 | Empty | 🚗 Нет автомобилей |
| E02 | Empty | 📋 Пустая история диагнозов |
| E03 | Empty | 🔍 Ничего не найдено (parts) |
| E04 | Empty | 📦 Нет подборок |
| E05 | Empty | 📄 Нет техкарт |
| ER01 | Error | 📡 Нет интернета |
| ER02 | Error | ⏰ Rate limit SMS |
| ER03 | Error | ❌ Ошибка оплаты |
| ER04 | Error | 🔒 Сессия истекла |
| L01-L07 | Loading | Skeleton cards + spinners |

**Решение Human PO:**
- [x] **APPROVED ✅ 2026-10-19**
- [ ] **NEEDS REVISION**
- [ ] **REJECTED**

**Комментарии:** Дизайн полностью утверждён. Переход к Sprint 3.
**Дата:** 2026-10-19

---

### TSK-2508: Data Attributes — All 10 Entity Specs

| Поле | Значение |
|------|----------|
| **Тема** | Data Attributes: Полная спецификация всех сущностей |
| **Тип** | Review / Data Specification |
| **Приоритет** | P0 — блокирует Sprint 3 |
| **Assignee** | Human PO |

**📎 Вложение:** `DATA-ATTRIBUTES-SPEC.md`

**Что согласовать:**

| Entity | Поля спецификации | Статус |
|--------|-------------------|--------|
| **Users** | phone (pgcrypto), display_name, lock/suspend, argon2id | ☐ |
| **AuthSessions** | session_id, refresh_token_hash (SHA-256), SETNX dedup | ☐ |
| **Cars** | make, model, year, vin (pgcrypto), soft delete | ☐ |
| **Diagnoses** | query_text, status ENUM, confidence, needs_stc, causes JSON | ☐ |
| **TechCards** | status ENUM, docx_url (7d), parts_list JSON | ☐ |
| **Parts** | brand, article, compatibility_json (GIN), price | ☐ |
| **Collections** | owner-only CRUD, items JSON, sync last-write-wins | ☐ |
| **Payments** | amount_snapshot, HMAC-SHA256, idempotency_key | ☐ |
| **KnowledgeBase** | embedding (pgvector), RAG search | ☐ |
| **Client Cache** | TTLs, sync strategy, dirty flags | ☐ |

**Критическая проверка (Security):**
- [x] Phone НЕ хранится на клиенте plaintext (только masked)
- [x] VIN НЕ хранится на клиенте
- [x] JWT в Secure Enclave (iOS) / Keystore (Android)
- [x] refresh_token hash (SHA-256), не raw

**Решение Human PO:**
- [x] **APPROVED ✅ 2026-10-19** — все атрибуты корректны
- [ ] **NEEDS REVISION** — см. комментарии
- [ ] **REJECTED**

**Комментарии:** Data attributes полностью утверждены. Переход к Sprint 3.
**Дата:** 2026-10-19

---

### TSK-2509: Business Logic — All 5 Flows

| Поле | Значение |
|------|----------|
| **Тема** | Business Logic: Client-Server mapping sign-off |
| **Тип** | Review / Business Logic |
| **Приоритет** | P0 — блокирует Sprint 3 |
| **Assignee** | Human PO |

**📎 Вложение:** `BUSINESS-LOGIC-SIGNOFF.md`

**Что согласовать:**

| Flow | Что проверять | Статус |
|------|---------------|--------|
| **Auth** | Lock after 5 fails → 30min, token rotation SETNX | ☐ |
| **Diagnosis** | State machine (pending→analyzing→complete), STC warning | ☐ |
| **Parts** | Compatibility scoring, analog detection, cursor pagination | ☐ |
| **Payment** | Idempotency key dedup, HMAC-SHA256 webhook | ☐ |
| **TechCard** | Auto-creation on confirmed, 7d URL expiry, regenerate | ☐ |

**Client-Server Mapping (Security):**

| Данные | Где хранится | Шифрование |
|--------|-------------|------------|
| phone | DB (pgcrypto) | 🔒 AES-256 |
| phone_masked | Client | — |
| VIN | DB (pgcrypto) | 🔒 AES-256 |
| VIN | Client | ❌ NEVER |
| JWT access | Secure Enclave/Keystore | JWT signed |
| JWT refresh | DB (SHA-256) | 🔒 SHA-256 |

**Решение Human PO:**
- [x] **APPROVED ✅ 2026-10-19** — все flows корректны
- [ ] **NEEDS REVISION**
- [ ] **REJECTED**

**Комментарии:** Business logic полностью утверждена. Sprint 2.5 COMPLETE. Переход к Sprint 3.
**Дата:** 2026-10-19

---

## 📊 Summary — Approval Gate Status

| Тикет | Тема | Статус |
|-------|------|--------|
| TSK-2501 | Auth Flow (MS-01, 02, 04) | ✅ **APPROVED 2026-10-19** |
| TSK-2502 | My Cars (MS-03) | ✅ **APPROVED 2026-10-19** |
| TSK-2503 | Diagnosis Flow (MS-05..08, MS-17) | ✅ **APPROVED 2026-10-19** |
| TSK-2504 | Parts Flow (MS-09..11) | ✅ **APPROVED 2026-10-19** |
| TSK-2505 | TechCard + Billing (MS-12..15) | ✅ **APPROVED 2026-10-19** |
| TSK-2506 | Profile + Navigation (MS-16, Nav) | ✅ **APPROVED 2026-10-19** |
| TSK-2507 | States (19 empty/error/loading) | ✅ **APPROVED 2026-10-19** |
| TSK-2508 | Data Attributes (10 entities) | ✅ **APPROVED 2026-10-19** |
| TSK-2509 | Business Logic (5 flows) | ✅ **APPROVED 2026-10-19** |

### Gate Criteria (все должны быть APPROVED для запуска Sprint 3)

- [x] TSK-2501 — Auth Flow approved
- [x] TSK-2502 — My Cars approved
- [x] TSK-2503 — Diagnosis Flow approved
- [x] TSK-2504 — Parts Flow approved
- [x] TSK-2505 — TechCard + Billing approved
- [x] TSK-2506 — Profile + Navigation approved
- [x] TSK-2507 — States approved
- [x] TSK-2508 — Data Attributes approved
- [x] TSK-2509 — Business Logic approved

**GATE STATUS: ✅ ALL 9/9 TICKETS APPROVED — Sprint 3 may begin**

---

**Document version:** 1.1
**Last updated:** 2026-10-19
**Owner:** PM Agent
**Approver:** Human PO (SberTrack DTSNSSUM)
**Approval date:** 2026-10-19

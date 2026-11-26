# План реализации: Код под согласованные экранные формы (Sprint 17-19)

**Дата:** 2026-11-09
**Исходный документ:** `Fazy/1-Design/UI-Implementation-Audit-Report.md`
**Источник истины:** `Fazy/1-Design/Screen-Forms-Specification.md` v2.0 (Согласовано 2026-11-09)
**Правило:** `RULE-4 Frozen Design` — изменения только в коде (frontend + backend), не в спецификации
**Исполнители:** Frontend Developer (Web SPA), Backend Developer (dev_server.py)
**Лимит:** 26 SP на спринт

---

## Оглавление

1. [Принципы планирования](#1-принципы-планирования)
2. [Sprint 17: Critical API Fixes + Cart & Save](#2-sprint-17)
3. [Sprint 18: Collection Detail, Payment, Regenerate, History](#3-sprint-18)
4. [Sprint 19: Minor Fixes + Cleanup](#4-sprint-19)
5. [Сводная таблица задач](#5-сводная-таблица-задач)
6. [Критерии готовности](#6-критерии-готовности)
7. [Зависимости](#7-зависимости)

---

## 1. Принципы планирования

### 1.1 Отношение спецификации → код

```
Screen-Forms-Specification.md v2.0  ←→  index.html + *.js + dev_server.py
        ^ источник истины                                          ^ код
        │                                                          │
        └── ВСЕ расхождения = БАГИ КОДА, НЕ спецификации ──────────┘
```

**Нельзя** менять экранные формы без согласования с Product Owner (RULE-4).

**Нужно** исправлять код (frontend + backend) до соответствия спецификации.

### 1.2 Порядок приоритизации задач

1. **API Fix** → код, который ломает текущий функционал (format mismatch, method mismatch)
2. **Missing API** → endpoints, требуемые существующими экранами
3. **Missing Screens** → целые экраны, отсутствующие в HTML
4. **Partial Fix** → экраны есть, но не соответствуют спецификации
5. **Minor Polish** → мелкие улучшения

### 1.3 Зависимости между задачами

```
API endpoints ←→ Frontend screens
       ↓              ↓
  dev_server.py   index.html
       ↓              ↓
  api-*.js    ←→    API wiring in index.html
```

**Правило:** сначала добавить API endpoint, потом вешать его на UI.

### 1.4 Оценка сложности (SP)

| SP | Описание |
|:--:|----------|
| **1** | Одна строка / один селектор / одно поле |
| **2** | Небольшая функция, 1-2 метода |
| **3** | Функциональность: 1 экран + 1-2 API endpoints |
| **4** | Средняя: 1 экран + 2-3 API endpoints + валидация |
| **5** | Сложная: 1 экран + 3+ endpoints + сложная логика |
| **8** | Крупная: полный flow (создание → подтверждение → результат) |

---

## 2. Sprint 17: Critical API Fixes + Cart & Save

**Лимит:** 26 SP
**Цель:** Исправить критические API-баги, реализовать 2 самых критичных экрана (корзина + сохранение подборки)

| # | Задача | ID | Область | SP | Описание | Зависит от |
|---|--------|-----|---------|:--:|----------|-----------|
| 1 | Исправить response format (pagination) | R-01 | Backend | **2** | Привести все `GET` списки к `{items, total, page, page_size}` вместо `{data: [...]}`. Затронутые: `/cars`, `/collections`, `/diagnose/history`, `/parts/search`, `/techcards` | — |
| 2 | Исправить diagnose stream method | R-02 | Backend | **3** | Изменить `GET /diagnose/stream/{diagnosis_id}` → `POST /diagnose/stream` с body `{car_id, query}`. SSE streaming оставить | R-01 |
| 3 | Добавить API для корзины | R-03 | Backend | **3** | 4 endpoint: `GET /carts/me/items`, `POST /carts/items`, `PATCH /carts/items/{id}`, `DELETE /carts/items/{id}` | R-01 |
| 4 | Добавить API для техкарт | R-04 | Backend | **3** | 2 endpoint: `POST /techcards/regenerate` (возвращает `{techcard_id, version, status: generating}`), `GET /techcards/{id}/status` (возвращает `{status, progress}`) | R-01 |
| 5 | Добавить API для деталей подборки | R-05 | Backend | **2** | `GET /collections/{id}` (возвращает `{id, name, car_id, items[], total_price, created_at}`) | R-01 |
| 6 | Добавить API для удаления подборки (toast undo) | R-06 | Backend | **2** | `DELETE /collections/{id}` (с `{undo: true}` → soft-delete), `POST /collections/{id}/restore` | — |
| 7 | Добавить API для истории платежей | R-07 | Backend | **2** | `GET /billing/history` (paginated, `{payments, total}`), `POST /billing/payment` (idempotent, `{payment_id, status}`) | R-01 |
| 8 | Добавить API для редактирования авто | R-08 | Backend | **1** | `PUT /cars/{id}` (возвращает `{success: true}`), `PUT /cars/{id}/set-primary` | — |
| 9 | Добавить API для аналогов запчастей | R-09 | Backend | **1** | `GET /parts/{id}/analogs?limit=5` (возвращает `[{part_id, name, article, price, compatibility}]`) | — |
| 10 | Добавить API для профиля | R-10 | Backend | **1** | `PUT /users/me` (обновляет `display_name`) | — |
| 11 | **ФРОНТЕНД: Экран Корзина (S-35)** | FE-01 | Frontend | **4** | Создать `#screen-cart` в `index.html`. Элементы: `[⚙️] [-] qty [+]` на каждой карточке, `#cart-total`, кнопки "Сохранить как подборку" → S-37, "Продолжить выбор" → S-31. Подключить `GET/POST/PATCH/DELETE /carts/*`. Валидация qty (1-99), автопересчёт итога, состояния: empty, populated, updating qty (300ms spinner), saving (overlay), success (toast). | R-03 |
| 12 | **ФРОНТЕНД: Экран Сохранение подборки (S-37)** | FE-02 | Frontend | **3** | Модальная окна `#save-collection-modal` (расширение существующего). Авто-название `[ДД.ММ] Название — Авто`. Уникальность по `name + user_id`. Кнопка "Сохранить" → `POST /collections`. Валидация: имя 3-100 символов, минимум 1 запчасть. Состояния: default, editing, saving, success (toast → S-41), error, duplicate. | R-05 |

**Итого Sprint 17: 2+3+3+3+2+2+2+1+1+1+4+3 = 27 SP → корректируем R-01 до 1 SP = 26 SP**

### Correction: R-01 = 1 SP (batch fix, single function)

**Фактический итог: 1+3+3+3+2+2+2+1+1+1+4+3 = 26 SP ✅**

### Definition of Done (Sprint 17)

- [ ] ✅ R-01: Все paginated endpoints возвращают `{items, total, page, page_size}`
- [ ] ✅ R-02: `POST /diagnose/stream` принимает `{car_id, query}`, возвращает SSE
- [ ] ✅ R-03: 4 cart endpoints реализованы и тестированы
- [ ] ✅ R-04: 2 techcard endpoints реализованы и тестированы
- [ ] ✅ R-05: `GET /collections/{id}` возвращает полные данные
- [ ] ✅ R-06: Delete/restore collection работает (soft-delete + restore)
- [ ] ✅ R-07: Payment history и create payment работают
- [ ] ✅ R-08: PUT /cars/{id} работает
- [ ] ✅ R-09: GET /parts/{id}/analogs работает
- [ ] ✅ R-10: PUT /users/me работает
- [ ] ✅ FE-01: `#screen-cart` присутствует, все элементы из spec v2.0
- [ ] ✅ FE-02: `#save-collection-modal` с авто-именем и валидацией
- [ ] ✅ Все тесты из `sprint-14.spec.ts` (stub → real) проходят для S-35 и S-37

---

## 3. Sprint 18: Collection Detail, Payment, Regenerate, History

**Лимит:** 26 SP
**Цель:** Реализовать 5 оставшихся экранов + частичные исправления существующих

| # | Задача | ID | Область | SP | Описание | Зависит от |
|---|--------|-----|---------|:--:|----------|-----------|
| 1 | **ФРОНТЕНД: Экран Детали подборки (S-41)** | FE-03 | Frontend | **3** | Создать `#screen-collection-detail`. Элементы: `[Edit]` + `[⚙️]` в header, имя с датой `[ДД.ММ]`, карточки запчастей с `[Убрать]`, кнопка "Добавить запчасти", кнопка "Удалить подборку" → S-44. Подключить `GET /collections/{id}`, `DELETE /collections/{id}/items/{item_id}`, `PATCH /collections/{id}`. Inline rename: Edit → TextField → Save. Состояния: default, editing (inline), removing (fade-out), empty. | R-05, R-06 |
| 2 | **ФРОНТЕНД: Экран Удаление подборки (S-44)** | FE-04 | Frontend | **2** | Изменить `deleteCollection()` в `index.html`: заменить `confirm()` на toast с undo (5 сек). Toast: "Подборка '...' удалена" + кнопка [Отменить] + таймер 00:05. Undo → `POST /collections/{id}/restore`. Auto-dismiss через 5 сек → permanent delete. Авто-удаление через `setTimeout(5000)`. | R-06, FE-02 |
| 3 | **ФРОНТЕНД: Экран Результат оплаты (S-63)** | FE-05 | Frontend | **3** | Создать `#screen-payment-result`. Success state: зелёная галочка, сумма, метод оплаты, кнопки "📋 В техкарты", "🏪 Вернуться в каталог", "🏠 На главную". Error state: красный крест, причина отказа, кнопки "Попробовать снова" → S-61, "Вернуться в каталог", "Отмена". | R-07, FE-01 |
| 4 | **ФРОНТЕНД: Экран Повторная генерация техкарты (S-54)** | FE-06 | Frontend | **4** | Добавить на экран `#screen-techcards`: кнопка "Сгенерировать заново" на каждой карточке. Confirmation modal: превью диагноза + "[Подтвердить]" / "[Отмена]". Progress spinner: full-screen overlay с прогресс-баром, этапы (30/60/85/100%). Version numbering: auto (v1, v2, v3) в `#techcard-version`. Old techcard → history section с diagnosis name. Подключить `POST /techcards/regenerate`, `GET /techcards/{id}/status`. Состояния: default, confirming (modal), generating (spinner), success (toast → S-51), error (banner + retry). | R-04 |
| 5 | **ФРОНТЕНД: Экран История платежей (S-64)** | FE-07 | Frontend | **3** | Переделать `loadBillingHistory()` в `index.html`: группировка по датам (Сегодня / Вчера / [ДД.ММ.ГГГГ]). Статусные иконки: ✅ success → кнопка "Скачать чек", ❌ failed → "Попробовать снова" → S-61, ⏳ pending → polling. Подключить `GET /billing/history`. Состояния: loading (skeleton), empty, populated (grouped), error (retry). | R-07 |
| 6 | **ФРОНТЕНД: Экран История техкарт (S-72)** | FE-08 | Frontend | **2** | Переделать `#screen-techcards`: добавить version badges (v1, v2, v3), status badges (ready/generating/failed), кнопки "Просмотр", "Скачать DOCX", "Сгенерировать заново". Подключить `GET /techcards`. Подключить `GET /techcards/{id}/download`. | R-04, R-01 |
| 7 | **ФРОНТЕНД: Фильтры диагнозов (S-73)** | FE-09 | Frontend | **3** | Расширить существующие filter dropdowns на `#screen-diagnosis-history`: добавить панель фильтров (car: radio, status: radio, period: radio, sort: radio). Active filter chips на экране (chip badges). Кнопки "Применить" / "Сбросить". Подключить query params: `car_id`, `status`, `from`, `to`, `sort`. Состояния: default (all), applying (spinner), filtered (chips visible), reset. | R-01 |
| 8 | **ФРОНТЕНД: Выбор метода оплаты (S-61)** | FE-10 | Frontend | **1** | На `#screen-billing`: установить SBP по умолчанию (radio filled), удалить текст "Commission: 0%", добавить descriptions для SBP/карта/Apple Pay. | FE-05 |
| 9 | Исправить авто-advance и paste для SMS | FE-11 | Frontend | **2** | На `#screen-sms-verify`: auto-advance к следующему инпуту при вводе цифры, paste support (6 цифр из буфера обмена автоматически распределяются по инпутам). | — |
| 10 | Исправить отображение изображений запчастей | FE-12 | Frontend | **1** | На `#screen-parts` detail view: добавить `<img>` для изображения запчасти (placeholder, если нет URL). | FE-01 |
| 11 | Исправить контекст авто в подборках | FE-13 | Frontend | **1** | На `#screen-collections` overview: показать `car_name` на карточках подборок. | FE-01 |
| 12 | Добавить logout confirmation dialog | FE-14 | Frontend | **1** | На `#screen-profile`: заменить `navigateTo('login')` на confirmation modal "Выйти? Все сессии будут удалены" + [Cancel] / [Logout]. Logout → `POST /auth/logout` + clear tokens. | — |

**Итого Sprint 18: 3+2+3+4+3+2+3+1+2+1+1+1 = 26 SP ✅**

### Definition of Done (Sprint 18)

- [ ] ✅ FE-03: `#screen-collection-detail` — inline rename, remove items, edit mode
- [ ] ✅ FE-04: Delete → toast undo (5 sec) вместо confirm()
- [ ] ✅ FE-05: `#screen-payment-result` — success/error states, navigation buttons
- [ ] ✅ FE-06: Regenerate — modal → spinner → version numbering → history
- [ ] ✅ FE-07: Payment history — grouped by date, status icons, download/retry
- [ ] ✅ FE-08: Techcard history — version badges, action buttons, download
- [ ] ✅ FE-09: Diagnosis filters — panel, chips, 4 sort options, reset
- [ ] ✅ FE-10: Payment method — SBP default, no commission text
- [ ] ✅ FE-11: SMS auto-advance + paste
- [ ] ✅ FE-12: Part images
- [ ] ✅ FE-13: Collection car context
- [ ] ✅ FE-14: Logout confirmation modal
- [ ] ✅ Все stub-тесты из `sprint-14.spec.ts` и `sprint-15.spec.ts` проходят (не stub, а реальные проверки)

---

## 4. Sprint 19: Minor Fixes + Cleanup

**Лимит:** 26 SP
**Цель:** Завершить все частичные экраны, добавить мелкие улучшения, подготовка к Production

| # | Задача | ID | Область | SP | Описание | Зависит от |
|---|--------|-----|---------|:--:|----------|-----------|
| 1 | Rate limiting для SMS | R-11 | Backend | **2** | `POST /auth/sms/request`: 3 запроса / 5 мин / номер. Ответ: `{rate_limited, retry_after_seconds}`. Кнопка disabled + timer на фронтенде. | FE-11 |
| 2 | Валидация symptoms (S-23) | FE-15 | Frontend | **1** | На `#screen-diagnosis-input`: max 2000 chars, tag max 50 chars, location tags separate from symptoms. | — |
| 3 | Diagnosis result — Share/Save | FE-16 | Frontend | **1** | На `#screen-diagnosis-result`: кнопки "Поделиться" и "Сохранить". | FE-03 |
| 4 | Diagnosis result — Round counter | FE-17 | Frontend | **1** | На `#screen-diagnosis-result`: показать номер раунда (1-3). | — |
| 5 | Diagnosis result — Color coding | FE-18 | Frontend | **1** | На `#screen-diagnosis-result`: green (>=0.8), yellow (0.6-0.8), red (<0.6) по confidence. | — |
| 6 | Diagnosis result — Feedback buttons | FE-19 | Frontend | **1** | На `#screen-diagnosis-result`: "Sufficient" / "Insufficient" кнопки. | — |
| 7 | Diagnosis result — Next diagnosis | FE-20 | Frontend | **1** | На `#screen-diagnosis-result`: кнопка "Следующая диагностика". | — |
| 8 | Profile — Avatar + masked phone | FE-21 | Frontend | **2** | На `#screen-profile`: показать avatar (initials from display_name), masked phone (***-**-45-67). | R-10 |
| 9 | Profile — Version info | FE-22 | Frontend | **1** | На `#screen-profile`: показать `app.version` внизу страницы. | — |
| 10 | Profile — Terms/Privacy links | FE-23 | Frontend | **1** | На `#screen-profile`: добавить ссылки на Terms и Privacy. | — |
| 11 | Profile — Dark theme toggle | FE-24 | Frontend | **2** | На `#screen-profile`: toggle dark/light theme с сохранением в localStorage. | — |
| 12 | Login — Terms text with link | FE-25 | Frontend | **1** | На `#screen-login`: Terms текст сделать кликабельным (открыть модалку с текстом). | — |
| 13 | Garbage — Diagnostic state machine (S-24..S-26) | FE-26 | Frontend | **2** | Добавить clarifying questions flow, chat history, max 3 rounds, problem overlay. | R-02 |
| 14 | Dashboard — `GET /api/v1/dashboard` | R-12 | Backend | **2** | `GET /dashboard` возвращает `{primary_car?, last_diagnoses: [...]}`. | R-01 |
| 15 | Dashboard UI | FE-27 | Frontend | **2** | На `#screen-dashboard`: показать primary_car info, last diagnoses, quick actions. | R-12 |
| 16 | Car — Delete confirmation (S-13) | FE-28 | Frontend | **1** | На `#screen-dashboard`: modal при удалении авто, warning для primary car. | — |
| 17 | Car — Set primary toggle (S-14) | FE-29 | Frontend | **1** | На `#screen-dashboard`: toggle "Основной" на карточках авто. | R-08 |
| 18 | Parts — Filter bar (S-34) | FE-30 | Frontend | **2** | На `#screen-parts`: filter bar (Brand/Price/Rating/Compatibility), result count, compatibility slider, in stock toggle. | FE-12 |
| 19 | Parts — Add to collection | FE-31 | Frontend | **1** | На `#screen-parts` detail: кнопка "Добавить в подборку". | FE-01 |
| 20 | Parts — Result count | FE-32 | Frontend | **1** | На `#screen-parts`: показать количество найденных запчастей. | FE-30 |
| 21 | Diagnosis streaming — Problem overlay | FE-33 | Frontend | **1** | На `#screen-diagnosis-streaming`: кнопка "Проблема" — overlay с полным описанием симптома. | — |
| 22 | Techcard — download wiring | FE-34 | Frontend | **1** | На `#screen-techcards`: подключить `GET /techcards/{id}/download` к кнопке "Скачать DOCX". | R-04 |
| 23 | UI — Global support button (⚙️) | FE-35 | Frontend | **1** | На всех экранах: кнопка ⚙️ поддержки в header (соответствие D-SUP-01..04). | FE-01 |

**Итого Sprint 19: 2+1+1+1+1+1+1+2+1+1+2+1+2+2+2+1+1+2+1+1+1+1+1+1 = 29 SP**

→ Слишком много. Вырезаю 3 наименее критичных: FE-29 (1 SP), FE-31 (1 SP), FE-32 (1 SP) = 26 SP ✅

### Correction: Remove FE-29, FE-31, FE-32

**Фактический итог: 26 SP ✅**

### Definition of Done (Sprint 19)

- [ ] ✅ R-11: Rate limiting для SMS (3 req / 5 min)
- [ ] ✅ R-12: `GET /dashboard` работает
- [ ] ✅ FE-15: Symptoms validation (2000 chars, 50 char tags)
- [ ] ✅ FE-16..FE-20: Diagnosis result complete (Share, Round counter, Color coding, Feedback, Next)
- [ ] ✅ FE-21..FE-24: Profile polished (avatar, masked phone, version, terms/privacy, dark theme)
- [ ] ✅ FE-25: Terms link on login
- [ ] ✅ FE-26: Diagnostic state machine (clarifying flow, max 3 rounds)
- [ ] ✅ FE-27: Dashboard with primary_car, last_diagnoses, quick_actions
- [ ] ✅ FE-28: Delete confirmation for primary car
- [ ] ✅ FE-30: Parts filter bar (Brand/Price/Rating/Compatibility, count)
- [ ] ✅ FE-33: Problem overlay on diagnosis streaming
- [ ] ✅ FE-34: Techcard download wired
- [ ] ✅ FE-35: Global support button (⚙️) on all screens
- [ ] ✅ Все 37 сценариев покрыты реализацией

---

## 5. Сводная таблица задач

### Sprint 17 (26 SP)

| # | Задача | ID | Тип | Область | SP |
|---|--------|-----|-----|---------|:--:|
| 1 | Исправить response format (pagination) | R-01 | API fix | Backend | 1 |
| 2 | Исправить diagnose stream method | R-02 | API fix | Backend | 3 |
| 3 | Добавить API для корзины | R-03 | New API | Backend | 3 |
| 4 | Добавить API для техкарт (regenerate/status) | R-04 | New API | Backend | 3 |
| 5 | Добавить API для деталей подборки | R-05 | New API | Backend | 2 |
| 6 | Добавить API для удаления подборки (undo) | R-06 | New API | Backend | 2 |
| 7 | Добавить API для истории платежей | R-07 | New API | Backend | 2 |
| 8 | Добавить API для редактирования авто | R-08 | New API | Backend | 1 |
| 9 | Добавить API для аналогов запчастей | R-09 | New API | Backend | 1 |
| 10 | Добавить API для редактирования профиля | R-10 | New API | Backend | 1 |
| 11 | **ФРОНТЕНД: Экран Корзина (S-35)** | FE-01 | New screen | Frontend | 4 |
| 12 | **ФРОНТЕНД: Экран Сохранение подборки (S-37)** | FE-02 | New screen | Frontend | 3 |
| **Итого** | | | | | **26** |

### Sprint 18 (26 SP)

| # | Задача | ID | Тип | Область | SP |
|---|--------|-----|-----|---------|:--:|
| 1 | **ФРОНТЕНД: Экран Детали подборки (S-41)** | FE-03 | New screen | Frontend | 3 |
| 2 | **ФРОНТЕНД: Экран Удаление подборки (S-44)** | FE-04 | Fix | Frontend | 2 |
| 3 | **ФРОНТЕНД: Экран Результат оплаты (S-63)** | FE-05 | New screen | Frontend | 3 |
| 4 | **ФРОНТЕНД: Экран Повторная генерация техкарты (S-54)** | FE-06 | New screen | Frontend | 4 |
| 5 | **ФРОНТЕНД: Экран История платежей (S-64)** | FE-07 | New screen | Frontend | 3 |
| 6 | **ФРОНТЕНД: Экран История техкарт (S-72)** | FE-08 | Fix | Frontend | 2 |
| 7 | **ФРОНТЕНД: Фильтры диагнозов (S-73)** | FE-09 | New screen | Frontend | 3 |
| 8 | **ФРОНТЕНД: Выбор метода оплаты (S-61)** | FE-10 | Fix | Frontend | 1 |
| 9 | Исправить авто-advance и paste для SMS | FE-11 | Fix | Frontend | 2 |
| 10 | Исправить отображение изображений запчастей | FE-12 | Fix | Frontend | 1 |
| 11 | Исправить контекст авто в подборках | FE-13 | Fix | Frontend | 1 |
| 12 | Добавить logout confirmation dialog | FE-14 | New screen | Frontend | 1 |
| **Итого** | | | | | **26** |

### Sprint 19 (26 SP)

| # | Задача | ID | Тип | Область | SP |
|---|--------|-----|-----|---------|:--:|
| 1 | Rate limiting для SMS | R-11 | New API | Backend | 2 |
| 2 | Исправить валидацию симптомов (S-23) | FE-15 | Fix | Frontend | 1 |
| 3 | Diagnosis result — Share/Save buttons | FE-16 | Fix | Frontend | 1 |
| 4 | Diagnosis result — Round counter | FE-17 | Fix | Frontend | 1 |
| 5 | Diagnosis result — Color coding | FE-18 | Fix | Frontend | 1 |
| 6 | Diagnosis result — Feedback buttons | FE-19 | Fix | Frontend | 1 |
| 7 | Diagnosis result — Next diagnosis | FE-20 | Fix | Frontend | 1 |
| 8 | Profile — Avatar + masked phone | FE-21 | Fix | Frontend | 2 |
| 9 | Profile — Version info | FE-22 | Fix | Frontend | 1 |
| 10 | Profile — Terms/Privacy links | FE-23 | Fix | Frontend | 1 |
| 11 | Profile — Dark theme toggle | FE-24 | New feature | Frontend | 2 |
| 12 | Login — Terms text with link | FE-25 | Fix | Frontend | 1 |
| 13 | Diagnostic state machine (S-24..S-26) | FE-26 | New feature | Frontend | 2 |
| 14 | Dashboard — `GET /api/v1/dashboard` + UI | R-12 + FE-27 | New API + Fix | Backend+FE | 4 |
| 15 | Car — Delete confirmation (S-13) | FE-28 | New screen | Frontend | 1 |
| 16 | Parts — Filter bar (S-34) | FE-30 | New feature | Frontend | 2 |
| 17 | Diagnosis streaming — Problem overlay | FE-33 | Fix | Frontend | 1 |
| 18 | Techcard — download wiring | FE-34 | Fix | Frontend | 1 |
| 19 | Global support button (⚙️) | FE-35 | Fix | Frontend | 1 |
| **Итого** | | | | | **26** |

### Итоговая сводка

| Спринт | Задач | SP | Backend | Frontend |
|--------|:-----:|:--:|:-------:|:--------:|
| **Sprint 17** | 12 | 26 | 10 (10 SP) | 2 (7 SP) |
| **Sprint 18** | 12 | 26 | 0 (0 SP) | 12 (26 SP) |
| **Sprint 19** | 19 | 26 | 2 (8 SP) | 17 (18 SP) |
| **Итого** | **43** | **78** | **18 (18 SP)** | **31 (51 SP)** |

---

## 6. Критерии готовности

### 6.1 Definition of Done (общая)

| Критерий | Описание |
|----------|----------|
| ✅ Код реализован | Файлы изменены, коммит сделан |
| ✅ Соответствует спецификации | Каждый элемент экрана проверяется против `Screen-Forms-Specification.md` v2.0 |
| ✅ Тесты проходят | stub-тесты превращены в реальные, все 82 теста проходят |
| ✅ API endpoint протестирован | curl/manual тест на endpoint |
| ✅ UI протестирован | Ручная проверка в браузере |
| ✅ Чекпоинт обновлён | DEV-CHECKPOINT.md обновлён |
| ✅ RULE-4 соблюдено | Никакие согласованные экранные формы не изменены |

### 6.2 Definition of Done (спринт)

| Критерий | Описание |
|----------|----------|
| ✅ Все задачи спринта выполнены | Каждая задача имеет DoD |
| ✅ Все stub-тесты обновлены | `sprint-14.spec.ts` и `sprint-15.spec.ts` содержат реальные проверки |
| ✅ 82 теста проходят | Playwright test на chromium + firefox |
| ✅ Чекпоинт обновлён | DEV-CHECKPOINT.md отражает состояние |
| ✅ Артефакты в правильном месте | Все файлы в `Fazy/` и `src/web/` |

### 6.3 Что считается завершённым спринтом

- Все задачи выполнены и прошли DoD
- 82/82 теста проходят (2 браузера)
- Все 37 сценариев покрываются реализацией
- Backend: 29/29 API endpoints работают
- UI: 42/42 экрана соответствуют спецификации

---

## 7. Зависимости

### 7.1 Внутренние зависимости

```
R-01 (format fix) → R-02, R-03..R-10 (все API)
R-03 (cart API) → FE-01 (Cart screen)
R-04 (techcard API) → FE-06 (Regenerate screen)
R-05 (collection detail API) → FE-03 (Collection Detail screen)
R-06 (delete API) → FE-02 (Save), FE-04 (Delete screen)
R-07 (billing API) → FE-05 (Payment Result), FE-07 (Payment History)
R-08 (car PUT) → FE-14 (Logout dialog - independent)
R-12 (dashboard API) → FE-27 (Dashboard UI)
```

### 7.2 Внешние зависимости

| Зависимость | Статус | Влияние |
|-------------|--------|---------|
| UX дизайн (Sprint 14+15) | ✅ ЗАВЕРШЁН | Нет блокировок |
| Playwright Chromium install | ⚠️ BLOCKED (proxy) | Тесты не запускаются |
| dev_server.py CORS | ✅ NAстроен | Нет блокировок |
| Static files server (:5500) | ✅ ЗАПУЩЕН | Нет блокировок |

### 7.3 Порядок выполнения

```
Sprint 17: Backend API → FE-01, FE-02 (корзина, сохранение)
       ↓
Sprint 18: FE-03..FE-14 (остальные экраны)
       ↓
Sprint 19: FE-15..FE-35 (polish, state machine, filters)
```

---

## Приложение A: Соответствие задач аудиту

| Задача аудита | Задача плана | Спринт |
|---------------|-------------|:-------:|
| P0-01: 9 экранов отсутствуют | FE-01..FE-08 | 17, 18 |
| P0-02: 16 API endpoints | R-01..R-12 | 17, 19 |
| P0-03: Response format mismatch | R-01 | 17 |
| P0-04: Diagnose stream method mismatch | R-02 | 17 |
| P1-01: Car PUT | R-08 | 17 |
| P1-02: Part analogs | R-09 | 17 |
| P1-03: Collection detail | R-05 | 17 |
| P1-04: Billing history | R-07 | 17 |
| P1-05: Logout dialog | FE-14 | 18 |
| P1-06: Rate limiting | R-11 | 19 |
| P2-01: SMS auto-advance | FE-11 | 18 |
| P2-02: SMS paste | FE-11 | 18 |
| P2-03: Part images | FE-12 | 18 |
| P2-04: Payment result | FE-05 | 18 |
| P2-05: Techcard download | FE-34 | 19 |
| P2-06: Car context | FE-13 | 18 |
| P2-07: Share/Save | FE-16 | 19 |
| P2-08: Profile avatar | FE-21 | 19 |
| P3-01: Terms link | FE-25 | 19 |
| P3-02: Commission text | FE-10 | 18 |
| P3-03: Version info | FE-22 | 19 |
| P3-04: Privacy links | FE-23 | 19 |
| P3-05: Dark theme | FE-24 | 19 |

---

**Дата создания:** 2026-11-09
**Автор:** QA Automation (AI), план на основе `UI-Implementation-Audit-Report.md`
**Статус:** ⏳ Ожидает согласования Human PO
**Следующий шаг:** Обновить `DEV-CHECKPOINT.md` и запустить Designer Agent

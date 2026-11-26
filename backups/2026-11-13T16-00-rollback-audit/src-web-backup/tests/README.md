# Playwright UI Tests — АвтоКулибин Web

UI-тесты для веб-SPA (`src/web/index.html`), покрывающие клиентские пути из `Client-Journey-Web.md`.

## Быстрый старт

```bash
cd src/web/tests

# 1. Установить зависимости
npm install

# 2. Установить браузеры (chromium, firefox, webkit)
npx playwright install

# 3. Запустить все тесты
npm test

# 4. Запустить в режиме отладки (откроется браузер)
npm run test:debug

# 5. Запустить с видимым UI
npm run test:headed

# 6. Запустить конкретную группу тестов
npm run test:auth
npm run test:parts
npm run test:diagnosis
npm run test:navigation
npm run test:errors

# 7. Посмотреть HTML-отчёт
npm run test:report
```

## Архитектура

```
src/web/tests/
├── playwright.config.ts      # Конфиг Playwright (проекты, браузеры, таймауты)
├── package.json              # Зависимости (playwright, typescript)
├── .gitignore
├── README.md                 # Этот файл
├── tests/                    # Файлы тестов
│   ├── auth.spec.ts          # TC-01, TC-02: Auth login + auto-login
│   ├── parts.spec.ts         # TC-08, TC-09, TC-20: Parts search + error handling
│   ├── diagnosis.spec.ts     # TC-05, TC-06: Diagnosis full cycle
│   ├── navigation.spec.ts    # TC-16: Sidebar navigation
│   ├── profile.spec.ts       # TC-12, TC-13, TC-14, TC-15: Collections, Billing, Profile
│   ├── errors.spec.ts        # TC-19, TC-20: Error paths
│   ├── sprint-14.spec.ts     # S-35, S-37, S-41, S-54: Sprint 14 UX screens
│   └── sprint-15.spec.ts     # S-44, S-61, S-63, S-64, S-73: Sprint 15 UX screens
├── fixtures/
│   ├── auth.fixture.ts       # Базовые fixtures (15 page objects)
│   └── page-objects/         # Page Object Model (15 POs)
│       ├── base-page.ts                    # Базовый класс с общими методами
│       ├── login-page.ts                   # MS-01, MS-02: Login + SMS
│       ├── dashboard-page.ts               # MS-03, MS-04: Garage + Add Car
│       ├── diagnosis-page.ts               # MS-05..MS-08: Diagnosis flow
│       ├── parts-page.ts                   # MS-09, MS-10: Parts search + detail
│       ├── collections-page.ts             # MS-11: Collections CRUD
│       ├── billing-page.ts                 # MS-14, MS-15: Billing
│       ├── profile-page.ts                 # MS-16: Profile + logout
│       ├── cart-page.ts                    # S-35: Cart (Корзина)
│       ├── techcard-page.ts                # S-54: Regenerate TechCard
│       ├── collection-detail-page.ts       # S-41: Collection Details
│       ├── delete-collection-page.ts       # S-44: Delete Collection (toast + undo)
│       ├── payment-history-page.ts         # S-64: Payment History
│       ├── techcard-history-page.ts        # S-72: TechCard History
│       └── diagnosis-filter-page.ts        # S-63, S-73: Diagnosis Filters
└── utils/
    ├── global-setup.ts       # Старт backend до тестов
    ├── global-teardown.ts    # Стоп backend после тестов
    └── test-server.ts        # Утилиты для запуска dev_server.py
```

## Page Object Model

### Original POs (8)

Каждый экран имеет Page Object с методами для взаимодействия:

```typescript
// Пример использования
test('my test', async ({ page, loginPage, dashboardPage }) => {
  // Login
  await loginPage.requestSms('+79991234567');
  await loginPage.verifySms('000000');

  // Dashboard
  await dashboardPage.addCar('Toyota', 'Camry', '2020');

  // Navigate
  await page.evaluate(() => window.navigateTo('parts'));
});
```

### Sprint 16 POs (7 new)

Добавлены для покрытия Sprint 14/15 UX экранов:

| Page Object | Screen | Сценарий | Статус экрана |
|-------------|--------|----------|:-------------:|
| `CartPage` | `#screen-cart` | S-35 (Корзина) | ⚠️ MISSING (stub) |
| `TechCardPage` | `#screen-techcard-regenerate` | S-54 (Повторная генерация) | ⚠️ MISSING (stub) |
| `CollectionDetailPage` | `#screen-collection-detail` | S-41 (Детали подборки) | ⚠️ MISSING (stub) |
| `DeleteCollectionPage` | `#screen-collections` | S-44 (Удаление) | ✅ FIXED (modal → toast) |
| `PaymentHistoryPage` | `#screen-billing` | S-64 (История платежей) | ⚠️ PARTIAL |
| `TechCardHistoryPage` | `#screen-techcards` | S-72 (История техкарт) | ⚠️ PARTIAL |
| `DiagnosisFilterPage` | `#screen-diagnosis-history` | S-63, S-73 (Фильтры диагнозов) | ✅ FOUND |

## Тестовые сценарии

| Файл | TC/Screen IDs | Описание |
|------|---------------|----------|
| `auth.spec.ts` | TC-01, TC-02, TC-02b | SMS login, auto-login with invalid/valid JWT |
| `parts.spec.ts` | TC-08, TC-09, TC-20 | Parts search, detail, network error |
| `diagnosis.spec.ts` | TC-05, TC-06 | Diagnosis full cycle, confirmation |
| `navigation.spec.ts` | TC-16 | Sidebar navigation, active state |
| `profile.spec.ts` | TC-11, TC-12, TC-13, TC-14, TC-15 | Collections CRUD, billing, profile, logout |
| `errors.spec.ts` | TC-19, TC-20b | SMS block, API error handling, 401 redirect |
| `sprint-14.spec.ts` | S-35, S-37, S-41, S-54 | Sprint 14 UX screens (4+3+4+4 = 15 SP) |
| `sprint-15.spec.ts` | S-44, S-64, S-73 | Sprint 15 UX screens (2+4+2 = 8 SP) |

## Sprint 16 — UI Test Coverage Restoration

**Goal:** Восстановить покрытие UI тестами для Sprint 14/15 экранов (26 SP, 12 задач)

### Задачи (12)

| # | Task | SP | Статус |
|---|------|:--:|--------|
| T-01 | Fix TC-02 (auto-login path) | 1 | ✅ DONE |
| T-02 | Create CartPage PO (S-35) | 2 | ✅ DONE |
| T-03 | Create TechCardPage PO (S-54) | 2 | ✅ DONE |
| T-04 | Fix deleteCollection modal bug (S-44) | 1 | ✅ DONE |
| T-05 | Create CollectionDetailPage PO (S-41) | 2 | ✅ DONE |
| T-06 | Create DeleteCollectionPage PO (S-44) | 2 | ✅ DONE |
| T-07 | Create PaymentHistoryPage PO (S-64) | 3 | ✅ DONE |
| T-08 | Create DiagnosisFilterPage PO (S-63/73) | 2 | ✅ DONE |
| T-09 | Create TechCardHistoryPage PO (S-72) | 2 | ✅ DONE |
| T-10 | Create sprint-14.spec.ts test file | 3 | 🟡 PENDING |
| T-11 | Create sprint-15.spec.ts test file | 3 | 🟡 PENDING |
| T-12 | Run full test suite & verify | 1 | 🟡 PENDING |

### App-Side Fixes

| Fix | File | Описание |
|-----|------|----------|
| TC-02 bug | `src/web/index.html` | Catch-блок init: добавлен `navigateTo('login')` при invalid JWT |
| deleteCollection | `collections-page.ts` | Modal → Toast with undo (per S-44 spec) |

## Требования

- **Node.js** ≥ 18
- **Бэкенд**: `src/backend/dev_server.py` (запускается автоматически через global-setup)
- **Браузеры**: Chromium (default), Firefox, WebKit

## Статус

- ✅ Scaffold создан
- ✅ Page Objects для всех 15 экранов (8 original + 7 Sprint 16)
- ✅ TC-02 fixed (auto-login path)
- ✅ deleteCollection fixed (modal → toast)
- ✅ 6 existing test files (18 TC mapping)
- ✅ Playwright config (chromium + firefox, system Chrome channel)
- 🟡 Sprint 14/15 test files (sprint-14.spec.ts, sprint-15.spec.ts) — PENDING
- ⚠️ **Требует запущенный `dev_server.py` на localhost:8000**
- ⚠️ **Требует настройку backend mock SMS** — `dev_server.py` должен принимать тестовый SMS-код
- ⚠️ **Браузеры Playwright нужно установить** — `npx playwright install` (blocked by corporate proxy, use system Chrome)

## Как запустить (когда backend готов)

```bash
# 1. Запустить бэкенд
cd src/backend && python dev_server.py

# 2. В другом терминале — тесты
cd src/web/tests
npx playwright test --project=chromium
```

## Решение проблем с загрузкой браузеров

Если `npx playwright install` блокируется корпоративным прокси:

```bash
# Использовать системный Chrome (установлен по умолчанию в конфиге)
npx playwright test --project=chromium

# Или установить браузеры через VPN / другой канал
npx playwright install --with-deps
```

## Добавление нового тест-кейса

1. Определить TC в `Fazy/1-Design/Test-Cases-Web.md`
2. Создать новый файл в `tests/` или добавить `test.describe` в существующий
3. Использовать page objects из `fixtures/page-objects/`
4. Привязать TC-ID в `test.describe()` name

## Настройка backend для тестов

Для успешного прохождения TC-01 (SMS login) необходимо:

1. `dev_server.py` должен генерировать фиксированный SMS-код для тестов
2. Код должен быть логирован в stdout или доступен через тестовый endpoint
3. CORS config должен разрешать запросы с `localhost`

Пример: в `dev_server.py` добавить:
```python
if os.environ.get('ENVIRONMENT') == 'test':
    TEST_SMS_CODE = '000000'
```

## Ручной запуск без global-setup

Если backend уже запущен на `localhost:8000`:

```bash
# Terminal 1: Backend
cd src/backend && python dev_server.py

# Terminal 2: Tests
cd src/web/tests
npx playwright test --project=chromium
```

## Скриншоты и видео

По умолчанию при падении теста:
- Скриншот сохраняется в `test-results/<test-name>/`
- Видео сохраняется в `test-results/<test-name>/`
- Trace сохраняется для Playwright Trace Viewer

```bash
# Открыть trace
npx playwright show-trace test-results/<test-name>/trace.zip
```

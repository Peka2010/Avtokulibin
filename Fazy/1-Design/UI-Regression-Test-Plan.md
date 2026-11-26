# План регрессионного тестирования UI — АвтоКулибин Web

**Дата:** 2026-11-09
**Фаза:** 2.0 (Implementation)
**Проект:** AI-агент «Автоконсультант АвтоКулибин» — Web SPA
**Фреймворк:** Playwright (Chromium + Firefox)
**Статус:** Подготовка к Sprint 17

---

## Оглавление

1. [Обзор и цели](#1-обзор-и-цели)
2. [Матрица покрытия экранов](#2-матрица-покрытия-экранов)
3. [Реестр тестов](#3-реестр-тестов)
4. [Стратегия выполнения регрессии](#4-стратегия-выполнения-регрессии)
5. [План по фазам](#5-план-по-фазам)
6. [Критерии запуска и пропуска](#6-критерии-запуска-и-пропуска)
7. [Матрица рисков](#7-матрица-рисков)
8. [Отчётность](#8-отчётность)

---

## 1. Обзор и цели

### 1.1 Цель регрессии

Обеспечить качество выпуска путём автоматизированной проверки всех пользовательских сценариев Web SPA после:
- Изменений в UI/UX (Sprint 14/15 UX экраны)
- Backend-изменений (API endpoints, auth flow)
- Инфраструктурных изменений (dev_server, CI)

### 1.2 Область применения

| Компонент | Покрытие |
|-----------|----------|
| **Web SPA** (`index.html`) | 15 экранов + модалки |
| **Playwright UI Tests** | 82 теста (38 на браузер) |
| **Браузеры** | Chromium, Firefox |
| **API** | Mock-сервер на :8000 |

### 1.3 Что НЕ входит в регрессию (отдельные задачи)

| Компонент | Причина |
|-----------|---------|
| iOS native tests | Отдельный фреймворк (Xcode) |
| Android native tests | Отдельный фреймворк (Gradle) |
| Backend unit/integration tests | pytest, отдельный пайплайн |
| Load/Performance tests | Отдельный фреймворк (k6) |

---

## 2. Матрица покрытия экранов

### 2.1 Экраны и статус покрытия

| # | Экран | Screen ID | Page Object | TC ID | Статус | Тестов |
|---|-------|-----------|-------------|-------|:------:|:------:|
| 0.1 | Dashboard (Главный) | `#screen-dashboard` | `DashboardPage` | — | ✅ | 3 |
| 1.1 | Ввод номера телефона | `#screen-login` | `LoginPage` | TC-01 | ✅ | 1 |
| 1.2 | SMS верификация | `#screen-sms-verify` | `LoginPage` | TC-01 | ✅ | 2 |
| 1.2b | Авто-логин | — | `LoginPage` | TC-02, TC-02b | ✅ | 2 |
| 2.1 | Гараж (My Cars) | `#screen-dashboard` | `DashboardPage` | — | ✅ | 3 |
| 2.2 | Добавить авто | `#screen-garage-add` | `DashboardPage` | — | ✅ | 1 |
| 3.1 | Выбор авто для диагностики | `#screen-diagnosis-start` | `DiagnosisPage` | TC-05 | ✅ | 1 |
| 3.2 | Ввод симптомов | `#screen-diagnosis-input` | `DiagnosisPage` | TC-05 | ✅ | 1 |
| 3.3 | Стриминг AI | `#screen-diagnosis-streaming` | `DiagnosisPage` | TC-05 | ✅ | 1 |
| 3.4 | Результат диагностики | `#screen-diagnosis-result` | `DiagnosisPage` | TC-05 | ✅ | 1 |
| 3.5 | История диагнозов | `#screen-diagnosis-history` | `DiagnosisPage` | TC-06 | ✅ | 1 |
| 4.1 | Поиск запчастей | `#screen-parts` | `PartsPage` | TC-08 | ✅ | 2 |
| 4.2 | Детали запчасти | `#screen-parts` | `PartsPage` | TC-09 | 🟡 | 1 |
| 5.1 | Коллекции (список) | `#screen-collections` | `CollectionsPage` | TC-12 | ✅ | 2 |
| 5.2 | Создать коллекцию | `#create-collection-modal` | `CollectionsPage` | TC-12 | ✅ | 1 |
| 5.4 | Детали подборки | `#screen-collection-detail` | `CollectionDetailPage` | — | ⚠️ | 0 (stub) |
| 5.5 | Удаление подборки | — | `DeleteCollectionPage` | — | ⚠️ | 0 (stub) |
| 6.1 | Формирование техкарты | — | `TechCardPage` | — | ⚠️ | 0 (stub) |
| 6.2 | Просмотр техкарты | — | `TechCardPage` | — | ⚠️ | 0 (stub) |
| 6.3 | Пересмотр техкарты | — | `TechCardPage` | — | ⚠️ | 0 (stub) |
| 6.5 | Повторная генерация | — | `TechCardPage` | S-54 | ⚠️ | 3 (stub) |
| 7.1 | Переход к оплате | — | `BillingPage` | — | ✅ | 1 |
| 7.2 | Результат оплаты | — | `PaymentHistoryPage` | S-63 | ⚠️ | 1 (stub) |
| 8.2 | История техкарт | `#screen-techcards` | `TechCardHistoryPage` | S-72 | ⚠️ | 2 (stub) |
| 9.1 | Профиль | `#screen-profile` | `ProfilePage` | TC-14 | ✅ | 1 |
| — | Выход из системы | — | `ProfilePage` | TC-15 | ✅ | 1 |
| — | Корзина (S-35) | `#screen-cart` | `CartPage` | S-35 | ⚠️ | 3 (stub) |
| — | Сохранение подборки (S-37) | — | `CollectionsPage` | S-37 | ⚠️ | 2 (stub) |
| — | История платежей (S-64) | — | `PaymentHistoryPage` | S-64 | ⚠️ | 4 (stub) |
| — | Фильтры диагнозов (S-73) | — | `DiagnosisFilterPage` | S-73 | ⚠️ | 2 (stub) |

### 2.2 Сводка покрытия

| Категория | Всего | ✅ Протестировано | ⚠️ Stub | ❌ Нет теста |
|-----------|:-----:|:-----------------:|:-------:|:-----------:|
| **Основные экраны (Sprint 0-5)** | 18 | 13 | 0 | 5 |
| **Sprint 14 (UX)** | 4 | 0 | 4 | 0 |
| **Sprint 15 (UX)** | 5 | 0 | 5 | 0 |
| **ВСЕГО** | **27** | **13 (48%)** | **9 (33%)** | **5 (19%)** |

### 2.3 Глубина покрытия по сценариям

| Функция | Покрытие | Примечание |
|---------|:--------:|------------|
| Auth (login, SMS, auto-login) | 100% | Полный цикл |
| Garage (CRUD cars) | 80% | Create/Read есть, Update/Delete отсутствуют |
| Diagnosis (full cycle) | 70% | Start→Input→Result есть, Streaming и Confirm неполные |
| Parts (search, detail) | 60% | Search OK, Detail stub |
| Collections (CRUD) | 80% | Create/Read OK, Delete stub |
| Collections Detail (S-41) | 20% | Stub PO |
| Delete Collection (S-44) | 30% | Stub PO |
| Cart (S-35) | 10% | Stub PO |
| Save Collection (S-37) | 20% | Stub PO |
| TechCard (regenerate S-54) | 15% | Stub PO |
| Payment (billing) | 60% | Billing screen OK, result/pay stub |
| Payment History (S-64) | 20% | Stub PO |
| Profile + Logout | 80% | Profile OK, Logout stub |
| Navigation | 100% | Полное покрытие sidebar |
| Error handling | 60% | 401, 503 OK, SMS block partial |

---

## 3. Реестр тестов

### 3.1 Существующие тесты (8 файлов, 82 теста)

| Файл | TC/Screen IDs | Chromium | Firefox | Статус |
|------|---------------|:--------:|:-------:|:------:|
| `auth.spec.ts` | TC-01, TC-02, TC-02b | 3 | 3 | ✅ |
| `diagnosis.spec.ts` | TC-05, TC-06 | 2 | 2 | ✅ |
| `errors.spec.ts` | TC-19, TC-20, TC-20b | 3 | 3 | ✅ |
| `navigation.spec.ts` | TC-16a, TC-16b, TC-16c | 3 | 3 | ✅ |
| `parts.spec.ts` | TC-08, TC-09, TC-20 | 3 | 3 | ✅ |
| `profile.spec.ts` | TC-11, TC-12, TC-13, TC-14, TC-15 | 5 | 5 | ✅ |
| `sprint-14.spec.ts` | S-35, S-37, S-41, S-54 | 11 | 11 | 🟡 Stub |
| `sprint-15.spec.ts` | S-44, S-63, S-64, S-72, S-73 | 11 | 11 | 🟡 Stub |

### 3.2 Архитектура тестов

```
src/web/tests/
├── playwright.config.ts          # Конфиг: chromium (system Chrome), firefox
├── fixtures/
│   ├── auth.fixture.ts           # 15 page objects (8 original + 7 Sprint 16)
│   └── page-objects/
│       ├── base-page.ts                  # Базовый класс
│       ├── login-page.ts                 # S-01, S-02
│       ├── dashboard-page.ts             # S-03, S-04
│       ├── diagnosis-page.ts             # S-05..S-08
│       ├── parts-page.ts                 # S-09, S-10
│       ├── collections-page.ts           # S-11
│       ├── billing-page.ts               # S-14, S-15
│       ├── profile-page.ts               # S-16
│       ├── cart-page.ts                  # S-35 (NEW)
│       ├── techcard-page.ts              # S-54 (NEW)
│       ├── collection-detail-page.ts     # S-41 (NEW)
│       ├── delete-collection-page.ts     # S-44 (NEW)
│       ├── payment-history-page.ts       # S-64 (NEW)
│       ├── techcard-history-page.ts      # S-72 (NEW)
│       └── diagnosis-filter-page.ts      # S-63, S-73 (NEW)
├── tests/
│   ├── auth.spec.ts            # Auth SMS + auto-login
│   ├── diagnosis.spec.ts        # Diagnosis full cycle
│   ├── errors.spec.ts           # Error paths (401, 503, SMS block)
│   ├── navigation.spec.ts       # Sidebar navigation
│   ├── parts.spec.ts            # Parts search + detail
│   ├── profile.spec.ts          # Collections CRUD, Billing, Profile, Logout
│   ├── sprint-14.spec.ts        # S-35, S-37, S-41, S-54 (stub)
│   └── sprint-15.spec.ts        # S-44, S-63, S-64, S-72, S-73 (stub)
└── utils/
    ├── global-setup.ts          # Start dev_server
    ├── global-teardown.ts       # Stop dev_server
    └── test-server.ts           # Dev server utilities
```

---

## 4. Стратегия выполнения регрессии

### 4.1 Уровни регрессии

| Уровень | Описание | Тесты | Частота |
|---------|----------|-------|---------|
| **Smoke** | Критический путь: Login → Dashboard → Diagnosis → Parts | 10 тестов | Каждый коммит |
| **Full** | Все 82 теста, все браузеры | 82 теста | Каждый PR + nightly |
| **Targeted** | Только затронутые модификациями тесты | Динамически | Каждая правка |
| **E2E** | Полный пользовательский путь от login до оплаты | 15+ тестов | Релиз-кандидат |

### 4.2 Smoke-тесты (критический путь)

| # | Тест | Покрытие |
|---|------|----------|
| S-01 | TC-01: Login → Dashboard | Auth + Garage |
| S-02 | TC-16: Sidebar navigation | Все экраны |
| S-03 | TC-08: Parts search | Parts |
| S-04 | TC-05: Diagnosis start | Diagnosis |
| S-05 | TC-14: Profile page | Profile |
| S-06 | TC-16c: Single screen visibility | Navigation |
| S-07 | TC-20: Parts 503 error | Error handling |
| S-08 | TC-20b: 401 redirect | Auth |
| S-09 | TC-12: Create collection | Collections |
| S-10 | TC-15: Logout | Profile |

### 4.3 Targeted-тесты (динамический выбор)

| Затронутый файл | Какие тесты запускать |
|-----------------|----------------------|
| `index.html` | Все экранные тесты + navigation + auth |
| `auth.js` / `api.js` | auth.spec.ts, errors.spec.ts |
| Любой `page-objects/*.ts` | Тест-файл, использующий этот PO |
| `dev_server.py` | Все API-dependent тесты |
| `css/` | Все экраны + screenshot diff |
| `src/web/js/` | Тесты, использующие модифицированные JS модули |

### 4.4 Цепочки зависимостей

```
Login (TC-01)
  └─> Dashboard (TC-16)
       ├─> Garage Add Car
       └─> Diagnosis (TC-05)
            ├─> Parts (TC-08)
            │    └─> Collection (TC-12)
            └─> History (TC-06)
                  ├─> Billing (TC-11)
                  └─> Profile (TC-14)
                       └─> Logout (TC-15)
```

---

## 5. План по фазам

### Фаза 1: Подготовка инфраструктуры

| # | Задача | Ответственный | Статус |
|---|--------|--------------|:------:|
| F-01 | Исправить Chrome channel hang | QA Engineer | ⚠️ BLOCKED |
| F-02 | Настроить proxy для `npx playwright install chromium` | DevOps | ⚠️ BLOCKED |
| F-03 | Запустить dev_server на :8000 с API endpoints | DevOps | ✅ |
| F-04 | Запустить static server на :5500 | DevOps | ✅ |
| F-05 | Синхронизировать CORS между :5500 и :8000 | Backend | ✅ |
| F-06 | Подготовить mock SMS code в dev_server | Backend | ⚠️ PARTIAL |
| F-07 | Настроить CI для Playwright (если есть CI) | DevOps | ❌ |

**Критический путь:** F-01 или F-02 → блокирует все тесты

### Фаза 2: Smoke-тестирование (когда инфраструктура готова)

| # | Тест | Ожидаемый результат | Приоритет |
|---|------|-------------------|:---------:|
| S-01 | TC-01: Login → Dashboard | ✅ Dashboard visible + JWT | P0 |
| S-02 | TC-16: Sidebar navigation | ✅ Все 7 переходов успешны | P0 |
| S-03 | TC-08: Parts search | ✅ API call + grid update | P0 |
| S-04 | TC-05: Diagnosis start | ✅ Screens visible | P1 |
| S-05 | TC-14: Profile page | ✅ Profile visible | P1 |
| S-06 | TC-16c: Single screen | ✅ 1 screen visible | P0 |
| S-07 | TC-20: Parts 503 | ✅ Error state graceful | P1 |
| S-08 | TC-20b: 401 redirect | ✅ Login shown | P0 |
| S-09 | TC-12: Create collection | ✅ Modal opens + saves | P1 |
| S-10 | TC-15: Logout | ✅ Token cleared | P1 |

**Критерий перехода:** 10/10 smoke-тестов прошли

### Фаза 3: Full-регрессия

После успешного smoke-тестирования:

| # | Тест-файл | Кол-во | Ожидаемый проход | Приоритет |
|---|-----------|:------:|:----------------:|:---------:|
| 1 | `auth.spec.ts` | 3 | 3/3 | P0 |
| 2 | `navigation.spec.ts` | 3 | 3/3 | P0 |
| 3 | `parts.spec.ts` | 3 | 3/3 | P1 |
| 4 | `diagnosis.spec.ts` | 2 | 2/2 | P1 |
| 5 | `profile.spec.ts` | 5 | 5/5 | P1 |
| 6 | `errors.spec.ts` | 3 | 3/3 | P0 |
| 7 | `sprint-14.spec.ts` | 11 | 0/11 (stub) | P2 |
| 8 | `sprint-15.spec.ts` | 11 | 0/11 (stub) | P2 |

**Ожидаемый результат:**
- Фазы 1-6: 19/20 прошли (95%)
- Фазы 7-8: 0/22 прошли (ожидается — stub PO)
- **Итого: 19/42 проверено, 23 stub**

### Фаза 4: Углублённое тестирование (пост-Stub)

Когда экраны S-35, S-41, S-54 будут реализованы в `index.html`:

| # | Экран | Тесты | Действия |
|---|-------|-------|----------|
| S-35 | Корзина | 3 теста | Заменить stub на реальные проверки DOM |
| S-37 | Сохранение подборки | 2 теста | Подключить API, проверить авто-название |
| S-41 | Детали подборки | 3 теста | Inline rename, remove item, edit |
| S-44 | Удаление подборки | 2 теста | Toast + undo workflow |
| S-54 | Повторная генерация | 3 теста | Progress stages, versioning, history |
| S-63 | Результат оплаты | 1 тест | Return to shop button |
| S-64 | История платежей | 4 теста | Grouping, download receipt, retry |
| S-72 | История техкарт | 2 теста | Version badges, export |
| S-73 | Фильтры диагнозов | 2 теста | Car/period filters |

---

## 6. Критерии запуска и пропуска

### 6.1 Критерии успешного прохождения

| Критерий | Порог | Статус |
|----------|:-----:|:------:|
| Smoke-тесты | 10/10 (100%) | ❌ BLOCKED (infra) |
| Full-регрессия (фаза 1-6) | 19/20 (95%) | ❌ BLOCKED (infra) |
| Full-регрессия (фаза 7-8 stub) | N/A | ✅ EXPECTED FAIL |
| Critical bugs | 0 | ❓ |
| High bugs | ≤ 2 | ❓ |

### 6.2 Критерии пропуска регрессии

| Сценарий | Можно пропустить | Условие |
|----------|------------------|---------|
| **Полная регрессия** | ❌ Нет | Всегда требуется |
| **Smoke-тесты** | ✅ Да | Только документальные правки (README, GLOSSARY) |
| **Targeted-тесты** | ✅ Да | Изменены только backend-модели без UI |
| **Sprint 14/15 stub-тесты** | ✅ Да | Пока экраны не реализованы |

### 6.3 Критерии блокировки релиза

| Критерий | Описание |
|----------|----------|
| ❌ Critical bug | P0 bug в auth, navigation, или core flow |
| ❌ Smoke-тест < 80% | Меньше 8/10 smoke-тестов прошли |
| ❌ Regression failure > 10% | Меньше 90% full-регрессии прошли |
| ❌ Regressions from previous | Был passing → стал failing |

---

## 7. Матрица рисков

### 7.1 Технические риски

| # | Риск | Вероятность | Влияние | Митигация |
|---|------|:-----------:|:-------:|-----------|
| R-01 | Chrome channel hang | Высокая | Критическое | Использовать system Chrome с debug flags |
| R-02 | Proxy блокирует playwright install | Высокая | Критическое | Настроить npm proxy + playwright CDN mirror |
| R-03 | CORS между :5500 и :8000 | Средняя | Высокая | Уже настроен в dev_server.py |
| R-04 | Mock SMS код не совпадает | Средняя | Высокая | Жестко задать TEST_SMS_CODE в dev_server |
| R-05 | Network timeout на slow CI | Низкая | Средняя | Увеличить navigationTimeout до 60s |
| R-06 | Race condition в SPA navigation | Низкая | Средняя | Добавить explicit waits + fallback timeouts |

### 7.2 Процессные риски

| # | Риск | Влияние | Митигация |
|---|------|:-------:|-----------|
| P-01 | Разработчики не запускают smoke-тесты локально | Высокое | Добавить pre-commit hook |
| P-02 | Stub-тесты забывают заменить на реальные | Среднее | Добавить трекер в DEV-CHECKPOINT |
| P-03 | Сдвиг UI-селекторов после рефакторинга | Средняя | Page Object Model уже защищает |
| P-04 | Разница между dev и production окружениями | Высокое | Добавить e2e в CI с production-like env |

---

## 8. Отчётность

### 8.1 Автоматическая генерация отчётов

Playwright автоматически создаёт:

| Отчёт | Путь | Когда генерируется |
|-------|------|-------------------|
| HTML Report | `playwright-report/index.html` | После каждого `npm test` |
| Test Results JSON | `test-results.json` | В CI |
| Screenshots | `test-results/<test-name>/` | При падении теста |
| Video | `test-results/<test-name>/` | При падении теста |
| Trace | `test-results/<test-name>/trace.zip` | При падении теста (retain-on-failure) |

### 8.2 Ручной анализ при падении

При любом отказе в регрессии:

1. Открыть trace: `npx playwright show-trace test-results/<name>/trace.zip`
2. Проверить селлшот в хронологии шагов
3. Определить: CSS selector mismatch, timeout, JS error, или API failure
4. Классифицировать баг: P0 (critical) → P1 (high) → P2 (medium) → P3 (low)
5. Создать задачу в SberTrack / JIRA с ссылкой на trace

### 8.3 Метрики для отслеживания

| Метрика | Целевое значение | Текущее |
|---------|------------------|---------|
| Smoke-тесты | 10/10 (100%) | 0/10 (BLOCKED) |
| Full-регрессия (фаза 1-6) | 19/20 (95%) | 0/20 (BLOCKED) |
| Stub-тесты (фаза 7-8) | N/A | 22 stub (ожидается) |
| Среднее время выполнения | < 5 мин | N/A |
| Flaky-тесты | 0 | N/A |

---

## Приложения

### Приложение A: Команды для запуска

```bash
cd src/web/tests

# Smoke-тесты (быстрый старт)
npx playwright test tests/auth.spec.ts tests/navigation.spec.ts tests/errors.spec.ts --project=chromium

# Full-регрессия
npx playwright test --project=chromium --project=firefox

# Targeted-тесты (например, при правке auth)
npx playwright test tests/auth.spec.ts tests/errors.spec.ts --project=chromium

# С визуальным UI (для отладки)
npx playwright test --headed

# Debug mode (открывается браузер)
npx playwright test --debug

# HTML Report
npx playwright test --reporter=html
open playwright-report/index.html

# Показать trace упавшего теста
npx playwright show-trace test-results/<test-name>/trace.zip
```

### Приложение B: Чек-лист перед запуском регрессии

- [ ] dev_server.py запущен на :8000 (`curl http://localhost:8000/api/v1/health` → 200)
- [ ] Static files на :5500 (`curl http://localhost:5500/index.html` → 200 OK)
- [ ] CORS настроен (API accepts requests from :5500)
- [ ] Mock SMS code установлен в dev_server (код: `482159`)
- [ ] Chrome.app запущен хотя бы раз (разрешения macOS)
- [ ] `npm install` выполнен (зависимости обновлены)
- [ ] Chrome channel доступен: `which google-chrome`

### Приложение C: Troubleshooting

| Проблема | Решение |
|----------|---------|
| Chrome channel hang на `page.goto()` | Попробовать `--no-sandbox --disable-gpu` флаги Chrome |
| Playwright не может скачать браузер | Настроить `HTTPS_PROXY` + `npx playwright install --force` |
| CORS error при API calls | Проверить `allow_origins` в dev_server.py CORS middleware |
| SMS verification fails | Проверить mock code в dev_server.py (`482159`) |
| Tests timeout на networkidle | Использовать `domcontentloaded` или увеличить `navigationTimeout` |
| Селекторы не найдены | Проверить, что экран `#screen-X` существует в index.html |

---

**Дата обновления:** 2026-11-09
**Автор:** QA Automation (Playwright)
**Ревизор:** —
**Следующая ревизия:** После решения F-01 (Chrome channel hang)

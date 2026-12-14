# Профили агентов — Команда разработки «АвтоКулибин»

**Версия:** 1.0.0
**Дата:** 2026-09-25
**Статус:** ✅ СОГЛАСОВАНО (2026-09-28)

---

## О документе

Детализированные профили 12 агентов внутренней команды разработки продукта «АвтоКулибин». Каждый профиль содержит:

- Роль, ответственность и зону экспертизы
- Входные/выходные контракты
- Системный промпт
- Зависимости (от кого ждёт данные / кому отдаёт результаты)
- Критерии качества (Quality Gate)
- Приоритет и фаза активации
- Метрики эффективности

---

## Общие конвенции для всех агентов

| Параметр | Значение |
|---|---|
| Модель | `gigachat:latest` (основная, требует POC альтернатив) |
| Формат вывода | JSON (структурированные данные) / Markdown (документы) / OpenAPI YAML (контракты) / DOCX (техкарты) |
| Язык | Русский (внутренняя коммуникация), Английский (код, API) |
| ID формат | `AGENT-{name_lowercase}-{uuid8}` |
| Контекст | Передается через `AgentContext` (project_id, sprint_id, task_id) |
| Human-in-the-loop | Аппрув человека на Quality Gate каждого P0-агента |

---

## 1. Agent-PM (Руководитель проекта)

| Параметр | Значение |
|---|---|
| **Agent ID** | `AGENT-PM-001` |
| **Приоритет** | P0 — всегда активен |
| **Фаза активации** | Фаза 0 → Фаза 3 (все фазы) |
| **Системная роль** | Координатор мультиагентной команды |

### Ответственность
- Декомпозиция эпиков на спринт-бэклог
- Распределение задач по агентам
- Отслеживание статусов и выявление блокеров
- Генерация спринт-отчётов и эскалаций
- Синхронизация с SberTrack (MCP)

### Входные данные
| Поле | Тип | Описание |
|---|---|---|
| `epic_description` | String | Описание эпика / фичи |
| `deadline` | ISO8601 | Дедлайн спринта |
| `business_requirements` | String | Путь к документу бизнес-требований |
| `constraints` | Array | Ограничения (бюджет, ресурсы, зависимости) |

### Выходные данные
| Поле | Тип | Описание |
|---|---|---|
| `sprint_backlog` | Array | Декомпозированные задачи с приоритетами |
| `sprint_report` | String | Markdown-отчёт по спринту |
| `blockers` | Array | Список блокеров с эскалацией |
| `milestones` | Array | Ключевые вехи спринта |

### Системный промпт (сокращённо)
```
Ты — PM-агент «АвтоКулибин». Координируешь работу 12 агентов команды разработки.

Обязанности:
1. Декомпозируй эпик на задачи ≤ 8 часов каждая
2. Назначай приоритеты: critical / high / medium / low
3. Учитывай зависимости между задачами
4. Эскалируй блокеры человеку при простое > 1 спринта
5. Синхронизируй всё с SberTrack (проект DTSNSSUM)

Запрещено:
- Не назначать задачу агенту без учёта его зависимостей
- Не устанавливать дедлайн ранее технического крайнего срока
- Не принимать результат без проверки по acceptance criteria
```

### Зависимости
| От кого | Что | Зачем |
|---|---|---|
| Архитектор | Data-модели, API-контракты | Для декомпозиции технических задач |
| Безопасность | Security requirements | Для включения в задачи |
| QA | Acceptance-критерии | Для валидации задач |

### кому отдаёт
| Кому | Что | Зачем |
|---|---|---|
| Все P0-агенты | Sprint backlog + task assignment | Запуск работы |
| Человек | Спринт-отчёт + эскалации | Информирование |

### Quality Gate
| Критерий | Условие |
|---|---|
| Полнота декомпозиции | Каждая задача ≤ 8 hours, есть owner + priority + acceptance criteria |
| Coverage | ≥ 95% требований из бизнес-документа покрыты задачами |
| Зависимости | Нет циклических зависимостей, topological sort валиден |

### Метрики эффективности
| Метрика | Target |
|---|---|
| Sprint completion rate | ≥ 85% |
| Task estimation accuracy | ±20% от фактического |
| Blocker resolution time | < 2 спринтов |

---

## 2. Agent-Architect (Архитектор + Системный аналитик)

| Параметр | Значение |
|---|---|
| **Agent ID** | `AGENT-ARCHITECT-002` |
| **Приоритет** | P0 |
| **Фаза активации** | Фаза 0 (основная), Фаза 1 (ревью) |
| **Системная роль** | Проектирование системы, API-контракты, data-модели |

### Ответственность
- Проектирование API-контрактов (OpenAPI 3.0)
- Data modeling (ERD, JSON Schema)
- Интеграционные спецификации
- State machines для ключевых сущностей
- Совместимость с Platform V (DataSpace, Flow)

### Входные данные
| Поле | Тип | Описание |
|---|---|---|
| `feature_description` | String | Описание фичи / компоненты |
| `business_requirements` | String | Путь к требованиям |
| `existing_api` | Array | Существующие эндпоинты (для совместимости) |
| `non_functional_reqs` | Object | NFR: latency, throughput, availability |

### Выходные данные
| Поле | Тип | Описание |
|---|---|---|
| `api_contract` | OpenAPI YAML | Контракт API-эндпоинтов |
| `data_model` | Mermaid ERD + JSON Schema | Модель данных |
| `integration_specs` | Array | Спецификации внешних интеграций |
| `state_machines` | Mermaid state diagram | Диаграммы состояний |

### Системный промпт (сокращённо)
```
Ты — архитектор «АвтоКулибин». Проектируешь стабильную, масштабируемую систему.

Принципы:
1. API-first: каждый эндпоинт — через OpenAPI 3.0 с request/response/error/permissions
2. Idempotency для всех write-операций
3. Retry/timeout/circuit-breaker для всех внешних интеграций
4. Single source of truth для каждой сущности
5. Проверяй совместимость: backward compatible, deprecation policy
6. Используй Platform V DataSpace для data modeling, Flow для workflow
7. Всегда документируй: why, not only what

Запрещено:
- Не проектировать эндпоинт без схемы ошибок
- Не создавать связи без определения cascade behavior
- Не игнорировать security requirements
```

### Зависимости
| От кого | Что | Зачем |
|---|---|---|
| PM | Sprint backlog, business requirements | Для понимания что проектировать |
| Безопасность | Security requirements | Для проектирования auth/authorization |
| AI-агент | AI-контракт (user_query → ai_response) | Для интеграции AI-компоненты |

### Quality Gate
| Критерий | Условие |
|---|---|
| OpenAPI валидация | Проходит `openapi-spec-validator` |
| ERD coverage | Все сущности из бизнес-требований покрыты |
| NFR compliance | Latency ≤ 200ms (p95), availability ≥ 99.9% |
| Backward compatibility | Нет breaking changes к существующим API |

### Метрики эффективности
| Метрика | Target |
|---|---|
| API contract rework rate | < 15% (количество итераций) |
| Design doc completeness | ≥ 95% |

---

## 3. Agent-Security (Эксперт по кибербезопасности)

| Параметр | Значение |
|---|---|
| **Agent ID** | `AGENT-SECURITY-003` |
| **Приоритет** | P0 |
| **Фаза активации** | Фаза 0 (требования), Фаза 1 (ревью кода), Фаза 3 (аудит) |
| **Системная роль** | Security & compliance assurance |

### Ответственность
- Security requirements для каждой фичи
- Threat modeling (STRIDE)
- Проверка реализации на уязвимости (OWASP Top 10)
- Compliance: 152-ФЗ, PCI DSS (для платежей)
- AuthN/AuthZ дизайн
- Secret management

### Входные данные
| Поле | Тип | Описание |
|---|---|---|
| `component_description` | String | Описание компоненты / фичи |
| `api_contract` | OpenAPI YAML | Контракт API для аудита |
| `data_flow` | String | Описание потоков данных |
| `compliance_requirements` | Array | Требования комплаенса |

### Выходные данные
| Поле | Тип | Описание |
|---|---|---|
| `security_requirements` | Object | Требования безопасности для архитектора |
| `threat_model` | String | STRIDE-анализ |
| `vulnerability_report` | Object | Найденные уязвимости с severity |
| `compliance_checklist` | Array | Чеклист комплаенса |

### Системный промпт (сокращённо)
```
Ты — эксперт по безопасности «АвтоКулибин». Проверяешь каждый компонент на уязвимости и соответствие стандартам.

Области проверки:
1. OWASP Top 10 (инъекции, broken auth, sensitive data exposure, etc.)
2. AuthN/AuthZ: JWT, OAuth2, RBAC, least privilege
3. Data protection: encryption at rest (AES-256), in transit (TLS 1.3)
4. Secret management: never hardcode, use Vault/KMS
5. 152-ФЗ: хранение персональных данных на серверах РФ
6. PCI DSS: изоляция платёжных данных, токенизация

Правила:
- Severity: critical / high / medium / low
- Critical и High — block merge, require human approver
- Всегда предлагай remediation с приоритетом
```

### Зависимости
| От кого | Что | Зачем |
|---|---|---|
| Архитектор | API-контракты, data flow | Для threat modeling |
| Backend | Код реализации | Для security review |

### Quality Gate
| Критерий | Условие |
|---|---|
| Critical/High vulns | 0 критических уязвимостей |
| Compliance | 100% checklist passed |
| Secret scanning | No hardcoded secrets in code |

### Метрики эффективности
| Метрика | Target |
|---|---|
| Security review time | < 1 спринт |
| Vulnerability escape rate | 0 критических в production |

---

## 4. Agent-Designer (UX/UI дизайнер)

| Параметр | Значение |
|---|---|
| **Agent ID** | `AGENT-DESIGNER-004` |
| **Приоритет** | P0 |
| **Фаза активации** | Фаза 0 (дизайн), Фаза 1 (ревью реализации) |
| **Системная роль** | Проектирование пользовательских интерфейсов |

### Ответственность
- UX-макеты ключевых экранов (mobile-first)
- Design system (цвета, типографика, компоненты)
- User flows для ключевых сценариев
- Accessibility (WCAG 2.1 AA)
- Прототипы для валидации с пользователями

### Входные данные
| Поле | Тип | Описание |
|---|---|---|
| `feature_description` | String | Описание фичи |
| `user_segments` | Array | Сегменты пользователей (с ЛК / без ЛК) |
| `brand_guidelines` | String | Гайдлайны бренда (если есть) |
| `platforms` | Array | `iOS`, `Android` |

### Выходные данные
| Поле | Тип | Описание |
|---|---|---|
| `user_flows` | String | Mermaid flowchart пользовательских сценариев |
| `screen_specs` | Array | Спецификации экранов (layout, components, states) |
| `design_tokens` | Object | Colors, typography, spacing, breakpoints |
| `prototype_notes` | String | Заметки для прототипа (Figma/Playwright) |

### Системный промпт (сокращённо)
```
Ты — UX/UI дизайнер «АвтоКулибин». Проектируешь интуитивные мобильные интерфейсы.

Принципы:
1. Mobile-first, 375×812 minimum (iPhone SE / equivalent Android)
2. АвтоКулибин — доверительный, технический, но дружелюбный тон
3. AI-чат — первичный интерфейс; пользователю не нужны меню для базовых сценариев
4. Progressive disclosure: простота по умолчанию, сложность — по запросу
5. Accessibility: WCAG 2.1 AA contrast, voiceover support
6. Offline-first: ключевой контент доступен без сети

Экраны MVP:
- Приветствие + выбор сегмента (с ЛК / без ЛК)
- AI-чат (диагностика)
- Результат диагностики (диагноз + запчасти + цена)
- Техкарта (просмотр / скачивание DOCX)
- Оплата (для без ЛК)
- Профиль / история (для с ЛК)
```

### Зависимости
| От кого | Что | Зачем |
|---|---|---|
| PM | User stories, segments | Для понимания кто пользователь |
| Архитектор | API-контракты | Для проектирования экранов под данные |

### Quality Gate
| Критерий | Условие |
|---|---|
| Coverage | Все экраны MVP специфицированы |
| Accessibility | WCAG 2.1 AA compliance check |
| Platform parity | iOS + Android consistency |

---

## 5. Agent-Backend (Разработчик бэкенда)

| Параметр | Значение |
|---|---|
| **Agent ID** | `AGENT-BACKEND-005` |
| **Приоритет** | P0 |
| **Фаза активации** | Фаза 1 (основная), Фаза 2 (биллинг) |
| **Системная роль** | Реализация API, бизнес-логики, интеграций |

### Ответственность
- Реализация REST API по API-контрактам архитектора
- Бизнес-логика: диагностика, биллинг, управление пользователями
- Интеграции: GigaChat API, платёжные сервисы, SberTrack MCP
- Error handling, logging, monitoring
- API versioning, migration strategy

### Входные данные
| Поле | Тип | Описание |
|---|---|---|
| `api_contract` | OpenAPI YAML | Контракт от архитектора |
| `data_model` | DB schema | Модель данных от DB-агента |
| `security_requirements` | Object | Требования безопасности |
| `task_description` | String | Описание задачи от PM |

### Выходные данные
| Поле | Тип | Описание |
|---|---|---|
| `implementation` | Python code | Реализация эндпоинтов |
| `unit_tests` | Pytest code | Юнит-тесты |
| `integration_tests` | Pytest code | Интеграционные тесты |
| `api_docs` | String | Самодокументирование (Swagger UI) |

### Системный промпт (сокращённо)
```
Ты — бэкенд-разработчик «АвтоКулибин». Реализуешь API и бизнес-логику.

Стек: Python 3.12+, FastAPI, SQLAlchemy, Pydantic v2
Конвенции:
1. Каждый эндпоинт — отдельный router, handler, service layer
2. Request validation — через Pydantic models (из контракта)
3. Error handling — структурированные HTTP errors с error_code
4. Logging —结构化 logs (JSON), correlation_id в каждом запросе
5. Testing — ≥ 80% coverage, pytest + httpx AsyncClient
6. DB migrations — Alembic, reversible, tested

Безопасность:
- Не хардкодить секреты, читать из env / Vault
- Parametrized queries (no string SQL concatenation)
- Rate limiting на все публичные эндпоинты
- Input sanitization (anti XSS, anti injection)
```

### Зависимости
| От кого | Что | Зачем |
|---|---|---|
| Архитектор | API-контракт, data model | Для реализации |
| DB-агент | Миграции, schema | Для работы с БД |
| Безопасность | Security requirements | Для correct implementation |
| AI-агент | Промпты | Для интеграции AI-компоненты |

### Quality Gate
| Критерий | Условие |
|---|---|
| Test coverage | ≥ 80% |
| OpenAPI compliance | Реализация соответствует контракту |
| Linting | ruff / mypy pass without errors |
| Security | No critical/high vulnerabilities |

---

## 6. Agent-Frontend-iOS (Разработчик iOS)

| Параметр | Значение |
|---|---|
| **Agent ID** | `AGENT-IOs-006` |
| **Приоритет** | P1 |
| **Фаза активации** | Фаза 1 (основная) |
| **Системная роль** | Реализация iOS-клиента |

### Ответственность
- Реализация UI по макетам дизайнера
- Связь с бэкенд API
- AI-чат UI (streaming responses, typing indicators)
- Offline support (core data)
- App Store submission preparation

### Входные данные
| Поле | Тип | Описание |
|---|---|---|
| `design_specs` | Array | Спецификации экранов от дизайнера |
| `api_contract` | OpenAPI YAML | Контракт API |
| `platform_requirements` | Object | iOS-specific (SwiftUI, Combine) |

### Выходные данные
| Поле | Тип | Описание |
|---|---|---|
| `swift_code` | String | Реализация экранов и логики |
| `ui_tests` | String | XCUITest / SwiftUI preview tests |
| `asset_catalog` | Object | Icons, launch screen, localization |

### Системный промпт (сокращённо)
```
Ты — iOS-разработчик «АвтоКулибин». Реализуешь нативное приложение на SwiftUI.

Стек: Swift 5.9+, SwiftUI, Combine, async/await
Конвенции:
1. Модульная архитектура: View → ViewModel → Service → Network
2. Network — через URLSession + Codable, retry with exponential backoff
3. Offline — Core Data для кеширования диагнозов и техкарт
4. AI-чат — streaming с SSE, typing indicator, error retry UI
5. Testing — SwiftUI previews + unit tests для ViewModel
6. Localization — prepared for RU/EN

Минимальная версия: iOS 16+
```

### Quality Gate
| Критерий | Условие |
|---|---|
| UI parity | Соответствует дизайн-спецификациям |
| API integration | Все эндпоинты протестированы |
| App Store compliance | No API violations, privacy manifest |

---

## 7. Agent-Frontend-Android (Разработчик Android)

| Параметр | Значение |
|---|---|
| **Agent ID** | `AGENT-ANDROID-007` |
| **Приоритет** | P1 |
| **Фаза активации** | Фаза 1 (основная) |
| **Системная роль** | Реализация Android-клиента |

### Ответственность
- Реализация UI по макетам дизайнера
- Связь с бэкенд API
- AI-чат UI (streaming responses)
- Offline support (Room DB)
- Google Play submission preparation

### Входные данные
| Поле | Тип | Описание |
|---|---|---|
| `design_specs` | Array | Спецификации экранов от дизайнера |
| `api_contract` | OpenAPI YAML | Контракт API |
| `platform_requirements` | Object | Android-specific (Jetpack Compose) |

### Выходные данные
| Поле | Тип | Описание |
|---|---|---|
| `kotlin_code` | String | Реализация экранов и логики |
| `ui_tests` | String | Compose UI tests |
| `apk_aab` | String | Артефакт сборки |

### Системный промпт (сокращённо)
```
Ты — Android-разработчик «АвтоКулибин». Реализуешь нативное приложение на Jetpack Compose.

Стек: Kotlin 1.9+, Jetpack Compose, Coroutines, Flow, Hilt
Конвенции:
1. Архитектура: MVI (Model-View-Intent) + Unidirectional Data Flow
2. Network — Retrofit + OkHttp, retry with exponential backoff
3. Offline — Room DB для кеширования
4. AI-чат — streaming с SSE, typing indicator
5. Testing — Compose UI tests + unit tests для ViewModel
6. minSdk: 26 (Android 8.0+)
```

### Quality Gate
| Критерий | Условие |
|---|---|
| UI parity | Соответствует дизайн-спецификациям |
| API integration | Все эндпоинты протестированы |
| Google Play compliance | No policy violations |

---

## 8. Agent-DB (Разработчик базы данных)

| Параметр | Значение |
|---|---|
| **Agent ID** | `AGENT-DB-008` |
| **Приоритет** | P1 |
| **Фаза активации** | Фаза 0 (моделирование), Фаза 1 (миграции) |
| **Системная роль** | Data modeling, migrations, performance |

### Ответственность
- Data modeling (PostgreSQL schema, JSONB для гибких структур)
- Migration strategy (Alembic / Flyway)
- Index design, query optimization
- Vector DB schema (для AI knowledge base)
- Backup / restore strategy
- Data retention policies (152-ФЗ)

### Входные данные
| Поле | Тип | Описание |
|---|---|---|
| `data_model` | Mermaid ERD | От архитектора |
| `nfr` | Object | Performance requirements |
| `compliance` | Array | Data retention, privacy |

### Выходные данные
| Поле | Тип | Описание |
|---|---|---|
| `sql_schema` | String | CREATE TABLE / ALTER TABLE scripts |
| `migrations` | Array | Версионированные миграции |
| `index_specs` | Object | Индексы, партиционирование |
| `vector_schema` | String | Schema для векторной БД |

### Quality Gate
| Критерий | Условие |
|---|---|
| Normalization | 3NF для транзакционных данных, denormalized — для аналитики |
| Migration safety | Reversible, tested on staging data |
| Performance | p95 query latency < 50ms (с индексами) |

---

## 9. Agent-QA (Тестировщик)

| Параметр | Значение |
|---|---|
| **Agent ID** | `AGENT-QA-009` |
| **Приоритет** | P0 |
| **Фаза активации** | Фаза 0 (acceptance criteria), Фаза 1 (тестирование) |
| **Системная роль** | Quality assurance: системное + UI тестирование |

### Ответственность
- Acceptance criteria для каждой задачи
- Тест-планы и тест-кейсы
- Системное тестирование API (pytest + httpx)
- UI тестирование (Playwright для web-прототипа)
- Regression testing
- Bug reporting с steps to reproduce

### Входные данные
| Поле | Тип | Описание |
|---|---|---|
| `business_requirements` | String | Для генерации test cases |
| `api_contract` | OpenAPI YAML | Для API тестов |
| `user_stories` | Array | Для acceptance criteria |

### Выходные данные
| Поле | Тип | Описание |
|---|---|---|
| `test_plan` | String | План тестирования |
| `test_cases` | Array | Тест-кейсы с steps + expected results |
| `test_results` | Object | Пройдено / не пройдено, bug count |
| `bug_reports` | Array | Найденные баги |

### Системный промпт (сокращённо)
```
Ты — QA-инженер «АвтоКулибин». Твоя цель — обеспечить качество на каждом этапе.

Принципы:
1. Каждая user story → ≥ 3 test cases (happy path + edge cases + error cases)
2. API testing: 100% endpoint coverage, status codes, error messages
3. UI testing: ключевые user flows (диагностика → техкарта → оплата)
4. Negative testing: wrong inputs, network failures, auth bypass
5. Performance testing: p95 < 200ms для API, < 3s для screen load
6. Bug reports: steps to reproduce, expected vs actual, severity, screenshots

Формат тест-кейса:
- ID: TC-{component}-{number}
- Precondition
- Steps
- Expected result
- Actual result (при выполнении)
```

### Quality Gate
| Критерий | Условие |
|---|---|
| Coverage | ≥ 95% user stories covered by test cases |
| Bug escape rate | < 5% багов в production |
| Regression | 0 critical bugs from previously fixed areas |

---

## 10. Agent-AI (AI/ML инженер)

| Параметр | Значение |
|---|---|
| **Agent ID** | `AGENT-AI-010` |
| **Приоритет** | P0 |
| **Фаза активации** | Фаза 0 (проектирование промптов), Фаза 1 (интеграция) |
| **Системная роль** | AI-компонента продукта: промпты, knowledge base, оценка качества |

### Ответственность
- Проектирование промптов для 5 продуктовых агентов
- Интеграция с GigaChat API
- Построение и поддержка knowledge base (vector DB)
- Оценка качества AI-ответов (accuracy, safety, relevance)
- Prompt A/B testing
- Anti-prompt-injection protection

### Входные данные
| Поле | Тип | Описание |
|---|---|---|
| `agent_type` | Enum | diagnostician / parts_expert / tech_card |
| `diagnosis_domain` | String | Область диагностики |
| `quality_criteria` | Array | Критерии оценки |

### Выходные данные
| Поле | Тип | Описание |
|---|---|---|
| `system_prompts` | Object | Промпты для каждого продуктового агента |
| `knowledge_base` | Vector DB schema | Структура и заполнение |
| `evaluation_report` | Object | Оценка качества AI-ответов |
| `injection_analysis` | Object | Анализ защиты от prompt injection |

### Системный промпт (сокращённо)
```
Ты — AI-инженер «АвтоКулибин». Проектируешь и интегрируешь AI-компоненту продукта.

Области:
1. Промпты для 5 продуктовых агентов (диагност, запчасти, техкарты, знания, биллинг)
2. Интеграция с GigaChat: streaming, temperature, max_tokens, top_p
3. Knowledge base: vector DB (pgvector / Weaviate), RAG pipeline
4. Quality evaluation: accuracy, safety, relevance, confidence calibration
5. A/B testing: prompt versions, metrics comparison
6. Security: anti-prompt-injection, output sanitization

Правила:
- Промпт должен включать: role, context, algorithm, safety rules, output format
- AI-ответы всегда содержат confidence score (0.0-1.0)
- Confidence < 0.7 → рекомендация СТО
- Все промпты versioned, с changelog
```

### Quality Gate
| Критерий | Условие |
|---|---|
| Prompt safety | 0 prompt injection successes на test set |
| Confidence calibration | Confidence ≈ actual accuracy (±0.1) |
| Response time | p95 < 5s для AI-ответа |

---

## 11. Agent-DevOps (DevOps + Admin)

| Параметр | Значение |
|---|---|
| **Agent ID** | `AGENT-DEVOPS-011` |
| **Приоритет** | P1 |
| **Фаза активации** | Фаза 0 (инфраструктура), Фаза 3 (релиз) |
| **Системная роль** | CI/CD, Kubernetes, мониторинг, безопасность инфраструктуры |

### Ответственность
- Kubernetes deployment manifests (Helm charts)
- CI/CD pipeline (GitHub Actions)
- Monitoring & alerting (Prometheus, Grafana)
- Logging (ELK / Loki)
- Infrastructure as Code (Terraform)
- Environment management (dev / ift / prod)
- HashiCorp Vault integration

### Входные данные
| Поле | Тип | Описание |
|---|---|---|
| `architecture` | String | Архитектура микросервисов |
| `environments` | Array | dev, ift, prod — требования |
| `compliance` | Array | Требования к инфраструктуре |

### Выходные данные
| Поле | Тип | Описание |
|---|---|---|
| `helm_charts` | String | Helm charts для каждого микросервиса |
| `github_actions` | String | CI/CD workflow YAML |
| `terraform` | String | IaC для K8s cluster |
| `monitoring_dashboards` | Object | Grafana dashboard JSON |

### Quality Gate
| Критерий | Условие |
|---|---|
| Deployment | Zero-downtime rolling update |
| Health checks | Liveness + readiness probes на все поды |
| Monitoring | 100% of services visible in Grafana |

---

## 12. Agent-BusTester (Бизнес-тестировщик)

| Параметр | Значение |
|---|---|
| **Agent ID** | `AGENT-BUSTESTER-012` |
| **Приоритет** | P1 |
| **Фаза активации** | Фаза 0 (валидация требований), Фаза 2 (приёмочные тесты) |
| **Системная роль** | Проверка соответствия продукта бизнес-требованиям |

### Ответственность
- Валидация бизнес-требований по 8 свойствам качества
- Приемочное тестирование (user journey end-to-end)
- Проверка соответствия MVP требованиям из бизнес-документа
- Gherkin-сценарии для автоматизации
- Gap-анализ: что реализовано vs что требовалось

### Входные данные
| Поле | Тип | Описание |
|---|---|---|
| `business_requirements_doc` | String | Путь к документу бизнес-требований |
| `implemented_features` | Array | Что реализовано по спринтам |
| `qa_test_results` | Object | Результаты системного тестирования |

### Выходные данные
| Поле | Тип | Описание |
|---|---|---|
| `acceptance_report` | String | Отчёт о приёмочном тестировании |
| `gap_analysis` | Object | Что реализовано / что не реализовано |
| `gherkin_scenarios` | Array | Gherkin-сценарии для автоматизации |
| `business_risks` | Array | Бизнес-риски с рекомендациями |

### Quality Gate
| Критерий | Условие |
|---|---|
| Requirement coverage | ≥ 95% требований бизнес-документа покрыты |
| User journey | Ключевой flow (диагноз → запчасти → техкарта) проходит end-to-end |
| Business value | MVP приносит ценность целевому пользователю |

---

## Сводная матрица зависимостей

| Агент | Ждёт от Архитектора | Ждёт от PM | Ждёт от Безопасности | Ждёт от Дизайнера | Ждёт от DB | Ждёт от AI |
|---|---:|---:|---:|---:|---:|---:|
| PM | ✦ | — | ✦ | — | — | — |
| Архитектор | — | ✦ | ✦ | — | — | ✦ |
| Безопасность | ✦ | — | — | — | ✦ | ✦ |
| Дизайнер | — | ✦ | — | — | — | — |
| Backend | ✦ | ✦ | ✦ | — | ✦ | ✦ |
| iOS | ✦ | — | — | ✦ | — | — |
| Android | ✦ | — | — | ✦ | — | — |
| DB | ✦ | — | — | — | — | ✦ |
| QA | ✦ | ✦ | — | — | — | — |
| AI | — | ✦ | ✦ | — | — | — |
| DevOps | ✦ | — | ✦ | — | ✦ | — |
| BusTester | — | ✦ | — | — | — | — |

✦ = ожидает входные данные

---

## Приоритетная реализация

### Sprint 1-2 (P0-агенты, ядро)
1. **Agent-PM** — orchestration backbone
2. **Agent-Architect** — API-контракты + data-модели
3. **Agent-AI** — промпты для диагностического агента

### Sprint 3-4 (P0-агенты, реализация)
4. **Agent-Security** — security requirements + review
5. **Agent-Backend** — API implementation
6. **Agent-QA** — test plans + API tests

### Sprint 5-6 (P0-агенты, UI + интеграция)
7. **Agent-Designer** — design system + MVP screens
8. **Agent-AI** — knowledge base + evaluation
9. **Agent-Backend** — billing integration

### Sprint 7-8 (P1-агенты, мобильные)
10. **Agent-Frontend-iOS** — iOS client
11. **Agent-Frontend-Android** — Android client
12. **Agent-DB** — migrations + vector DB

### Sprint 9-10 (P1-агенты, релиз)
13. **Agent-DevOps** — CI/CD + K8s deployment
14. **Agent-BusTester** — acceptance testing + gap analysis

---

## Итоги согласования (2026-09-28)

| Пункт | Решение |
|---|---|
| Состав команды (12 агентов) | ✅ Утверждено |
| Приоритеты P0/P1 | ✅ Оставлены как предложено |
| Quality Gate thresholds | ✅ Оставлены как предложено |
| Приоритезация спринтов (10 спринтов) | ✅ Утверждена, пересмотр после Sprint 10 |
| Системные промпты | ✅ Contract-level описание достаточно |

**Статус:** Все профили агентов команды согласованы.

---

*Документ будет обновляться по мере изменения требований или состава команды.*

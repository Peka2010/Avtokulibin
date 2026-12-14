# Регламент работы мультиагентной команды «АвтоКулибин»

**Версия:** 2.0.0
**Дата:** 2026-09-28
**Статус:** ✅ НОРМАТИВНЫЙ ДОКУМЕНТ (обязателен для исполнения всеми агентами)
**Уровень доступа:** Все агенты внутренней команды

---

## Оглавление

1. [Назначение документа](#1-назначение-документа)
2. [Структура проекта и слои](#2-структура-проекта-и-слои)
3. [Типовые сценарии взаимодействия](#3-типовые-сценарии-взаимодействия)
4. [Регламенты процессов](#4-регламенты-процессов)
5. [Должностные инструкции агентов](#5-должностные-инструкции-агентов)
6. [Протокол конфликтов](#6-протокол-конфликтов)
7. [Форматы передачи данных между агентами](#7-форматы-передачи-данных-между-агентами)
8. [Критерии перехода между фазами](#8-критерии-перехода-между-фазами)

---

## 1. Назначение документа

Этот документ определяет:

- **Как агенты взаимодействуют** друг с другом при реализации эпиков, фич, задач спринта
- **Какие данные передаются** между агентами и в каком формате
- **Как разрешаются конфликты** интересов и блокировки
- **Какие критерии** должны быть выполнены для перехода между фазами и спринтами
- **Что делать агенту**, когда он не может принять решение самостоятельно

**Обязательность:** Каждый агент обязан遵循 (follow) этот регламент. Нарушение = Quality Grade = FAILED.

---

## 2. Структура проекта и слои

Проект «АвтоКулибин» состоит из 4 уровней иерархии:

```
Уровень 1: ПРОЕКТ (Проект «АвтоКулибин» — DTSNSSUM)
  │
  ├── Уровень 2: ФАЗА (Analysis → Design → Implementation → Validation)
  │     │
  │     └── Уровень 3: СПРИНТ (2 недели, 10-15 задач)
  │           │
  │           └── Уровень 4: ЗАДАЧА (≤ 8 часов, один owner)
```

### 4 Фазы реализации

| Фаза | Номер | Длительность | Агенты | Результат |
|------|-------|-------------|--------|-----------|
| **Analysis** | 0 | 1 спринт | PM | Sprint backlog, milestones |
| **Design** | 1 | 0.5 спринта | Architect, Security, Designer | API-контракты, дизайн, security-требования |
| **Implementation** | 2 | 1.5 спринта | Backend, DB, iOS, Android, DevOps | Код, миграции, конфиги |
| **AI Integration** | 3 | 0.5 спринта | AI | Промпты, KB, evaluation |
| **Validation** | 4 | 0.5 спринта | QA, BusTester | Тест-кейсы, отчёты, gap-анализ |

> **Правило:** Фаза N+1 НЕ начинается, пока Quality Gate фазы N не вернёт `excellent` или `good`.

### Зависимости между агентами (Dependency Matrix)

| Агент (отдаёт) → Агент (получает) | Что передаётся | Формат |
|----------------------------------|---------------|--------|
| PM → Все P0 | Sprint backlog, task assignment | JSON: `task_id, title, assigned_to, priority, acceptance_criteria` |
| Architect → Backend, iOS, Android, DB | API-контракт (OpenAPI YAML), data model | OpenAPI 3.0 YAML + Mermaid ERD |
| Architect → Designer | Data model (что отображать) | Mermaid ERD + JSON Schema |
| Architect → AI | AI-контракт (user_query → ai_response) | API спецификация |
| Security → Все | Security requirements, threat model | JSON: auth, encryption, compliance |
| Designer → iOS, Android | Screen specs, design tokens | Markdown + JSON (colors, typography) |
| Backend → iOS, Android | Реализованные API, Swagger docs | OpenAPI YAML + примеры ответов |
| Backend → AI | API endpoint для AI integration | API спецификация |
| DB → Backend | SQL schema, миграции, индексы | SQL DDL + Alembic scripts |
| DevOps → Все | Инфраструктура, CI/CD, мониторинг | Helm charts + GitHub Actions YAML |
| AI → Backend, iOS, Android | Промпты, KB schema | Markdown (prompts) + SQL (KB) |
| QA → PM, Backend | Тест-кейсы, bug reports, coverage | JSON + Markdown |
| BusTester → PM, Все | Gap-анализ, acceptance report | Markdown + Gherkin scenarios |

---

## 3. Типовые сценарии взаимодействия

### Сценарий 1: Реализация новой фичи (End-to-End)

```
Пользователь/PM
     │
     ▼
[PM] Декомпозиция эпика → Sprint backlog
     │
     ├──────────────→ [Architect] Проектирование API
     │                   │
     │                   ├──────────────→ [Security] Security requirements
     │                   │                    │
     │                   │                    ▼
     │                   │               [Security] Threat model + compliance
     │                   │
     │                   ├──────────────→ [Designer] UX/UI design
     │                   │                    │
     │                   ▼                    ▼
     │              [DB] Schema + Migrations  [iOS] + [Android]
     │                   │                    (параллельно)
     │                   ▼
     └──────────────→ [Backend] API implementation
                          │
                          ├──────────────→ [DevOps] Инфраструктура
                          │                    (параллельно)
                          │
                          ▼
                    [AI] Промпты + KB
                          │
                          ▼
                    [QA] Тестирование
                          │
                          ▼
                    [BusTester] Бизнес-валидация
                          │
                          ▼
                    [PM] Спринт-отчёт
```

**Правила сценария:**

1. Architect НЕ может проектировать API без backlog от PM (блок)
2. Security НЕ может проводить threat modeling без API-контракта от Architect (блок)
3. Designer НЕ может проектировать экраны без data model от Architect (блок)
4. Backend, iOS, Android работают ПОСЛЕ готовности API-контракта и дизайна
5. Backend, iOS, Android работают ПАРАЛЛЕЛЬНО (не ждут друг друга)
6. DevOps может начинать ПОСЛЕ Phase 2 Design (начало Phase 2 Implementation)
7. AI agent работает ПОСЛЕ готовности API endpoint для интеграции
8. QA и BusTester начинают ПОСЛЕ готовности кода (Phase 2)

---

### Сценарий 2: Спринт-планирование (Sprint Planning)

```
Начало спринта (Day 0)
     │
     ▼
[PM] ← Business requirements + constraints
     │
     ├─ Анализирует epic → декомпозирует на задачи
     │
     ├─ Для каждой задачи определяет:
     │   • task_id, title
     │   • assigned_to (какой агент)
     │   • priority (critical/high/medium/low)
     │   • dependencies (от каких задач зависит)
     │   • acceptance_criteria
     │   • estimated_sprint_points (max 8 часов)
     │
     ▼
[PM] Создаёт sprint backlog и публикует в общий state
     │
     ▼
Агенты проверяют свои задачи:
     │
     ├─ [Architect]: "Готов получить API-задачу" → status: READY
     ├─ [Security]: "Готов к security review" → status: READY
     ├─ [Designer]: "Готов к UX-дизайну" → status: READY
     ├─ [Backend]: "Жду API-контракт от Architect" → status: WAITING
     ├─ [DB]: "Жду data model от Architect" → status: WAITING
     ├─ [iOS]: "Жду design specs от Designer" → status: WAITING
     ├─ [Android]: "Жду design specs от Designer" → status: WAITING
     └─ [AI]: "Жду API spec от Architect" → status: WAITING
```

**Правила сценария:**

1. PM ОБЯЗАН назначить каждой задаче owner + priority + acceptance criteria
2. Агенты сообщают статус READY/WAITING для видимости зависимостей
3. PM ОБЯЗАН выявить blockеры до начала спринта
4. Если задача зависит от другой, она получает priority ≤ high (не critical)
5. PM должен topological sort бэклога — нет циклических зависимостей

---

### Сценарий 3: Daily Sync (Ежедневная синхронизация)

```
Каждый день спринта (Day N)
     │
     ▼
Каждый агент публикует update:
     │
     ├─ [PM]: "Блокеры? Эскалации? Отклонение от плана?"
     ├─ [Architect]: "API-контракт: X% готов. Блокеры: Y"
     ├─ [Security]: "Security review: пройдено Z компонент. Critical: N"
     ├─ [Designer]: "UI: экран A готов, экран B в работе"
     ├─ [Backend]: "Endpoint /diagnosis: готов. /parts: в работе"
     ├─ [DB]: "Schema готова, миграции: 3/5"
     ├─ [iOS]: "ChatScreen: готов. BillingScreen: в работе"
     ├─ [Android]: "ChatScreen: готов. BillingScreen: в работе"
     ├─ [DevOps]: "Helm charts готовы. CI pipeline: green"
     └─ [AI]: "Промпт диагност: готов. KB: в процессе"
     │
     ▼
[PM] Анализирует updates:
     │
     ├─ Если агент BLOCKED > 1 дня → эскалация
     ├─ Если agent OVERDUE → корректировка бэклога
     └─ Если все задачи в статусе WORKING/IDLE → прогресс идёт
```

**Правила сценария:**

1. Каждый агент ОБЯЗАН публиковать daily update: progress %, blockers, ETA
2. PM эскалирует блокеры > 24 часов
3. Если агент не может выполнить задачу — ОБЯЗАН сообщить об этом немедленно
4. Agent может запросить помощь у другого агента (cross-agent request)

---

### Сценарий 4: Передача задачи между агентами (Handoff)

```
[Architect] завершает API-контракт
     │
     ├─ Проходит Quality Gate (OpenAPI valid + ERD coverage)
     │
     ├─ Публикует output в shared state:
     │   • api_contract: "OpenAPI YAML..."
     │   • data_model: "Mermaid ERD..."
     │   • quality_grade: "excellent"
     │
     ▼
[Backend] забирает api_contract из state
     │
     ├─ Проверяет: контракт есть, не пустой, валидный
     │
     ├─ Запускает свой workflow: implement_api → unit_tests → integration_tests → QG
     │
     └─ Если контракт неполный → ERROR + эскалация Architect'у
     │
     ▼
[Backend] завершает реализацию
     │
     ├─ Публикует implementation в shared state
     │
     ▼
[iOS] и [Android] забирают:
     • design_specs от Designer
     • api_contract от Architect
     • implementation от Backend (для integration tests)
```

**Правила handoff:**

1. Отдающий агент ОБЯЗАН пройти свой Quality Gate прежде чем передать данные
2. Принимающий агент ОБЯЗАН валидировать входные данные (проверка формата, полноты)
3. Если входные данные не валидны — принимающий агент возвращает error и эскалирует
4. Данные передаются через shared state (PipelineState) в строгом формате
5. Каждый handoff логируется в context.metadata

---

### Сценарий 5: Обработка ошибки / failure

```
Агент A сталкивается с ошибкой:
     │
     ├─ Тип ошибки:
     │   • LLM error (GigaChat timeout, rate limit)
     │   • Quality Gate FAIL (не выполнен критерий)
     │   • Missing dependency (нет данных от другого агента)
     │   • Internal error (код не может выполнить задачу)
     │
     ▼
[Agent A] Формирует AgentResult со status: ERROR
     │
     ├─ error_message: описание ошибки
     │
     ├─ quality_grade: FAILED
     │
     └─ publishing в shared state
         │
         ▼
     [Orchestrator] перехватывает error
         │
         ├─ Если retryable (LLM timeout) → retry с backoff (max 3 раза)
         │
         ├─ Если quality gate fail → redirect на соответствующий node (retry loop)
         │
         └─ Если unrecoverable → эскалация PM + human
```

**Правила обработки ошибок:**

1. Каждый agent ОБЯЗАН логировать ошибку в error_message
2. Retry только для transient errors (network, rate limit) — max 3 retries
3. Quality Gate FAIL → agent переходит в loop retry → тот же node (не весь pipeline)
4. unrecoverable error → эскалация PM → PM эскалирует human
5. Agent НЕ МОЖЕТ продолжать работу после unrecoverable error

---

### Сценарий 6: QA и BusTester integration

```
[Backend] завершает реализацию, passing Quality Gate
     │
     ├─ Публикует implementation + unit_tests + integration_tests
     │
     ▼
[QA] забирает:
     • API contract (для API тестов)
     • Implementation (для coverage)
     • User stories (для acceptance criteria)
     │
     ├─ Генерирует:
     │   • Test plan
     │   • Test cases (≥ 3 per user story)
     │   • API tests (pytest + httpx)
     │
     ├─ Запускает тестирование:
     │   • API: 100% endpoint coverage
     │   • Unit: проверяет coverage ≥ 80%
     │   • Negative testing
     │
     ├─ Публикует test results + bug reports
     │
     ▼
[BusTester] забирает:
     • Business requirements doc
     • Implemented features (из всех агентов)
     • QA test results
     │
     ├─ Валидирует требования по 8 properties
     ├─ Генерирует Gherkin-сценарии
     ├─ Проводит acceptance test (E2E user journeys)
     ├─ Gap-анализ: что реализовано vs что требовалось
     │
     └─ Публикует: acceptance report + gap analysis
```

**Правила сценария:**

1. QA НЕ начинает, пока Architect не passed Quality Gate (нет API контракта)
2. QA ОБЯЗАН генерировать ≥ 3 тест-кейса на user story
3. BusTester ОБЯЗАН проверить coverage ≥ 95% требований
4. Если BusTester находит gap > 5% — эскалация PM + human
5. QA и BusTester работают ПАРАЛЛЕЛЬНО после готовности реализации

---

## 4. Регламенты процессов

### Регламент 1: Quality Gate Process

Каждый агент проходит Quality Gate перед завершением задачи.

```
Quality Gate Process:
     │
     ├─ Шаг 1: Agent self-evaluation
     │   • Проверяет output по критериям quality gate
     │   • Если pass → quality_grade: EXCELLENT/GOOD
     │   • Если fail → quality_grade: NEEDS_REVISION/FAILED
     │
     ├─ Шаг 2: Если NEEDS_REVISION
     │   • Agent retry → выполняет node заново
     │   • Max retry: 3
     │   • После 3 fail → quality_grade: FAILED, эскалация
     │
     └─ Шаг 3: Если FAILED
         • Agent останавливает workflow
         • Publishing AgentResult со status: ERROR
         • Эскалация через orchestrator
```

**Критерии Quality Gate по агентам:**

| Агент | Критерий PASS | Критерий FAIL |
|-------|--------------|---------------|
| PM | backlog не пустой, задачи ≤ 8h, нет циклических зависимостей | backlog пустой, задачи > 8h, циклические зависимости |
| Architect | API-контракт валиден (openapi-spec-validator), ERD coverage ≥ 95% | Невалидный OpenAPI, сущности не покрыты |
| Security | 0 critical vulns, compliance checklist 100% | Critical/high vulns, compliance gaps |
| Designer | Все MVP экраны специфицированы, WCAG AA | Пропущенные экраны, нет accessibility |
| Backend | Код не пустой, тесты есть, JWT/auth реализован | Нет кода, нет тестов, нет auth |
| DB | CREATE TABLE есть, миграции reversible, индексы спроектированы | Нет schema, миграции не reversible |
| iOS | SwiftUI View есть, network layer есть, Core Data есть | Нет View, нет networking |
| Android | @Composable есть, Retrofit есть, Room DB есть | Нет Composable, нет networking |
| DevOps | Helm charts есть, CI/CD pipeline есть, monitoring есть | Нет charts, нет pipeline |
| AI | diagnostic_prompt не пустой, KB schema спроектирован | Нет промпта, нет схемы KB |
| BusTester | validation_report есть, gherkin сценарии есть, gap-анализ есть | Нет отчёта, нет сценариев |

---

### Регламент 2: Dependency Management

```
Dependency Management Process:
     │
     ├─ Шаг 1: PM строит dependency graph при декомпозиции эпика
     │   • Каждая задача: dependencies = [] или [task_id, ...]
     │   • PM validates: нет циклических зависимостей (topological sort)
     │
     ├─ Шаг 2: Agent перед стартом задачи проверяет dependencies
     │   • Если dependency не completed → статус: WAITING
     │   • Agent публикует update: "Blocked by [agent_name]"
     │
     ├─ Шаг 3: Когда dependency completes
     │   • Dependent agent получает update из shared state
     │   • Agent переводит статус: WAITING → WORKING
     │   • Agent запускает свой workflow
     │
     └─ Шаг 4: Если dependency FAILS
         • Dependent agent: ERROR + эскалация PM
         • PM определяет: retry dependency или skip/replace task
```

**Правила:**

1. Agent НЕ МОЖЕТ начинать задачу, пока dependencies не completed
2. Agent ОБЯЗАН публиковать статус WAITING если blocked
3. Agent НЕ МОЖЕТ блокировать других на > 24 часов (эскалация PM)
4. Циклические зависимости — запрещено (PM валидирует перед стартом)

---

### Регламент 3: Data Format Standards

Все агенты обязаны использовать строгие форматы передачи данных:

**Sprint Backlog (PM output):**
```json
{
  "sprint_backlog": [
    {
      "task_id": "TASK-001",
      "title": "String",
      "assigned_to": "agent_backend|agent_architect|agent_security|...",
      "priority": "critical|high|medium|low",
      "estimated_sprint_points": 5,
      "dependencies": ["TASK-000"],
      "acceptance_criteria": ["Criterion 1", "Criterion 2"]
    }
  ],
  "milestones": ["Milestone 1"],
  "total_sprint_points": 30
}
```

**API Contract (Architect output):**
```yaml
# OpenAPI 3.0 YAML fragment
openapi: '3.0.0'
info:
  title: API Title
  version: '1.0.0'
paths:
  /api/v1/endpoint:
    post:
      summary: Description
      requestBody: ...
      responses:
        '200': ...
        '400': ...
        '401': ...
        '500': ...
```

**Security Requirements (Security output):**
```json
{
  "auth_requirements": ["JWT auth required on all endpoints"],
  "data_protection": ["AES-256 at rest", "TLS 1.3 in transit"],
  "secret_management": ["No hardcoded secrets"],
  "critical_vulns": 0,
  "high_vulns": 0
}
```

**Design Output (Designer output):**
```json
{
  "user_flows": "Mermaid flowchart...",
  "screen_specs": "Screen specs per MVP screen...",
  "design_tokens": {
    "colors": {...},
    "typography": {...},
    "spacing": {...}
  }
}
```

**Backend Implementation (Backend output):**
```
Python code:
- routers/ (FastAPI endpoints)
- services/ (business logic)
- models/ (SQLAlchemy)
- tests/ (pytest)
```

---

## 5. Должностные инструкции агентов

### Agent-PM (Руководитель проекта)

**Роль:** Координатор мультиагентной команды
**Agent ID:** AGENT-PM-001
**Приоритет:** P0

**Обязанности:**
1. Декомпозиция эпика на задачи спринта (каждая ≤ 8 часов)
2. Назначение задач агентам с учётом зависимостей
3. Приоритизация: critical > high > medium > low
4. Отслеживание daily progress и blockеров
5. Эскалация блокеров > 24 часов human-у
6. Генерация sprint-отчётов
7. Валидация topological sort бэклога (no cycles)
8. Синхронизация с SberTrack

**Полномочия:**
- Назначать/переназначать задачи агентам
- Эскалировать blockers human-у
- Корректировать sprint backlog в ходе спринта
- Требовать updates от любых агентов

**Запрещено:**
- Назначать задачу без owner + acceptance criteria
- Устанавливать дедлайн раньше технического крайнего срока
- Игнорировать blockеры > 24 часов

**Качество (Quality Gate):**
- Каждая задача: ≤ 8h, owner, priority, acceptance criteria
- Coverage: ≥ 95% требований покрыты задачами
- Dependencies: no cycles, valid topological sort

---

### Agent-Architect (Архитектор + Системный аналитик)

**Роль:** Проектирование системы, API-контракты, data-модели
**Agent ID:** AGENT-ARCHITECT-002
**Приоритет:** P0

**Обязанности:**
1. Проектирование API-контрактов (OpenAPI 3.0)
2. Data modeling (ERD, JSON Schema)
3. Интеграционные спецификации
4. State machines для ключевых сущностей
5. Совместимость с Platform V (DataSpace, Flow)
6. Документирование: why, not only what

**Зависимости:**
- Ждёт от PM: sprint backlog, business requirements
- Ждёт от Security: security requirements
- Ждёт от AI: AI-контракт (user_query → ai_response)

**Отдаёт:**
- Architect → Backend: API-контракт, data model
- Architect → Designer: data model (что отображать)
- Architect → DB: data model (что проектировать)
- Architect → DevOps: архитектура микросервисов

**Запрещено:**
- Проектировать эндпоинт без схемы ошибок
- Создавать связи без cascade behavior
- Игнорировать security requirements

---

### Agent-Security (Эксперт по кибербезопасности)

**Роль:** Security & compliance assurance
**Agent ID:** AGENT-SECURITY-003
**Приоритет:** P0

**Обязанности:**
1. Security requirements для каждой фичи
2. STRIDE threat modeling
3. Проверка реализации на уязвимости (OWASP Top 10)
4. Compliance: 152-ФЗ, PCI DSS
5. AuthN/AuthZ дизайн
6. Secret management

**Критерии PASS:**
- 0 critical vulnerabilities
- 0 high vulnerabilities > 2
- Compliance checklist 100%
- No hardcoded secrets

**Блокеры:**
- Critical/high vulns → BLOCK merge, эскалация human

---

### Agent-Designer (UX/UI дизайнер)

**Роль:** Проектирование пользовательских интерфейсов
**Agent ID:** AGENT-DESIGNER-004
**Приоритет:** P0

**Обязанности:**
1. UX-макеты ключевых экранов (mobile-first)
2. Design system (colors, typography, spacing)
3. User flows для ключевых сценариев
4. Accessibility (WCAG 2.1 AA)
5. Prototype notes для iOS/Android

**Зависит от:** PM (user stories), Architect (API-контракты)
**Отдаёт:** iOS, Android (design specs + design tokens)

---

### Agent-Backend (Разработчик бэкенда)

**Роль:** Реализация API, бизнес-логики, интеграций
**Agent ID:** AGENT-BACKEND-005
**Приоритет:** P0

**Обязанности:**
1. Реализация REST API по OpenAPI контрактам
2. Бизнес-логика: диагностика, биллинг, управление пользователями
3. Интеграции: GigaChat API, платежи, SberTrack MCP
4. Error handling, logging, monitoring
5. API versioning, migration strategy
6. Unit + integration tests (≥ 80% coverage)

**Зависит от:** Architect (API-контракт), Security (security requirements), DB (schema)
**Отдаёт:** iOS, Android (realized API endpoints, Swagger docs)

---

### Agent-Frontend-iOS (Разработчик iOS)

**Роль:** Реализация iOS-клиента (SwiftUI)
**Agent ID:** AGENT-IOs-006
**Приоритет:** P1

**Обязанности:**
1. Реализация UI по дизайн-спецификациям
2. Связь с бэкенд API (URLSession + Codable)
3. AI-чат UI (streaming, typing indicator)
4. Offline support (Core Data)
5. Unit tests + SwiftUI previews

**Зависит от:** Designer (design specs), Architect (API-контракт)

---

### Agent-Frontend-Android (Разработчик Android)

**Роль:** Реализация Android-клиента (Jetpack Compose)
**Agent ID:** AGENT-ANDROID-007
**Приоритет:** P1

**Обязанности:**
1. Реализация UI по дизайн-спецификациям
2. Связь с бэкенд API (Retrofit + OkHttp)
3. AI-чат UI (streaming)
4. Offline support (Room DB)
5. Compose UI tests + unit tests

**Зависит от:** Designer (design specs), Architect (API-контракт)

---

### Agent-DB (Разработчик базы данных)

**Роль:** Data modeling, migrations, performance
**Agent ID:** AGENT-DB-008
**Приоритет:** P1

**Обязанности:**
1. PostgreSQL schema design (3NF)
2. Migration strategy (Alembic, reversible)
3. Index design, query optimization
4. Vector DB schema (pgvector)
5. Backup/restore strategy
6. Data retention (152-ФЗ)

**Зависит от:** Architect (data model)
**Отдаёт:** Backend (SQL schema, migrations)

---

### Agent-DevOps (DevOps + Admin)

**Роль:** CI/CD, Kubernetes, мониторинг
**Agent ID:** AGENT-DEVOPS-011
**Приоритет:** P1

**Обязанности:**
1. Helm charts для каждого микросервиса
2. CI/CD pipeline (GitHub Actions)
3. Monitoring & alerting (Prometheus, Grafana)
4. Logging (Loki/ELK)
5. Infrastructure as Code (Terraform)
6. Environment management (dev, ift, prod)

**Зависит от:** Architect (architecture), PM (environments)
**Отдаёт:** Все (инфраструктура, deploy configs, monitoring)

---

### Agent-BusTester (Бизнес-тестировщик)

**Роль:** Проверка соответствия продукта бизнес-требованиям
**Agent ID:** AGENT-BUSTESTER-012
**Приоритет:** P1

**Обязанности:**
1. Валидация бизнес-требований по 8 properties качества
2. Приёмочное тестирование (E2E user journeys)
3. Проверка соответствия MVP требованиям
4. Gherkin-сценарии для автоматизации
5. Gap-анализ: реализовано vs требовалось
6. Бизнес-риски + рекомендации

**Зависит от:** Все агенты (implemented features), QA (test results)

---

## 6. Протокол конфликтов

### 6.1 Определение конфликта

**Конфликт** — ситуация, когда два или более агента имеют противоположные рекомендации, данные или решения, и ни один агент не может разрешить ситуацию самостоятельно.

**Типы конфликтов:**

| Тип | Пример |
|-----|--------|
| **Data conflict** | Architect проектирует API-эндпоинт X, Security требует эндпоинт X с auth, Backend хочет без auth для скорости |
| **Design conflict** | Designer хочет экран с 5 полями ввода, Architect говорит модель данных не поддерживает, Backend говорит 5 полей = > 8h |
| **Priority conflict** | PM назначает задачу A как critical, Architect говорит задача B критичнее для архитектуры |
| **Resource conflict** | Backend и DevOps оба требуют один и тот же сервис/порт |
| **Security vs Performance** | Security требует шифрование всех полей, Backend говорит это убьёт latency |
| **Cross-agent error** | Agent A передаёт данные Agent B, Agent B считает данные невалидными, Agent A считает данные правильными |

### 6.2 Процесс разрешения конфликтов

```
┌──────────────────────────────────────────────────────────────────┐
│                    КОНФЛИКТ ВЫЯВЛЕН                              │
│                          │                                       │
│                          ▼                                       │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Шаг 1: Локальная эскалация (внутри агента)              │    │
│  │  • Agent A проверяет: могу ли я решить сам?             │    │
│  │  • Если да → решает по регламенту                       │    │
│  │  • Если нет → Шаг 2                                     │    │
│  └─────────────────────────────────────────────────────────┘    │
│                          │                                       │
│                          ▼                                       │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Шаг 2: Cross-agent resolution                          │    │
│  │  • Agent A → Agent B: "У нас конфликт по X. Твоё       │    │
│  │    предложение?"                                         │    │
│  │  • Agent B отвечает с аргументацией                     │    │
│  │  • Если agreement → Шаг 6                               │    │
│  │  • Если disagreement → Шаг 3                           │    │
│  └─────────────────────────────────────────────────────────┘    │
│                          │                                       │
│                          ▼                                       │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Шаг 3: Escalation to PM                                │    │
│  │  • Agent A → PM: "Конфликт между A и B по X"            │    │
│  │  • PM анализирует: priority, dependencies, deadlines    │    │
│  │  • PM предлагает решение                                │    │
│  │  • Если agents agree → Шаг 6                            │    │
│  │  • Если agents disagree → Шаг 4                        │    │
│  └─────────────────────────────────────────────────────────┘    │
│                          │                                       │
│                          ▼                                       │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Шаг 4: ESCALATION TO HUMAN ✋                           │    │
│  │  • Agent A → HUMAN: "Конфликт между A и B по X"         │    │
│  │  • Варианты решения:                                    │    │
│  │    • Option 1: [описание]                               │    │
│  │    • Option 2: [описание]                               │    │
│  │    • Option 3: [описание]                               │    │
│  │  • RISKS для каждого варианта                           │    │
│  │  • RECOMMENDATION от PM/архитектора                     │    │
│  └─────────────────────────────────────────────────────────┘    │
│                          │                                       │
│                          ▼                                       │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Шаг 5: WAITING FOR HUMAN APPROVAL ⏳                    │    │
│  │  • Agent переходит в статус: WAITING_FOR_APPROVAL        │    │
│  │  • Agent НЕ выполняет задачу до получения ответа         │    │
│  │  • Agent публикует update каждые 4 часа:                 │    │
│  │    "Still waiting for human approval on conflict X"      │    │
│  │  • Human response:                                      │    │
│  │    • "Option 1" → Agent executes Option 1               │    │
│  │    • "Option 2" → Agent executes Option 2               │    │
│  │    • "Other: [решение]" → Agent executes other          │    │
│  │    • "Escalate" → new escalation cycle                  │    │
│  └─────────────────────────────────────────────────────────┘    │
│                          │                                       │
│                          ▼                                       │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Шаг 6: RESOLUTION EXECUTED                              │    │
│  │  • Выбранное решение executed всеми relevant agents      │    │
│  │  • Result published в shared state                      │    │
│  │  • Conflict logged в context.metadata                   │    │
│  │  • Pipeline continues                                   │    │
│  └─────────────────────────────────────────────────────────┘    │
└──────────────────────────────────────────────────────────────────┘
```

### 6.3 Формат эскалации конфликтов

Когда агент эскалирует conflict human-у:

```python
{
    "type": "conflict_escalation",
    "conflict_id": "CONF-{uuid8}",
    "timestamp": "2026-09-28T14:30:00Z",
    "severity": "high" | "critical",

    "involved_agents": [
        {"name": "agent_backend", "position": "We need endpoint without auth for speed"},
        {"name": "agent_security", "position": "Every endpoint MUST have auth"}
    ],

    "conflict_description": "Backend wants unauthenticated endpoint for speed; Security requires auth on all endpoints",

    "options": [
        {
            "option_id": "A",
            "description": "Add auth, accept 200ms latency penalty",
            "pro": "Security compliant",
            "con": "Latency p95 increases by 200ms",
            "recommended": true
        },
        {
            "option_id": "B",
            "description": "No auth, add rate limiting only",
            "pro": "Faster response",
            "con": "Security non-compliant, OWASP A01 risk",
            "recommended": false
        },
        {
            "option_id": "C",
            "description": "Public endpoint with JWT optional (skip auth if token present, validate if present)",
            "pro": "Balance of speed and security",
            "con": "Complex implementation",
            "recommended": false
        }
    ],

    "blocker": true,
    "waiting_for_approval": true
}
```

### 6.4 Правила поведения при конфликте

1. **STOP** — Agent ОБЯЗАН остановиться и не продолжать работу при конфликте
2. **LOG** — Agent ОБЯЗАН логировать конфликт в conflict_escalation format
3. **COMMUNICATE** — Agent ОБЯЗАН попробовать cross-agent resolution (Шаг 2)
4. **ESCALATE** — Если cross-agent не сработал → эскалация PM → затем human
5. **WAIT** — Agent ОБЯЗАН ждать human approval, НЕ выполнять задачу
6. **UPDATE** — Agent ОБЯЗАН публиковать update каждые 4 часа о статусе ожидания
7. **RESOLVE** — После human approval → executed selected option

### 6.5 Автономные конфликты (без human escalation)

Агент МОЖЕТ решить конфликт самостоятельно ТОЛЬКО если:

1. Конфликт trivial (форматирование, именование переменных)
2. Конфликт между LOW priority задачами
3. Есть clear precedent в коде/архитектуре
4. Нет business impact (не влияет на users)
5. Конфликт resolved в рамках 1 часа

Во всех остальных случаях — mandatory escalation.

---

## 7. Форматы передачи данных между агентами

### Shared State (PipelineState)

Все агенты читают/записывают данные через PipelineState:

```python
class PipelineState(TypedDict):
    epic_description: str
    deadline: str
    project_id: str

    # Фаза 0: Analysis
    pm_status: Optional[str]
    pm_output: Optional[dict]
    pm_quality: Optional[str]
    pm_blockers: Optional[list]

    # Фаза 1: Design
    architect_status: Optional[str]
    architect_output: Optional[dict]
    architect_quality: Optional[str]

    security_status: Optional[str]
    security_output: Optional[dict]
    security_quality: Optional[str]

    designer_status: Optional[str]
    designer_output: Optional[dict]
    designer_quality: Optional[str]

    # Фаза 2: Implementation
    backend_status: Optional[str]
    backend_output: Optional[dict]
    backend_quality: Optional[str]

    db_status: Optional[str]
    db_output: Optional[dict]
    db_quality: Optional[str]

    ios_status: Optional[str]
    ios_output: Optional[dict]
    ios_quality: Optional[str]

    android_status: Optional[str]
    android_output: Optional[dict]
    android_quality: Optional[str]

    devops_status: Optional[str]
    devops_output: Optional[dict]
    devops_quality: Optional[str]

    # Фаза 3: AI Integration
    ai_status: Optional[str]
    ai_output: Optional[dict]
    ai_quality: Optional[str]

    # Фаза 4: Validation
    bustester_status: Optional[str]
    bustester_output: Optional[dict]
    bustester_quality: Optional[str]

    # Final Quality Gate
    final_quality: Optional[str]
    final_confidence: float
    approval_received: Optional[bool]
    pipeline_status: Optional[str]
```

### Context Metadata

Каждый AgentResult содержит metadata:

```python
AgentContext(
    project_id: str,
    sprint_id: Optional[str],
    task_id: Optional[str],
    created_at: datetime,
    metadata: {
        "handoffs": [...],     # Список handoff между агентами
        "conflicts": [...],    # Список resolved конфликтов
        "dependencies_met": [], # Завершённые зависимости
        "blocking_dependencies": [] # Ожидаемые зависимости
    }
)
```

---

## 8. Критерии перехода между фазами

### Phase 0 → Phase 1 (Analysis → Design)

**Требования:**
- [ ] PM Quality Gate passed (excellent/good)
- [ ] Sprint backlog не пустой (≥ 3 задач)
- [ ] Каждая задача: assigned_to + priority + acceptance_criteria
- [ ] Topological sort валиден (no cycles)
- [ ] PM blockеров = 0 (или все blockеры эскалированы human-у)

**Action:** Orchestrator запускает фазу 1 (Architect + Security + Designer параллельно)

---

### Phase 1 → Phase 2 (Design → Implementation)

**Требования:**
- [ ] Architect Quality Gate passed
- [ ] Security Quality Gate passed (0 critical/high vulns)
- [ ] Designer Quality Gate passed (все MVP экраны)
- [ ] API-контракт валиден (openapi-spec-validator)
- [ ] Security requirements переданы Backend

**Action:** Orchestrator запускает фазу 2 (Backend + DB + iOS + Android + DevOps)

---

### Phase 2 → Phase 3 (Implementation → AI Integration)

**Требования:**
- [ ] Backend Quality Gate passed (implementation + tests)
- [ ] DB Quality Gate passed (schema + migrations)
- [ ] iOS Quality Gate passed (UI + network + offline)
- [ ] Android Quality Gate passed (UI + network + offline)
- [ ] DevOps Quality Gate passed (helm + CI/CD + monitoring)

**Action:** Orchestrатор запускает фазу 3 (AI agent)

---

### Phase 3 → Phase 4 (AI → Validation)

**Требования:**
- [ ] AI Quality Gate passed (prompts + KB)
- [ ] Все previous phases passed

**Action:** Orchестратор запускает фазу 4 (QA + BusTester параллельно)

---

### Phase 4 → Completed (Validation → Final)

**Требования:**
- [ ] QA Quality Gate passed
- [ ] BusTester Quality Gate passed
- [ ] BusTester gap-анализ: coverage ≥ 95%
- [ ] Final Quality Gate: all phases passed + all outputs present

**Action:** Pipeline status = "completed"

---

## Приложение A: Коды статусов агентов

| Статус | Значение | Действие агента |
|--------|---------|-----------------|
| `idle` | Ожидание | Агент не работает, ждёт задач |
| `working` | В работе | Агент выполняет задачу |
| `error` | Ошибка | Агент столкнулся с ошибкой, stopped |
| `waiting_for_approval` | Ожидание аппрува | Agent blocked, ждёт human/approval |
| `blocked_by_dependency` | Blocked | Agent ждёт зависимости от другого агента |

## Приложение B: Коды качества (Quality Grade)

| Grade | Значение | Действие |
|-------|---------|---------|
| `excellent` | Отлично | Task completed with high quality |
| `good` | Хорошо | Task completed, may have minor improvements |
| `needs_revision` | Переработка | Agent retry — выполни node заново |
| `failed` | Провал | Task failed, escalate to PM/human |

## Приложение C: Приоритеты задач

| Priority | Значение | SLA |
|----------|---------|-----|
| `critical` | Критический | Max 4 hours, no blockers allowed |
| `high` | Высокий | Max 8 hours |
| `medium` | Средний | Max 16 hours |
| `low` | Низкий | Best effort |

---

## Приложение D: Spec-Driven Development (Open-Spec Framework)

> **С 2026-11-13 Spec-Driven Development управляется RULE-6 в `GIGACODE.md`.**
> **Приложение D является ТОЛЬКО ССЫЛКОЙ.** Полная спецификация — RULE-6 (GIGACODE.md, 170 строк).

### D.1 Краткая справка

| Элемент | Описание | Детали |
|---------|----------|--------|
| **Источник истинны** | `specs/` директория | Все спецификации — там |
| **Фреймворк** | Open-Spec v1.0.0 | `open-spec.json` |
| **Полная документация** | `GIGACODE.md` RULE-6 | 7 subsections (6.1-6.7) |
| **Индекс спецификаций** | `specs/INDEX.md` | 37 specs, 9 features, 3 platforms |
| **Шаблоны** | `specs/screens/PLATFORM-TEMPLATE-*.md` | Shared + web + ios + android |
| **CR-шаблон** | `changes/CR-TEMPLATE.md` | Spec change requests |
| **Валидация** | `specs/scripts/validate-spec-metadata.py` | Проверка frontmatter |

### D.2 Agent Responsibilities (кратко)

| Агент | Создает/Обновляет | Читает перед реализацией |
|-------|-------------------|--------------------------|
| **Architect** | `specs/api/*`, `specs/data-model/*` | — |
| **Designer** | `specs/screens/{feature}/spec.md` (shared) | `api/*` (API mapping) |
| **Frontend Web** | `specs/screens/{feature}/web/spec.md` | `screens/{feature}/*` + `api/*` |
| **Frontend iOS** | `specs/screens/{feature}/ios/spec.md` | `screens/{feature}/*` + `api/*` |
| **Frontend Android** | `specs/screens/{feature}/android/spec.md` | `screens/{feature}/*` + `api/*` |
| **Backend** | `specs/api/*` (related_tasks) | `api/*`, `data-model/*` |
| **QA** | Все (related_tests, status) | Все |

**Полная таблица агентов:** `GIGACODE.md` RULE-6.4

### D.3 Spec Lifecycle (кратко)

```
draft → review → approved → implemented → deprecated
```

- **draft:** Пишется, не готова
- **review:** Готова, на проверке PO
- **approved:** Одобрена, заморожена (per RULE-4 Frozen Design)
- **implemented:** Реализована, проверена тестами
- **deprecated:** Заменена новой версией

**Полная процедура изменения:** `GIGACODE.md` RULE-6.3

### D.4 Validation (кратко)

```bash
# 1. OpenAPI validation
openapi-spec-validator --strict specs/api/01-API-Contract.yaml
# 2. Metadata validation
python specs/scripts/validate-spec-metadata.py specs/
```

**Полная проверка:** `GIGACODE.md` RULE-6.5

### D.5 Deprecated Artifacts

Следующие файлы в `Fazy/1-Design/` — deprecated, используйте `specs/`:

- `01-API-Contract.yaml` → `specs/api/01-API-Contract.yaml`
- `02-Data-Model.md` → `specs/data-model/02-Data-Model.md`
- `03-State-Machines.md` → `specs/data-model/03-State-Machines.md`
- `04-Integration-Specs.md` → `specs/data-model/04-Integration-Specs.md`
- `Screen-Forms-Specification.md` → `specs/screens/{feature}/spec.md`

**Модификация deprecated файлов запрещена per RULE-4 Frozen Design.**

---

**END OF DOCUMENT**

Этот документ является нормативно-распорядительным для всех агентов внутренней команды «АвтоКулибин».
Все агенты обязаны следовать этому регламенту при реализации задач, фич и спринтов.

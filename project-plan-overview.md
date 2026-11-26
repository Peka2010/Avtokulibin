# План проекта — AI-агент «Автоконсультант АвтоКулибин»

**Проект:** DTSNSSUM  
**Критичность:** Класс 3 (Standard)  
**Этап:** MVP Development  
**Дата:** 2026-09-28  

---

## Оглавление

1. [Фаза 0: Анализ и планирование (PM)](#фаза-0-анализ-и-планирование-pm)
2. [Фаза 1: Проектирование (Architect, Security, Designer)](#фаза-1-проектирование)
3. [Фаза 2: Реализация (Backend, DB, iOS, Android, DevOps)](#фаза-2-реализация)
4. [Фаза 3: AI-интеграция (AI)](#фаза-3-ai-интеграция)
5. [Фаза 4: Валидация (QA, BusTester)](#фаза-4-валидация)
6. [Фаза 5: Pre-Release и Production Readiness](#фаза-5-prerelease-и-production-readiness)
7. [Фаза 6: Post-MVP (Community, Video, Voice)](#фаза-6-post-mvp)
8. [Кросс-фазовые процессы](#кросс-фазовые-процессы)
9. [Зависимости и критический путь](#зависимости-и-критический-путь)
10. [Риски и митигация](#риски-и-митигация)
11. [Критерии успеха и метрики](#критерии-успеха-и-метрики)

---

## Фаза 0: Анализ и планирование (PM)

> **Роль:** PM Agent  
> **Блок:** `decompose → QG → {end/retry}`  
> **Вход:** Бизнес-требования, Контекст намерений, База знаний продукта  
> **Выход:** Epic breakdown, Sprint Backlog, Roadmap, Dependencies Map

### 0.1. Анализ бизнес-требований

| #   | Задача | Описание | Ответственный | Артефакт |
| --- | ------ | -------- | ------------- | -------- |
| 0.1.1 | Анализ БТ | Изучить БТ v2 (финал), изменения DTSNSSUM-4, html+pdf версии | PM | Requirements Traceability Matrix |
| 0.1.2 | Анализ СТ | Изучить системные требования DTSNSSUM-8 | PM | System Requirements Spec |
| 0.1.3 | Анализ базы знаний | Обзор видения, стратегии, метрик, дорожной карты, бэклога | PM | Knowledge Base Summary |
| 0.1.4 | Анализ продукта-соседей | Изучить раздел "Внутренние соседи" (09-Соседи) | PM | Integration Map |
| 0.1.5 | Конкурентный анализ | Сравнение с конкурентами (раздел 10) | PM | Competitive Analysis Report |

### 0.2. Декомпозиция эпика

| #   | Задача | Описание | Ответственный | Артефакт |
| --- | ------ | -------- | ------------- | -------- |
| 0.2.1 | Формирование эпика | Определить главный эпик проекта и под-эпики | PM | Epic Definition Doc |
| 0.2.2 | User Stories | Декомпозиция эпика на user stories (Gherkin AC) | PM | User Stories Backlog |
| 0.2.3 | Приоритизация | RICE или ICE scoring для каждой story | PM | Prioritized Backlog |
| 0.2.4 | Sprint Backlog | Группировка по спринтам (2 недели) | PM | Sprint Plan (Sprint 0–N) |
| 0.2.5 | Зависимости | Mapping dependencies между задачами | PM | Dependency Graph |

### 0.3. Планирование

| #   | Задача | Описание | Ответственный | Артефакт |
| --- | ------ | -------- | ------------- | -------- |
| 0.3.1 | Roadmap | Долгосрочная дорожная карта (MVP → Growth → Post-MVP) | PM | Roadmap Document |
| 0.3.2 | Resource Plan | Распределение агентов по задачам | PM | Resource Allocation Matrix |
| 0.3.3 | Risk Register | Идентификация рисков и митигация | PM | Risk Register |
| 0.3.4 | Quality Gate Criteria | Критерии приёмки для каждой фазы | PM | Quality Gate Definition |

**Quality Gate — Фаза 0:**

- [ ] Все бизнес-требования проанализированы и задокументированы
- [ ] Epic breakdown завершён, все stories имеют Gherkin acceptance criteria
- [ ] Sprint backlog приоритизирован и готов к передаче Architect
- [ ] Зависимости между задачами описаны и согласованы
- [ ] Roadmap утверждён стейкхолдерами

---

## Фаза 1: Проектирование

> **Блок:** Architect не проектирует без backlog от PM  
> **Запуск:** Только после Quality Gate Фазы 0

### 1.1. Функциональная архитектура (Architect)

| #   | Задача | Описание | Ответственный | Артефакт |
| --- | ------ | -------- | ------------- | -------- |
| 1.1.1 | API Design (OpenAPI 3.0) | REST API контракты для всех endpoints | Architect | `openapi/autokulibin.yaml` |
| 1.1.2 | Data Model | ER-диаграмма, таблицы PostgreSQL, отношения | Architect | `docs/data-model.md` |
| 1.1.3 | Domain Model | Агрегаты, value objects, domain events | Architect | `docs/domain-model.md` |
| 1.1.4 | Integrations | Внешние сервисы: GigaChat, платёжная система, SMS | Architect | Integration Contracts |
| 1.1.5 | State Machines | Диаграммы состояний (диагноз, заказ, оплата) | Architect | State Machine Diagrams |

### 1.2. Инфраструктурная архитектура (Architect)

| #   | Задача | Описание | Ответственный | Артефакт |
| --- | ------ | -------- | ------------- | -------- |
| 1.2.1 | System Architecture | Deployment diagram, network zones | Architect | System Architecture Doc |
| 1.2.2 | K8s Design | Namespaces, ingresses, services, network policies | Architect | Helm Chart v2 |
| 1.2.3 | CI/CD Design | Pipeline stages, gates, environments | Architect | CI/CD Design Doc |
| 1.2.4 | Observability | Metrics, logging, tracing strategy | Architect | Observability Spec |

### 1.3. Безопасность (Security)

| #   | Задача | Описание | Ответственный | Артефакт |
| --- | ------ | -------- | ------------- | -------- |
| 1.3.1 | Threat Modeling (STRIDE) | Threat-модель для всех компонентов | Security | STRIDE Report |
| 1.3.2 | OWASP Top 10 | Анализ уязвимостей по OWASP | Security | OWASP Report |
| 1.3.3 | 152-ФЗ Compliance | Проверка соответствия ФЗ-152 (персданные) | Security | Compliance Report |
| 1.3.4 | PCI DSS | Требования к платёжным данным (если применимо) | Security | PCI DSS Gap Analysis |
| 1.3.5 | Auth Design | SMS/biometrics/third-party auth flow | Security | Auth Design Doc |
| 1.3.6 | Secret Management | Vault integration, key rotation | Security | Secret Management Spec |

### 1.4. UX/UI Дизайн (Designer)

| #   | Задача | Описание | Ответственный | Артефакт |
| --- | ------ | -------- | ------------- | -------- |
| 1.4.1 | User Flows | Основные пользовательские сценарии | Designer | User Flow Diagrams |
| 1.4.2 | Wireframes | Low-fi wireframes всех экранов | Designer | Wireframe Gallery |
| 1.4.3 | Hi-Fi Screens | Full screen specs для iOS + Android | Designer | Screen Specs |
| 1.4.4 | Design Tokens | Colors, typography, spacing, motion | Designer | Design Tokens Spec |
| 1.4.5 | Accessibility | WCAG 2.1 AA compliance check | Designer | A11y Report |

**Quality Gate — Фаза 1:**

- [ ] API контракты (OpenAPI 3.0) утверждены
- [ ] Data model согласован с Architect и DB
- [ ] Threat model пройден, critical/high уязвимости устранены
- [ ] 152-ФЗ compliance подтверждён
- [ ] UX/UI дизайн утверждён, design tokens готовы
- [ ] Инфраструктурный дизайн готов к реализации

---

## Фаза 2: Реализация

> **Параллельные потоки:** Backend, DB, iOS, Android, DevOps  
> **Вход:** Утверждённая Фаза 1 (all QG passed)

### 2.1. Бэкенд (Backend Agent)

| #   | Задача | Описание | Ответственный | Артефакт |
| --- | ------ | -------- | ------------- | -------- |
| 2.1.1 | FastAPI Setup | Проект, конфигурация, middleware, lifespan | Backend | `src/backend/` scaffold |
| 2.1.2 | Auth Service | SMS auth, password, biometrics, third-party | Backend | Auth Module |
| 2.1.3 | User Service | CRUD users, cars, profiles | Backend | User Module |
| 2.1.4 | Diagnosis Service | AI diagnosis request handling, response parsing | Backend | Diagnosis Module |
| 2.1.5 | Parts Service | Parts catalog, search, alternatives | Backend | Parts Module |
| 2.1.6 | Tech Card Service | DOCX generation, versioning | Backend | TechCard Module |
| 2.1.7 | Billing Service | Payment processing, subscriptions | Backend | Billing Module |
| 2.1.8 | Unit Tests | Coverage ≥ 80% для всех модулей | Backend | Test Suite |
| 2.1.9 | Integration Tests | E2E API tests, mocking external deps | Backend | Integration Tests |

### 2.2. База данных (DB Agent)

| #   | Задача | Описание | Ответственный | Артефакт |
| --- | ------ | -------- | ------------- | -------- |
| 2.2.1 | Schema Implementation | SQL/ORM schema по design doc | DB | `src/db/schema/` |
| 2.2.2 | Alembic Migrations | Initial + incremental migrations | DB | Migrations |
| 2.2.3 | pgvector Integration | Vector stores for embeddings | DB | Vector Config |
| 2.2.4 | Indexing Strategy | B-tree, GIN, GiST indexes | DB | Index Definitions |
| 2.2.5 | Data Seeding | Demo/reference data | DB | Seed Scripts |

### 2.3. iOS (iOS Agent)

| #   | Задача | Описание | Ответственный | Артефакт |
| --- | ------ | -------- | ------------- | -------- |
| 2.3.1 | SwiftUI Architecture | MVVM, project scaffold | iOS | `src/ios/` scaffold |
| 2.3.2 | Auth UI | SMS/biometrics login screens | iOS | Auth Screens |
| 2.3.3 | Diagnosis UI | Chat interface, streaming AI responses | iOS | Diagnosis Screen |
| 2.3.4 | Parts UI | Search, filter, compare, save | iOS | Parts Screens |
| 2.3.5 | Tech Card UI | View, download, share DOCX | iOS | TechCard Screens |
| 2.3.6 | Network Layer | URLSession, concurrency, error handling | iOS | Networking Module |
| 2.3.7 | Offline (Core Data) | Local caching, sync strategy | iOS | Core Data Layer |
| 2.3.8 | Unit Tests | UITests + unit tests coverage | iOS | Test Suite |

### 2.4. Android (Android Agent)

| #   | Задача | Описание | Ответственный | Артефакт |
| --- | ------ | -------- | ------------- | -------- |
| 2.4.1 | Compose Architecture | MVVM/Clean Architecture, project scaffold | Android | `src/android/` scaffold |
| 2.4.2 | Auth UI | SMS/biometrics login screens | Android | Auth Screens |
| 2.4.3 | Diagnosis UI | Chat interface, streaming AI responses | Android | Diagnosis Screen |
| 2.4.4 | Parts UI | Search, filter, compare, save | Android | Parts Screens |
| 2.4.5 | Tech Card UI | View, download, share DOCX | Android | TechCard Screens |
| 2.4.6 | Network Layer | Retrofit, Coroutines, Flow | Android | Networking Module |
| 2.4.7 | Offline (Room DB) | Local caching, sync strategy | Android | Room Layer |
| 2.4.8 | Unit Tests | Unit + instrumentation tests coverage | Android | Test Suite |

### 2.5. DevOps (DevOps Agent)

| #   | Задача | Описание | Ответственный | Артефакт |
| --- | ------ | -------- | ------------- | -------- |
| 2.5.1 | Helm Chart v2 | Production-grade chart with all templates | DevOps | `infrastructure/helm/` |
| 2.5.2 | CI/CD Pipeline | GitHub Actions (lint → test → security → build → deploy) | DevOps | `.github/workflows/` |
| 2.5.3 | Dockerfile | Multi-stage, non-root, healthcheck | DevOps | `Dockerfile` |
| 2.5.4 | Monitoring | Prometheus + Grafana dashboards | DevOps | Monitoring Config |
| 2.5.5 | Alerting | Alertmanager rules | DevOps | Alert Rules |
| 2.5.6 | Logging | Structured logging, ELK/Loki | DevOps | Logging Config |

**Quality Gate — Фаза 2:**

- [ ] Бэкенд: все модули реализованы, unit + integration tests пройдены
- [ ] DB: schema migrated, pgvector working, indexes applied
- [ ] iOS: all screens implemented, offline works, tests pass
- [ ] Android: all screens implemented, offline works, tests pass
- [ ] DevOps: Helm deployed to dev, CI/CD pipeline green, monitoring active

---

## Фаза 3: AI-интеграция

> **Вход:** Бэкенд готов (диагностический и parts endpoints)

### 3.1. AI Agent (AI Agent)

| #   | Задача | Описание | Ответственный | Артефакт |
| --- | ------ | -------- | ------------- | -------- |
| 3.1.1 | Prompt Engineering | System prompts для Diagnostician, PartsExpert | AI | Prompt Library |
| 3.1.2 | Knowledge Base | Загрузка и структурирование KB (каталоги авто, запчасти) | AI | `knowledge-base/` |
| 3.1.3 | Vector Search | pgvector queries, RAG pipeline | AI | RAG Implementation |
| 3.1.4 | Anti-Injection | Guardrails against prompt injection attacks | AI | Guardrails Config |
| 3.1.5 | Streaming Responses | SSE для streaming AI chat | AI | Streaming Module |
| 3.1.6 | Evaluation | Prompt eval framework, quality metrics | AI | Eval Report |
| 3.1.7 | GigaChat Production | Подключение реального GigaChat endpoint | AI | GigaChat Integration |
| 3.1.8 | 5 Domain Agents | Diagnostician, PartsExpert, TechCard, LibsManager, Billing | AI | Multi-Agent Runtime |

**Quality Gate — Фаза 3:**

- [ ] Prompts прошли evaluation (accuracy, safety, relevance)
- [ ] RAG pipeline возвращает релевантные результаты
- [ ] Anti-injection guardrails прошли stress-test
- [ ] GigaChat production подключён и стабильно работает
- [ ] 5 domain агентов координируются через Diagnostician

---

## Фаза 4: Валидация

> **Параллельные потоки:** QA, BusTester  
> **Вход:** Фазы 1–3 все QG passed

### 4.1. QA Agent

| #   | Задача | Описание | Ответственный | Артефакт |
| --- | ------ | -------- | ------------- | -------- |
| 4.1.1 | Test Plan | Общая стратегия тестирования | QA | Test Plan Document |
| 4.1.2 | Test Cases (≥3 per story) | Functional, edge cases, negative scenarios | QA | Test Case Library |
| 4.1.3 | API pytest generation | Автоматические тесты для API endpoints | QA | API Tests |
| 4.1.4 | UI Tests | iOS UITests + Android instrumentation | QA | UI Test Suite |
| 4.1.5 | Performance Tests | Load testing, latency benchmarks | QA | Perf Test Report |
| 4.1.6 | Security Tests | OWASP ZAP scan, dependency audit | QA | Security Test Report |
| 4.1.7 | Regression Tests | Smoke test suite для CI/CD | QA | Smoke Tests |

### 4.2. BusTester Agent

| #   | Задача | Описание | Ответственный | Артефакт |
| --- | ------ | -------- | ------------- | -------- |
| 4.2.1 | Requirement Validation | Валидация БТ vs реализация | BusTester | Validation Report |
| 4.2.2 | Gherkin Scenarios | BDD scenarios для acceptance | BusTester | Feature Files |
| 4.2.3 | Gap Analysis | Найденные расхождения с БТ | BusTester | Gap Analysis Report |
| 4.2.4 | E2E Acceptance | End-to-end acceptance по user stories | BusTester | Acceptance Report |
| 4.2.5 | Business Metrics | Проверка достижения product metrics | BusTester | Metrics Validation |

**Quality Gate — Фаза 4:**

- [ ] Все test cases пройдены (pass rate ≥ 95%)
- [ ] API coverage ≥ 80%
- [ ] Critical/high bugs закрыты
- [ ] Все бизнес-требования валидированы
- [ ] Gap analysis не имеет critical расхождений
- [ ] E2E acceptance пройдена

---

## Фаза 5: Pre-Release и Production Readiness

| #   | Задача | Описание | Ответственный | Артефакт |
| --- | ------ | -------- | ------------- | -------- |
| 5.1 | Pre-Release Checklist | Финальная проверка перед релизом | PM | Checklist |
| 5.2 | Performance Tuning | Оптимизация DB queries, API latency | Backend + DB | Tuning Report |
| 5.3 | Security Hardening | Final security audit, pen-test | Security | Pen-Test Report |
| 5.4 | Compliance Audit | 152-ФЗ финальная проверка | Security | Compliance Certificate |
| 5.5 | Documentation | User docs, API docs, runbooks | Designer + Backend | Documentation |
| 5.6 | App Store Prep | Screenshots, descriptions, review prep | Designer + iOS + Android | Store Listings |
| 5.7 | Production Deploy | Deploy to prod (canary → full) | DevOps | Deploy Log |
| 5.8 | Monitoring Baseline | Establish KPI baselines | DevOps | Baseline Report |

**Release Criteria:**

- [ ] Все QG фаз пройдены
- [ ] Zero critical/high bugs
- [ ] Performance meets SLA targets
- [ ] Security audit passed
- [ ] Compliance certified
- [ ] App Store submissions approved
- [ ] Production monitoring active

---

## Фаза 6: Post-MVP

> **Запуск:** После успешного MVP release

| #   | Задача | Описание | Ответственный | Артефакт |
| --- | ------ | -------- | ------------- | -------- |
| 6.1 | Community Agent | Социальные функции, отзывы, рейтинги | Backend + AI | Community Module |
| 6.2 | Video Agent | Видео-диагностика, how-to гайды | AI + Android + iOS | Video Module |
| 6.3 | Voice Agent | Голосовой ввод/вывод, voice commands | AI + iOS + Android | Voice Module |
| 6.4 | Monetization Growth | Payment optimization, A/B testing | Backend + Designer | Growth Report |
| 6.5 | KB Expansion | Расширение базы знаний, новые автобренды | AI | KB Update Report |
| 6.6 | Analytics | Advanced analytics, cohort analysis, funnels | Backend + Designer | Analytics Dashboard |

---

## Кросс-фазовые процессы

### Непрерывные процессы

| Процесс | Частота | Ответственный | Инструмент |
| ------- | ------- | ------------- | ---------- |
| Error Code Management | По мере возникновения | Все агенты | `REESTR-OShIBOK.md` |
| Code Review | Каждый PR | Architect + Peer | GitHub PR |
| Knowledge Base Updates | Еженедельно | PM + AI | `Baza-znaniĭ-produkta/` |
| Risk Monitoring | Еженедельно | PM | Risk Register |
| Stakeholder Reporting | Еженедельно | PM | Status Report |

### Регламенты

- **Конфликты:** См. `REGLAMENT-RABOTY-KOMANDY.md` — протокол эскалации
- **Коды ошибок:** См. `REESTR-KODOV-OShIBOK.md` — 35 кодов, 9 типов
- **Профили агентов:** См. `PROFILI-AGENTOV-KOMANDY.md`

---

## Зависимости и критический путь

### Фазовые зависимости

```
Фаза 0 (PM)
    ↓ [Sprint Backlog + Quality Gate]
Фаза 1 (Architect → Security → Designer)
    ↓ [API Contracts + Threat Model + Design Tokens]
Фаза 2 (Backend || DB || iOS || Android || DevOps)  ← параллельно
    ↓ [Working Product]
Фаза 3 (AI Integration)
    ↓ [AI Runtime + RAG + GigaChat]
Фаза 4 (QA || BusTester)  ← параллельно
    ↓ [Validation Report + Acceptance]
Фаза 5 (Pre-Release)
    ↓
MVP RELEASE
    ↓
Фаза 6 (Post-MVP)
```

### Критический путь

```
PM (0.1–0.3) → Architect (1.1–1.2) → Security (1.3) 
  → Backend (2.1) + DB (2.2) [последовательно] 
  → AI (3.x) [ждёт Backend] 
  → QA (4.x) [ждёт AI]
```

### Параллельные потоки (не на критическом пути)

- **Designer (1.4)** — может идти параллельно с Architect (1.1–1.2), завершить до 1.3 QG
- **iOS (2.3) + Android (2.4)** — параллельно с Backend/DB, но ждёт API contracts
- **DevOps (2.5)** — может начать после Architect (1.2), не ждёт Backend

---

## Риски и митигация

| #   | Риск | Вероятность | Воздействие | Митигация | Ответственный |
| --- | ---- | ----------- | ----------- | --------- | ------------- |
| 1   | GigaChat production endpoint не доступен вовремя | Высокая | Высокое | Mock на время dev, параллельная работа с内壁 командой | AI + DevOps |
| 2   | 152-ФЗ compliance не пройден | Средняя | Высокое | Ранний involvement Security, compliance checklist с начала | Security |
| 3   | NDA/ограничения сети мешают GigaChat SDK | Высокая | Среднее | Mock клиент уже реализован, использовать до разрешения | AI |
| 4   | Качество AI ответов ниже порога | Средняя | Высокое | RAG tuning, prompt iteration, eval framework | AI |
| 5   | Рассинхрон iOS/Android с API | Средняя | Среднее | OpenAPI contract first, mock server | Backend + Architect |
| 6   | PostgreSQL/pgvector производительность | Низкая | Высокое | Load testing на раннем этапе, indexing strategy | DB |
| 7   | Scope creep (Community/Video/Voice в MVP) | Высокая | Среднее | Чёткий MVP scope в Epic, все остальное → Post-MVP | PM |
| 8   | Низкое покрытие тестов | Средняя | Среднее | CI/CD gate на coverage ≥ 80% | DevOps + QA |

---

## Критерии успеха и метрики

### Product Metrics (из дерева метрик)

| Метрика | MVP Target | Measurement |
| ------- | ---------- | ----------- |
| DAU/MAU | TBD | Analytics |
| Diagnosis accuracy | ≥ 85% | Eval framework |
| Parts match rate | ≥ 90% | User feedback |
| Tech card generation time | ≤ 5 sec | Backend metrics |
| App Store rating | ≥ 4.5 | Store data |

### Development Metrics

| Метрика | Target |
| ------- | ------ |
| Code coverage | ≥ 80% |
| API response latency (p95) | ≤ 500ms |
| AI response latency (p95) | ≤ 3 sec |
| Zero critical/high bugs at release | ✓ |
| CI/CD pipeline success rate | ≥ 95% |
| Helm deploy success rate | 100% |

### Security Metrics

| Метрика | Target |
| ------- | ------ |
| OWASP critical vulnerabilities | 0 |
| 152-ФЗ compliance | ✓ |
| Pen-test findings resolved | 100% |
| Secret management | Vault integrated |

---

## Приложение A: Структура репозитория (целевая)

```
autokulibin/
├── agents/                          # 12 development agents
├── clients/                         # GigaChat client (mock + prod)
├── config/                          # Pydantic settings
├── infrastructure/
│   └── helm/                        # K8s Helm chart
├── orchestrator/                    # LangGraph pipeline
├── scripts/                         # Credential setup
├── src/
│   ├── backend/                     # FastAPI application
│   ├── ios/                         # SwiftUI app
│   └── android/                     # Jetpack Compose app
├── tests/                           # Unit + integration tests
├── openapi/                         # OpenAPI specs
├── knowledge-base/                  # Product KB for AI
└── docs/                            # Architecture docs
```

---

## Приложение B: Ссылки на документы

| Документ | Путь |
| -------- | ---- |
| Бизнес-требования (БТ v2 финал) | `Бизнес-требования к AI-агенту.../` |
| Системные требования (СТ v2 финал) | `Изменения v2 (финал) к СТ.../` |
| Контекст намерений | `Контекст. Намерения.../` |
| База знаний продукта | `Baza-znaniĭ-produkta/` |
| Профили агентов | `Мультиагентная-команда/PROFILI-AGENTOV-KOMANDY.md` |
| Регламент работы | `Мультиагентная-команда/REGLAMENT-RABOTY-KOMANDY.md` |
| Реестр кодов ошибок | `Мультиагентная-команда/REESTR-KODOV-OShIBOK.md` |
| Архитектура команды | `Мультиагентная-команда/ARKHITEKTURA-KOMANDY.md` |
| Продуктовые агенты | `Мультиагентная-команда/MULTIAGENTNAYaSISTEMA-PRODUKTA.md` |
| GigaChat API Status | `Мультиагентная-команда/GIGACHAT-API-STATUS.md` |

---

## Приложение C: Sprint Log & Execution Tracker

| Спринт | Название | Дата | Статус | SP | Результаты |
|:------:|----------|------|:------:|:--:|------------|
| **S0-S5** | Core Foundation & Offline | Oct 2026 | ✅ Done | - | Base migrations, offline iOS/Android, GigaChat mock |
| **S6** | QA + Security + Release Prep | Oct 2026 | ✅ Done | - | Backend tests (595 passing, ~78% cov), security audit |
| **S7** | Real SSE + Collections API | Oct 2026 | ✅ Done | - | Android SSE, Collections CRUD, dev server |
| **S8-S9** | (Skipped — Merged into 17-19) | - | - | - | Web prototype + API integration |
| **S10-S16** | Web UI & Regression Fix | Nov 2026 | ✅ Done | 26 | Playwright scaffold, UI Regression Plan, Bug Tracker |
| **S17** | Sprint 17 Implementation | Nov 2026 | ✅ Done | 26 | R-01, R-02, R-09..R-10, FE-01, FE-02 (12 tasks) |
| **S18** | Sprint 18 Implementation | Nov 2026 | ✅ Done | 26 | FE-03..FE-14 (12 tasks: 8 screens + 4 fixes) |
| **S19** | Sprint 19 Implementation | Nov 2026 | ✅ Done | 26 | FE-15..FE-35 + R-11 (19 tasks: polish + state machine) |
| **S20** | **Fix Web Model & UX** | **Nov 2026** | **🔴 IN PROGRESS** | **26** | **Bug fixes from Session 58-59 (25 planned, 1 buffer)** |

### Sprint 20 Details

**Цель:** Исправление багов и улучшений UX, выявленных в Session 58 и Session 59 (ручное тестирование web-модели).

**Бэклог (25 SP):**

| ID | Задача | Описание | SP | Приоритет |
|:--:|--------|----------|:--:|:---------:|
| **FE-20-01** | Fix Model field + validation | B-BUG-01 + B-BUG-04 + Email field (Profile) | 4 | 🟠 P1 |
| **FE-20-02** | Remove Mileage spinners | UX-02: `type="number"` → `type="tel"` | 1 | 🟡 P2 |
| **FE-20-03** | Add VIN mask | B-BUG-02: regex `[A-HJ-NPR-Z0-9]{17}` | 1 | 🟠 P1 |
| **FE-20-04** | Add Plate mask | B-BUG-03: RU format validation | 1 | 🟠 P1 |
| **FE-20-05** | Fix Parts Search (Car ID) | BUG-05/06: graceful fallback for missing car | 4 | 🟠 P1 |
| **FE-20-06** | Fix Make Autocomplete | UX-01: filter dropdown by typed chars | 4 | 🟠 P1 |
| **FE-20-07** | Fix "undefined элементов" | BUG-08: JS count error in Collections | 4 | 🟠 P1 |
| **FE-20-08** | Fix "Создать" button | BUG-09: Collections modal wiring | 4 | 🟠 P1 |
| **FE-20-09** | Rename "Коллекции"→"Подборки" | UX-04: header text fix | 4 | 🟠 P1 |
| **FE-20-10** | Fix Techcard History "undefined" | BUG-10: template fix | 4 | 🟠 P1 |
| **FE-20-11** | Add "Назад" to Techcards | BUG-11: nav fix | 4 | 🟠 P1 |
| **FE-20-12** | Add "Create" action to Techcards | BUG-12: empty state CTA | 4 | 🟡 P2 |
| **FE-20-13** | Fix "Invalid Date" in Billing | BUG-13: date formatting | 3 | 🟠 P1 |
| **FE-20-14** | Reorder Payment Methods | UX-12: МИР first | 3 | 🟡 P2 |
| **FE-20-15** | Replace Apple Pay → SberPay | UX-13: branding fix | 3 | 🟡 P2 |
| **FE-20-16** | Fix Profile Save button | BUG-16: make active | 6 | 🟠 P1 |
| **FE-20-17** | Fix "Notifications" toggle | BUG-17: slider not working | 6 | 🟠 P1 |
| **FE-20-18** | Fix Avatar Initials | UX-15: "П" → "ИП" | 6 | 🟡 P2 |
| **FE-20-19** | Rename diagnosis/techcards in UI | UX-07: remove anglicisms | 6 | 🟠 P1 |
| **FE-20-20** | Replace Wrench → Lightbulb icon | UX-10/14: global help icon | 6 | 🟡 P2 |
| **FE-20-21** | Fix Empty Diagnosis Screen UX | UX-03: 2 buttons "В гараж" + "Добавить Авто" | 6 | 🟡 P2 |

**Правила выполнения Sprint 20:**
1. FE-20-01 (Garage Form Core Fixes) — BLOCKER. Нельзя переходить к остальным задачам, пока форма «Добавить авто» не будет полностью рабочей.
2. FE-20-05/06 (Parts Search) — блокируется FE-20-01 (нужен созданный автомобиль для полного тестирования).
3. После каждого фикс-пула (4 SP) проводить полное ручное тестирование (Session 60+).
4. Резерв 1 SP используется только для непредвиденных мелких багов.

**Даты Sprint 20:**
- Planning: 2026-11-10
- Target Start: 2026-11-11
- Target End: 2026-11-24 (2 недели)

---

## Приложение D: Блокирующие проблемы (Current)

| ID | Описание | Статус | Влияние |
|----|----------|:------:|---------|
| **B-005** | Parts API requires Car ID (resolved in Sprint 10) | ✅ RESOLVED | Блокировало Parts Search |
| **B-BUG-01..04** | Garage Form critical bugs (Sprint 20) | 🔴 OPEN | Блокирует добавление авто и весь сценарий диагностики |
| **BUG-05..06** | Parts Search broken without Car (Sprint 20) | 🔴 OPEN | Блокирует поиск запчастей |

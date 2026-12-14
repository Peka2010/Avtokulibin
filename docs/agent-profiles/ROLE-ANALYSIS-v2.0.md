# Role Analysis — АвтоКулибин v2.0

**Дата:** 2026-12-11
**Версия:** 2.0.0
**Статус:** ✅ СОГЛАСОВАНО

---

## 1. Текущий состав ролей (до обновления)

### 1.1 Функциональные роли (GigaCode, 10-roles.md) — 8 ролей

| # | Роль | Зона | Соответствие агентам разработки |
|---|------|------|--------------------------------|
| 1 | Planner | 30 | Agent-PM |
| 2 | Architect | 00 | Agent-Architect |
| 3 | Implementer | 40 | Agent-Backend, Agent-Frontend-iOS, Agent-Frontend-Android |
| 4 | Tester | 50 | Agent-QA |
| 5 | Reviewer | 40 (чек-лист) | Agent-QA (cross-check) |
| 6 | Defect-Owner | 60 | Agent-QA → Implementer |
| 7 | TechDebt-Owner | 70 | Agent-Backend (self) |
| 8 | Process-Owner | 90 | Agent-PM |

**Проблема:** 8 функциональных ролей не покрывают все 12 агентов разработки и все технологии стека.

### 1.2 Агенты разработки (PROFILI-AGENTOV-KOMANDY.md) — 12 агентов

| # | Агент | ID | Приоритет | Статус реализации |
|---|-------|----|-----------|-------------------|
| 1 | Agent-PM | AGENT-PM-001 | P0 | ✅ Профиль есть |
| 2 | Agent-Architect | AGENT-ARCHITECT-002 | P0 | ✅ Профиль есть |
| 3 | Agent-Security | AGENT-SECURITY-003 | P0 | ✅ Профиль есть |
| 4 | Agent-Designer | AGENT-DESIGNER-004 | P0 | ✅ Профиль есть |
| 5 | Agent-Backend | AGENT-BACKEND-005 | P0 | ✅ Профиль есть |
| 6 | Agent-Frontend-iOS | AGENT-IOs-006 | P1 | ✅ Профиль есть |
| 7 | Agent-Frontend-Android | AGENT-ANDROID-007 | P1 | ✅ Профиль есть |
| 8 | Agent-DB | AGENT-DB-008 | P1 | ✅ Профиль есть |
| 9 | Agent-QA | AGENT-QA-009 | P0 | ✅ Профиль есть |
| 10 | Agent-AI | AGENT-AI-010 | P0 | ✅ Профиль есть |
| 11 | Agent-DevOps | AGENT-DEVOPS-011 | P1 | ✅ Профиль есть |
| 12 | Agent-BusTester | AGENT-BUSTESTER-012 | P1 | ✅ Профиль есть |

### 1.3 Продуктовые агенты (MULTIAGENTNAYa-SISTEMA-PRODUKTA.md) — 5 агентов

| # | Агент | Роль | Статус |
|---|-------|------|--------|
| 1 | Agent-Diagnostician | Главный координатор | ✅ Промпт есть |
| 2 | Agent-PartsExpert | Эксперт по запчастям | ✅ Промпт есть |
| 3 | Agent-TechCard | Генератор техкарт | ✅ Промпт есть |
| 4 | Agent-LibsManager | Менеджер знаний | ✅ Промпт есть |
| 5 | Agent-Billing | Агент биллинга | ✅ Промпт есть |

### 1.4 Маркетинговые агенты (MKTG/AGENT-ROLES.md) — 5 агентов

| # | Агент | ID | Приоритет |
|---|-------|----|-----------|
| 1 | Agent-Marketing-PM | agent-marketing-pm | P0 |
| 2 | Agent-Market-Analyst | agent-market-analyst | P0 |
| 3 | Agent-Brand-Promoter | agent-brand-promoter | P0 |
| 4 | Agent-Business-Analyst | agent-business-analyst | P1 |
| 5 | Agent-Content-Creator | agent-content-creator | P1 |

---

## 2. Анализ техстека и выявленные gaps

### 2.1 Текущий техстек

| Компонент | Стэк | Статус |
|-----------|------|--------|
| **Backend** | Python 3.12, FastAPI, LangGraph, GigaChat | ✅ Код есть (docs/archive/legacy/multiagentnaya-komanda/) |
| **Database** | PostgreSQL 16, pgvector, pgcrypto | ✅ Schema есть |
| **Cache** | Redis 7 | ✅ Spec есть |
| **Object Storage** | MinIO | ✅ Spec есть |
| **Web Frontend** | Vanilla JS, HTML5, CSS3 | ⚠️ Prototype only (backups/) |
| **iOS** | Swift 5.9+, SwiftUI, Core Data | ⚠️ Scaffold only (backups/) |
| **Android** | Kotlin 1.9+, Jetpack Compose, Room | ⚠️ Scaffold only (backups/) |
| **Infrastructure** | Docker, Helm, K8s, GitHub Actions | ✅ Spec есть |
| **Monitoring** | Prometheus, Grafana | ✅ Spec есть |
| **AI/ML** | GigaChat, pgvector RAG, LangGraph | ⚠️ Mock only |
| **Auth** | JWT, SMS | ✅ Spec есть |

### 2.2 Будущий техстек (после устранения stubs)

| Компонент | Статус | Зависимости |
|-----------|--------|-------------|
| **Kafka/RabbitMQ** | Planned (Sprint 24+) | Async messaging между агентами |
| **Report Designer** | Planned (Sprint 24+) | DOCX генерация |
| **Notification Service** | Planned (G-11) | Push/Email/SMS |
| **Analytics Pipeline** | Planned (G-13) | ClickHouse / BigQuery |
| **i18n/L10n** | Planned (Sprint 12) | RU/EN/localizations |
| **Load Testing** | Planned (Sprint 25) | k6 / Locust |
| **App Store / Google Play** | Planned (Sprint 25) | Release management |
| **Vault (secrets)** | Planned (Sprint 24) | Secret management |

### 2.3 Gaps: Роли vs Техстек

| Gap | Описание | Impact | Приоритет |
|-----|----------|--------|-----------|
| **G-ROLE-01** | Нет роли Web Frontend Developer | Web SPA не реализуется | P0 |
| **G-ROLE-02** | Нет роли Data Engineer | RAG pipeline, pgvector не настраивается | P0 |
| **G-ROLE-03** | Нет роли SRE/Platform Engineer | K8s, Helm, CI/CD не разворачиваются | P0 |
| **G-ROLE-04** | Нет роли Release Manager | App Store/Google Play деплой невозможен | P1 |
| **G-ROLE-05** | Нет роли Performance Engineer | Load testing не проводится | P1 |
| **G-ROLE-06** | Нет роли i18n Specialist | Мультиязычность не реализуется | P2 |
| **G-ROLE-07** | Agent-DevOps покрывает и SRE и DevOps | Перегрузка, нужен split | P1 |
| **G-ROLE-08** | Нет роли Product Owner (AI) | Продуктовые агенты без управления | P1 |

---

## 3. Предлагаемая новая структура ролей

### 3.1 Функциональные роли (GigaCode) — расширение с 8 до 13

| # | Роль | Зона | Добавлена | Замена/Новая |
|---|------|------|-----------|-------------|
| 1 | Planner | 30 | Существующая | Agent-PM |
| 2 | Architect | 00 | Существующая | Agent-Architect |
| 3 | **Web-Frontend** | 40 | **НОВАЯ** | Agent-Web-Frontend |
| 4 | Implementer | 40 | Существующая | Agent-Backend |
| 5 | Tester | 50 | Существующая | Agent-QA |
| 6 | Reviewer | 40 | Существующая | Agent-QA (cross) |
| 7 | Defect-Owner | 60 | Существующая | Agent-QA → Implementer |
| 8 | TechDebt-Owner | 70 | Существующая | Agent-Backend |
| 9 | Process-Owner | 90 | Существующая | Agent-PM |
| 10 | **Data-Engineer** | 45 | **НОВАЯ** | Agent-Data-Engineer |
| 11 | **SRE-Engineer** | 45 | **НОВАЯ** | Agent-SRE-Engineer |
| 12 | **Release-Manager** | 45 | **НОВАЯ** | Agent-Release-Manager |
| 13 | **Performance-Engineer** | 50 | **НОВАЯ** | Agent-Perf-Engineer |

### 3.2 Агенты разработки — расширение с 12 до 17

| # | Агент | ID | Приоритет | Статус |
|---|-------|----|-----------|--------|
| 1 | Agent-PM | AGENT-PM-001 | P0 | ✅ Существующий |
| 2 | Agent-Architect | AGENT-ARCHITECT-002 | P0 | ✅ Существующий |
| 3 | Agent-Security | AGENT-SECURITY-003 | P0 | ✅ Существующий |
| 4 | Agent-Designer | AGENT-DESIGNER-004 | P0 | ✅ Существующий |
| 5 | Agent-Backend | AGENT-BACKEND-005 | P0 | ✅ Существующий |
| 6 | Agent-Frontend-iOS | AGENT-IOs-006 | P1 | ✅ Существующий |
| 7 | Agent-Frontend-Android | AGENT-ANDROID-007 | P1 | ✅ Существующий |
| 8 | **Agent-Web-Frontend** | **AGENT-WEB-FE-013** | **P0** | **НОВЫЙ** |
| 9 | Agent-DB | AGENT-DB-008 | P1 | ✅ Существующий |
| 10 | Agent-QA | AGENT-QA-009 | P0 | ✅ Существующий |
| 11 | Agent-AI | AGENT-AI-010 | P0 | ✅ Существующий |
| 12 | Agent-DevOps | AGENT-DEVOPS-011 | P1 | ✅ Существующий |
| 13 | Agent-BusTester | AGENT-BUSTESTER-012 | P1 | ✅ Существующий |
| 14 | **Agent-Data-Engineer** | **AGENT-DATA-ENG-014** | **P0** | **НОВЫЙ** |
| 15 | **Agent-SRE-Engineer** | **AGENT-SRE-015** | **P1** | **НОВЫЙ** |
| 16 | **Agent-Release-Manager** | **AGENT-RELEASE-016** | **P1** | **НОВЫЙ** |
| 17 | **Agent-Performance-Engineer** | **AGENT-PERF-017** | **P2** | **НОВЫЙ** |

### 3.3 Продуктовые агенты — без изменений (5)

Все 5 продуктовых агентов остаются без изменений.

### 3.4 Маркетинговые агенты — без изменений (5)

Все 5 маркетинговых агентов остаются без изменений.

---

## 4. Итоговая сводка

| Категория | Было | Стало | Изменение |
|-----------|------|-------|-----------|
| Функциональные роли (GigaCode) | 8 | **13** | +5 |
| Агенты разработки | 12 | **17** | +5 |
| Продуктовые агенты | 5 | 5 | — |
| Маркетинговые агенты | 5 | 5 | — |
| **Всего агентов** | **22** | **27** | **+5** |

---

## 5. Mapping: Функциональная роль ↔ Агент ↔ Техстек

| Функциональная роль | Агент | Техстек | Зона ответственности |
|---------------------|-------|---------|----------------------|
| Planner | Agent-PM | LangGraph orchestration | Sprint planning, backlog, coordination |
| Architect | Agent-Architect | OpenAPI, ERD, state machines | API contracts, data models, integration specs |
| **Web-Frontend** | **Agent-Web-Frontend** | **Vanilla JS, HTML5, CSS3** | **Web SPA, 12-screen prototype → production** |
| Implementer | Agent-Backend | FastAPI, SQLAlchemy, Pydantic | API implementation, business logic |
| Tester | Agent-QA | pytest, Playwright | Unit/integration/UI tests |
| Reviewer | Agent-QA (cross) | DEVELOPMENT-PROTOCOL.md | Code review, CI gate |
| Defect-Owner | Agent-QA → Implementer | 60-defects.md | Bug fixing workflow |
| TechDebt-Owner | Agent-Backend | 70-techdebt.md | Tech debt resolution |
| Process-Owner | Agent-PM | 90-retrospective.md | Sprint retro, rule updates |
| **Data-Engineer** | **Agent-Data-Engineer** | **pgvector, RAG pipeline, MinIO** | **Vector DB, knowledge base, data pipelines** |
| **SRE-Engineer** | **Agent-SRE-Engineer** | **K8s, Helm, CI/CD, Prometheus** | **Infrastructure, deployment, monitoring** |
| **Release-Manager** | **Agent-Release-Manager** | **App Store, Google Play, Fastlane** | **Release management, store submissions** |
| **Performance-Engineer** | **Agent-Perf-Engineer** | **k6, Locust, profiling** | **Load testing, performance optimization** |

---

## 6. Зависимости новых ролей

| Новая роль | Ждёт от | Отдаёт |
|-----------|---------|--------|
| **Web-Frontend** | Architect (API contract), Designer (specs) | Web SPA code, web tests |
| **Data-Engineer** | Architect (data model), AI (RAG spec) | Vector DB schema, RAG pipeline, KB data |
| **SRE-Engineer** | Architect (infra design), Security (compliance) | Helm charts, CI/CD, monitoring dashboards |
| **Release-Manager** | SRE-Engineer (deployed env), QA (test results) | Release notes, store submissions |
| **Performance-Engineer** | SRE-Engineer (staging env), Backend (API) | Load test reports, optimization recommendations |

---

**Владелец:** Architect Agent + Process-Owner
**Связанные файлы:** `10-roles.md`, `00-project.md`, `docs/agent-profiles/`
**Следующий пересмотр:** После Sprint 10 (оценка эффективности новых ролей)

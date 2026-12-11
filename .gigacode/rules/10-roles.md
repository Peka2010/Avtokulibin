# 10 — Roles: контракт ролей и зон ответственности

**Дата создания:** 2026-12-11 (Session 2612111)
**Дата обновления:** 2026-12-11 (Session 82 — v2.0, расширение с 8 до 13 ролей)
**Источник:** `Multiagentnaya-komanda/PROFILI-AGENTOV-KOMANDY.md` (17 профилей разработки), `Multiagentnaya-komanda/MULTIAGENTNAYa-SISTEMA-PRODUKTA.md` (5 продуктовых агентов), `MKTG/AGENT-ROLES.md` (5 маркетинговых агентов). Полные профили → `docs/agent-profiles/`.

---

## 📊 Сводная статистика ролей

| Категория | Количество | Описание |
|-----------|------------|----------|
| **Функциональные роли (GigaCode)** | **13** | Роли для AI-агентов в рабочем процессе |
| **Агенты разработки** | **17** | Реальные агенты, реализующие функциональные роли |
| **Продуктовые агенты** | **5** | Встроенные в продукт AI-агенты |
| **Маркетинговые агенты** | **5** | Маркетинг-трек |
| **Всего агентов** | **27** | |

---

## Контракт thirteen функциональных ролей

### P0-роли (критические, всегда активны)

| # | Роль | Зона | Агент | Вход | Выход | Связанные файлы |
|---|------|------|-------|------|-------|-----------------|
| 1 | **Planner** | 30 | Agent-PM | Epic, бизнес-требования | Sprint backlog (≤ 8 SP, owner + priority + AC) | `20-scope.md`, `30-planning.md` |
| 2 | **Architect** | 00 | Agent-Architect | Sprint backlog, BRD | API-контракт (OpenAPI 3.0), data model (ERD + JSON Schema) | `00-project.md`, `40-workflow.md` |
| 3 | **Web-Frontend** | 40 | Agent-Web-Frontend | API-контракт, design specs | Web SPA code, PWA manifest, web tests | `40-workflow.md`, `50-testing.md` |
| 4 | **Implementer** | 40 | Agent-Backend | API-контракт, security requirements | Код + unit-тесты ≥ 80% + linting pass | `40-workflow.md`, `50-testing.md` |
| 5 | **Tester** | 50 | Agent-QA | Код, API-контракт | Coverage-отчёт, интеграционные тесты, баг-репорт | `50-testing.md`, `60-defects.md` |
| 6 | **Data-Engineer** | 45 | Agent-Data-Engineer | Data model, RAG spec | Vector DB schema, RAG pipeline, migrations | `40-workflow.md`, `70-techdebt.md` |

### P1-роли (высокий приоритет)

| # | Роль | Зона | Агент | Вход | Выход | Связанные файлы |
|---|------|------|-------|------|-------|-----------------|
| 7 | **Reviewer** | 40 | Agent-QA (cross) | PR от Implementer/Web-FE | Approval/Reject, CI gate pass | `DEVELOPMENT-PROTOCOL.md` (§1.1–1.3) |
| 8 | **Defect-Owner** | 60 | Agent-QA → Implementer | B-BUG-XXX от Tester | Fix PR, обновлённый 60-defects.md | `60-defects.md` |
| 9 | **TechDebt-Owner** | 70 | Agent-Backend | TD-XXX из бэклога | Fix PR, обновлённый 70-techdebt.md | `70-techdebt.md` |
| 10 | **SRE-Engineer** | 45 | Agent-SRE-Engineer | Architecture, security reqs | Helm charts, CI/CD, monitoring | `40-workflow.md`, `80-escalation.md` |
| 11 | **Release-Manager** | 45 | Agent-Release-Manager | Build artifacts, test results | Release notes, store submissions | `40-workflow.md`, `50-testing.md` |

### P2-роли (средний приоритет)

| # | Роль | Зона | Агент | Вход | Выход | Связанные файлы |
|---|------|------|-------|------|-------|-----------------|
| 12 | **Process-Owner** | 90 | Agent-PM | Sprint metrics, findings | Retro-задачи, обновление правил | `90-retrospective.md` |
| 13 | **Performance-Engineer** | 50 | Agent-Perf-Engineer | Perf requirements, staging env | Load test reports, optimization recs | `50-testing.md`, `40-workflow.md` |

---

## 🔄 Mapping: Функциональная роль ↔ Агент ↔ Техстек

| Функциональная роль | Агент | Техстек | Зона ответственности |
|---------------------|-------|---------|----------------------|
| Planner | Agent-PM | LangGraph orchestration | Sprint planning, backlog, coordination |
| Architect | Agent-Architect | OpenAPI, ERD, state machines | API contracts, data models, integration specs |
| **Web-Frontend** | **Agent-Web-Frontend** | **Vanilla JS, HTML5, CSS3, PWA** | **Web SPA, 12-screen prototype → production** |
| Implementer | Agent-Backend | FastAPI, SQLAlchemy, Pydantic | API implementation, business logic |
| Tester | Agent-QA | pytest, Playwright | Unit/integration/UI tests |
| Reviewer | Agent-QA (cross) | DEVELOPMENT-PROTOCOL.md | Code review, CI gate |
| Defect-Owner | Agent-QA → Implementer | 60-defects.md | Bug fixing workflow |
| TechDebt-Owner | Agent-Backend | 70-techdebt.md | Tech debt resolution |
| **Data-Engineer** | **Agent-Data-Engineer** | **pgvector, RAG, MinIO, Alembic** | **Vector DB, knowledge base, data pipelines** |
| **SRE-Engineer** | **Agent-SRE-Engineer** | **K8s, Helm, CI/CD, Prometheus** | **Infrastructure, deployment, monitoring** |
| **Release-Manager** | **Agent-Release-Manager** | **Fastlane, TestFlight, Google Play** | **Release management, store submissions** |
| **Performance-Engineer** | **Agent-Perf-Engineer** | **k6, Locust, profiling** | **Load testing, performance optimization** |
| Process-Owner | Agent-PM | 90-retrospective.md | Sprint retro, rule updates |

---

## 📦 Продуктовые агенты (встроены в продукт)

> **Не являются функциональными ролями GigaCode.** Это AI-агенты, встроенные в продукт «АвтоКулибин».

| # | Агент | Роль | Промпт | Статус |
|---|-------|------|--------|--------|
| 1 | Agent-Diagnostician | Главный координатор | ✅ Есть | `docs/agent-profiles/MULTIAGENTNAYa-SISTEMA-PRODUKTA.md` |
| 2 | Agent-PartsExpert | Эксперт по запчастям | ✅ Есть | `docs/agent-profiles/MULTIAGENTNAYa-SISTEMA-PRODUKTA.md` |
| 3 | Agent-TechCard | Генератор техкарт | ✅ Есть | `docs/agent-profiles/MULTIAGENTNAYa-SISTEMA-PRODUKTA.md` |
| 4 | Agent-LibsManager | Менеджер знаний | ✅ Есть | `docs/agent-profiles/MULTIAGENTNAYa-SISTEMA-PRODUKTA.md` |
| 5 | Agent-Billing | Агент биллинга | ✅ Есть | `docs/agent-profiles/MULTIAGENTNAYa-SISTEMA-PRODUKTA.md` |

---

## 📦 Маркетинговые агенты (MKTG track)

> **Не являются функциональными ролями GigaCode.** Это AI-агенты маркетинг-трека.

| # | Агент | ID | Приоритет |
|---|-------|----|-----------|
| 1 | Agent-Marketing-PM | agent-marketing-pm | P0 |
| 2 | Agent-Market-Analyst | agent-market-analyst | P0 |
| 3 | Agent-Brand-Promoter | agent-brand-promoter | P0 |
| 4 | Agent-Business-Analyst | agent-business-analyst | P1 |
| 5 | Agent-Content-Creator | agent-content-creator | P1 |

---

## 🚫 Вне роли → 80

> **Правило:** Если проблема не входит ни в одну из тринадцати ролей — эскалировать в `80-escalation.md`. Ни один агент не принимает решение вне своей зоны без эскалации.

---

## 📎 Ссылки на полные профили

> **Полные профили всех 17 агентов разработки:** `docs/agent-profiles/`
> - `AGENT-PM-001.md` — Agent-PM (Planner)
> - `AGENT-ARCHITECT-002.md` — Agent-Architect (Architect)
> - `AGENT-SECURITY-003.md` — Agent-Security
> - `AGENT-DESIGNER-004.md` — Agent-Designer
> - `AGENT-BACKEND-005.md` — Agent-Backend (Implementer)
> - `AGENT-IOs-006.md` — Agent-Frontend-iOS
> - `AGENT-ANDROID-007.md` — Agent-Frontend-Android
> - `AGENT-WEB-FE-013.md` — **Agent-Web-Frontend (Web-Frontend)** 🆕
> - `AGENT-DB-008.md` — Agent-DB
> - `AGENT-QA-009.md` — Agent-QA (Tester, Reviewer)
> - `AGENT-AI-010.md` — Agent-AI
> - `AGENT-DEVOPS-011.md` — Agent-DevOps
> - `AGENT-BUSTESTER-012.md` — Agent-BusTester
> - `AGENT-DATA-ENG-014.md` — **Agent-Data-Engineer (Data-Engineer)** 🆕
> - `AGENT-SRE-015.md` — **Agent-SRE-Engineer (SRE-Engineer)** 🆕
> - `AGENT-RELEASE-016.md` — **Agent-Release-Manager (Release-Manager)** 🆕
> - `AGENT-PERF-017.md` — **Agent-Performance-Engineer (Performance-Engineer)** 🆕

> **Полные профили 5 продуктовых агентов:** `docs/agent-profiles/MULTIAGENTNAYa-SISTEMA-PRODUKTA.md`
> **Полные профили 5 маркетинговых агентов:** `MKTG/AGENT-ROLES.md`
> **Анализ gaps и mapping:** `docs/agent-profiles/ROLE-ANALYSIS-v2.0.md`

---

**Владелец:** PM Agent (Planner) + Architect Agent
**Связанные файлы:** `00-project.md`, `20-scope.md`, `30-planning.md`, `40-workflow.md`, `50-testing.md`, `60-defects.md`, `70-techdebt.md`, `80-escalation.md`, `90-retrospective.md`

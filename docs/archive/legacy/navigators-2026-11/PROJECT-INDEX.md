# Project Index — АвтоКулибин

> ⚠️ **Статус 2026-12-15 (ревизия индексации, трек SDD v2.1.0):** устаревший навигатор. Блок «Branch Navigation» не соответствует фактическим веткам (`track/development`, `DEV-CHECKPOINT.md`, `MKTG-CHECKPOINT.md` отсутствуют) и противоречит RULE-11 «единый чекпоинт»; `GIGACODE.md`, `BUG-TRACKER.md`, `TECHNICAL-DEBT-BACKLOG.md`, `TOKEN-LOGS.md`, `TOKEN-METRICS-HISTORY.md`, `Consensus-Fix-List-v13.md.bak`, `Мультиагентная-команда/*` перемещены в `docs/archive/`; `src/web/tests/README.md` в трек-ветке лежит как `web/tests/README.md`; «13 specs» против фактических 36 + 4 шаблона; 8 ссылок на deliverables MKTG ведут в несуществующие каталоги. Живая ценность (каталог корневых артефактов, deep-dive `Fazy/`, File Move Log Session 68) переносится в `NAVIGACIYA.md` (зона Z3), файл выводится из live зоной Z6. Актуальное состояние — `PROJECT-CHECKPOINT.md`.

**Дата создания:** 2026-11-13 (Session 68)
**Версия:** 1.1 (MKTG Track navigation added)

---

## 🔄 Branch Navigation

Проект работает в двух параллельных треках:

| Трек | Ветка | Чекпоинт | Цель |
|------|-------|----------|------|
| **DEV** | `track/development` | [DEV-CHECKPOINT.md](DEV-CHECKPOINT.md) | Product implementation (iOS + Android + Web) |
| **MKTG** | `track/marketing-investor` | [MKTG-CHECKPOINT.md](MKTG-CHECKPOINT.md) | Investor readiness & LPTD approval |

### Переключение веток

```bash
# Development track (product)
git checkout track/development

# Marketing track (investor materials)
git checkout track/marketing-investor
```

### Branch-aware файлы

| Файл | DEV Track | MKTG Track | Назначение |
|------|:---------:|:----------:|------------|
| Чекпоинт | [DEV-CHECKPOINT.md](DEV-CHECKPOINT.md) | [MKTG-CHECKPOINT.md](MKTG-CHECKPOINT.md) | Статус сессий |
| Правила | [GIGACODE.md](GIGACODE.md) | [GIGACODE.md](GIGACODE.md) | Общие правила (RULE-1..7) |
| Индекс | Эта страница | [MKTG/INDEX.md](MKTG/INDEX.md) | Трек-специфичный индекс |
| Регламент | [REGLAMENT-RABOTY-KOMANDY.md](Мультиагентная-команда/REGLAMENT-RABOTY-KOMANDY.md) | [MKTG/WORK-REGULATIONS.md](MKTG/WORK-REGULATIONS.md) | Agent workflows |

> ⚠️ **Правило:** Всегда проверяйте `git branch` перед чтением чекпоинта. Файл [RULE-1](GIGACODE.md) определяет scope изменений.

---

## Quick Navigation

| Документ | Путь | Назначение |
|----------|------|------------|
| [GIGACODE.md](GIGACODE.md) | `GIGACODE.md` | PROJECT RULES (RULE-1…RULE-7) |
| [DEV-CHECKPOINT.md](DEV-CHECKPOINT.md) | `DEV-CHECKPOINT.md` | Текущий статус, чекпоинт сессий |
| [CROSS-REFERENCE.md](CROSS-REFERENCE.md) | `CROSS-REFERENCE.md` | Связи между артефактами |
| [PROJECT-CONTEXT.md.bak](PROJECT-CONTEXT.md.bak) — [deprecated] | `PROJECT-CONTEXT.md` | Бизнес-контекст, stack, vision |
| [PROJECT-MASTER-PLAN-v1.0.md](PROJECT-MASTER-PLAN-v1.0.md) | `PROJECT-MASTER-PLAN-v1.0.md` | План проекта v6.0 |
| [PROJECT-CONTEXT-HUB.md](PROJECT-CONTEXT-HUB.md) | `PROJECT-CONTEXT-HUB.md` | Хаб контекста v1.2 |

---

## Governance & Rules

| Документ | Путь | Описание |
|----------|------|----------|
| [GIGACODE.md](GIGACODE.md) | `GIGACODE.md` | PROJECT RULES: RULE-1…RULE-9 |
| [DEVELOPMENT-PROTOCOL.md](DEVELOPMENT-PROTOCOL.md) | `DEVELOPMENT-PROTOCOL.md` | Dev protocols, CI/CD gates |
| [ENVIRONMENT-GUIDE.md](ENVIRONMENT-GUIDE.md) | `ENVIRONMENT-GUIDE.md` | Environment setup guide |
| [UNIQUE-NAMING-CONVENTIONS.md](UNIQUE-NAMING-CONVENTIONS.md) | `UNIQUE-NAMING-CONVENTIONS.md` | Правила уникальных имён артефактов |
| [GLOSSARY.md](GLOSSARY.md) | `GLOSSARY.md` | 150+ терминов и 60+ акронимов |
| [ADR-INDEX.md](ADR-INDEX.md) | `ADR-INDEX.md` | Architecture Decision Records |
| [BLOCKERS-AND-CRITICAL-PATHS.md](BLOCKERS-AND-CRITICAL-PATHS.md) | `BLOCKERS-AND-CRITICAL-PATHS.md` | Блокеры и критические пути |
| [Sprints.md](Sprints.md) | `Sprints.md` | Sprint definitions, timeline v6.0 |

---

## Requirements & Planning

| Документ | Путь | Описание |
|----------|------|----------|
| [project-plan-overview.md](project-plan-overview.md) | `project-plan-overview.md` | Detailed project plan (6 phases, renamed from План-проекта.md) |
| [05-Risk-Register.md](05-Risk-Register.md) | `05-Risk-Register.md` | Risk Register: 38 risks (moved from Fazy/0-Analiz/) |
| [TECHNICAL-DEBT-BACKLOG.md](TECHNICAL-DEBT-BACKLOG.md) | `TECHNICAL-DEBT-BACKLOG.md` | TD-01…TD-13, 56% closed, 11 SP remaining |
| [Consensus-Fix-List-v13.md.bak](Consensus-Fix-List-v13.md.bak) | `Consensus-Fix-List-v13.md.bak` | 82 findings from 4 validators (deprecated, superseded by specs/) |

---

## Quality & Tracking

| Документ | Путь | Описание |
|----------|------|----------|
| [BUG-TRACKER.md](BUG-TRACKER.md) | `BUG-TRACKER.md` | Текущие баги (B-BUG-41…B-BUG-48) |
| [TOKEN-METRICS.md](TOKEN-METRICS.md) | `TOKEN-METRICS.md` | 10 метрик потребления токенов (определения + мониторинг) |
| [TOKEN-METRICS-HISTORY.md](TOKEN-METRICS-HISTORY.md) | `TOKEN-METRICS-HISTORY.md` | История метрик токенов (baseline: 2026-11-19) |
| [TOKEN-LOGS.md](TOKEN-LOGS.md) | `TOKEN-LOGS.md` | Описание CSV-формата и финансовый шаблон |
| [GAP-FIX-PLAN-v1.0.md](GAP-FIX-PLAN-v1.0.md) | `GAP-FIX-PLAN-v1.0.md` | План устранения разрывов аудита |
| [PROJECT-AUDIT-2026-11-13.md](PROJECT-AUDIT-2026-11-13.md) | `PROJECT-AUDIT-2026-11-13.md` | Project audit report (Health: 67% YELLOW) |
| [SECURITY-CLEANUP-REPORT-2026-11-26.md](SECURITY-CLEANUP-REPORT-2026-11-26.md) | `SECURITY-CLEANUP-REPORT-2026-11-26.md` | Security cleanup audit Nov 26 |

---

## Technical Debt & Retrospectives

| Документ | Путь | Описание |
|----------|------|----------|
| [TECHNICAL-DEBT-BACKLOG.md](TECHNICAL-DEBT-BACKLOG.md) | `TECHNICAL-DEBT-BACKLOG.md` | TD-01…TD-13, 56% closed, 11 SP remaining (moved from Fazy/2-Implementation/) |
| [RETROSPECTIVE-PHASE2.md](RETROSPECTIVE-PHASE2.md) | `RETROSPECTIVE-PHASE2.md` | Session 2.5 retrospective (moved from Fazy/2-Implementation/) |
| [COMPLIANCE-AUDIT-152FZ.md](COMPLIANCE-AUDIT-152FZ.md) | `COMPLIANCE-AUDIT-152FZ.md` | 152-FZ compliance audit (moved from Fazy/2-Implementation/) |

> **Примечание:** `TECHNICAL-DEBT-BACKLOG.md` — ЕДИНСТВЕННЫЙ регистр TD для code-review findings (TD-01…TD-13). Архитектурные deferred features (G-04+) задокументированы в нём же (§Архитектурный техдолг).

---

## Release & Compliance

| Документ | Путь | Описание |
|----------|------|----------|
| [APP-STORE-IOS-PREP.md](APP-STORE-IOS-PREP.md) | `APP-STORE-IOS-PREP.md` | App Store iOS prep (moved from Fazy/2-Implementation/) |
| [APP-STORE-ANDROID-PREP.md](APP-STORE-ANDROID-PREP.md) | `APP-STORE-ANDROID-PREP.md` | Google Play prep (moved from Fazy/2-Implementation/) |
| [PRIVACY-POLICY.md](PRIVACY-POLICY.md) | `PRIVACY-POLICY.md` | Политика ПДн (moved from Fazy/2-Implementation/) |
| [DPA-TEMPLATE.md](DPA-TEMPLATE.md) | `DPA-TEMPLATE.md` | Шаблон DPA (moved from Fazy/2-Implementation/) |

---

## Phase Directories (Deep Dives)

### Fazy/0-Analiz/ — Analysis & Planning (7 files)

```
Fazy/0-Analiz/
├── 01-Requirements-Traceability-Matrix.md
├── 02-User-Stories-Backlog.md
├── 03-Sprint-Plan-and-RICE.md
├── 04-Roadmap.md
├── 06-Resource-Allocation.md
├── 07-Quality-Gate-Definition.md
└── README.md
```

> ⚠️ `05-Risk-Register.md` перемещён в корень (Session 68). См. таблицу выше.

### Fazy/1-Design/ — Design & Architecture (18 files)

```
Fazy/1-Design/
├── 01-API-Contract.yaml          # OpenAPI 3.0, v1.2.1, 39 endpoints
├── 02-Data-Model.md              # 15 tables, v3.1
├── 03-State-Machines.md          # 4 state machines, v2.0
├── 04-Integration-Specs.md       # GigaChat, SberPay, KB, Notification
├── 05-System-Architecture.md     # v15.0
├── 07-Architecture-Change-Log-v15.0.md
├── Screen-Forms-Specification.md # UI spec (RULE-4 PROTECTED)
├── User-Scenarios-Web.md         # 37 scenarios, 9 phases
├── Test-Cases-Web.md             # Test cases for Web
├── UI-Regression-Test-Plan.md    # 82 Playwright tests
├── UI-Implementation-Audit-Report.md
├── Support-Feature-Design.md     # [⚙️] support button design
├── Screen-Forms-Support-Feature.md
├── Screen-Forms-Missing-Specs.md
├── Client-Journey-Web.md
├── 14-User-Flows.md
└── README.md
```

> ⚠️ `Screen-Forms-Specification.md` защищён RULE-4 — не модифицировать без PO.

### Fazy/2-Implementation/ — Implementation (remaining files)

```
Fazy/2-Implementation/
├── 2.5-Design-Approval/          # Design approval artifacts
├── ROADMAP-WEB-VERSION.md        # Web roadmap v2.0
├── SESSION-P0-P1-FIXED-20261019.md
├── FAKE-REGISTRY.md              # 28 mock objects
└── README.md
```

> ⚠️ Файлы, перемещённые в корень (Session 68): `TECHNICAL-DEBT-BACKLOG.md`, `RETROSPECTIVE-PHASE2.md`, `PRIVACY-POLICY.md`, `DPA-TEMPLATE.md`, `APP-STORE-*.md`, `COMPLIANCE-AUDIT-152FZ.md`.

---

## Agent & Team Documentation

| Документ | Путь | Описание |
|----------|------|----------|
| [REGLAMENT-RABOTY-KOMANDY.md](Мультиагентная-команда/REGLAMENT-RABOTY-KOMANDY.md) | `Мультиагентная-команда/REGLAMENT-RABOTY-KOMANDY.md` | Agent workflows, handoff, quality gates |
| [PROFILI-AGENTOV-KOMANDY.md](Мультиагентная-команда/PROFILI-AGENTOV-KOMANDY.md) | `Мультиагентная-команда/PROFILI-AGENTOV-KOMANDY.md` | Agent role instructions |
| [retrospective-sprint-1.md](Мультиагентная-команда/retrospective-sprint-1.md) | `Мультиагентная-команда/retrospective-sprint-1.md` | Sprint 1 retrospective |

---

## Specs & Tests

| Документ | Путь | Описание |
|----------|------|----------|
| [specs/INDEX.md](specs/INDEX.md) | `specs/INDEX.md` | Open-Spec index (13 specs, 5 categories) |
| [src/web/tests/README.md](src/web/tests/README.md) | `src/web/tests/README.md` | Playwright UI tests |
| [manual-testing/](manual-testing/) | `manual-testing/2026-11-13/` | Manual test reports (4 sessions) |

---

## MKTG Track — Marketing & Investor Readiness

> **Ветка:** `track/marketing-investor`
> **Фаза:** 3.0 — Investor Readiness
> **Спринты:** S0–S27 (218 SP)
> **Цель:** Получение одобрения LPTD Сбера

### Quick Access

| Документ | Путь | Описание |
|----------|------|----------|
| [MKTG/INDEX.md](MKTG/INDEX.md) | `MKTG/INDEX.md` | Главный индекс MKTG трека |
| [MKTG-CHECKPOINT.md](MKTG-CHECKPOINT.md) | `MKTG-CHECKPOINT.md` | Статус сессий MKTG трека |
| [MKTG/MASTER-PLAN.md](MKTG/MASTER-PLAN.md) | `MKTG/MASTER-PLAN.md` | Мастер-план маркетинга |
| [MKTG/INVESTOR-TRACK-PLAN.md](MKTG/INVESTOR-TRACK-PLAN.md) | `MKTG/INVESTOR-TRACK-PLAN.md` | План трека (218 SP, S0-S27) |
| [MKTG/QUICK-START.md](MKTG/QUICK-START.md) | `MKTG/QUICK-START.md` | Быстрый старт (S0-S2) |
| [MKTG/AGENT-ROLES.md](MKTG/AGENT-ROLES.md) | `MKTG/AGENT-ROLES.md` | Роли агентов MKTG трека |
| [MKTG/TEAM-ARCHITECTURE.md](MKTG/TEAM-ARCHITECTURE.md) | `MKTG/TEAM-ARCHITECTURE.md` | Архитектура команды |
| [MKTG/WORK-REGULATIONS.md](MKTG/WORK-REGULATIONS.md) | `MKTG/WORK-REGULATIONS.md` | Регламент работы MKTG |
| [MKTG/ESCALATION-MATRIX.md](MKTG/ESCALATION-MATRIX.md) | `MKTG/ESCALATION-MATRIX.md` | Матрица эскалаций |
| [MKTG/BRANCH-INDEX.md](MKTG/BRANCH-INDEX.md) | `MKTG/BRANCH-INDEX.md` | Структура и связи с DEV |

### Фаза 3.0 — Investor Deck (S0-S5, 54 SP)

| Документ | Путь | Описание |
|----------|------|----------|
| [MKTG/3.0-Investor-Deck/](MKTG/3.0-Investor-Deck/) | `MKTG/3.0-Investor-Deck/` | Индекс фазы |
| 📊 [INVESTOR-DECK-v3-FINAL.pptx](MKTG/3.0-Investor-Deck/deliverables-s28/INVESTOR-DECK-v3-FINAL.pptx) | `MKTG/.../INVESTOR-DECK-v3-FINAL.pptx` | 30-slide pitch deck |
| 📄 [INVESTOR-DECK-SPEAKER-NOTES.docx](MKTG/3.0-Investor-Deck/deliverables-s28/INVESTOR-DECK-SPEAKER-NOTES.docx) | `MKTG/.../INVESTOR-DECK-SPEAKER-NOTES.docx` | Speaker notes |
| 📄 [ELEVATOR-PITCH-SCRIPT.docx](MKTG/3.0-Investor-Deck/deliverables-s28/ELEVATOR-PITCH-SCRIPT.docx) | `MKTG/.../ELEVATOR-PITCH-SCRIPT.docx` | 60-sec script |
| 📄 [ONE-PAGER-EXECUTIVE-SUMMARY.docx](MKTG/3.0-Investor-Deck/deliverables-s28/ONE-PAGER-EXECUTIVE-SUMMARY.docx) | `MKTG/.../ONE-PAGER-EXECUTIVE-SUMMARY.docx` | Executive summary |

### Фаза 3.1 — Demo Materials (S6-S11, 52 SP)

| Документ | Путь | Описание |
|----------|------|----------|
| [MKTG/3.1-Demo-Materials/](MKTG/3.1-Demo-Materials/) | `MKTG/3.1-Demo-Materials/` | Индекс фазы |
| 🎬 [DEMO-MATERIALS-PHASE-3.1.pptx](MKTG/3.1-Demo-Materials/DEMO-MATERIALS-PHASE-3.1.pptx) | `MKTG/3.1-Demo-Materials/` | Демо-презентация |

### Фаза 3.2 — Business Case (S12-S15, 34 SP)

| Документ | Путь | Описание |
|----------|------|----------|
| [MKTG/3.2-Business-Case/](MKTG/3.2-Business-Case/) | `MKTG/3.2-Business-Case/` | Индекс фазы |
| 📊 [FINANCIAL-MODEL-3YEAR.xlsx](MKTG/3.2-Business-Case/deliverables-s31/FINANCIAL-MODEL-3YEAR.xlsx) | `MKTG/.../FINANCIAL-MODEL-3YEAR.xlsx` | 3-year financial projection |
| 📊 [UNIT-ECONOMICS-MODEL.xlsx](MKTG/3.2-Business-Case/deliverables-s31/UNIT-ECONOMICS-MODEL.xlsx) | `MKTG/.../UNIT-ECONOMICS-MODEL.xlsx` | Unit economics |
| 📊 [SENSITIVITY-ANALYSIS.xlsx](MKTG/3.2-Business-Case/deliverables-s31/SENSITIVITY-ANALYSIS.xlsx) | `MKTG/.../SENSITIVITY-ANALYSIS.xlsx` | Sensitivity analysis |

### Фаза 3.6 — LPTD Deliverables (S25+)

| Документ | Путь | Описание |
|----------|------|----------|
| [MKTG/3.6-LPTD-Deliverables/](MKTG/3.6-LPTD-Deliverables/) | `MKTG/3.6-LPTD-Deliverables/` | LPTD финальные материалы |
| 🎬 [PRODUCT-OVERVIEW.mp4](MKTG/3.6-LPTD-Deliverables/PRODUCT-OVERVIEW.mp4) | `MKTG/3.6-LPTD-Deliverables/PRODUCT-OVERVIEW.mp4` | Product overview video |

---

## File Move Log (Session 68 — 2026-11-13)

| Файл | Откуда | Куда | Причина |
|------|--------|------|---------|
| `TECHNICAL-DEBT-BACKLOG.md` | `Fazy/2-Implementation/` | `TECHNICAL-DEBT-BACKLOG.md` (root) | Главный регистр TD |
| `RETROSPECTIVE-PHASE2.md` | `Fazy/2-Implementation/` | `RETROSPECTIVE-PHASE2.md` (root) | Источник TD-01…TD-13 |
| `PRIVACY-POLICY.md` | `Fazy/2-Implementation/` | `PRIVACY-POLICY.md` (root) | Юридический документ |
| `DPA-TEMPLATE.md` | `Fazy/2-Implementation/` | `DPA-TEMPLATE.md` (root) | Шаблон договора |
| `APP-STORE-IOS-PREP.md` | `Fazy/2-Implementation/` | `APP-STORE-IOS-PREP.md` (root) | Подготовка к релизу |
| `APP-STORE-ANDROID-PREP.md` | `Fazy/2-Implementation/` | `APP-STORE-ANDROID-PREP.md` (root) | Подготовка к релизу |
| `05-Risk-Register.md` | `Fazy/0-Analiz/` | `05-Risk-Register.md` (root) | Risk Register |
| `COMPLIANCE-AUDIT-152FZ.md` | `Fazy/2-Implementation/` | `COMPLIANCE-AUDIT-152FZ.md` (root) | Юридический аудит 152-ФЗ |

---

**Последнее обновление:** 2026-11-13 (Session 68 — file consolidation) | **v1.1** MKTG Track navigation added

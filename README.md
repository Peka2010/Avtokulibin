# Autokulibin Project — Root README

# АвтоКулибин — AI Diagnostic Consultant

AI-powered automotive diagnostic and parts consultation platform.

## Project Overview

Autokulibin is an AI agent that helps users diagnose vehicle issues through a conversational interface, recommend parts, and generate repair documentation (tech cards).

## Architecture

- **Backend:** Python 3.12 + FastAPI + PostgreSQL 15 + pgvector + Redis
- **Mobile (iOS + Android):** React Native 0.7x + TypeScript, Expo Managed + EAS (`src/mobile-rn`, ADR-014; нативный трек `src/mobile` — ARCHIVED)
- **Web:** Vanilla JS + HTML5 + CSS3 SPA
- **Infrastructure:** Kubernetes + Helm + CI/CD (GitVerse)

## Quick Links

| Category | Document |
|----------|----------|
| **Checkpoint** | [PROJECT-CHECKPOINT.md](PROJECT-CHECKPOINT.md) — единый чекпоинт состояния проекта (RULE-3/RULE-11), архитектура v16.0 |
| **Master Plan** | [PROJECT-MASTER-PLAN-v1.0.md](PROJECT-MASTER-PLAN-v1.0.md) — Sprint 21-25 plan |
| **Context** | [PROJECT-CONTEXT.md.bak](PROJECT-CONTEXT.md.bak) — [deprecated] — Project overview + quick links |
| **Index** | [PROJECT-INDEX.md](PROJECT-INDEX.md) — ⚠️ устаревший навигатор 2026-11-13: содержит несуществующие пути (`DEV-CHECKPOINT.md`, `track/development`); вывод из live — трек SDD v2.1.0 (зона Z6) |
| **Навигация** | трек SDD v2.1.0 (Session 89): единый хаб `NAVIGACIYA.md` (вводится зоной Z3), валидатор `scripts/audit-rules-pointers.ps1`, гейт `nav-audit`; план-график — [.gigacode/plans/1797319661290-swift-lagoon.plan.md](.gigacode/plans/1797319661290-swift-lagoon.plan.md); карта носителей — RULE-7 |
| **ADR** | [ADR-INDEX.md](ADR-INDEX.md) — Architecture Decision Records |
| **Cross-Ref** | [CROSS-REFERENCE.md](CROSS-REFERENCE.md) — 150+ cross-links |
| **Specs** | [specs/INDEX.md](specs/INDEX.md) — ярус `autokulibin-sdd/spec` 1.2.0: 36 спеков (9 экранов × 4) + 4 шаблона; носитель — `main` (ADR-017, E4), change requests — [specs/changes/](specs/changes/README.md) |
| **Rules** | [.gigacode/rules/](.gigacode/rules/00-project.md) — RULE-1…15; реестр носителей — [.gigacode/framework.md](.gigacode/framework.md) |
| **Runtime** | [.gigacode/rules/13-runtime.md](.gigacode/rules/13-runtime.md) — реестр задач, статусы, Grade, SLA, границы автономии агентов |
| **Reglament** | [.gigacode/rules/14-reglament.md](.gigacode/rules/14-reglament.md) — активации ролей, навыки, протокол конфликта, контуры ревизии |
| **Environment** | [ENVIRONMENT-GUIDE.md](ENVIRONMENT-GUIDE.md) — Setup guide |
| **Team** | роли — [.gigacode/rules/10-roles.md](.gigacode/rules/10-roles.md), профили — [docs/agent-profiles/](docs/agent-profiles/); легаси `docs/archive/legacy/multiagentnaya-komanda/` — reference-only (ADR-021) |
| **Glossary** | [GLOSSARY.md](GLOSSARY.md) — 150+ terms, 60+ acronyms |

## Phase Status

| Phase | Status | Key Artifacts |
|-------|--------|---------------|
| **Phase 0: Analysis** | ✅ COMPLETED | Epic breakdown, 45 user stories, sprint plan |
| **Phase 1: Design** | ✅ COMPLETED | API contract, data model, state machines, screen specs |
| **Phase 1.2: Security** | ✅ COMPLETED | STRIDE review, 152-ФЗ compliance |
| **Phase 1.3: Designer** | ✅ COMPLETED | 22 screens, 30+ design tokens, user flows |
| **Phase 1.4: Validation** | ✅ COMPLETED | 82 findings, 48 fixes applied |
| **Phase 2.0: Implementation** | ✅ Sprint 0-21 | Backend API, Web SPA, Mobile UI (Buildable) |
| **Phase 2.1: Procurement** | 🔴 PENDING | SMS/Payment/GigaChat keys, Domain, Hosting |
| **Phase 3.0: PROМ MVP** | ⬜ PLANNED | Production deployment, App Stores |

## Current Sprint Summary (Session 76)

| Metric | Status |
|--------|--------|
| **Total Sprints** | 21 (Sprint 0-21) |
| **Total Story Points** | 137 SP delivered (Sprint 21 UX) |
| **Tech Debt** | 11 SP Legacy + 29 SP Preventive |
| **Gaps Fixed** | 19/24 (79%) |
| **Next Step** | Phase 2: Procurement (PO-1 to PO-4) |

### Sprint 21 Deliverables (UX Fixes & Alignment)

| ID | Task | Description | Status |
|----|------|-------------|:------:|
| G-23 | Nav shell | Sidebar → bottom tabs (5 tabs) | ✅ |
| G-24 | Diagnosis chips | Static → dynamic tags | ✅ |
| B-BUG-41..46 | Dashboard bugs | Engine field, error banner, colors | ✅ |
| UX Polish | Loading/Empty states | Global UX improvements | ✅ |

## Directory Structure

```
autokulibin/
├── .gigacode/                  # правила (rules/), манифест фреймворка, планы
├── .gitverse/workflows/        # CI (пайплайны агентов; self-hosted runner — E5/G-36)
├── Fazy/                       # Phase documentation
│   ├── 0-Analiz/              # Phase 0: Analysis
│   ├── 1-Design/              # Phase 1: Design (live-ref, детальность QG)
│   └── 2-Implementation/      # Phase 2: Implementation
├── docs/archive/legacy/multiagentnaya-komanda/     # легаси-прототип команды (reference-only, ADR-021)
├── specs/                      # Open-Spec: api, data-model, screens 9×4 (носитель — main)
├── src/                        # Source code (трек-ветки)
│   ├── backend/               # FastAPI backend
│   ├── mobile/                # native iOS + Android — ARCHIVED (ADR-014)
│   ├── mobile-rn/             # React Native + Expo (Sprint 24)
│   └── web/                   # Web SPA
├── docs/                       # Project documentation (agent-profiles, why, sessions, archive)
└── logs/                       # метрики CSV и реестр задач (agent-queue — E5)
```

> `backups/` выводится из индекса на этапе E6 (ADR-020): снапшоты хранятся в S3 cloud.ru и локальном зеркале.

## Key Contacts

- **Project Lead:** PM Agent
- **Architecture:** Architect Agent
- **Security:** Security Agent
- **Implementation:** Backend, RN-Frontend, Web-Frontend, DevOps Agents
- **Product Owner:** Human PO

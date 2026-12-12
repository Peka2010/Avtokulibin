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
| **Checkpoint** | [DEV-CHECKPOINT.md](DEV-CHECKPOINT.md) — Session summary, architecture v15.2 |
| **Master Plan** | [PROJECT-MASTER-PLAN-v1.0.md](PROJECT-MASTER-PLAN-v1.0.md) — Sprint 21-25 plan |
| **Context** | [PROJECT-CONTEXT.md.bak](PROJECT-CONTEXT.md.bak) — [deprecated] — Project overview + quick links |
| **Index** | [PROJECT-INDEX.md](PROJECT-INDEX.md) — Navigation by category |
| **ADR** | [ADR-INDEX.md](ADR-INDEX.md) — Architecture Decision Records |
| **Cross-Ref** | [CROSS-REFERENCE.md](CROSS-REFERENCE.md) — 150+ cross-links |
| **Specs** | [specs/INDEX.md](specs/INDEX.md) — Open-Spec index (13 specs) |
| **Environment** | [ENVIRONMENT-GUIDE.md](ENVIRONMENT-GUIDE.md) — Setup guide |
| **Team** | [Мультиагентная-команда/REGLAMENT-RABOTY-KOMANDY.md](Мультиагентная-команда/REGLAMENT-RABOTY-KOMANDY.md) |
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
├── .github/workflows/         # CI/CD pipeline
├── Fazy/                      # Phase documentation
│   ├── 0-Analiz/              # Phase 0: Analysis
│   ├── 1-Design/              # Phase 1: Design
│   └── 2-Implementation/      # Phase 2: Implementation
├── Muльтиагентная-команда/    # Team structure & protocols
├── specs/                     # Open-Spec directory (API, Data, Screens)
├── src/                       # Source code
│   ├── backend/               # FastAPI backend
│   ├── mobile/                # native iOS + Android — ARCHIVED (ADR-014)
│   ├── mobile-rn/             # React Native + Expo (Sprint 24)
│   └── web/                   # Web SPA
├── backups/                   # Backup snapshots
└── docs/                      # Project documentation
```

## Key Contacts

- **Project Lead:** PM Agent
- **Architecture:** Architect Agent
- **Security:** Security Agent
- **Implementation:** Backend, RN-Frontend, Web-Frontend, DevOps Agents
- **Product Owner:** Human PO

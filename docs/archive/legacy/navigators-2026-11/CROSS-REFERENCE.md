# Cross-Reference Index — АвтоКулибин

> ⚠️ **Статус 2026-12-15 (ревизия индексации, трек SDD v2.1.0):** исторический навигатор. Тематические матрицы §§1–5, 7–12 живые (ведут в `Fazy/1-Design/`, `Fazy/0-Analiz/`), но §6 ссылается на каталог, удалённый этапом E7 (реально: `docs/archive/legacy/multiagentnaya-komanda/`, профили — `docs/agent-profiles/`); отражено состояние до ADR-014/ADR-017 (нет ссылок на `specs/screens/*`, ios/android поданы как отдельные платформы). Ценность переносится в хаб `NAVIGACIYA.md` (зона Z3), файл выводится из live зоной Z6. Норму носителя даёт RULE-7 (`.gigacode/rules/00-project.md`), спецификации — `specs/INDEX.md`.

**Дата:** 2026-09-29
**Версия:** 1.0
**Статус:** Active — обновляется при изменении артефактов

> 📎 [📋 Project Index](PROJECT-INDEX.md) — Навигация по всем артефактам проекта

---

## Назначение

Этот документ связывает все артефакты проекта между собой. Позволяет:
- Найти все документы по теме
- Понять зависимости между спецификациями
- Найти relevant файлы при разработке

---

## 1. Архитектура и Инфраструктура

| Тема | API Contract | Data Model | State Machines | Integration | System Arch | ADR |
|------|-------------|------------|----------------|-------------|-------------|-----|
| **Auth (SMS, JWT)** | `01-API-Contract.yaml` §Auth, §TokenRefresh | `02-Data-Model.md` §2.1-2.2 | `03-State-Machines.md` §1, §5 | `04-Integration-Specs.md` §2 | `05-System-Architecture.md` §7 | ADR-008 |
| **Cars CRUD** | `01-API-Contract.yaml` §Cars | `02-Data-Model.md` §2.3 | — | — | — | — |
| **Diagnosis AI** | `01-API-Contract.yaml` §Diagnose, §SSEChunk | `02-Data-Model.md` §2.4 | `03-State-Machines.md` §2 | `04-Integration-Specs.md` §1 | — | ADR-001, ADR-005, ADR-013 |
| **Parts Search** | `01-API-Contract.yaml` §Parts | — | — | `04-Integration-Specs.md` §1 | — | — |
| **TechCards** | `01-API-Contract.yaml` §TechCards | `02-Data-Model.md` §2.5 | `03-State-Machines.md` §4 | `04-Integration-Specs.md` §5 | — | ADR-007 |
| **Payments** | `01-API-Contract.yaml` §Billing | `02-Data-Model.md` §2.11 | `03-State-Machines.md` §3 | `04-Integration-Specs.md` §3 | — | — |
| **KB / RAG** | `01-API-Contract.yaml` §Admin | `02-Data-Model.md` §2.9 | `03-State-Machines.md` §6 | — | — | ADR-002 |
| **PgBouncer** | — | — | — | `04-Integration-Specs.md` §7.3 | `05-System-Architecture.md` §2.4 | ADR-004 |
| **Redis** | — | — | — | `04-Integration-Specs.md` §7.4 | `05-System-Architecture.md` §2.3 | ADR-008 |
| **MinIO** | — | — | — | `04-Integration-Specs.md` §5 | `05-System-Architecture.md` §1 | — |
| **Vault** | — | `02-Data-Model.md` §2.1 | — | — | `05-System-Architecture.md` §7 | ADR-003 |
| **Ingress** | — | — | — | — | `05-System-Architecture.md` §4.3 | ADR-009 |
| **PG Provider** | — | — | — | — | `05-System-Architecture.md` §4.1 | ADR-010 |
| **CI/CD** | — | — | — | `04-Integration-Specs.md` §7.6 | `05-System-Architecture.md` §8 | — |
| **Helm** | — | — | — | — | `05-System-Architecture.md` §8.1 | — |

---

## 2. Дизайн и UX

| Тема | Designer Handoff | Design Tokens | Component Library | User Flows | Screen Specs | Empty/Error/Loading |
|------|-----------------|---------------|-------------------|------------|--------------|---------------------|
| **Landing** | `09-Designer-Handoff.md` §4 | `12-Design-Tokens.md` §Colors | — | `14-User-Flows.md` §1 | `15-Screen-Specifications.md` Screen-01 | `16-Empty-Error-Loading-States.md` |
| **My Cars** | `09-Designer-Handoff.md` §5 | — | `13-Component-Library-Spec.md` Card | `14-User-Flows.md` §2 | Screen-02 | — |
| **Diagnosis** | `09-Designer-Handoff.md` §6 | — | `13-Component-Library-Spec.md` Streaming | `14-User-Flows.md` §2 | Screen-05 to Screen-08 | — |
| **Parts** | `09-Designer-Handoff.md` §7 | — | `13-Component-Library-Spec.md` Search | — | Screen-09 to Screen-11 | — |
| **TechCards** | `09-Designer-Handoff.md` §8 | — | `13-Component-Library-Spec.md` DOCX | — | Screen-12 to Screen-14 | — |
| **Profile** | `09-Designer-Handoff.md` §9 | — | `13-Component-Library-Spec.md` Settings | — | Screen-15 | — |
| **Auth (SMS)** | `09-Designer-Handoff.md` §3 | — | `13-Component-Library-Spec.md` SMS Input | `14-User-Flows.md` §1 | Screen-03 | — |
| **Payments** | `09-Designer-Handoff.md` §10 | — | `13-Component-Library-Spec.md` Payment | — | Screen-15 | — |

---

## 3. Планирование и Управление

| Тема | RCE Matrix | User Stories | Sprint Plan | Roadmap | Risk Register | Resource Allocation | Quality Gates |
|------|-----------|--------------|-------------|---------|---------------|---------------------|---------------|
| **BRD → Epic** | `01-Requirements-Traceability-Matrix.md` | `02-User-Stories-Backlog.md` | `03-Sprint-Plan-and-RICE.md` | `04-Roadmap.md` | `05-Risk-Register.md` | `06-Resource-Allocation.md` | `07-Quality-Gate-Definition.md` |
| **Epic breakdown** | §Epic-01 to EP-11 | US-01-01 to US-45 | Sprint 0 to Sprint 7 | Theme 1 (MVP) → Theme 2 (Growth) | 31 risks, 0 Critical | 12 agents, 120K/мес | QG-0 to QG-5 |
| **RICE scoring** | §Traceability | §Prioritized | `03-Sprint-Plan-and-RICE.md` §RICE | — | §Risk scoring | §Agent utilization | §QG criteria |

---

## 4. Безопасность

| Тема | STRIDE Report | Security Review | Compliance | Audit Log |
|------|--------------|-----------------|------------|-----------|
| **STRIDE findings** | — | `security-review-scans/` | — | — |
| **SEC-01** (Redis rate limiting) | — | §SEC-01 | — | — |
| **SEC-02** (IDOR) | — | §SEC-02 | — | — |
| **SEC-03** (Vault) | — | §SEC-03 | 152-ФЗ | — |
| **SEC-04** (Admin audit) | — | §SEC-04 | — | `02-Data-Model.md` §2.13 |
| **SEC-05** (Payment validation) | — | §SEC-05 | PCI DSS | — |

---

## 5. Валидация и Тестирование

| Тема | Architecture Validation | Designer QG | Consensus Fixes | Sprint Tasks |
|------|------------------------|-------------|-----------------|--------------|
| **v13 Validation** | `11-Architecture-Validation-v13.md` | `17-Quality-Gate-Validation-Designer.md` | `18-Architecture-v14-Consensus-Fixes.md` | `Sprints.md` |
| **Scores** | Architect 4/5, Security 3.7/5, Designer 3.8/5 | 91/91 QG PASS | v14 → v14.1 (+0.3) | 79 tasks, 684 SP |
| **Cross-functional** | 3 agents, 23 issues | 15 screens mapped | 82 findings from 4 validators | P0/P1/P2/P3 priorities |

---

## 6. Команда и Процессы

| Тема | Team Architecture | Agent Profiles | Work Regulations | Error Codes | Product Agents |
|------|-------------------|----------------|------------------|-------------|----------------|
| **12 Agents** | `ARKHITEKTURA-KOMANDY.md` | `PROFILI-AGENTOV-KOMANDY.md` | `REGLAMENT-RABOTY-KOMANDY.md` | `REESTR-KODOV-OShIBOK.md` | `MULTIAGENTNAYaSISTEMA-PRODUKTA.md` |
| **Roles** | PM, Architect, Security, Designer, Backend, iOS, Android, DB, QA, AI, DevOps, BusTester | P0/P1 priorities, Quality Gates | Escalation protocols, PR reviews | 35 codes, 9 types | Diagnostician, PartsExpert, TechCard, LibsManager, Billing |
| **Pipeline** | §4 Pipeline | §Profiles | §Regulations | §Codes | §Product agents |

---

## 7. Миграции и Deployment

| Тема | Data Model Migrations | Helm Charts | CI/CD Pipeline | Backup/DR |
|------|----------------------|-------------|----------------|-----------|
| **M001-M012** | `02-Data-Model.md` §6 | `05-System-Architecture.md` §8.1 | `04-Integration-Specs.md` §7.6 | `07-Backup-Strategy.md`, `08-DR-Plan.md` |
| **M011-M012** (v14) | `02-Data-Model.md` §2.4-2.5 | Helm values per env | GitHub Actions workflow | pg_basebackup + WAL |
| **PG vector** | `02-Data-Model.md` §3 (migration plan) | — | — | — |
| **Redis HA** | — | — | — | `04-Integration-Specs.md` §7.10 |

---

## 8. Кросс-ссылки по темам

### Тема: Authentication
| Артефакт | Где |
|----------|-----|
| API endpoint | `01-API-Contract.yaml` §Auth, §TokenRefresh |
| Data model | `02-Data-Model.md` §2.1 (users), §2.2 (auth_sessions) |
| State machine | `03-State-Machines.md` §1 (User Lifecycle), §5 (Auth Session) |
| Integration | `04-Integration-Specs.md` §2 (SMS Gateway) |
| Design | `09-Designer-Handoff.md` §3, `15-Screen-Specifications.md` Screen-03 |
| Security | STRIDE SEC-02 (IDOR), ADR-003 (Vault) |

### Тема: AI Diagnosis
| Артефакт | Где |
|----------|-----|
| API endpoint | `01-API-Contract.yaml` §Diagnose, §SSEChunk |
| Data model | `02-Data-Model.md` §2.4 (diagnoses) |
| State machine | `03-State-Machines.md` §2 (Diagnosis Lifecycle) |
| Integration | `04-Integration-Specs.md` §1 (GigaChat), §7.2 (Factory) |
| Design | `09-Designer-Handoff.md` §6, `15-Screen-Specifications.md` Screen-05 to 08 |
| ADR | ADR-001 (Mock-first), ADR-005 (Factory), ADR-013 (SSE) |

### Тема: Payments
| Артефакт | Где |
|----------|-----|
| API endpoint | `01-API-Contract.yaml` §Billing |
| Data model | `02-Data-Model.md` §2.11 (payments, amount_snapshot) |
| State machine | `03-State-Machines.md` §3 (Payment Lifecycle) |
| Integration | `04-Integration-Specs.md` §3 (Payment Gateway), §3.5.1 (HMAC) |
| Design | `09-Designer-Handoff.md` §10, `15-Screen-Specifications.md` Screen-15 |
| Security | STRIDE SEC-05 (server-side validation) |

---

## 9. Traceability Matrix Quick Lookup

| Epic | BRD | User Stories | Sprint | Архитектурный файл |
|------|-----|-------------|--------|-------------------|
| EP-01: AI Diagnosis | BRD-01 | US-01-01 to 06 | Sprint 2-3 | `01-API-Contract.yaml` §Diagnose, `02-Data-Model.md` §2.4 |
| EP-02: Parts Catalog | BRD-02 | US-02-01 to 05 | Sprint 3-5 | `01-API-Contract.yaml` §Parts, `04-Integration-Specs.md` §1 |
| EP-03: Tech Cards | BRD-03 | US-03-01 to 04 | Sprint 3-4 | `02-Data-Model.md` §2.5, `03-State-Machines.md` §4 |
| EP-04: Personal Account | BRD-04 | US-04-01 to 06 | Sprint 1-2 | `02-Data-Model.md` §2.1-2.2 |
| EP-05: Auth System | BRD-05 | US-05-01 to 05 | Sprint 1 | `04-Integration-Specs.md` §2 |
| EP-06: Knowledge Base | BRD-06 | US-06-01 to 03 | Sprint 4 | `02-Data-Model.md` §2.9 |
| EP-07: Monetization | BRD-07, BRD-08 | US-07-01 to 04 | Sprint 5 | `01-API-Contract.yaml` §Billing |
| EP-08: Infrastructure | BRD-09 | US-08-01 to 05 | Sprint 0-1 | `05-System-Architecture.md` |
| EP-09: Mobile Apps | BRD-10 | US-09-01 to 05 | Sprint 1-7 | `09-Designer-Handoff.md` |

---

## 10. Quality Gate Traceability

| QG | Phase | Criteria Count | Артефакт |
|----|-------|----------------|----------|
| **QG-0** | Phase 0 (Analysis) | 10 | `07-Quality-Gate-Definition.md` |
| **QG-1** | Phase 1 (Design) | 7 | `06-Quality-Gate-Validation.md` (passed 7/7) |
| **QG-1.3** | Phase 1.3 (Designer) | 91 | `17-Quality-Gate-Validation-Designer.md` (passed 91/91) |
| **QG-1.4** | Phase 1.4 (Validation) | ~82 | `11-Architecture-Validation-v13.md` |

---

## 11. Sprint Task Traceability

| Sprint | Tasks | Архитектурные зависимости |
|--------|-------|-------------------------|
| **0** | 0.1-0.17 | CI/CD (CF-01), Helm (CF-02), Vault (CF-03), SecurityContext (CF-04), Ingress (CF-23), Migrations M011-M012 |
| **1** | 1.1-1.10 | Auth (01-API-Contract.yaml), Token refresh (CF-05), Mobile Nav (CF-08), Design tokens (12-Design-Tokens.md) |
| **2** | 2.1-2.12 | Diagnosis (02-Data-Model.md), SSE (01-API-Contract.yaml), Offline cache (CF-07), Core Data/Room |
| **3** | 3.1-3.9 | TechCard ENUM (CF-26), Auto-creation (CF-15), Parts (01-API-Contract.yaml) |
| **4** | 4.1-4.9 | Redis HA (CF-21), KB RAG (02-Data-Model.md §2.9), Mobile profile (15-Screen-Specifications.md) |
| **5** | 5.1-5.9 | Payments (01-API-Contract.yaml), Amount snapshot (CF-28), Payment flows (CF-09/10) |
| **6** | 6.1-6.10 | GigaChat prod (ADR-001), Vault full (CF-03), Performance |
| **7** | 7.1-7.8 | Production release, Redis Cluster (ADR-008 Phase 3), Mobile testing |

---

## 12. Error Codes Reference

| Код | Описание | Артефакт |
|-----|----------|----------|
| `AUTH_001` | SMS code expired | `04-Integration-Specs.md` §2.4 |
| `AUTH_002` | Invalid SMS code | `04-Integration-Specs.md` §2.4 |
| `DIAG_001` | AI timeout | `04-Integration-Specs.md` §1.6 |
| `DIAG_002` | Invalid diagnosis query | `01-API-Contract.yaml` §Diagnose |
| `PAY_001` | Payment amount mismatch | `02-Data-Model.md` §2.11, ADR-012 |
| `PAY_002` | Payment gateway error | `04-Integration-Specs.md` §3.4 |
| `TECH_001` | DOCX generation failed | `04-Integration-Specs.md` §5 |
| `CACHE_001` | Redis unavailable | `04-Integration-Specs.md` §7.4.7 |
| `RATE_001` | Rate limit exceeded | `04-Integration-Specs.md` §7.4.3 |

Полный реестр: [`REESTR-KODOV-OShIBOK.md`](Мультиагентная-команда/REESTR-KODOV-OShIBOK.md)

---

**Document version:** 1.0  
**Last updated:** 2026-09-29  
**Total cross-references:** ~150+  
**Next review:** When new architecture decision is made

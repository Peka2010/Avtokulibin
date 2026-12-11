# 10 — Roles: контракт ролей и зон ответственности

**Дата создания:** 2026-12-11 (Session 2612111)
**Источник:** `Multiagentnaya-komanda/PROFILI-AGENTOV-KOMANDY.md` (12 профилей разработки), `Multiagentnaya-komanda/MULTIAGENTNAYa-SISTEMA-PRODUKTA.md` (5 продуктовых агентов). Полные профили → `docs/agent-profiles/`.

---

## Контракт восьми ролей

| Роль | Зона | Связанные файлы | Вход | Выход |
|------|------|-----------------|------|-------|
| **Planner** | 30 | `20-scope.md`, `30-planning.md` | Epic, бизнес-требования | Sprint backlog (задачи ≤ 8 SP, owner + priority + AC), обновление 20-scope.md |
| **Architect** | 00 | `00-project.md`, `40-workflow.md` | Sprint backlog, BRD | API-контракт (OpenAPI 3.0), data model (ERD + JSON Schema), state machines |
| **Implementer** | 40 | `40-workflow.md`, `50-testing.md` | API-контракт, security requirements | Код + unit-тесты ≥ 80% + linting pass |
| **Tester** | 50 | `50-testing.md`, `60-defects.md` | Код, API-контракт | Coverage-отчёт, интеграционные тесты, баг-репорт (B-BUG-XXX) |
| **Reviewer** | 40 (чек-лист) | DEVELOPMENT-PROTOCOL.md (§1.1–1.3) | PR от Implementer | Approval/Reject, CI gate pass |
| **Defect-Owner** | 60 | `60-defects.md` | B-BUG-XXX от Tester | Fix PR, обновлённый 60-defects.md (статус RESOLVED) |
| **TechDebt-Owner** | 70 | `70-techdebt.md` | TD-XXX из бэклога | Fix PR, обновлённый 70-techdebt.md (статус CLOSED) |
| **Process-Owner** | 90 | `90-retrospective.md` | Sprint metrics, findings | Retro-задачи, обновление правил (rules/ + why/) |

## Вне роли → 80

> **Правило:** Если проблема не входит ни в одну из восьми ролей — эскалировать в 80-escalation.md. Ни один агент не принимает решение вне своей зоны без эскалации.

---

## Ссылка на полные профили

> **Полные профили 12 агентов разработки:** `docs/agent-profiles/PROFILI-AGENTOV-KOMANDY.md`
> **Полные профили 5 продуктовых агентов:** `docs/agent-profiles/MULTIAGENTNAYa-SISTEMA-PRODUKTA.md`
> **Ретроспектива Sprint 1:** `docs/agent-profiles/retrospective-sprint-1.md`

---

**Владелец:** PM Agent (Planner) + Architect Agent
**Связанные файлы:** `00-project.md`, `20-scope.md`, `30-planning.md`, `40-workflow.md`, `50-testing.md`, `60-defects.md`, `70-techdebt.md`, `80-escalation.md`, `90-retrospective.md`

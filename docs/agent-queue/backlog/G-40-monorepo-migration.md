---
id: G-40
role: Architect
sp: 5
priority: high
depends_on: [PLAN-G39]
spec: n/a
status: backlog
attempt: 0
---

# G-40 — Монорепо: перенос кода из трек-веток в `main` + модель ветвления

Основание: решение Human PO **L3-17** (2026-12-17), носитель `infrastructure/DEPLOYMENT-ARCHITECTURE.md` §2.1–2.2, редакция RULE-1 в `00-project.md`.

Цель: вместо трек-веток `src/backend`, `src/web`, `specs` (и планируемой `src/mobile-rn`) — единая рабочая ветка `main` с каталогами и фильтрами CI по путям; промоушен `develop` → stage, `main` → prod (prod только по ручному одобрению PO).

## Acceptance criteria

- [ ] В `main` созданы каталоги `src/backend/`, `src/web/`, `deploy/`; содержимое перенесено из трек-веток без потери истории (перенос коммитами-мерджами или `git read-tree`, выбранный способ зафиксирован в `docs/why/`)
- [ ] `src/mobile-rn/` создаётся сразу в `main` (G-26 выполняется в новой структуре)
- [ ] Трек-ветки `src/backend`, `src/web`, `specs` переведены в статус снапшотов: теги `*-pre-monorepo`, запись в `PROJECT-CHECKPOINT.md` §Ветки и в RULE-7
- [ ] Все пайплайны `.gitverse/workflows/*.yaml` переведены с `branches: ['src/…']` на `paths:` (плюс реакция на `.gitverse/workflows/**`) и на ветки `develop`/`main`
- [ ] `src/backend/.env` выведен из индекса, в `.gitignore` добавлены `.env`-пути, в репозитории остаётся `.env.example` (значения не вносятся — `13-runtime.md` §13.8)
- [ ] `50-testing.md` §CI-гейты отражают фактический набор; `12-binding.md` обновлён (сделано редакцией L3-17, проверить после переноса)
- [ ] Проверено: `pwsh -File scripts/audit-rules-pointers.ps1 -Hub -Dup -FailOnLiveDangling -Baseline …` → dangling=0; `scripts/audit-agent-queue.ps1` → violations=0; валидатор спеков зелёный

## Ссылки

`infrastructure/DEPLOYMENT-ARCHITECTURE.md`, `80-escalation.md` (L3-17, L3-14, L3-13), `ADR-INDEX.md` (ADR-024), `00-project.md` (RULE-1, RULE-5, RULE-7), `13-runtime.md` §13.1, план `.gigacode/plans/1797424244730-lucky-island.plan.md`

---
id: PLAN-G39
role: Architect
sp: 5
priority: high
depends_on: [G-30]
spec: n/a
status: done
report: "docs/agent-runs/2026-12-17-PLAN-G39-architec.md"
run_id: ""
grade: "good"
result_commit: "6fa692d"
closed_at: "2026-12-17 16:22"
claimed_by: "IDE-agent (GigaCode, профиль модели проекта)"
claimed_at: "2026-12-16 16:28"
attempt: 1
owner_decision: "Human PO, 2026-12-15 (переосмысление L3-9: бюджет не фиксирует агент, вместо него — совместный проект архитектуры инфраструктуры)"
---

# PLAN-G39 — Проект архитектуры развёртывания инфраструктуры (G-39)

Совместная работа Human PO + Architect (00) + SRE-Engineer (45): превратить `ADR-015` (Proposed)
в реализуемый проект создания инфраструктуры. Разблокирует G-36 (self-hosted runner) → E5/E6
плана SDD v2.0.0, а также CI-гейты трека SDD v2.1.0 (навигация).

Граница: стоимость аренды, тарифы и аккаунты (cloud.ru, Expo EAS, Apple $99/год, Google $25) —
зона ответственности **только PO**; агент их не фиксирует и не запрашивает (решение PO 2026-12-15).
Здесь — только технический проект.

## Acceptance criteria

- [ ] Топология сред зафиксирована и сверена с `infrastructure/ENVIRONMENTS.md`: dev / stage / prod / CI / EAS / локальное зеркало — состав, изоляция, границы ПДн (152-ФЗ)
- [ ] Требования к self-hosted раннеру cloud.ru (G-36): базовый образ и пины (git, pwsh, Node LTS, Python 3.12), сетевой контур (что может и чего не может вызывать раннер), отсутствие права выхода за пределы рабочего репозитория (`13-runtime.md` §13.9)
- [ ] Порядок запуска: последовательность шагов создания (network → PG+pgvector → Redis → S3 → registry → runner → пайплайны) с точками проверки и процедурой отката на каждом шаге
- [ ] Контур секретов и доступов: связь с `infrastructure/SECRETS-REGISTRY.md` (TD-20) — кто выпускает, где хранится, как ротируется (значения в репозиторий не вносятся)
- [ ] Зеркало и резервный контур (ADR-020): где исполняется `scripts/mirror-sync.ps1` (раннер вместо локальной машины), расписание `mirror-backup`, процедура восстановления
- [ ] SLA-подтверждение: целевое время прогонов `spec-validate` ≤ 10 мин, `backend` ≤ 25 мин, `web` ≤ 15 мин, `mobile-rn` ≤ 45 мин (EAS вне очереди облака) — чем меряется на стенде
- [ ] Результат: ADR-015 переводится из Proposed в Accepted **решением PO** (запись в `ADR-INDEX.md`), G-36 и E5 теряют статус блокера, в `20-scope.md` G-39 → CLOSED

## Ссылки

`ADR-INDEX.md` (ADR-015, ADR-018, ADR-020), `infrastructure/ENVIRONMENTS.md`, `infrastructure/INTEGRATIONS.md`,
`infrastructure/SECRETS-REGISTRY.md`, `ENVIRONMENT-GUIDE.md`, `.gigacode/rules/13-runtime.md` §13.4/§13.9,
`20-scope.md` (G-30…G-33, G-36, G-37, G-39), `80-escalation.md` (L3-9, L3-10, L3-12)

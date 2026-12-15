---
id: PLAN-Z1
role: Process-Owner
sp: 1
priority: medium
depends_on: []
spec: n/a
status: done
result_commit: "см. git log --oneline -- docs/agent-queue/blocked/PLAN-Z2-pointer-validator.md"
grade: good
attempt: 1
closed_at: "2026-12-15"
---

# PLAN-Z1 — регистрация трека SDD v2.1.0 в реестрах и очереди

Заведение трека «единый механизм индексации и навигации» по плану
`.gigacode/plans/1797319661290-swift-lagoon.plan.md` (§G, §N). Основание — ревизия
индексации и навигации 2026-12-15 (`docs/sessions/session-89.md` раздел 1).

## Acceptance criteria

- [x] `20-scope.md`: строка **G-38** (19 SP) + пересчёт «Итого» (38 gaps: 14 CLOSED / 22 PENDING / 2 IN PROGRESS, 186 SP)
- [x] `70-techdebt.md`: строка **TD-22** (19 SP, Sprint 26–27) + пересчёт открытого остатка (13 записей = 46 SP); TD-19 сокращена 2 → 1 SP, `depends_on: [PLAN-Z2]`
- [x] `30-planning.md`: секция **§Трек SDD v2.1.0** (Z1…Z8: SP, владелец, спринт, статус) + предпосылки
- [x] `12-binding.md` v1.5.0: строки «Навигация и индексы (трек SDD v2.1.0)» и «Гейт `nav-audit`» (RULE-BIND-04 — тем же коммитом)
- [x] `13-runtime.md` §13.1: легализован id-префикс `PLAN-Z{n}` и правило «id = первые два токена имени»
- [x] `README.md`: строка «Навигация» + пометка устаревания `PROJECT-INDEX.md`
- [x] `docs/agent-queue/blocked/PLAN-Z2…PLAN-Z8.md` — 7 задач с frontmatter, `depends_on`, `block_reason`
- [x] `pwsh -File scripts/audit-agent-queue.ps1` → OK, дублей id нет

## Ссылки

`docs/sessions/session-89.md`, `.gigacode/plans/1797319661290-swift-lagoon.plan.md`,
`13-runtime.md` §13.1, `70-techdebt.md` (гейт 70.1), `12-binding.md` (RULE-BIND-04)

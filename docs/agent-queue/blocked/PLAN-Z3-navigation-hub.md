---
id: PLAN-Z3
role: Process-Owner
sp: 5
priority: high
depends_on: [PLAN-Z2]
spec: n/a
status: blocked
block_reason: "ждёт Z2 (нужен валидатор для сверки хаба с RULE-7)"
attempt: 0
---

# PLAN-Z3 — хаб `NAVIGACIYA.md` + перенос ценности трёх навигаторов

Единая точка входа «где искать» (решение PO: один хаб + валидатор). Не дублирует норму:
карту «где живёт информация» по-прежнему даёт RULE-7 (`00-project.md`), хаб обязан с ней сверяться (гейт `-Dup`).

## Acceptance criteria

- [ ] создан `NAVIGACIYA.md` (RULE-2/RULE-10) с 9 разделами плана §B.3: старт-здесь (RULE-3 §3.4, RULE-9) · ярусы и носители (`framework.md`) · частотность HIGH/MEDIUM/LOW + матрица «роль → куда смотреть» для 14 ролей v2.2 · тематические матрицы · каталог корневых/доменных артефактов со статусами `актуально / history / reference-only` · ветки и носители исполнения · реестр переносов · «чем проверяется» · «что не читать как норму»
- [ ] перенесено уникальное содержание: `CROSS-REFERENCE.md` §§1,2,3,5,7,8,9,10,11,12; `PROJECT-INDEX.md` — каталог корневых артефактов, deep-dive `Fazy/`, File Move Log (Session 68), MKTG-quick-access; `PROJECT-CONTEXT-HUB.md` — метод частотности и ролевая матрица
- [ ] ссылки переведены на живой носитель: `specs/api/01-API-Contract.yaml`, `specs/data-model/*`, `specs/screens/{feature}/spec.md` + оверрайды `ios/`, `android/` (ADR-014/017); `Fazy/**` помечен `live-ref (исторический)`
- [ ] 0 ссылок на удалённые пути (`Мультиагентная-команда/`, `GIGACODE.md`, `DEV-CHECKPOINT.md`, `CHECKPOINT.md`, `track/development`, `source-documents/`)
- [ ] `pwsh -File scripts/audit-rules-pointers.ps1 -Hub` → хаб найден, все разделы на месте, `dangling(live)` по хабу = 0

## Ссылки

план §B.3, §C (Z3), `docs/agent-queue/blocked/PLAN-Z6-archive-navigators.md`

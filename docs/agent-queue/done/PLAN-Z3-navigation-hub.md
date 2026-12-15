---
id: PLAN-Z3
role: Process-Owner
sp: 5
priority: high
depends_on: [PLAN-Z2]
spec: n/a
status: done
result_commit: "см. chore(queue): PLAN-Z3 result_commit"
grade: good
attempt: 1
closed_at: "2026-12-15"
---

# PLAN-Z3 — хаб `NAVIGACIYA.md` + перенос ценности трёх навигаторов

Единая точка входа «где искать» (решение PO: один хаб + валидатор). Не дублирует норму:
карту «где живёт информация» по-прежнему даёт RULE-7 (`.gigacode/rules/00-project.md`), хаб
сверяется с ней машинно (гейт `-Dup` → `carrier-maps=1`).

## Acceptance criteria

- [x] создан `NAVIGACIYA.md` (RULE-2/RULE-10) с 9 разделами плана §B.3: «Старт здесь» (RULE-3 §3.4, RULE-9) · «Ярусы и носители» · «Частотность» (HIGH/MEDIUM/LOW + матрица «роль → куда смотреть» на 14 ролей v2.2) · «Тематические матрицы» · «Каталог артефактов» (домены со статусами `актуально / live-ref / reference-only / плановый`) · «Ветки и носители исполнения» · «Реестр переносов» · «Чем проверяется» · «Что НЕ читать как норму»
- [x] перенесено уникальное содержание: тематические матрицы и служебные срезы из `CROSS-REFERENCE.md` (§§1–3, 5, 7–12 → тема/контракт/модель/экран/ADR, QG-трейс, Traceability, Error codes); каталог артефактов, deep-dive `Fazy/`, File Move Log (Session 68) и MKTG-quick-access из `PROJECT-INDEX.md`; метод частотности и ролевая матрица из `PROJECT-CONTEXT-HUB.md`
- [x] ссылки переведены на живой носитель: `specs/api/01-API-Contract.yaml`, `specs/data-model/02…04`, `specs/screens/{feature}/spec.md` + `web/`, `ios/`, `android/` (ADR-014/ADR-017); `Fazy/**` помечен live-ref; пути `02-Data-Model.md` → `specs/data-model/02-Data-Model.md`
- [x] 0 ссылок на удалённые пути (`Мультиагентная-команда/`, корневой `GIGACODE.md`, `DEV-CHECKPOINT.md`, `CHECKPOINT.md`, `track/development`, `source-documents/`); в веточной таблице зафиксировано удаление `checkpoint-78-small` (L3-14)
- [x] `pwsh -File scripts/audit-rules-pointers.ps1 -Hub -Dup` → `hub=ok`, `carrier-maps=1`, вклад хаба в `dangling` = 0 (итог: `ok=441 planned=71 moved=31 shortref=70 dangling=3` — три dangling принадлежат README/00-project/70-techdebt и закрываются в Z4)

## Попутный дефект (найдено проверкой после Z3)

Удаление worktree по L3-14 обнажило просроченный default `-SpecsRoot` в
`scripts/validate-spec-metadata.ps1` и `scripts/convert-specs-to-rn-overlay.ps1`
(указывал на `.worktrees/specs-rn/specs`, хотя с E4 носитель — `specs/` в `main`).
Зарегистрировано как **B-BUG-58** (P2) в `.gigacode/rules/60-defects.md`, исправлено в этой же сессии;
проверка: `pwsh -File scripts/validate-spec-metadata.ps1` → OK (36 файлов, 9×4).

## Ссылки

план §B.3, §C (Z3), `docs/agent-queue/blocked/PLAN-Z6-archive-navigators.md`, `docs/archive/reorg-2026-12/pointers-baseline-2026-12.md`

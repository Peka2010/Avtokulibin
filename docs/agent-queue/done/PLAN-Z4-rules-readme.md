---
id: PLAN-Z4
role: Process-Owner
sp: 3
priority: high
depends_on: [PLAN-Z3]
spec: n/a
status: done
result_commit: "см. chore(queue): PLAN-Z4 result_commit"
grade: good
attempt: 1
closed_at: "2026-12-15"
---

# PLAN-Z4 — правки нормы и входа (RULE-7, framework, 50-testing, README)

Правка `.gigacode/rules/**` — остановочная точка RULE-15.2: исполнена в рамках команды PO
на трек SDD v2.1.0 («коммиты и правки по зонам плана — автономно, rationale обязательно»).

## Acceptance criteria

- [x] `.gigacode/rules/00-project.md` RULE-7: добавлены строки «**Хаб навигации** → `NAVIGACIYA.md`» и «Контроль навигации → `scripts/audit-rules-pointers.ps1` + baseline»; закрыт висячий указатель «Roadmap» (→ `Fazy/0-Analiz/04-Roadmap.md`, `Fazy/2-Implementation/ROADMAP-WEB-VERSION.md`, с пояснением, что отдельный месячный файл не ведётся); строка «Архитектура» переведена на живой носитель `specs/api/` + `specs/data-model/` (ADR-017); добавлена строка архива навигаторов `docs/archive/legacy/navigators-2026-11/` (создаётся Z6)
- [x] `.gigacode/framework.md`: ярус **process → 2.1.0** (новое правило/носитель/гейт = `x.(y+1).z`), дата 2026-12-15; в §Слои управления добавлен слой «Навигация (не норма)»; §Проверка п.2 — валидатор больше не «будущий»; в таблице плановых носителей `scripts/audit-rules-pointers.ps1` и `NAVIGACIYA.md` отмечены ✅
- [x] `.gigacode/rules/50-testing.md`: в §CI-гейты добавлена строка `nav-audit` (проверяет dangling=0, carrier-maps=1, структуру хаба; включение в `spec-validate` — зона Z7 после G-36). Пороги покрытия и DoD **не менялись** → L3-3 не задействован
- [x] `.gigacode/rules/70-techdebt.md`: формулировка TD-22 больше не содержит висячего имени файла (сам комментарий не создаёт dangling)
- [x] `README.md`: хаб `NAVIGACIYA.md` в Quick Links (строка вместо мёртвой ссылки на `PROJECT-CONTEXT.md.bak`); удалены «Current Sprint Summary (Session 76)», «Gaps Fixed 19/24 (79%)», «TD 11 SP Legacy + 29 SP Preventive» и таблица Sprint 21 — состояние остаётся в `PROJECT-CHECKPOINT.md` (RULE-11); `Cross-Ref` и `Index` помечены как исторические до Z6
- [x] `pwsh -File scripts/audit-rules-pointers.ps1 -Hub -Dup -FailOnLiveDangling -Baseline docs/archive/reorg-2026-12/pointers-baseline-2026-12.md` → **dangling=0**, `hub=ok`, `carrier-maps=1`, **GATE exit 0**; в baseline добавлена вторая машиночитаемая строка (после Z4), в `-Baseline` исправлен парсинг (берётся строка, начинающаяся с `dangling=`, а не упоминание в прозе)

## Что осталось зоне Z5

Rationale по гейту 90.2: `docs/why/unified-navigation-hub.md` + ADR-022 в `ADR-INDEX.md`.

## Ссылки

план §B.2, §C (Z4), `docs/archive/reorg-2026-12/pointers-baseline-2026-12.md`, `12-binding.md` v1.5.0

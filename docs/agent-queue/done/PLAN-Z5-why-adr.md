---
id: PLAN-Z5
role: Architect
sp: 1
priority: medium
depends_on: [PLAN-Z4]
spec: n/a
status: done
result_commit: "см. chore(queue): PLAN-Z5 result_commit"
grade: good
attempt: 1
closed_at: "2026-12-15"
---

# PLAN-Z5 — rationale (`docs/why/`) + ADR-022

Гейт 90.2: ни одно правило не меняется без записи в `docs/why/<имя-файла>.md`; ADR — только секцией
в `ADR-INDEX.md` (конвенция индекса, отдельные файлы не ведутся).

## Acceptance criteria

- [x] создан `docs/why/unified-navigation-hub.md`, блоки: (1) проблема — шесть параллельных носителей, висячий путь внутри RULE-7, ссылки на несуществующий валидатор; (2) решение — хаб `NAVIGACIYA.md` + RULE-7 как источник нормы + `scripts/audit-rules-pointers.ps1` + блокирующий `nav-audit` + вывод навигаторов в архив зоной Z6 + allowlist исторических документов; (3) отклонённые варианты — правка навигаторов на месте, перенос RULE-7 в хаб, JSON-манифест, простое удаление, переписывание истории; (4) цена (19 SP), риски (`-Dup` против четвёртого дубля) и откат (`revert b9505cc`, `revert 449b97c`)
- [x] в `ADR-INDEX.md` добавлена секция **ADR-022: Единый хаб навигации и машинный контроль указателей** (🟢 Принято, 2026-12-15, Sprint 26–27; Context/Decision/Consequences/Файлы)
- [x] снято собственное противоречие индекса: шапка «Как добавить новый ADR» требовала файл `ADR-NNN-short-title.md` и шаблон `templates/ADR-template.md`, чего конвенция не предполагает — шаги переписаны под секцию в индексе; обновлены счётчики (`Document version 1.3`, `Total ADRs: 22`, `Last updated 2026-12-15`)
- [x] `pwsh -File scripts/audit-rules-pointers.ps1 -Hub -Dup -FailOnLiveDangling` → **dangling=0**, `hub=ok`, `carrier-maps=1` (подтверждено после правки формулировки ADR-022, которая сама создала висячий указатель на несуществующий корневой чекпоинт — прецедент, показывающий работу гейта)

## Ссылки

`docs/why/sdd-v2-boundaries.md` (предыдущая граница ярусов), `ADR-INDEX.md` (ADR-021 → ADR-022),
план §C (Z5), `90-retrospective.md` (гейт 90.2)

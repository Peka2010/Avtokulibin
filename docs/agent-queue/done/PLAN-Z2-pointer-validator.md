---
id: PLAN-Z2
role: SRE-Engineer
sp: 3
priority: high
depends_on: [PLAN-Z1]
spec: n/a
status: done
result_commit: "см. chore(queue): PLAN-Z2 result_commit"
grade: good
attempt: 1
closed_at: "2026-12-15"
---

# PLAN-Z2 — валидатор целостности указателей `scripts/audit-rules-pointers.ps1`

Машинный контроль того, что все пути из индексов и правил существуют. Закрывает дыру,
отмеченную в ревизии 2026-12-15: `framework.md` §Проверка п.2 и `14-reglament.md` §14.5
ссылались на несуществующий скрипт. Валидатор один — TD-19 использует его отчёт (см. `70-techdebt.md`).

## Acceptance criteria

- [x] извлекает пути-кандидаты из `.gigacode/rules/*.md` (11), `.gigacode/framework.md`, `README.md`, `NAVIGACIYA.md`, `ADR-INDEX.md`, `specs/INDEX.md` — скан 18 носителей: ok=325, planned=49, moved=62, shortref=70, dangling=3, external=9
- [x] классификация: `ok` (есть в дереве `main` или разрешается как соседний файл носителя) / `planned` (объявленный носитель будущего этапа) / `track` (трек-ветка, печатается ветка) / `moved` (каталог устарел, подсказан новый путь) / `shortref` (ссылка именем файла — работает, неточно) / `external` (`~/`, `%VAR%`, URL, `C:\`) / `dangling`
- [x] allowlist плановых и иллюстративных носителей (перечень — `docs/archive/reorg-2026-12/pointers-baseline-2026-12.md`), плюс пропуск ASCII-деревьев каталогов, диапазонов вида `001…018.md`, шаблонов с `* ? < >` и иллюстративных строк с маркером ❌
- [x] флаги: `-Hub` (наличие `NAVIGACIYA.md` + 9 обязательных разделов), `-Dup` (число нормативных карт «Где живёт информация» / «Артефакт | Путь | Владелец»), `-Baseline <файл>` (регресс dangling → exit 2; при отсутствии файла — запись снимка), `-FailOnLiveDangling`, `-Quiet`, `-Scan`, `-Root`
- [x] smoke-проверка: файл с одной валидной (`README.md`) и одной заведомо битой (`NO-SUCH-FILE-XYZ.md`) ссылкой → `-FailOnLiveDangling` даёт exit 2 (2026-12-15; зонд в `%TEMP%` удалён после прогона)
- [x] baseline зафиксирован в `docs/archive/reorg-2026-12/pointers-baseline-2026-12.md`: строка состояния, семантика категорий, три dangling к закрытию в Z4

## Найденное первым прогоном (уходит в Z4 / TD-19)

`dangling=3`: `00-project.md` и `70-techdebt.md` → `ROADMAP-18-MONTH.md` (подтверждает находку ревизии: файла нет ни в `main`, ни в трек-ветках), `README.md` → `PROJECT-CONTEXT.md` (выведен из репозитория).
`moved=62` и `shortref=70` — реестр устаревших и неточных указателей для Z4; крупнейшие источники: `ADR-INDEX.md`, `.gigacode/framework.md`, `specs/INDEX.md`, `10-roles.md`.
`carrier-maps=1` — нормативная карта носителей ровно одна (RULE-7 в `00-project.md`), что и требовалось подтвердить до появления хаба.

## Ссылки

план §A (DoD 2–3), §C (зона Z2), `docs/agent-queue/blocked/PLAN-Z7-ci-gate.md` (гейт `nav-audit` использует `-FailOnLiveDangling` + `-Baseline`), `TD-19`

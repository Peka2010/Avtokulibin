---
id: PLAN-Z2
role: SRE-Engineer
sp: 3
priority: high
depends_on: [PLAN-Z1]
spec: n/a
status: blocked
block_reason: "ожидает старта трека SDD v2.1.0 (Z1 закрыт — переход в backlog по команде PO на исполнение зон)"
attempt: 0
---

# PLAN-Z2 — валидатор целостности указателей `scripts/audit-rules-pointers.ps1`

Машинный контроль того, что все пути из индексов и правил существуют. Закрывает дыру,
отмеченную в ревизии 2026-12-15: `framework.md` §Проверка п.2 и `14-reglament.md` §14.5
ссылаются на несуществующий скрипт. Валидатор один — TD-19 использует его отчёт (см. `70-techdebt.md`).

## Acceptance criteria

- [ ] извлекает пути-кандидаты из `.gigacode/rules/*.md`, `.gigacode/framework.md`, `README.md`, `NAVIGACIYA.md`, `ADR-INDEX.md`, `specs/INDEX.md`
- [ ] классифицирует каждый путь: `ok` (есть в рабочем дереве `main`) / `track-only` (найден в трек-ветке — печатает ветку) / `moved` (найден по имени файла в архиве — печатает предполагаемый путь) / `dangling`
- [ ] allowlist исторических live-документов (перечень — план §I, последний пункт): их содержимое не считается нарушением
- [ ] флаги: `-Hub` (проверка наличия и обязательных разделов `NAVIGACIYA.md`), `-Dup` (дубли строк-носителей против RULE-7), `-Baseline <файл>` (сравнение с зафиксированным снимком, рост dangling → ненулевой exit), `-FailOnLiveDangling`
- [ ] smoke-проверка: временно добавленная заведомо битая ссылка → exit ≠ 0; после удаления → exit 0
- [ ] baseline зафиксирован в `docs/archive/reorg-2026-12/pointers-baseline-2026-12.md` (числа: candidates / ok / track-only / moved / dangling / allowlist)

## Ссылки

план `.gigacode/plans/1797319661290-swift-lagoon.plan.md` §A (DoD 2–3), §C (зона Z2), `docs/agent-queue/blocked/PLAN-Z7-ci-gate.md`, `TD-19`

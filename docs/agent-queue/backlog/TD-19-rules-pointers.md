---
id: TD-19
role: Process-Owner
sp: 2
priority: medium
depends_on: []
spec: n/a
status: backlog
block_reason: "проверка механики claim/release завершена (E5-подготовка)"
claimed_by: "Process-Owner"
claimed_at: "2026-12-14 15:58"
run_id: "local-test"
attempt: 1
---

# TD-19 — остаток висячих указателей и сверка носителей

Часть исправлена на E3/E4 (00-project RULE-7, 60-defects источник, README, specs/INDEX). Осталось:

## Acceptance criteria

- [ ] `scripts/audit-rules-pointers.ps1`: извлекает пути из `.gigacode/rules/*.md`, `.gigacode/framework.md`, `README.md`, `ADR-INDEX.md` и проверяет существование (учитывая трек-ветки) — violations = 0
- [ ] Приложение D `docs/archive/legacy/multiagentnaya-komanda/REGLAMENT-RABOTY-KOMANDY.md` больше не ссылается на несуществующие пути либо уходит в архив этапом E7 (ADR-021)
- [ ] Числа спеков согласованы во всех носителях: 36 (+4 шаблона) — README, specs/INDEX.md, framework.md
- [ ] `TOKEN-LOGS.md`, `TOKEN-METRICS-HISTORY.md`, `TOKEN-METRICS-SESSION-81.md` перемещены в `docs/archive/legacy/` (RULE-7: метрики = TOKEN-METRICS.md + logs/*.csv)
- [ ] `*.bak` (12 файлов) перемещены в `docs/archive/legacy/bak/`
- [ ] Результат — запись в `docs/archive/checkpoint-history.md` (строка сессии)

## Ссылки

`docs/archive/reorg-2026-12/scope.md` §C.1, `12-binding.md` (пятничный контроль), ADR-021

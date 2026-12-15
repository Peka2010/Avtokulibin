---
id: PLAN-Z6
role: Process-Owner
sp: 2
priority: medium
depends_on: [PLAN-Z3, PLAN-Z4, PLAN-Z5]
spec: n/a
status: blocked
block_reason: "перемещение live-файлов — остановочная точка RULE-15.2: требуется отдельная команда PO"
attempt: 0
---

# PLAN-Z6 — вывод устаревших навигаторов из live (только после команды PO)

Порядок принципиален: сначала перенос ценности (Z3) и правки ссылок (Z4/Z5), потом перемещение.

## Acceptance criteria

- [ ] `docs/archive/reorg-2026-12/navigators-move.md`: таблица «раздел источника → раздел хаба» по всем трём файлам; ни один уникальный блок не остался без приёмника (включая File Move Log Session 68 и тематические матрицы)
- [ ] перемещение `git mv` (только с явным префиксом пути — `13-runtime.md` §13.8 п.5): `CROSS-REFERENCE.md`, `PROJECT-INDEX.md`, `PROJECT-CONTEXT-HUB.md` → `docs/archive/legacy/navigators-2026-11/`
- [ ] запись в `docs/archive/legacy/MANIFEST.csv` (путь, sha256, дата, основание ADR-021 / трек v2.1.0)
- [ ] `pwsh -File scripts/verify-legacy-archive.ps1 -Navigators` → `3/3 sha256 OK`; `-PostDat` → 80/80 без регресса
- [ ] `git grep -n "PROJECT-INDEX.md\|CROSS-REFERENCE.md\|PROJECT-CONTEXT-HUB.md" -- .gigacode README.md NAVIGACIYA.md` → только указания на архивное местоположение
- [ ] откат: `git revert` коммита Z6

## Ссылки

план §C (Z6), §J находки, `13-runtime.md` §13.8 п.5, `docs/why/sdd-v2-boundaries.md`

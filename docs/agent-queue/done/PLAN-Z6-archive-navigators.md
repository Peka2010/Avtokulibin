---
id: PLAN-Z6
role: Process-Owner
sp: 2
priority: medium
depends_on: [PLAN-Z3, PLAN-Z4, PLAN-Z5]
spec: n/a
status: done
result_commit: "см. chore(queue): PLAN-Z6 result_commit"
grade: good
attempt: 1
closed_at: "2026-12-15"
---

# PLAN-Z6 — вывод устаревших навигаторов из live

Команда Human PO выдана 2026-12-15 («выполняй Z6») — остановочная точка RULE-15.2 по перемещению
live-файлов погашена. Порядок соблюдён: ценность перенесена в хаб (Z3), нормы и вход исправлены (Z4),
rationale и ADR-022 записаны (Z5) — только после этого файлы убраны из корня.

## Acceptance criteria

- [x] `docs/archive/reorg-2026-12/navigators-move.md`: потабличный перенос — `CROSS-REFERENCE.md` (§§1–3, 5–12 → хаб §4/§5; §4 Безопасность и §6 Команда сознательно не перенесены, с обоснованием), `PROJECT-INDEX.md` (каталог, deep-dive `Fazy/`, **File Move Log Session 68**, MKTG-quick-access, `manual-testing/`; Branch Navigation и ложные счётчики отклонены), `PROJECT-CONTEXT-HUB.md` (метод частотности + ролевая матрица, расширенная до 14 ролей; «ПРАВИЛО АКТУАЛИЗАЦИИ» и путь чужой macOS-машины отклонены). Ни один уникальный блок не остался без приёмника
- [x] перемещение `git mv` с явным префиксом пути (`13-runtime.md` §13.8 п.5): `PROJECT-INDEX.md`, `PROJECT-CONTEXT-HUB.md`, `CROSS-REFERENCE.md` → `docs/archive/legacy/navigators-2026-11/`; ветка `specs` и её снапшот не затронуты
- [x] `docs/archive/legacy/MANIFEST.csv`: три новые строки (source = прежний live-путь, target, bytes, sha256, дата, commit `9cfc6e9`) — всего 83 строки
- [x] `pwsh -File scripts/verify-legacy-archive.ps1 -Navigators` → **3/3 sha256 OK, live-копий нет** (режим `-Navigators` добавлен в скрипт: проверяет хеш архива и отсутствие live-копии)
- [x] `pwsh -File scripts/verify-legacy-archive.ps1 -PostDat` → **83/83**, без регресса по легаси-архиву E7
- [x] указатели переведены: `README.md` (строки Index и Cross-Ref), `NAVIGACIYA.md` (§4, §5, §7, §9), `.gigacode/rules/00-project.md` (RULE-7 «Архив навигаторов», исключение RULE-10), `.gigacode/rules/20-scope.md` (G-38 → 🟡 Частично, «Итого»: 14 CLOSED / 21 PENDING / 3 IN PROGRESS)
- [x] `pwsh -File scripts/audit-rules-pointers.ps1 -Hub -Dup` → **dangling=0**, `hub=ok`, `carrier-maps=1`

## Ссылки

план §C (Z6), §J (находки аудита), `docs/why/unified-navigation-hub.md`, ADR-021 (прецедент DaT с гейтом полноты)

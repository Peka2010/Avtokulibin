# Baseline указателей — трек SDD v2.1.0, зона Z2

**Дата:** 2026-12-15 (Session 89) · **Носитель:** `scripts/audit-rules-pointers.ps1` (TD-22)
**План:** `.gigacode/plans/1797319661290-swift-lagoon.plan.md` §A (DoD 2–3), §C (Z2)
**Команда прогона:**

```
pwsh -File scripts/audit-rules-pointers.ps1 -Hub -Dup
pwsh -File scripts/audit-rules-pointers.ps1 -Hub -Dup -Baseline docs/archive/reorg-2026-12/pointers-baseline-2026-12.md
```

## Строка состояния (машиночитаемая)

```
dangling=3 moved=62 shortref=70 ok=325 planned=49 track=0 external=9 hub=absent(planned Z3) carrier-maps=1
```

Скан: 18 носителей — `README.md`, `ADR-INDEX.md`, `specs/INDEX.md`, `.gigacode/framework.md`, `.gigacode/rules/*.md` (11), проверка `NAVIGACIYA.md` (появится в Z3).

## Классификация (что означает каждая категория)

| Категория | Смысл | Влияние на гейт |
|---|---|---|
| `ok` | путь существует в рабочем дереве `main` либо разрешается как соседний файл носителя | нет |
| `planned` | объявленный носитель будущего этапа (allowlist в скрипте): `NAVIGACIYA.md`, `docs/agent-runs/`, `docs/escalations/`, `skills/`, `scripts/collect-usage.ps1`, `logs/sources/`, `src/mobile-rn/`, `docs/archive/legacy/navigators-2026-11/`, `docs/why/unified-navigation-hub.md` | нет |
| `track` | путь живёт в трек-ветке (`specs`, `src/backend`, `src/web`, `src/mobile`, `track/marketing-investor`) | нет |
| `external` | вне-репозиторный путь (`~/.gigacode/*`, `%LOCALAPPDATA%\*`, URL, `C:\*`) | нет |
| `shortref` | ссылка именем файла без каталога, файл найден в live-слое — работает, но неточна | нет (косметика, правки по мере прохождения Z4) |
| `moved` | ссылка с каталогом, каталог больше не существует; файл найден в `backups/` или `docs/archive/` → устаревший указатель | нет на этом этапе; чинится в Z4/TD-19 |
| `dangling` | не найдено нигде | **да**: `-FailOnLiveDangling` → exit 2; рост против этого baseline → exit 2 |

## Три оставшихся dangling (к закрытию в Z4)

| Носитель | Указатель | Статус |
|---|---|---|
| `.gigacode/rules/00-project.md` | `ROADMAP-18-MONTH.md` (строка RULE-7 «Roadmap») | подтверждено ревизией 2026-12-15: файла нет ни в `main`, ни в трек-ветках; заменить на `Fazy/0-Analiz/04-Roadmap.md` + `Fazy/2-Implementation/ROADMAP-WEB-VERSION.md` |
| `.gigacode/rules/70-techdebt.md` | `ROADMAP-18-MONTH.md` | то же (указатель в шапке-источнике) |
| `README.md` | `PROJECT-CONTEXT.md` | файл выведен из репозитория (был `.bak`, удалён на E7); ссылка помечена deprecated — снять в Z4 |

## Проверка зондом (50-testing)

- Зонд: файл с одной валидной ссылкой (`README.md`) и одной битой (`NO-SUCH-FILE-XYZ.md`) → `-FailOnLiveDangling` дал **exit 2** (2026-12-15, прогон в `%TEMP%`, после проверки удалён).
- `-Dup`: `carrier-maps=1` — нормативная карта «Где живёт информация» ровно одна (`.gigacode/rules/00-project.md`), то есть RULE-7 остаётся единственным источником; упоминания в прозе других файлов не считаются.
- `-Hub`: до Z3 статус `absent(planned Z3)` (не нарушение); после Z3 требуется `hub=ok` — наличие `NAVIGACIYA.md` и девяти обязательных разделов.

## Как читать этот файл дальше

Каждая последующая зона трека (Z3–Z8) обязана не увеличивать `dangling` и `moved` относительно этой строки; целевое состояние трека — `dangling=0`, `carrier-maps=1`, `hub=ok` (DoD §A строки 1–3). Отчёт CI-джобы фиксируется в `docs/agent-runs/` (гейт 13.5) после Z7.

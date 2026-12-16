# Манифест фреймворка `autokulibin-sdd`

**Версия фреймворка:** 2.0.0 (ярусы: process **2.2.0** / spec 1.2.0 / runtime 1.0.0)
**Дата:** 2026-12-16 (Session 90, RULE-16 дешифровка идентификаторов по L3-16 → process 2.2.0) · 2026-12-15 (Session 89, зона Z4 плана SDD v2.1.0) · 2026-12-14 (Session 88)
**Статус:** ✅ ACTIVE (решение Human PO: утверждён план `.gigacode/plans/1797234206603-glowing-moon.plan.md`, этап E2)
**Владелец:** Process-Owner (90) + Architect (00)

> Файл-манифест: только ярусы, версии и носители. Содержание правил здесь НЕ дублируется (RULE-7).
> Предыстория иерархии: `docs/why/sdd-v2-boundaries.md`; порядок появления — `docs/archive/reorg-2026-12/scope.md`.

## Ярусы

| Ярус | Имя | Версия | Носители (единственные источники) |
|---|---|---|---|
| Process | `autokulibin-sdd/process` | **2.2.0** (RULE-16 дешифровка идентификаторов, 2026-12-16, L3-16; Z4 2026-12-15 — хаб RULE-7 и закрытие висячего Roadmap) | `.gigacode/rules/00-project.md`, `10-roles.md`, `12-binding.md`, `20-scope.md`, `30-planning.md`, `40-workflow.md`, `50-testing.md`, `60-defects.md`, `70-techdebt.md`, `80-escalation.md`, `90-retrospective.md` |
| Specification | `autokulibin-sdd/spec` | 1.2.0 (факт с этапа E4, 2026-12-14) | `open-spec.json`, каталог `specs/` в `main`, `specs/changes/` |
| Execution runtime | `autokulibin-sdd/runtime` | 1.0.0 | `.gigacode/rules/13-runtime.md`, `.gigacode/rules/14-reglament.md`, `.gitverse/workflows/`, `infrastructure/ENVIRONMENTS.md`, `infrastructure/INTEGRATIONS.md`, `docs/agent-queue/`, `docs/agent-runs/` |

## Слои управления (что чем является)

| Слой | Артефакт | Правовой статус |
|---|---|---|
| Норма процесса | `.gigacode/rules/*` | обязательна; изменение — по RULE-14/RULE-15.2 и гейту 90.2 (правило + `docs/why/`) |
| Конфигурация SDD | `open-spec.json` | машиночитаемая деталь RULE-6, не человекочитаемое правило (RULE-7) |
| Контракт ролей | `10-roles.md` + профили `docs/agent-profiles/AGENT-*.md` | профиль — реализация роли, не источник нормы |
| Доказательства гейтов | `Fazy/2-Implementation/2.5-Design-Approval/`, `docs/agent-runs/`, `docs/escalations/` | live-ref: подтверждают факт, норму не задают |
| История | `docs/archive/**` (в т.ч. `rules-pre-reorg/`, `legacy/`, `checkpoint-history.md`) | read-only / append-only (для истории чекпоинта) |
| Легаси мультиагентной команды 2026-09…11 | `docs/archive/legacy/multiagentnaya-komanda/`, `docs/archive/rules-pre-reorg/REGLAMENT-RABOTY-KOMANDY.md`, `docs/archive/legacy/bak/`, `docs/archive/legacy/TOKEN-*.md` | **не норма**: reference-only. Профили и процессы — `docs/agent-profiles/` (E1); полная копия + `MANIFEST.csv` (sha256); DaT live-копий исполнен 2026-12-14 по команде PO (ADR-021, L3-11), гейт `scripts/verify-legacy-archive.ps1 -PostDat` → 80/80 |
| Навигация (не норма) | `NAVIGACIYA.md` (точка входа «где искать»), целостность — `scripts/audit-rules-pointers.ps1` | производный индекс: помогает искать, норму не задаёт; единственный источник карты носителей — RULE-7 (`.gigacode/rules/00-project.md`) |
| Архитектурные решения | `ADR-INDEX.md` | единственный индекс ADR; отдельные файлы `ADR-NNN-*.md` в репозитории не ведутся (конвенция зафиксирована здесь) |

## Версионирование

| Событие | Изменение версии |
|---|---|
| правка формулировок правила без смены semantics | `x.y.(z+1)` яруса |
| новое/изменённое правило, новая роль, новый гейт | `x.(y+1).z` яруса |
| смена архитектуры, границ или модели исполнения (ADR) | `(x+1).0.0` фреймворка |

Каждое изменение версии фиксируется: коммит в правилах + запись в `docs/archive/checkpoint-history.md` + (для архитектуры) ADR в `ADR-INDEX.md` + rationale в `docs/why/` (гейт 90.2).

## Проверка консистентности манифеста

1. Версия яруса Specification в этом файле = `version` в `open-spec.json` (с E4 обе — 1.2.0).
2. Все пути из колонок «Носители» существуют — проверяется `scripts/audit-rules-pointers.ps1` (введён зоной Z2 трека SDD v2.1.0, 2026-12-15; прогон `-Hub -Dup`, снимок `docs/archive/reorg-2026-12/pointers-baseline-2026-12.md`). Плановые носители до своего этапа помечены ниже и не считаются нарушением.
3. Каждый файл правил имеет привязку «правило ↔ артефакт ↔ роль» в `12-binding.md` (RULE-BIND-01…04).
4. Профили ролей `10-roles.md` ↔ `docs/agent-profiles/AGENT-*.md` — 18 к 18 (счётчик переноса: `docs/archive/reorg-2026-12/scope.md` §5) — подтверждено коммитом `c06f5c2`.
5. Перенос легаси проверен хешированием: `pwsh -File scripts/verify-legacy-archive.ps1` → 80/80 (гейт перед удалением live-копий, ADR-021).

### Статус плановых носителей (ещё не созданы — это ожидаемое состояние, а не dangling)

| Путь | Создаётся |
|---|---|
| `docs/agent-queue/{backlog,claimed,blocked,done}/` | ✅ создано на E5-подготовке (2026-12-14): 4 задачи, скрипты `queue-claim/release/close`, `audit-agent-queue.ps1`; запуск джоб — после G-36 |
| `docs/agent-runs/` | этап E5 (первая джоба) |
| `docs/escalations/` | первый спор (механика описана в `14-reglament.md` §14.4) |
| `skills/`, `scripts/queue-claim.ps1`, `scripts/queue-release.ps1`, `scripts/queue-close.ps1`, `scripts/audit-agent-queue.ps1` | ✅ скрипты и реестр — E5-подготовка (2026-12-14); `skills/` — этап E5 |
| `infrastructure/SECRETS-REGISTRY.md` | ✅ создан на E5-подготовке (без значений); CI-проверка секретов — TD-20 после G-36 |
| `scripts/collect-usage.ps1`, `logs/sources/` | этап E8, TD-16 |
| `scripts/mirror-sync.ps1` (ADR-020, G-37) | ✅ скрипт создан на E6-подготовке (2026-12-14, проверено Bundle/Verify/Restore); `untrack backups/` и `push --mirror` — команда PO (L3-12) |
| `specs/` в `main` (46 файлов) и `specs/changes/{CR-TEMPLATE,README}.md` | ✅ создано на этапе E4 (2026-12-14, ADR-017) |
| `scripts/audit-rules-pointers.ps1` | ✅ создан зоной Z2 (2026-12-15): `-Hub`, `-Dup`, `-Baseline`, `-FailOnLiveDangling`; блокирующий гейт `nav-audit` — зона Z7 после G-36 |
| `NAVIGACIYA.md` | ✅ создан зоной Z3 (2026-12-15): 9 разделов, `hub=ok` |

**Связанные файлы:** `13-runtime.md`, `14-reglament.md`, `ADR-INDEX.md` (ADR-017…ADR-021), `docs/why/sdd-v2-boundaries.md`

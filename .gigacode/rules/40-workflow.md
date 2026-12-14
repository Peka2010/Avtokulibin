# 40 — Workflow: цикл задачи

**Дата создания:** 2026-12-11 (Session 2612111)
**Дата обновления:** 2026-12-14 (Session 88, E3 — шаг 0 «claim» и шаг 7 «return» контура исполнения: `13-runtime.md`, `14-reglament.md`)
**Источник:** DEVELOPMENT-PROTOCOL.md (корень), Quality Gate definitions (Fazy/0-Analiz/07-Quality-Gate-Definition.md, Fazy/1-Design/06-Quality-Gate-Validation.md, Fazy/1-Design/17-Quality-Gate-Validation-Designer.md) как детализация QG-критериев.

---

## Цикл задачи: 6 содержательных шагов + контур исполнения

0. **Вход в работу (Planner → исполнитель)** — задача берётся из `docs/agent-queue/backlog/` через `scripts/queue-claim.ps1` (коммит-лок), либо ставится в очередь Planner'ом по команде PO. Headless-агент не порождает задач: внеплановая работа = L3-1 (`13-runtime.md` §13.1).

1. **Планирование (Planner, зона 30)** — декомпозиция эпика/скоупа из 20-scope.md на задачи ≤ 8 SP, назначение owner + priority + acceptance criteria, топологическая сортировка зависимостей. QG-0.1…QG-0.10.
2. **Проектирование (Architect, зона 00)** — API-контракт (OpenAPI 3.0), data model (ERD + JSON Schema), state machines, integration specs. QG-1.1…QG-1.7.
3. **Реализация (Implementer, зона 40)** — код по контракту архитектора, unit-тесты ≥ 80%, linting pass, security checklist. Рабочий коммит содержит **ID закрываемой задачи** (G-NN / TD-NN / B-BUG-NN / FE-BE-…-NN) в заголовке — источник привязки токенов к SP (M3/M4/M6, B-BUG-55); если ID в коммите невозможен — строка в `logs/session-task-registry.csv` на финализации.
4. **Тестирование (Tester, зона 50)** — юнит-тесты на бизнес-логику, интеграционные тесты на стыках (мобильное↔веб↔бэкенд), regression pass. QG-2.1…QG-2.16.
5. **Ревью (Reviewer, зона 40 — чек-лист)** — code review по DEVELOPMENT-PROTOCOL.md, CI gates pass, quality gate grade ≥ `good`.
6. **Закрытие (Planner, зона 30)** — статус `implemented`, обновление 20-scope.md (критерии "готово"), перенос в 30-planning.md (спринт закрыт), ретро-задача для 90-retrospective.md если findings > 0.
7. **Возврат результата (исполнитель → Process-Owner)** — задача перемещается в `docs/agent-queue/done/`, пишется отчёт `docs/agent-runs/{date}-{job}-{run}.md` (Grade, токены, длительность, применённые навыки), коммит несёт trailer `Agent-Role:` и `Agent-Run:`. Без отчёта шаг не считается завершённым (гейт 13.5); при необходимости L3-действия джоба останавливается в статусе `waiting_for_approval` (`13-runtime.md` §13.8).

---

## Правило трафика

> **Правило трафика:** Каждый шаг цикла — **коммит в репозиторий**, не обсуждение в чате. Артефакты шагов (контракты, код, тесты, отчёты) — источник истины. Чат — только для эскалаций (80-escalation.md) и ретроспектив (90-retrospective.md). Если артефакт не закоммичен — шаг не завершён.

> **в чат только имена файлов и diff**

> **Коммиты — L1-действие.** По команде PO на задачу/план агент выполняет правки файлов, запуск проверочных команд и `git add` + `git commit` по зонам **без промежуточных подтверждений** (00-project.md RULE-15.1). Подтверждение нужно только в точках RULE-15.2 и при L3-1…L3-4.

> **Контур исполнения (SDD v2.0.0).** Шаги 3–5 выполняются либо IDE-агентом, либо headless-джобой на self-hosted раннере cloud.ru; содержательные требования не меняются, меняется носитель: артефакты джобы — `docs/agent-runs/`, гейты — `.gitverse/workflows/`, границы автономии и правило «автор ≠ ревьюер» — `13-runtime.md` §13.8, активации и конфликты — `14-reglament.md`.

---

**Владелец:** Architect Agent + PM Agent
**Связанные файлы:** `00-project.md`, `10-roles.md`, `13-runtime.md`, `14-reglament.md`, `20-scope.md`, `30-planning.md`, `50-testing.md`, `60-defects.md`, `70-techdebt.md`, `80-escalation.md`, `90-retrospective.md`

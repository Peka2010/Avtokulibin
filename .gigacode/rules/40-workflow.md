# 40 — Workflow: цикл задачи

**Дата создания:** 2026-12-11 (Session 2612111)
**Источник:** DEVELOPMENT-PROTOCOL.md (корень), Quality Gate definitions (Fazy/0-Analiz/07-Quality-Gate-Definition.md, Fazy/1-Design/06-Quality-Gate-Validation.md, Fazy/1-Design/17-Quality-Gate-Validation-Designer.md) как детализация QG-критериев.

---

## Шесть шагов цикла задачи

1. **Планирование (Planner, зона 30)** — декомпозиция эпика/скоупа из 20-scope.md на задачи ≤ 8 SP, назначение owner + priority + acceptance criteria, топологическая сортировка зависимостей. QG-0.1…QG-0.10.
2. **Проектирование (Architect, зона 00)** — API-контракт (OpenAPI 3.0), data model (ERD + JSON Schema), state machines, integration specs. QG-1.1…QG-1.7.
3. **Реализация (Implementer, зона 40)** — код по контракту архитектора, unit-тесты ≥ 80%, linting pass, security checklist. Рабочий коммит содержит **ID закрываемой задачи** (G-NN / TD-NN / B-BUG-NN / FE-BE-…-NN) в заголовке — источник привязки токенов к SP (M3/M4/M6, B-BUG-55); если ID в коммите невозможен — строка в `logs/session-task-registry.csv` на финализации.
4. **Тестирование (Tester, зона 50)** — юнит-тесты на бизнес-логику, интеграционные тесты на стыках (мобильное↔веб↔бэкенд), regression pass. QG-2.1…QG-2.16.
5. **Ревью (Reviewer, зона 40 — чек-лист)** — code review по DEVELOPMENT-PROTOCOL.md, CI gates pass, quality gate grade ≥ `good`.
6. **Закрытие (Planner, зона 30)** — статус `implemented`, обновление 20-scope.md (критерии "готово"), перенос в 30-planning.md (спринт закрыт), ретро-задача для 90-retrospective.md если findings > 0.

---

## Правило трафика

> **Правило трафика:** Каждый шаг цикла — **коммит в репозиторий**, не обсуждение в чате. Артефакты шагов (контракты, код, тесты, отчёты) — источник истины. Чат — только для эскалаций (80-escalation.md) и ретроспектив (90-retrospective.md). Если артефакт не закоммичен — шаг не завершён.

> **в чат только имена файлов и diff**

> **Коммиты — L1-действие.** По команде PO на задачу/план агент выполняет правки файлов, запуск проверочных команд и `git add` + `git commit` по зонам **без промежуточных подтверждений** (00-project.md RULE-15.1). Подтверждение нужно только в точках RULE-15.2 и при L3-1…L3-4.

---

**Владелец:** Architect Agent + PM Agent
**Связанные файлы:** `00-project.md`, `10-roles.md`, `20-scope.md`, `30-planning.md`, `50-testing.md`, `60-defects.md`, `70-techdebt.md`, `80-escalation.md`, `90-retrospective.md`

# 30 — Planning: порядок планирования

**Дата создания:** 2026-12-11 (Session 2612111)
**Источник:** `Sprints.md` (Sprint 0-21), `Fazy/0-Analiz/03-Sprint-Plan-and-RICE.md` (RICE-методика), `SPRINT-IMPLEMENTATION-PLAN.md` (Sprint 17-19). Данные Sprint 0–21/RICE/IMPLEMENTATION-PLAN — артефакт в репозитории, не тело файла.

---

## Шесть шагов порядка планирования

1. **Planner читает 20-scope.md** — gaps, user stories, приоритеты, критерии "готово". Определяет epic для спринта.
2. **Planner декомпозирует epic на задачи ≤ 8 SP** — каждая задача: title, assigned_to (роль из 10-roles.md), priority, acceptance_criteria. Топологическая сортировка зависимостей.
3. **Planner рассчитывает capacity спринта** — 25-30 SP. Резервирует 20-40% на Tech Debt (70-techdebt.md) per RULE-8.
4. **Planner назначает задачи ролям** — Architect (00), Implementer (40), Tester (50), Reviewer (40). Учитывает зависимости из шага 2.
5. **Planner коммитит спринт-план** — обновление 30-planning.md в репозитории. План коммитится, не живёт в чате.
6. **Planner обновляет 20-scope.md** — статус задач (OPEN → IN PROGRESS → RESOLVED). planner не меняет скоуп без записи в 20.

## Правила планирования

> **План коммитится, не живёт в чате.** Спринт-план — артефакт в репозитории (`30-planning.md`). Чат — только для эскалаций и ретроспектив. Если план не закоммичен — он не существует.

> **Planner не меняет скоуп без записи в 20.** Любое изменение скоупа (добавление/удаление задач, изменение приоритетов) → запись в `20-scope.md` + эскалация в `80-escalation.md` если изменение > 20% спринта.

## Нерешённые задачи и триггеры (Session 83, v1.8)

| ID | Тип | Что | Где | Владелец | Триггер исполнения |
|----|-----|-----|-----|----------|--------------------|
| PLAN-TASK-01 | Задача | Исправить строку «Итого» в `20-scope.md`: таблица даёт **14 CLOSED / 10 PENDING**, строка заявляет 17/7 (аудит 2026-12-11) | `.gigacode/rules/20-scope.md` | Planner (30) | Перед следующим sprint planning (шаг 1 цикла 40-workflow) |
| PLAN-TRIGGER-01 | Триггер | При входе в бэкэнд-трек: сверить фактический состав `src/backend` в коммите `8658f1a` (сообщение: «171 files, 4.2M»; дерево: **118 файлов**); расхождение зафиксировать в разделе `src/backend` файла `PROJECT-CHECKPOINT.md` и закрыть запись здесь | `origin/src/backend` | Implementer (40) + Reviewer (40) | Первый checkout / рабочий коммит на ветке `src/backend` |
| PLAN-TRIGGER-02 | Триггер | При входе в бэкэнд-трек (решение PO 2026-12-11, M8-M10): внедрить токен-лог middleware GigaChat (`GIGACHAT_LOG_TOKENS=true`; строки `source=Backend` в `logs/token-consumption.csv`) с полями kb_cache/context_bytes для диагностики; включить M8-M10 в расчёт `calculate-token-metrics.ps1`. Отслеживается как `TD-14` | `src/backend` (трек) | Data-Engineer (45) + Implementer (40) | Первый рабочий коммит на ветке `src/backend` (совместно с PLAN-TRIGGER-01) |

**Правило закрытия:** выполненные строки переносятся в `90-retrospective.md` (findings), из таблицы удаляются; незакрытые к концу спринта — эскалация L2 (Planner + Architect).

## Данные Sprint 0–21 / RICE / IMPLEMENTATION-PLAN

> **Данные Sprint 0–21/RICE/IMPLEMENTATION-PLAN — артефакт в репозитории, не тело файла.** Полный спринт-бэклог: `Sprints.md`. RICE-методика: `Fazy/0-Analiz/03-Sprint-Plan-and-RICE.md`. Sprint 17-19 план: `SPRINT-IMPLEMENTATION-PLAN.md`.

---

**Владелец:** PM Agent (Planner)
**Связанные файлы:** `00-project.md`, `10-roles.md`, `20-scope.md`, `40-workflow.md`, `70-techdebt.md`, `80-escalation.md`

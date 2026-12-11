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

## Данные Sprint 0–21 / RICE / IMPLEMENTATION-PLAN

> **Данные Sprint 0–21/RICE/IMPLEMENTATION-PLAN — артефакт в репозитории, не тело файла.** Полный спринт-бэклог: `Sprints.md`. RICE-методика: `Fazy/0-Analiz/03-Sprint-Plan-and-RICE.md`. Sprint 17-19 план: `SPRINT-IMPLEMENTATION-PLAN.md`.

---

**Владелец:** PM Agent (Planner)
**Связанные файлы:** `00-project.md`, `10-roles.md`, `20-scope.md`, `40-workflow.md`, `70-techdebt.md`, `80-escalation.md`

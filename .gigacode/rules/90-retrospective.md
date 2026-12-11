# 90 — Retrospective: ретроспектива спринта и улучшение процессов

**Дата создания:** 2026-12-11 (Session 2612111)
**Источник:** `Multiagentnaya-komanda/retrospective-sprint-1.md` (Sprint 1), `RETROSPECTIVE-PHASE2.md`.

---

## Гейт: три вопроса ретро

> **Гейт 90.1:** Ретроспектива спринта начинается с трёх вопросов:
> 1. **Что пошло не так?** (findings, P0/P1 issues, root causes)
> 2. **Что пошло хорошо?** (successes, patterns to repeat)
> 3. **Что изменим в следующем спринте?** (action items, owners, deadlines)

## Гейт: изменение правила

> **Гейт 90.2:** Изменение правила = обновление `rules/` + `why/`. Ни одно правило не меняется без записи в `docs/why/<имя-файла>.md` с объяснением причины.

## Гейт: сверка семи целей раз в три спринта

> **Гейт 90.3:** Раз в три спринта Process-Owner запускает сверку семи целей проекта:
> 1. Автономность реализации (планирование, спринты, задачи)
> 2. Матрица эскалации (L1/L2/L3, SLA)
> 3. Качество кода (Quality Gate, coverage, code review)
> 4. Эффективность токенов (GigaCode token budget)
> 5. Минимизация трафика (локальный репозиторий vs GigaCode)
> 6. Документирование (заменяемость команды/модели)
> 7. (Дополнительная из 00-project.md)
> Результат — запись в `90-retrospective.md` + эскалация в `80-escalation.md` если цель < 80%.

## Процесс ретроспективы

1. **Code Review** — 4 агента-валидатора (Backend, iOS, Android, DevOps) ревью артефактов спринта.
2. **Root Cause Analysis** — топ-3 корневые причины проблем.
3. **Circle Mapping** — Circle of Control (решить сейчас) vs Circle of Concern (архитектура/процессы).
4. **Retro Findings** — проблемы из Control → задачи для следующего спринта.
5. **Tech Debt Migration** — deferred tasks + retro findings → бэклог следующего спринта.
6. **Priority Assignment** — P0 blocking → P1 high → P2 medium → P3 low.
7. **Documentation** — обновление `30-planning.md` и `PROJECT-CHECKPOINT.md`.

---

## Финализация сессии

> **Гейт 90.4:** При завершении сессии (по триггеру RULE-3) AI-агент ДОЛЖЕН выполнить финализацию: коммиты по правилам, актуализация плана и техдолга, индексация.

### Порядок финализации

1. **Коммиты по правилам**
   - Проверить что все изменения зафиксированы: `git status`
   - Сгруппировать изменения по категориям (rules/, docs/, src/, scripts/)
   - Создать логичные коммиты с описательными сообщениями
   - Формат: `type(scope): description` (feat, chore, fix, docs, refactor)

2. **Актуализация плана**
   - Обновить `30-planning.md`: статус спринта, выполненные задачи
   - Обновить `20-scope.md`: статус gaps (OPEN → CLOSED)
   - Обновить `70-techdebt.md`: статус TD-XXX (OPEN → CLOSED)

3. **Актуализация техдолга**
   - Проверить `70-techdebt.md`: пересчитать SP-остаток
   - Обновить статусы TD-задач
   - Переназначить спринты если нужно

4. **Индексация**
   - Обновить `PROJECT-CHECKPOINT.md`: HEAD, сессия, статус
   - Добавить сессию в историю изменений
   - Запустить парсер метрик: `pwsh -File scripts/parse-gigacode-to-csv.ps1`
   - Запустить расчёт метрик: `pwsh -File scripts/calculate-token-metrics.ps1`
   - Зафиксировать метрики в чекпоинте

5. **Бэкап**
   - Создать бэкап чекпоинта: `pwsh -File scripts/create-checkpoint-backup.ps1`

6. **Финальный коммит**
   - `git add . && git commit -m "chore(checkpoint): Session {N} — финализация"`
   - Показать пользователю: HEAD, версия чекпоинта, статус сессии

---

**Владелец:** Process-Owner (PM Agent)
**Связанные файлы:** `00-project.md`, `10-roles.md`, `30-planning.md`, `40-workflow.md`, `70-techdebt.md`, `80-escalation.md`

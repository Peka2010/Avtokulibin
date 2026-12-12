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

### Порядок финализации (B-BUG-54 fix, 2026-12-11 — согласован с RULE-3 §3.1)

1. **Коммиты по правилам** (контентные)
   - Проверить что все изменения зафиксированы: `git status`
   - Сгруппировать изменения по категориям (rules/, docs/, src/, scripts/) и создать логичные коммиты
   - Формат: `type(scope): description` (feat, chore, fix, docs, refactor)

2. **Актуализация плана**
   - Обновить `30-planning.md`: статус спринта, выполненные задачи
   - Обновить `20-scope.md`: статус gaps (OPEN → CLOSED)
   - Обновить `70-techdebt.md`: статус TD-XXX (OPEN → CLOSED)

3. **Актуализация техдолга**
   - Проверить `70-techdebt.md`: пересчитать SP-остаток
   - Обновить статусы TD-задач
   - Переназначить спринты если нужно

4. **Метрики и бэкап — контентные коммиты ДО коммита чекпоинта**
   - Парсер метрик: `pwsh -File scripts/parse-gigacode-to-csv.ps1`
   - Расчёт метрик: `pwsh -File scripts/calculate-token-metrics.ps1`
   - Бэкап чекпоинта: `pwsh -File scripts/create-checkpoint-backup.ps1`
   - Коммиты: `chore(metrics)`, `chore(backup)`

5. **Индексация — anchor HEAD**
   - Определить anchor: `git log -1 --oneline` (tip после шага 4)
   - Обновить `PROJECT-CHECKPOINT.md`: HEAD = anchor (последний контентный коммит), сессия, статус, метрики; буллит сессии ≤2 строк в окне 5 сессий
   - Строку истории добавить в `docs/archive/checkpoint-history.md`; подробности — в `docs/sessions/session-{N}.md`

6. **Финальный коммит чекпоинта + тег-якорь**
   - `git add PROJECT-CHECKPOINT.md && git commit -m "chore(checkpoint): Session {N} — финализация"`
   - `git tag -a session-{N}-final -m "Session {N} FINAL"` — тег на коммит финализации, новых коммитов не создаёт
   - `git push origin <ветка> --follow-tags`
   - ⛔ Коммиты после этого шага запрещены (кроме тегов) — RULE-3 §3.1, вариант C
   - Показать пользователю: anchor HEAD, тег, версия чекпоинта, статус сессии

---

## Findings — Session 85 (2026-12-12, финализация)

- **PLAN-TASK-01 закрыт:** «Итого» в `20-scope.md` пересчитана по факту таблицы (33 gaps: 14 CLOSED / 19 PENDING, 151 SP) при внесении G-26…G-34 (S84); строка удалена из таблицы `30-planning.md` (правило закрытия 30-planning).
- **Зоны плана RN-миграции исполнены в S85:** 3 (`8fac7bc`, `f008324`), 4 (`282e397`), 5 (`3cf4b35`), 5I (`b89aa45`), 5I-C+7 (`feb2ede`). Остаток: зона 6 (BLOCKED — команда 0.3), зона 8 (этот чекпоинт), зона 9 (финальный grep-аудит на финализации).
- **B-BUG-54 → VERIFIED** (два прогона синхронности: S84, S85); статус обновлён в `60-defects.md`.
- **Гейты открыты:** 0.3 (specs-ветка), 0.5 (G-23/G-24 PENDING — в `20-scope.md` обе ⏳ PENDING, факт подтверждён), 0.8 (ADR-015 Accepted + бюджет L3-9).
- **Метрики:** строка S84 появится в jsonl после закрытия окна (прецедент S83→S84); S85 — пересчёт на старте S86.

---

**Владелец:** Process-Owner (PM Agent)
**Связанные файлы:** `00-project.md`, `10-roles.md`, `30-planning.md`, `40-workflow.md`, `70-techdebt.md`, `80-escalation.md`

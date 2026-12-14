# 30 — Planning: порядок планирования

**Дата создания:** 2026-12-11 (Session 2612111)
**Дата обновления:** 2026-12-14 (Session 88, E3 — §Ворота спринта из legacy РЕГЛАМЕНТa §8 и §Трек SDD v2.0.0)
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
| PLAN-TRIGGER-01 | Триггер | При входе в бэкэнд-трек: сверить фактический состав `src/backend` в коммите `8658f1a` (сообщение: «171 files, 4.2M»; дерево: **118 файлов**); расхождение зафиксировать в разделе `src/backend` файла `PROJECT-CHECKPOINT.md` и закрыть запись здесь | `origin/src/backend` | Implementer (40) + Reviewer (40) | Первый checkout / рабочий коммит на ветке `src/backend` |
| PLAN-TRIGGER-02 | Триггер | При входе в бэкэнд-трек (решение PO 2026-12-11, M8-M10): внедрить токен-лог middleware GigaChat (`GIGACHAT_LOG_TOKENS=true`; строки `source=Backend` в `logs/token-consumption.csv`) с полями kb_cache/context_bytes для диагностики; включить M8-M10 в расчёт `calculate-token-metrics.ps1`. Отслеживается как `TD-14` | `src/backend` (трек) | Data-Engineer (45) + Implementer (40) | Первый рабочий коммит на ветке `src/backend` (совместно с PLAN-TRIGGER-01) |

**Правило закрытия:** выполненные строки переносятся в `90-retrospective.md` (findings), из таблицы удаляются; незакрытые к концу спринта — эскалация L2 (Planner + Architect).

> **Примечание 2026-12-12 (Session 85):** PLAN-TASK-01 закрыт и перенесён в `90-retrospective.md` (Гейт 90.4, правило закрытия 30-planning).

## Спринт-трек 23–25: RN-миграция + инфраструктура (Session 84, v1.9)

> Основание: ADR-014 (RN+Expo, Accepted), ADR-015 (инфраструктура, Proposed — до гейта 0.8), gaps G-26…G-34 (`20-scope.md`), L3-6…L3-9. Sprint 22 без изменений (TD 15 SP). Ёмкость 25–30 SP, доля TD/Infra 20–40% (RULE-8). План-график: `.gigacode/plans/1797073988139-tidy-moon.plan.md`.

### Sprint 23 — Backend TD (19 SP, без изменений) + инфраструктурный хвост (11 SP) + TD-17/TD-18 (3 SP, Session 86)

| Задача | Owner | SP | Зависимости / AC |
|--------|-------|:--:|------------------|
| TD-05, TD-08, TD-10, TD-11, TD-14, TD-15, TD-16 + TD-17 (хук RULE-5), TD-18 (ревизия индекса) + Backend Tests (12 SP) | Implementer / Tester / Data-Engineer / SRE (TD-16, TD-17) | 25 | TD-14 выполняется на dev-среде (после G-30); TD-16 — ADR-016 (учёт токенов); TD-17 — `00-project.md` RULE-5 Level-1 |
| G-30 dev-среда cloud.ru (PG+pgvector, Redis, S3) | SRE-Engineer (45) | 8 | до TD-14; доступ из Windows-машины |
| G-34 реестр секретов/доступов, маршрутизация ресурсов | SRE-Engineer + Security | 3 | при превышении ёмкости → перенос в Sprint 24 (фиксация carry-over) |

### Sprint 24 — Mobile RN Migration (21 SP)

| Задача | Owner | SP | AC (кратко) |
|--------|-------|:--:|-------------|
| G-31 EAS organization + build profiles + аккаунты сторов | Release-Manager (45) + SRE | 3 | `eas build --profile development` успешно; keystore/APNs в EAS credentials |
| G-26 RN scaffold `src/mobile-rn` (Expo init, expo-router, auth skeleton) | RN-Frontend (AGENT-RN-018) | 5 | запуск на Android-эмуляторе Windows; линт pass |
| G-27 RN api-client + SSE-клиент | RN-Frontend + Architect | 5 | chunk types по ADR-013; retry/backoff; Jest ≥ 80% модуля |
| G-28 Экраны auth / garage / diagnosis на RN | RN-Frontend + Tester | 8 | по shared-spec + оверрайдам ios/android; Jest ≥ 80% |
| G-29 EAS Build/Submit конвейер + store-listing | RN-Frontend + Release-Manager | 3 | internal testflight / closed track Play |

> Содержание Sprint 24 по исходному плану (E-4) → **Sprint 25** (L3-6).

### Sprint 25+ — E-4 + прод-контур (16 SP infra)

| Задача | Owner | SP |
|--------|-------|:--:|
| G-32 stage-среда: деплой из GitVerse CI, анонимизированные данные, контур e2e (Maestro/Playwright/k6) | SRE + Tester | 5 |
| G-33 prod-среда: HA (ADR-006/008), TLS (ADR-009), мониторинг, бэкапы/DR | SRE-Engineer | 8 |
| E-4 (перенесённое содержание Sprint 24) | по исходному плану | — |

**Правила трека:** задачи > 8 SP не дробить здесь — декомпозиция на шаге 1 цикла `40-workflow` при открытии спринта; статусы gaps ведёт `20-scope.md`; при срыве G-30/G-31 — эскалация L2 (Planner + Architect), при срыве срока контракта cloud.ru — L3 (бюджет/сроки).

## Данные Sprint 0–21 / RICE / IMPLEMENTATION-PLAN

> **Данные Sprint 0–21/RICE/IMPLEMENTATION-PLAN — артефакт в репозитории, не тело файла.** Полный спринт-бэклог: `Sprints.md`. RICE-методика: `Fazy/0-Analiz/03-Sprint-Plan-and-RICE.md`. Sprint 17-19 план: `SPRINT-IMPLEMENTATION-PLAN.md`.

---

## Ворота спринта (перенос из legacy `REGLAMENT-RABOTY-KOMANDY.md` §8, этап E3)

| Ворота | Условие выхода | Кто подтверждает | Артефакт |
|---|---|---|---|
| Planning → Execution | ёмкость 25–30 SP; доля TD/Infra 20–40% (RULE-8); у каждой задачи owner + priority + AC + ссылка на спеку; `docs/agent-queue/backlog/` заполнен | Planner (30) | коммит плана (`30-planning.md`) |
| Execution → Review | по каждой задаче есть коммит с ID; CI зелёный; Grade ≥ `good` | Implementer / CI | check-run, `docs/agent-runs/` |
| Review → Testing | ревью пройдено без самоаппрува (правило «автор ≠ ревьюер», `13-runtime.md` §13.8) | Reviewer (40) | PR-review |
| Testing → Done | coverage ≥ 80%, стыки (RN↔backend, web↔backend) проверены, DoD из `20-scope.md` | Tester (50) | coverage-отчёт |
| Done → Retro | статусы gaps/TD обновлены; findings > 0 ⇒ заведены задачи | Process-Owner (90) | `20-scope.md`, `70-techdebt.md` |
| Retro → Planning | каждый finding имеет задачу (гейт 90.5); переносы зафиксированы как carry-over | Process-Owner (90) | этот файл |

## Трек SDD v2.0.0 (этапы E0…E9, Session 88)

> План-график: `.gigacode/plans/1797234206603-glowing-moon.plan.md`. Носители нового яруса: `.gigacode/framework.md`, `13-runtime.md`, `14-reglament.md`. Ёмкость трека ≈ 39 SP — размещение ниже требует решения PO по коллизии с RN-блоком (L3-10).

| Этап | SP | Владелец | Спринт | Статус |
|---|:--:|---|---|---|
| E0 пре-флайт (тег `pre-sdd-v2`, реестр переноса, B-BUG-57) | 2 | Process-Owner | 23 | ✅ `3fbaff9` |
| E1 перенос профилей 001–012 + легаси-документов | 3 | Architect | 23 | ✅ `c06f5c2` |
| E2 framework.md + 13-runtime + 14-reglament + ADR-017…021 + why | 5 | Architect + Process-Owner | 23 | ✅ `19d4331` |
| E3 правки правил 00…90 | 6 | Process-Owner | 23–24 | 🟡 выполняется (`f6b449c`, `2db0e7b`, `20fb570`, …) |
| E4 `specs/` в main + `specs/changes/` + open-spec v1.2.0 + README | 5 | Architect + RN-Frontend | 24 | ⏳ команда PO (L3-13) |
| E5 CI: пайплайны + self-hosted runner + секреты (G-35, G-36, TD-20) | 8 | SRE + Release-Manager | 24–25 | ⏳ блокер: гейт 0.8 (L3-9) |
| E6 зеркало + S3, untrack `backups/`, финализация без рабочего дерева (G-37, TD-21) | 3 | SRE + Process-Owner | 24–25 | ⏳ команда PO (L3-12) |
| E7 DaT легаси после верификации (ADR-021) | 2 | Process-Owner | 25 | ⏳ команда PO (L3-11) |
| E8 метрики headless (TD-16, M11–M14) | 3 | Process-Owner + Data-Engineer | 24 | ⏳ после E5 |
| E9 валидация, ретро, финализация | 2 | Process-Owner + Tester | 25 | ⏳ |

Правила трека: задачи E-серии не создают gaps сверх заведённых (G-35…G-37); срыв E5 из-за отсутствия бюджета ⇒ эскалация L3-9; срыв E4/E6/E7 без команды PO ⇒ работы не выполняются (RULE-15.2).

---

**Владелец:** PM Agent (Planner)
**Связанные файлы:** `00-project.md`, `10-roles.md`, `13-runtime.md`, `14-reglament.md`, `20-scope.md`, `40-workflow.md`, `70-techdebt.md`, `80-escalation.md`, `.gigacode/framework.md`, `ADR-INDEX.md` (ADR-014/015/017…021)

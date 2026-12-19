# 30 — Planning: порядок планирования

**Дата создания:** 2026-12-11 (Session 2612111)
**Дата обновления:** 2026-12-17 (Session 91 — **L3-18 / ADR-023**: в §Sprint 25–26 добавлены G-43 (dev-ВМ удалённого рабочего места, 5 SP) и G-44 (DNS/TLS доменов, 3 SP), пересчёт ёмкости: 48 SP → G-33 и часть G-44 на Sprint 27; ранее в тот же день — закрытие G-39 (L3-17)) · 2026-12-15 (Session 89 — L3-10 исполнено: RN-блок остаётся в Sprint 24, хвост SDD v2.0.0 (E5/E6/E8/E9) перенесён в Sprint 25–26; статусы E3/E4/E7 приведены к факту `80-escalation.md`; заведён §Трек SDD v2.1.0 — навигация и индексы) · 2026-12-14 (Session 88, E3 — §Ворота спринта из legacy РЕГЛАМЕНТa §8 и §Трек SDD v2.0.0)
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
| PLAN-TRIGGER-03 | Напоминание | При каждой новой сессии **после 15.01.2027** напомнить PO о решении по подписке cloud.ru (L3-19): разблокировка квот ВМ/managed-PG, возврат G-43/G-36/VKS в план | `PROJECT-CHECKPOINT.md`, `80-escalation.md` (L3-19) | Process-Owner (90) | Старт сессии с датой ≥ 2027-01-16 |

**Правило закрытия:** выполненные строки переносятся в `90-retrospective.md` (findings), из таблицы удаляются; незакрытые к концу спринта — эскалация L2 (Planner + Architect).

> **Примечание 2026-12-12 (Session 85):** PLAN-TASK-01 закрыт и перенесён в `90-retrospective.md` (Гейт 90.4, правило закрытия 30-planning).

## Спринт-трек 23–25: RN-миграция + инфраструктура (Session 84, v1.9)

> Основание: ADR-014 (RN+Expo, Accepted), ADR-015 (инфраструктура, Proposed — см. L3-9 и gap G-39), gaps G-26…G-34 (`20-scope.md`), L3-6…L3-9. Sprint 22 без изменений (TD 15 SP). Ёмкость 25–30 SP, доля TD/Infra 20–40% (RULE-8). План-график: `.gigacode/plans/1797073988139-tidy-moon.plan.md`.
>
> **Размещение по спринтам — решение Human PO 2026-12-15 (L3-10):** RN-блок (21 SP) **не сдвигается** и остаётся в Sprint 24; хвост плана SDD v2.0.0 (E5, E6, E8, E9 ≈ 16 SP) перенесён в Sprint 25–26 как carry-over (секция §Sprint 25–26 ниже).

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

> Содержание Sprint 24 по исходному плану (E-4) → **Sprint 25** (L3-6). Решение PO 2026-12-15: объём Sprint 24 (G-31, G-26…G-29) остаётся без изменений; G-31 — блокер старта блока (аккаунты/EAS открывает PO).

### Sprint 25+ — E-4 + прод-контур (16 SP infra)

| Задача | Owner | SP |
|--------|-------|:--:|
| G-32 stage-среда: деплой из GitVerse CI, анонимизированные данные, контур e2e (Maestro/Playwright/k6) | SRE + Tester | 5 |
| G-33 prod-среда: HA (ADR-006/008), TLS (ADR-009), мониторинг, бэкапы/DR | SRE-Engineer | 8 |
| E-4 (перенесённое содержание Sprint 24) | по исходному плану | — |

**Правила трека:** задачи > 8 SP не дробить здесь — декомпозиция на шаге 1 цикла `40-workflow` при открытии спринта; статусы gaps ведёт `20-scope.md`; при срыве G-30/G-31 — эскалация L2 (Planner + Architect), при срыве срока контракта cloud.ru — L3 (бюджет/сроки).

### Sprint 25–26 — carry-over хвоста SDD v2.0.0 (решение PO 2026-12-15, L3-10)

| Задача | Owner | SP | Спринт | Примечание |
|--------|-------|:--:|:------:|------------|
| E5 CI: пайплайны + секреты + деплой dev/stage (G-35, TD-20) | SRE + Release-Manager | 5 | 25 | **по L3-17 блокер снят: облачные раннеры GitVerse, без ожидания G-36**; bootstrap self-hosted раннера вынесен в G-36 (5 SP, позже — доступ внутрь VPC и `mirror-backup`) |
| G-40 монорепо: перенос кода из трек-веток в `main`, ветвление `develop`/`main`, фильтры CI по путям, вывод `src/backend/.env` из индекса | Architect + SRE + Planner | 5 | 25 | носитель `infrastructure/DEPLOYMENT-ARCHITECTURE.md` §2.1–2.2; правка RULE-1 внесена (L3-17); перемещение/удаление файлов — остановочная точка RULE-15.2 |
| G-41 S3-контур артефактов CI (бакет, шаг выгрузки, URL для QA) | SRE-Engineer (45) | 3 | 25 | создание бакета — платная операция, команда PO; подменяет `actions/upload-artifact` там, где его нет |
| G-42 OTA-каналы (`eas update`) + RuStore в релизном контуре | RN-Frontend + Release-Manager | 3 | 24–25 | после G-31 (EAS organization); дополняет AC G-29 |
| G-43 dev-ВМ удалённого рабочего места (ADR-023, JetBrains Gateway по SSH) | SRE-Engineer (45) + Human PO (создание ВМ) | 5 | **отложено 18.12** | 🔴 **блокер уровня подписки:** квоты проекта на ВМ = 0 (диски 0 ГБ, vCPU/RAM исчерпаны при пустом проекте), Dedicated→Shared/Balanced недоступен, заявка на увеличение отклонена support-ом; возврат в план — по решению PO (L3-19); до него тяжёлые работы идут на облачных CI-раннерах (L3-17), а не локально **L3-18**: класс/бюджет и создание ВМ — только PO (L3-9, RULE-15.2); первый шаг — машинная проверка плагина GigaCode в remote-бэкенде и ведения учёта токенов (иначе повторяется B-BUG-55); пины образа — как у G-36 |
| G-44 DNS и TLS для купленных доменов `antropych.ru` / `antropych.online` | SRE-Engineer (45) + Human PO (регистратор) | 3 | 25–26 | домены куплены, но **не подключены** (инвентарь: DNS-зон нет); делегирование и продление — только PO; схема имён и TLS — в `infrastructure/DEPLOYMENT-ARCHITECTURE.md` §2.3/§7.1 |
| E6 зеркало + S3, финализация без рабочего дерева (G-37, TD-21) | SRE + Process-Owner | 3 | 25–26 | **по L3-17: job `mirror-backup` исполняется в CI на облачном раннере, без ожидания G-36**; бакет `antropych-mirror` создан PO 17.12 (рекомендованный класс хранения — «Однозонный»); сам прогон `-ToS3`/`-Restore` отлён указанием PO (A7b — последним); **`untrack backups/` не исполняется** (команда PO по L3-12 не выдана) |
| E8 метрики headless (TD-16, M11–M14) | Process-Owner + Data-Engineer | 3 | 26 | после E5 |
| E9 валидация, ретро, финализация трека SDD v2.0.0 | Process-Owner + Tester | 2 | 26 | после E5/E6/E8 |

Итого carry-over SDD v2.0.0: **13 SP** (E5 5 + E6 3 + E8 3 + E9 2) + **контур-трек L3-17: 11 SP** (G-40 5, G-41 3, G-42 3) + **контур L3-18: 8 SP** (G-43 5, G-44 3) = **32 SP** в Sprint 25–26. Ёмкость Sprint 25 = G-32 (5) + G-33 (8) + новые 11 → **суммарно 48 SP против 25–30: G-33 (8 SP) перенесён на Sprint 27, G-44 частично (TLS/дашборды) — тоже на 27**, фиксация carry-over обязательна (RULE-8); доля TD/Infra сохраняется в коридоре 20–40%. Sprint 26 открывается под процессный трек (см. §Трек SDD v2.1.0 выше).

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

> План-график: `.gigacode/plans/1797234206603-glowing-moon.plan.md`. Носители нового яруса: `.gigacode/framework.md`, `13-runtime.md`, `14-reglament.md`. Ёмкость трека ≈ 39 SP. **Размещение утверждено PO 2026-12-15 (L3-10):** E0–E4 и E7 закрыты в Sprint 23–24, хвост E5/E6/E8/E9 → Sprint 25–26 (см. §Sprint 25–26 выше).

| Этап | SP | Владелец | Спринт | Статус |
|---|:--:|---|---|---|
| E0 пре-флайт (тег `pre-sdd-v2`, реестр переноса, B-BUG-57) | 2 | Process-Owner | 23 | ✅ `3fbaff9` |
| E1 перенос профилей 001–012 + легаси-документов | 3 | Architect | 23 | ✅ `c06f5c2` |
| E2 framework.md + 13-runtime + 14-reglament + ADR-017…021 + why | 5 | Architect + Process-Owner | 23 | ✅ `19d4331` |
| E3 правки правил 00…90 | 6 | Process-Owner | 23–24 | ✅ исполнено (Session 88; `f6b449c`, `2db0e7b`, `20fb570`, …) |
| E4 `specs/` в main + `specs/changes/` + open-spec v1.2.0 + README | 5 | Architect + RN-Frontend | 24 | ✅ исполнено 2026-12-14 (L3-13; 46 путей в `main`, `open-spec.json` v1.2.0) |
| E5 CI: пайплайны + секреты + деплой dev/stage (G-35, TD-20; bootstrap раннера вынесен в G-36) | 5 | SRE + Release-Manager | 25 | ⏳ carry-over (L3-10); **блокер снят решением PO 2026-12-17 (L3-17): облачные раннеры GitVerse, self-hosted позже — G-36 теряет статус блокера E5/Z7** |
| E6 зеркало + S3, финализация без рабочего дерева (G-37, TD-21) | 3 | SRE + Process-Owner | 25–26 | ⏳ carry-over; **по L3-17 `mirror-backup` — в CI на облачном раннере, не ждёт G-36**; бакет `antropych-mirror` есть (17.12), прогон отложен (A7b); **untrack `backups/` вынесен из объёма** (команда PO по L3-12 не выдана) |
| E7 DaT легаси после верификации (ADR-021) | 2 | Process-Owner | 25 | ✅ исполнено 2026-12-14 (L3-11; гейт `verify-legacy-archive.ps1 -PostDat` → 80/80) |
| E8 метрики headless (TD-16, M11–M14) | 3 | Process-Owner + Data-Engineer | 26 | ⏳ carry-over после E5 |
| E9 валидация, ретро, финализация | 2 | Process-Owner + Tester | 26 | ⏳ carry-over |

Правила трека: задачи E-серии не создают gaps сверх заведённых (G-35…G-37, с 2026-12-15 — также G-39); срыв E5 ⇒ эскалация L2 (раннер/инфраструктура), финансовая часть — L3-9/P10 только за PO; срыв E6 без команды PO ⇒ работы не выполняются (RULE-15.2).

## Трек SDD v2.1.0: навигация и индексы (этапы Z1…Z8, Session 89)

> План-график: `.gigacode/plans/1797319661290-swift-lagoon.plan.md`. Основание — ревизия индексации и навигации 2026-12-15 (`docs/sessions/session-89.md`). Носители: хаб `NAVIGACIYA.md`, валидатор `scripts/audit-rules-pointers.ps1`, CI-гейт `nav-audit`. Реестры: gap **G-38** (`20-scope.md`), **TD-22** (`70-techdebt.md`), задачи `PLAN-Z1…PLAN-Z8` (`docs/agent-queue/`). Ёмкость 19 SP: ядро Z1–Z5 (13 SP) — Sprint 26, хвост Z6–Z8 (6 SP) — Sprint 27.
> Предпосылки (решение PO 2026-12-15): Z1–Z6 не ждут бюджета и не блокированы L3-10/L3-12; Z7 исполняется только после появления self-hosted раннера (G-36 в рамках проекта `G-39`); Z6 — остановочная точка RULE-15.2 (команда PO на перемещение live-файлов).

| Этап | SP | Владелец | Спринт | Статус |
|---|:--:|---|---|---|
| Z1 регистрация трека в реестрах и очереди | 1 | Planner + Process-Owner | 26 | ✅ `8661db5` (+ `e78a487` статусы навигаторов) |
| Z2 валидатор `scripts/audit-rules-pointers.ps1` + baseline указателей | 3 | SRE-Engineer + Process-Owner | 26 | ✅ `b05a2e1` (Session 89; baseline `docs/archive/reorg-2026-12/pointers-baseline-2026-12.md`: dangling=3) |
| Z3 хаб `NAVIGACIYA.md` + перенос ценности трёх навигаторов | 5 | Process-Owner + Architect | 26 | ✅ (Session 89; `hub=ok`, `carrier-maps=1`; попутно **B-BUG-58** — просроченный `-SpecsRoot`) |
| Z4 правки RULE-7 / `framework.md` (process 2.1.0) / `12-binding.md` / `50-testing.md` / `README.md` | 3 | Process-Owner | 26 | ✅ (Session 89; гейт `-Hub -Dup -FailOnLiveDangling`: **dangling=0**, hub=ok, carrier-maps=1) |
| Z5 `docs/why/unified-navigation-hub.md` + ADR-022 | 1 | Process-Owner + Architect | 26 | ✅ (Session 89; ADR-022 принято, счётчик индекса 22) |
| Z6 перенос навигаторов в `docs/archive/legacy/navigators-2026-11/` + гейт полноты | 2 | Process-Owner | 26–27 | ✅ `480c0d6` (Session 89; команда PO выдана, `-Navigators` → 3/3 sha256 OK, `-PostDat` → 83/83) |
| Z7 CI-гейт `nav-audit` в `spec-validate` | 2 | SRE-Engineer | 27 | ⏳ блокер: раннер G-36 (E5) |
| Z8 закрытие: реестры, ретро, чекпоинт | 2 | Process-Owner | 27 | ⏳ |

Правила трека: новый носитель нормы один — `NAVIGACIYA.md` как навигация; карту «где живёт информация» продолжает давать RULE-7 (`00-project.md`), хаб обязан с ней сверяться (гейт `-Dup`). Исторические live-документы (`PROJECT-AUDIT-*`, `BLOCKERS-*`, `GAP-FIX-PLAN-*`, `session-83.md` и др.) не правятся — они в allowlist валидатора. Пороги `50-testing.md` и DoD `20-scope.md` не меняются (L3-3 не задействован); TD-19 сокращена до правок текстов и зависит от Z2 (валидатор один — в TD-22).

---

**Владелец:** PM Agent (Planner)
**Связанные файлы:** `00-project.md`, `10-roles.md`, `13-runtime.md`, `14-reglament.md`, `20-scope.md`, `40-workflow.md`, `70-techdebt.md`, `80-escalation.md`, `.gigacode/framework.md`, `ADR-INDEX.md` (ADR-014/015/017…021)

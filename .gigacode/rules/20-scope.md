# 20 — Scope: gaps, user stories, приоритеты, критерии готово

**Дата создания:** 2026-12-11 (Session 2612111)
**Дата обновления:** 2026-12-17 (Session 91 — **G-39 → CLOSED** по решению PO (L3-17); новые **G-43** (удалённое рабочее место, ADR-023/L3-18) и **G-44** (домены `antropych.ru`/`antropych.online` не подключены); ранее в тот же день — **L3-17**: носитель `infrastructure/DEPLOYMENT-ARCHITECTURE.md`, ADR-015 → Accepted условно, G-40…G-42, G-36 теряет блокер E5, G-37 — job `mirror-backup` в CI, бакет `antropych-mirror`) · 2026-12-15 (Session 89 — L3-10: перенос хвоста SDD на Sprint 25–26; новые gaps **G-38** (трек SDD v2.1.0, навигация) и **G-39** (проект архитектуры развёртывания); L3-12: untrack `backups/` — команда не выдана) · 2026-12-14 (Session 88, E3 — добавлены G-35…G-37: реестр задач, self-hosted runner, режим зеркала; ADR-018…ADR-020)
**Источник:** `GAP-FIX-PLAN-v1.0.md` (24 gaps), `Fazy/0-Analiz/02-User-Stories-Backlog.md` (User Stories). Спринтовый бэклог перенесён в `30-planning.md` (коммитится, ведёт Planner).

---

## Gaps (разрывы аудита)

| ID | Разрыв | Severity | SP | Статус |
|----|--------|----------|:--:|:------:|
| G-01 | State machine: spec 4 vs DB 7 states | 🔴 CRITICAL | 3 | ✅ CLOSED |
| G-02 | Cart API: frontend 4 endpoints без бэкенда | 🔴 CRITICAL | 5 | ✅ CLOSED |
| G-03 | `is_primary` missing from migration | 🔴 CRITICAL | 5 | ✅ CLOSED |
| G-05 | Techcard review modal (S-52) missing | 🔴 CRITICAL | 5 | ✅ CLOSED |
| G-06 | DOCX download button (S-53) not wired | 🔴 CRITICAL | 3 | ✅ CLOSED |
| G-07 | `service_prices` table missing | 🔴 CRITICAL | 5 | ✅ CLOSED |
| G-08 | OAuth (Google/Apple) missing | 🔴 CRITICAL | 5 | ✅ CLOSED |
| G-09 | Diagnosis follow-up/regenerate missing | 🔴 CRITICAL | 5 | ✅ CLOSED |
| G-10 | Support button [⚙️] on 2/22 screens | 🔴 CRITICAL | 5 | ✅ CLOSED |
| G-11 | Notification system not implemented | 🟡 HIGH | 8 | ⏳ PENDING |
| G-12 | Offline mode no backend support | 🟡 HIGH | 8 | ⏳ PENDING |
| G-13 | Analytics endpoints missing | 🟡 HIGH | 5 | ✅ CLOSED |
| G-14 | No backend tests for 4 routers | 🟡 HIGH | 8 | ⏳ PENDING |
| G-15 | Collection PATCH/restore missing | 🟡 HIGH | 3 | ✅ CLOSED |
| G-16 | Car set-primary not in spec | 🟡 HIGH | 2 | ✅ CLOSED |
| G-17 | RTM not linked to spec files | 🟡 HIGH | 2 | ✅ CLOSED |
| G-18 | KB Entry no approval workflow | 🟡 HIGH | 5 | ✅ CLOSED |
| G-19 | Part field names differ | 🟢 MEDIUM P1 | 2 | ⏳ PENDING |
| G-20 | Collection spec `auto_name` missing | 🟢 MEDIUM P1 | 2 | ⏳ PENDING |
| G-21 | Payment method enum differs | 🟢 MEDIUM P1 | 2 | ⏳ PENDING |
| G-22 | Techcard status: spec 2 vs migration 7 | 🟢 MEDIUM P2 | 2 | ⏳ PENDING |
| G-23 | Navigation: spec bottom tabs vs code sidebar | 🟢 MEDIUM P0 | 5 | ⏳ PENDING |
| G-24 | Symptom chips static vs dynamic (B-BUG-47) | 🟢 MEDIUM P0 | 5 | ⏳ PENDING |
| G-25 | JWT decoding duplicated across routers | 🟢 MEDIUM P2 | 3 | ⏳ PENDING |
| G-26 | RN scaffold в `src/mobile-rn` (Expo init, EAS project, auth+nav skeleton) | 🟡 HIGH | 5 | ⏳ PENDING (Sprint 24) |
| G-27 | RN api-client + SSE-клиент (ADR-013) | 🟡 HIGH | 5 | ⏳ PENDING (Sprint 24) |
| G-28 | Перенос экранов auth/garage/diagnosis на RN | 🟡 HIGH | 8 | ⏳ PENDING (Sprint 24) |
| G-29 | EAS Build/Submit конвейер + store-listing под RN | 🟢 MEDIUM | 3 | ⏳ PENDING (Sprint 24) |
| G-30 | Dev-среда cloud.ru (PG16+pgvector, Redis, S3) — разблокирует TD-14/интегри | 🟡 HIGH | 8 | ⏳ PENDING (Sprint 23) · **тест 19.12: managed PG блокирован квотой (`acquire_quota failed`)** |
| G-31 | EAS organization + build profiles + аккаунты сторов (блокирует G-26) | 🟡 HIGH | 3 | ⏳ PENDING (Sprint 24) |
| G-32 | Stage-среда: деплой из CI, анонимизированные данные, контур e2e | 🟡 HIGH | 5 | ⏳ PENDING (Sprint 24–25) |
| G-33 | Prod-среда: HA, TLS, мониторинг, бэкапы/DR | 🟡 HIGH | 8 | ⏳ PENDING (Sprint 25+) |
| G-34 | Интеграция разнородных ресурсов: реестр секретов/доступов, маршрутизация | 🟡 HIGH | 3 | ⏳ PENDING (Sprint 23–24) |
| G-35 | Реестр задач headless-агентов `docs/agent-queue/` + claim/release (носитель `13-runtime.md` §13.1, ADR-019) | 🟡 HIGH | 3 | 🟡 Частично (скелет, скрипты и 4 задачи — 2026-12-14; запуск джоб после G-36) |
| G-36 | Self-hosted runner в cloud.ru: bootstrap, образ, пины версий, подключение пайплайнов (ADR-018) | 🟡 HIGH | 5 | ⏳ PENDING (Sprint 25–26, решение PO 2026-12-15 / L3-10; **переклассифицирован L3-17 2026-12-17: больше не блокер E5/Z7 — CI стартует на облачных раннерах; self-hosted нужен для доступа внутрь VPC (приватные БД) и `mirror-backup`**; 🔴 18.12 — упирается в тот же блокер, что и G-43: **ВМ недоступна на текущем уровне подписки**, отложено до решения PO по тарифу) |
| G-37 | Режим зеркала: `scripts/mirror-sync.ps1`, bundle, выгрузка снапшотов в S3, untrack `backups/` (ADR-020) | 🟡 HIGH | 3 | 🟡 Частично (скрипт + цикл bundle→restore 2026-12-14; **untrack `backups/` — команда PO не выдана 2026-12-15**; **по L3-17 2026-12-17 job `mirror-backup` исполняется в CI на облачном раннере без ожидания G-36, бакет `antropych-mirror` создан PO 17.12 (класс хранения — «Однозонный» по предупреждению облака); сам прогон `-ToS3`/`-Restore` остаётся отложенным указанием PO (A7b — последним)**) |
| G-38 | Единый механизм индексации и навигации: хаб `NAVIGACIYA.md`, валидатор указателей `scripts/audit-rules-pointers.ps1`, CI-гейт `nav-audit`, вывод устаревших корневых навигаторов (`docs/archive/legacy/navigators-2026-11/PROJECT-INDEX.md`, `…/PROJECT-CONTEXT-HUB.md`, `…/CROSS-REFERENCE.md`) из live после переноса ценности — основание: ревизия 2026-12-15 (`docs/sessions/session-89.md`) | 🟡 HIGH | 19 | 🟡 Частично (Z1–Z6 исполнены 2026-12-15: хаб, валидатор + baseline, RULE-7/framework/50-testing/README, ADR-022, архив навигаторов; остаток Z7–Z8 — после G-36) |
| G-39 | Проект архитектуры развёртывания инфраструктуры: топология dev/stage/prod на cloud.ru, требования к self-hosted раннеру, сетевой контур и доступы, порядок запуска и откат — совместная работа PO + Architect/SRE (решение PO 2026-12-15 по L3-9) | 🟡 HIGH | 5 | ✅ **CLOSED 2026-12-17** (Session 91): носитель `infrastructure/DEPLOYMENT-ARCHITECTURE.md` утверждён PO (**L3-17**, ответы на вопросы 1–11); ADR-015 → **Accepted условно** (фолбэк §7.2 при неподтверждении приватного доступа Container Apps). Зона A (cloud.ru `evo`, инвентарь, S3, навыки, границы) ✅, зона B (RULE-16/L3-16) ✅, зона C ✅. Передано в другие разрывы: проверка приватного доступа и dev-ресурсы → G-30, стенд SLA/дашборды (Prometheus/Grafana + Sentry) → G-33, волна CI и артефакты → G-40/G-41 (Sprint 25) |
| G-40 | Миграция кода из трек-веток в монорепо `main` (`src/backend`, `src/web`, `src/mobile-rn`) + переход на ветвление `develop`→stage / `main`→prod и фильтры CI по путям; трек-ветки становятся снапшотами с тегами (как `specs` после E4) — основание: L3-17, ADR-024 (кандидат) | 🟡 HIGH | 5 | ⏳ PENDING (Sprint 25; требует команды PO на перенос/удаление из индекса — RULE-15.2) |
| G-41 | S3-контур артефактов CI: бакет (например `avtokulibin-artifacts`), шаг выгрузки в пайплайнах (coverage, junit, preview-APK), замена/подтверждение `actions/upload-artifact` в GitVerse, URL для QA — основание: L3-17, указание PO 2026-12-17 | 🟡 HIGH | 3 | ⏳ PENDING (Sprint 25; создание бакета — платная операция, команда PO) |
| G-42 | Релизный контур мобильного клиента: OTA-каналы `eas update` (dev/preview/production), публикация в **RuStore** наряду с Google Play / TestFlight, `--no-wait` и preview-APK в S3 для QA — основание: L3-17 (дополняет AC G-29) | 🟢 MEDIUM | 3 | ⏳ PENDING (Sprint 24–25, после G-31) |
| G-43 | Удалённое рабочее место в cloud.ru (ADR-023, решение PO L3-18): dev-ВМ + **JetBrains Gateway / Remote Development по SSH** — перенос агента GigaCode, рабочего дерева, тулчейнов, сборки/тестов и индексации на сервер; локальная машина = тонкий клиент + зеркало резерва (уточнение ADR-020) | 🟡 HIGH | 5 | 🔴 **Заблокировано квотами (проверено 2026-12-17):** ВМ/диски/floating IP в проекте пусты, но `org quotas` для ключа проекта = HTTP 403, `billing balance` требует `CLOUDRU_AGREEMENT_ID`; расход 01.12–17.12 = 2 370 ₽ (serverless + БЯМ) — подтверждено снимком карточки (18.12): остаток квоты дисков = **0 ГБ**, квота vCPU/RAM «исчерпана» при пустом проекте → лимиты выставлены в нуль; **переключение Dedicated→Shared/Balanced заблокировано уровнем подписки, заявка на увеличение отклонена support-ом («на данном уровне подписки квоты не расширяют»)**; детали — `infrastructure/CLOUDRU-INVENTORY.md` §4. **Вне Sprint 25: реализация невозможна до смены тарифа (решение PO, L3-9)**; класс ВМ и бюджет — PO, создание ВМ — платная операция по команде PO; первый шаг после разблокировки — машинная проверка работоспособности плагина в remote-бэкенде и ведения учёта токенов (иначе повторяется B-BUG-55); вариант «временно потестить без реестров» отклонён PO). **Решение PO 19.12: смена подписки отложена до 15.01.2027 (вендор отказал в квоте); внешний VPS отклонён. Напоминание при каждой сессии после 15.01.2027.** |
| G-44 | Домены и TLS: **куплены, но не подключены в cloud.ru** `antropych.ru` и `antropych.online` (указание PO 2026-12-17; инвентарь 16.12 — `dns list` пуст) — DNS-зона, делегирование у регистратора, схема имён (`api-<env>.antropych.ru`, статика/CDN, рабочее место), TLS-сертификаты (редакция ADR-009 в связке с ADR-025), контроль доступов регистратора | 🟡 HIGH | 3 | ⏳ PENDING (Sprint 25–26; делегирование и продление у регистратора — только PO; **решение PO 18.12: используются оба домена — `antropych.ru` основной для `api-<env>` и сайта, `antropych.online` — второй**) |

**Итого:** 43 gap (15 CLOSED, 25 PENDING, 3 IN PROGRESS — G-35, G-37, G-38), 205 SP total; закрыт **G-39** (проект архитектуры развёртывания, 2026-12-17, L3-17); **G-43 (удалённое рабочее место, ADR-023) и G-44 (домены и TLS) — по решению PO L3-18 от 2026-12-17**. Основание строк G-26…G-34: ADR-014/ADR-015 (L3-6…L3-9); основание G-35…G-37: ADR-019/ADR-018/ADR-020 (L3-10…L3-13, этап E3 плана SDD v2.0.0); основание G-38: ревизия индексации и навигации 2026-12-15 (трек SDD v2.1.0, план `.gigacode/plans/1797319661290-swift-lagoon.plan.md`); основание G-39: решение Human PO 2026-12-15 по L3-9 (архитектура инфраструктуры — совместный проект, бюджет вне задач агента); **основание G-40…G-42 и переклассификации G-36: решение Human PO 2026-12-17 L3-17, носитель `infrastructure/DEPLOYMENT-ARCHITECTURE.md`**; трек — `30-planning.md` §Sprint 23–25 + §Sprint 25–26 + §Трек SDD v2.0.0. Дата обновления 2026-12-17: Session 91 (зона C шаг 0 G-39 → интервью пройдено и закрыто, L3-17, новые G-40…G-42, G-36 без статуса блокера; G-39 → CLOSED, пересчёт «Итого»). (скрипт-сверка: `git grep -c -E "^\| G-[0-9]+ \|" -- .gigacode/rules/20-scope.md`).*

## User Stories (выборка EP-01)

| ID | Epic | Story | Sprint | Priority | Est |
|----|------|-------|--------|----------|:---:|
| US-01-01 | EP-01 | Текстовая диагностика | 3 | P0 | 5 sp |
| US-01-02 | EP-01 | Вероятности причин | 3 | P0 | 3 sp |
| US-01-03 | EP-01 | Уточняющие вопросы | 3 | P1 | 5 sp |

> **Полный бэклок User Stories:** `Fazy/0-Analiz/02-User-Stories-Backlog.md`

## Приоритеты

| Приоритет | Критерий | Пример |
|-----------|----------|--------|
| **P0** | Блокирует MVP, падение системы, потеря данных | B-BUG-47 (экран 3.2 не соответствует spec) |
| **P1** | Блокирует UX, основная функциональность неработает | B-BUG-41 (missing engine field) |
| **P2** | Ограничение UX, можно работать с workaround | B-BUG-14 (event listeners accumulate) |
| **P3** | Cosmetic, minor UX improvements | B-BUG-17 (no image/avatar placeholder) |

## Критерии "готово" (Definition of Done)

1. ✅ Код реализован по API-контракту (00-project.md)
2. ✅ Unit-тесты ≥ 80% coverage (50-testing.md)
3. ✅ Integration tests pass (мобильное↔веб↔бэкенд)
4. ✅ Code review approved (DEVELOPMENT-PROTOCOL.md §1.1)
5. ✅ Quality Gate grade ≥ `good` (07-Quality-Gate-Definition.md)
6. ✅ Обновлён 60-defects.md (баги закрыты)
7. ✅ Обновлён 70-techdebt.md (если были TD)

## Правило изменения скоупа

> **Скоуп меняет только владелец продукта (Human PO) через 80-escalation.md.** Ни Planner, ни Architect, ни Implementer не меняют скоуп без эскалации и утверждения Human PO. Изменение скоупа → обновление 20-scope.md + запись в 80-escalation.md.

---

**Владелец:** Product Owner (Human PO)
**Связанные файлы:** `00-project.md`, `30-planning.md`, `60-defects.md`, `80-escalation.md`

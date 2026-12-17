# НАВИГАЦИЯ — единый хаб информации проекта «АвтоКулибин»

**Дата создания:** 2026-12-15 (Session 89, трек SDD v2.1.0, зона Z3) · **Владелец:** Process-Owner (90)
**План-график:** `.gigacode/plans/1797319661290-swift-lagoon.plan.md` · **Основание:** `docs/sessions/session-89.md`
**Статус файла:** навигация, **не норма**. Единственный источник карты «где живёт информация» — RULE-7
в `.gigacode/rules/00-project.md`; состояние проекта — `PROJECT-CHECKPOINT.md`; версии ярусов —
`.gigacode/framework.md`. Этот файл отвечает на вопрос «**мне нужно X — куда смотреть**» и не дублирует
правила, статусы и пороги (RULE-7, RULE-11). Целостность указателей проверяется машиной:
`pwsh -File scripts/audit-rules-pointers.ps1 -Hub -Dup`.

---

## 1. Старт здесь (порядок чтения новой сессии)

| Шаг | Действие | Носитель |
|---|---|---|
| 1 | Состояние проекта: версия, HEAD-anchor, gaps/TD/дефекты, окно 5 сессий | `PROJECT-CHECKPOINT.md` (ярус R1) |
| 2 | Что менялось между финалами сессий | ярус R2: `git diff session-{N-1}-final..session-{N}-final -- PROJECT-CHECKPOINT.md` |
| 3 | Данные старше окна | ярус R3: окно 30 дней по `PROJECT-CHECKPOINT.md` и истории; ярус R4: `docs/archive/checkpoint-history.md` → `docs/sessions/` → `git log --follow -p` |
| 4 | Порядок поиска информации (RULE-9) | `origin` (`git show <ref>:<path>`, MCP GitVerse) → локальное дерево → `docs/archive/**` и снапшоты → трек-ветки → вопрос PO |
| 5 | Цикл задачи и границы автономии | `.gigacode/rules/40-workflow.md`, RULE-15.1/15.2 в `.gigacode/rules/00-project.md` |

Правило трафика: каждый шаг цикла — коммит в репозиторий, в чат только имена файлов, `git diff --stat` и вывод проверок.

## 2. Ярусы и носители (версии — `.gigacode/framework.md`)

| Ярус | Единственный носитель нормы | Индекс слоя | Что здесь искать |
|---|---|---|---|
| Process `autokulibin-sdd/process` | `.gigacode/rules/00…90` (13 файлов) | RULE-7 и §Слои управления в `.gigacode/framework.md` | правила, роли, скоуп, workflow, тесты, дефекты, долг, эскалации, ретро |
| Specification `autokulibin-sdd/spec` | каталог `specs/` в `main` (ADR-017) | `specs/INDEX.md` | API-контракт, модель данных, экраны 9×4, change requests `specs/changes/` |
| Runtime `autokulibin-sdd/runtime` | `.gigacode/rules/13-runtime.md`, `.gigacode/rules/14-reglament.md` | `docs/agent-queue/README.md`, `.gitverse/workflows/` | реестр задач, статусы, Grade, SLA, границы автономии, пайплайны |
| Состояние | `PROJECT-CHECKPOINT.md` | `docs/archive/checkpoint-history.md`, `docs/sessions/` | статус, приоритеты, метрики, окно сессий |
| Решения | `ADR-INDEX.md` (отдельные файлы ADR не ведутся) | — | контекст/решение/последствия ADR-001 / ADR-021 |
| Обоснования изменений | `docs/why/` (гейт 90.2) | — | почему правило или процесс изменились |

## 3. Частотность: что открывать когда

### HIGH — каждую сессию

| Артефакт | Зачем |
|---|---|
| `PROJECT-CHECKPOINT.md` | состояние, HEAD, окно сессий, приоритеты |
| `.gigacode/rules/00-project.md` | RULE-1…16: границы, автономия, чекпоинт, protected-файлы, дешифровка кодов (RULE-16) |
| `.gigacode/rules/20-scope.md`, `.gigacode/rules/30-planning.md` | gaps и спринт-трек (S23–27, §Трек SDD v2.0.0, §Трек SDD v2.1.0) |
| `docs/agent-queue/` (backlog / claimed / blocked / done) | очередь работ и их статусы |
| `TOKEN-METRICS.md`, `logs/token-consumption.csv`, `logs/session-task-registry.csv` | метрики RULE-13 и привязка задач |

### MEDIUM — при планировании, дизайне, ревью

| Артефакт | Зачем |
|---|---|
| `specs/INDEX.md`, `specs/api/01-API-Contract.yaml`, `specs/data-model/` | контракт и модель перед реализацией (RULE-6) |
| `specs/screens/` | экраны: shared + `web/`, `ios/`, `android/` (оверрайды RN, ADR-014) |
| `.gigacode/rules/10-roles.md`, `.gigacode/rules/12-binding.md`, `.gigacode/rules/13-runtime.md`, `.gigacode/rules/14-reglament.md` | роли, привязка правило↔артефакт, исполнение, взаимодействие |
| `.gigacode/rules/50-testing.md`, `.gigacode/rules/60-defects.md`, `.gigacode/rules/70-techdebt.md`, `.gigacode/rules/80-escalation.md`, `.gigacode/rules/90-retrospective.md` | Контур качества: гейты, дефекты, долг, эскалации, ретро |
| `.gitverse/workflows/`, `infrastructure/` | CI-гейты, среды, интеграции, реестр секретов |
| `docs/agent-profiles/` | 18 профилей агентов + конвенции и сводная матрица |
| `PROJECT-MASTER-PLAN-v1.0.md`, `Sprints.md`, `project-plan-overview.md` | фазы, история спринтов, детальный план |

### LOW — релизы, расследования, глубокая ретроспектива

| Артефакт | Зачем |
|---|---|
| `docs/archive/checkpoint-history.md`, `docs/sessions/` | полная история сессий и решений |
| `docs/archive/legacy/`, `docs/archive/rules-pre-reorg/`, `docs/archive/reorg-2026-12/` | легаси-команда, правила до реорганизации, реестры переносов |
| `Fazy/0-Analiz/`, `Fazy/1-Design/`, `Fazy/2-Implementation/` | детали требований, design-контур, доказательства гейтов (live-ref, не норма носителя) |
| `Biznes-trebovaniya_AI-agent_AvtoKulibin/`, `Sistemnye-trebovaniya-AI-agent_AvtoKulibin/`, `Kontekst-Namereniya-AvtoKulibin/`, `Izmeneniya-v2-k-*`, `Izmeneniya-v3-k-*` | исходные бизнес/системные требования и аддендумы |
| `05-Risk-Register.md`, `COMPLIANCE-AUDIT-152FZ.md`, `PRIVACY-POLICY.md`, `DPA-TEMPLATE.md`, `SECURITY-CLEANUP-REPORT-2026-11-26.md` | риски, 152-ФЗ, ПДн, безопасность |
| `APP-STORE-IOS-PREP.md`, `APP-STORE-ANDROID-PREP.md`, `ENVIRONMENT-GUIDE.md`, `KNOWLEDGE-BASE-GUIDE.md`, `Baza-znaniĭ-produkta/` | подготовка релизов, окружения, база знаний продукта |
| `MKTG/` | маркетинг-трек (см. `MKTG/INDEX.md`) |

### Роли → куда смотреть (14 ролей, `.gigacode/rules/10-roles.md` v2.2)

| Роль (зона) | Исполнитель | Читать | Производить |
|---|---|---|---|
| Planner (30) | IDE | `.gigacode/rules/20-scope.md`, `.gigacode/rules/30-planning.md` | спринт-пл��н, файлы очереди |
| Architect (00) | IDE | `.gigacode/rules/00-project.md`, `specs/api/`, `specs/data-model/` | контракты, модель, `ADR-INDEX.md` |
| Designer (10) | IDE | `specs/screens/`, `Fazy/1-Design/Screen-Forms-Specification.md` | спецификации экранов (RULE-4) |
| Implementer / Backend (40) | headless (`.gitverse/workflows/backend.yaml`) | `specs/api/`, `specs/data-model/` | код `src/backend` + тесты ≥ 80 % |
| Web-Frontend (40) | headless (`.gitverse/workflows/web.yaml`) | `specs/screens/*/web/` | код `src/web` |
| RN-Frontend (40) | headless (`.gitverse/workflows/mobile-rn.yaml`) + IDE | `specs/screens/*` + оверрайды `ios/`, `android/` | `src/mobile-rn` (G-26…G-29) |
| Reviewer (40) | IDE (≠ автор) | `DEVELOPMENT-PROTOCOL.md` §1.1–1.3 | approve/reject, check-run |
| Tester (50) | CI + IDE-выборка | `.gigacode/rules/50-testing.md`, `specs/` | coverage, e2e, `.gigacode/rules/60-defects.md` |
| Defect-Owner (60) | IDE → Implementer | `.gigacode/rules/60-defects.md` | fix-PR, обновление статусов |
| TechDebt-Owner (70) | IDE | `.gigacode/rules/70-techdebt.md` | TD-записи, закрытия |
| Data-Engineer (45) | headless | `specs/data-model/`, `infrastructure/` | миграции, RAG-контур |
| SRE-Engineer (45) | IDE + раннеры | `.gigacode/rules/13-runtime.md`, `infrastructure/` | `.gitverse/workflows/`, реестр секретов |
| Release-Manager (45) | headless (`.gitverse/workflows/release.yaml`) | `APP-STORE-*-PREP.md` | релиз, store submission, notes |
| Performance-Engineer (50) | headless | `.gigacode/rules/50-testing.md` | нагрузочные отчёты |
| Process-Owner (90) | IDE | все правила, `.gigacode/rules/90-retrospective.md` | ретро, чекпоинт, `docs/why/` |

## 4. Тематические матрицы (перенос `docs/archive/legacy/navigators-2026-11/CROSS-REFERENCE.md`, адаптирован под specs/ и ADR-014/017)

Норма: контракт и модель — в `specs/` (носитель `main`, ADR-017); мобильные платформы — оверрайды RN-клиента
(`ios/`, `android/`), не отдельные реализации. `Fazy/1-Design/` остаётся как live-ref истории решений и деталей QG.

| Тема | API | Модель данных | Состояния | Экран (shared + оверрайды) | Интеграция | ADR |
|---|---|---|---|---|---|---|
| Auth (SMS, JWT, OAuth) | `specs/api/01-API-Contract.yaml` §Auth, §TokenRefresh | `specs/data-model/02-Data-Model.md` §2.1–2.2 | `specs/data-model/03-State-Machines.md` §1, §5 | `specs/screens/auth/spec.md` + `web/`, `ios/`, `android/` | `specs/data-model/04-Integration-Specs.md` §2 | ADR-008 |
| Гараж / автомобили | §Cars | §2.3 | §1 | `specs/screens/garage/spec.md` | — | — |
| Диагностика AI | §Diagnose, §SSEChunk | §2.4 | §2 | `specs/screens/diagnosis/spec.md` | §1 (+ `docs/why/` по LLM-провайдеру) | ADR-001, ADR-005, ADR-013 |
| Запчасти | §Parts | §2.6–2.8 | — | `specs/screens/parts/spec.md` | §1 | — |
| Техкарты | §TechCards | §2.5 | §4 | `specs/screens/techcards/spec.md` | §5 | ADR-007 |
| Оплата | §Billing | §2.11 | §3 | `specs/screens/billing/spec.md` | §3 | ADR-012 |
| Коллекции | §Collections | §2.9–2.10 | — | `specs/screens/collections/spec.md` | — | — |
| Профиль, поддержка | §Profile, §Support | §2.1 | — | `specs/screens/profile/spec.md`, `specs/screens/global/spec.md` | §6 | — |
| База знаний / RAG | §Admin | §2.9 | §6 | `specs/screens/global/spec.md` | §7 | ADR-002 |

Служебные срезы того же индекса (перенесены как исторические, источник — `docs/archive/legacy/navigators-2026-11/CROSS-REFERENCE.md` v1.0):

| Срез | Значение | Где подробнее |
|---|---|---|
| Quality Gates | QG-0 (10 крит.) → QG-1 (7/7) → QG-1.3 (91/91) → QG-1.4 (~82 находки) | `Fazy/0-Analiz/07-Quality-Gate-Definition.md`, `Fazy/1-Design/06-Quality-Gate-Validation.md`, `Fazy/1-Design/17-Quality-Gate-Validation-Designer.md` |
| Traceability | EP-01…EP-09 ↔ BRD-01…BRD-10 ↔ US-01-01…US-09-05 ↔ Sprint 0–7 | `Fazy/0-Analiz/01-Requirements-Traceability-Matrix.md`, `Fazy/0-Analiz/02-User-Stories-Backlog.md` |
| Ошибки | `AUTH_001/002`, `DIAG_001/002`, `PAY_001/002`, `TECH_001`, `CACHE_001`, `RATE_001` | реестр (легаси): `docs/archive/legacy/multiagentnaya-komanda/REESTR-KODOV-OShIBOK.md` |
| Проверка требований | бизнес/системные требования + аддендумы v2/v3 | ворота спринта в `.gigacode/rules/30-planning.md`, RTM выше |

## 5. Каталог артефактов (домены, со статусом)

| Домен | Артефакты | Статус |
|---|---|---|
| Норма процесса | `.gigacode/framework.md`, `.gigacode/rules/00…90` | актуально |
| Состояние и история | `PROJECT-CHECKPOINT.md` · `docs/archive/checkpoint-history.md` · `docs/sessions/session-89.md` (и ранее) · `TOKEN-METRICS.md` + `logs/` | актуально · история (append-only) |
| Спецификации | `specs/INDEX.md` (36 спеков + 4 шаблона), `specs/api/`, `specs/data-model/`, `specs/screens/`, `specs/changes/`, `open-spec.json` | актуально (носитель `main` с E4) |
| Планы и график | `PROJECT-MASTER-PLAN-v1.0.md`, `.gigacode/rules/30-planning.md`, `Sprints.md`, `project-plan-overview.md`, `SPRINT-IMPLEMENTATION-PLAN.md`, `GAP-FIX-PLAN-v1.0.md`, `.gigacode/plans/` | актуально · отдельные sections истории S0–21 |
| Roadmap | `Fazy/0-Analiz/04-Roadmap.md`, `Fazy/2-Implementation/ROADMAP-WEB-VERSION.md` | актуально (RULE-7 исправлена зоной Z4: отдельный месячный roadmap-файл в репозитории не ведётся) |
| Requirements (вход) | каталоги требований и аддендумы (см. LOW-таблицу) | актуально как источник требований |
| Архитектура/дизайн (детали) | `Fazy/1-Design/*` (32 файла: контракт, модель, state machines, интеграции, экраны, токены, deep link, regression plan) | live-ref / reference-only, не носитель нормы |
| Инфраструктура | `infrastructure/ENVIRONMENTS.md`, `infrastructure/INTEGRATIONS.md`, `infrastructure/SECRETS-REGISTRY.md`, `infrastructure/CLOUDRU-INVENTORY.md`, **`infrastructure/DEPLOYMENT-ARCHITECTURE.md`** (проект G-39, DRAFT на утверждение PO), `ENVIRONMENT-GUIDE.md`, `05-Risk-Register.md` | актуально (раннер — G-36/G-39) |
| Исполнение агентов | `.gitverse/workflows/` (8 пайплайнов), `docs/agent-queue/`, `docs/agent-runs/`, `docs/escalations/`, `skills/README.md` (реестр навыков, зона A5 — 2026-12-17) | реестр · плановые носители до Z7 |
| Код | `src/backend`, `src/web` (трек-ветки), `src/mobile` (ARCHIVED, тег `mobile-native-final`), `src/mobile-rn` (G-26) | по трек-веткам |
| Продукт/знания | `Baza-znaniĭ-produkta/`, `KNOWLEDGE-BASE-GUIDE.md`, `GLOSSARY.md`, `docs/agent-profiles/MULTIAGENTNAYa-SISTEMA-PRODUKTA.md` | актуально |
| Юридический контур | `PRIVACY-POLICY.md`, `DPA-TEMPLATE.md`, `COMPLIANCE-AUDIT-152FZ.md` | актуально |
| Релизный контур | `APP-STORE-IOS-PREP.md`, `APP-STORE-ANDROID-PREP.md` | актуально |
| Навигаторы (архив) | `docs/archive/legacy/navigators-2026-11/PROJECT-INDEX.md`, `docs/archive/legacy/navigators-2026-11/PROJECT-CONTEXT-HUB.md`, `docs/archive/legacy/navigators-2026-11/CROSS-REFERENCE.md` | reference-only; выведены из live зоной Z6 (2026-12-15), сверка `scripts/verify-legacy-archive.ps1 -Navigators` → 3/3 sha256 OK |
| Маркетинг | `MKTG/INDEX.md`, `MKTG/MASTER-PLAN.md`, `MKTG/INVESTOR-TRACK-PLAN.md`, `MKTG/QUICK-START.md`, `MKTG/AGENT-ROLES.md`, `MKTG/WORK-REGULATIONS.md`, `MKTG/BRANCH-INDEX.md` | трек P10/P12, статус — решение PO |

## 6. Ветки и носители исполнения (RULE-1: правки — только своей ветки)

| Ветка | Состояние | Что даёт |
|---|---|---|
| `main` | рабочая, development track | правила, спеки (ADR-017), docs, инфраструктурные реестры, CI-конфиги |
| `specs` | снапшот с тегами (`specs-pre-rn`, `pre-sdd-v2`) | история спецификаций до E4; норму даёт `specs/` в `main` |
| `src/backend` | трек-ветка | FastAPI-код (вход: PLAN-TRIGGER-01/02, TD-14) |
| `src/web` | трек-ветка | Web SPA + Playwright-контур (в ней путь `web/tests/...`, без префикса `src/`) |
| `src/mobile` | ARCHIVED (ADR-014) | нативный легаси-код, reference-only |
| `src/mobile-rn` | не создана (G-26, Sprint 24) | единая RN-кодовая база |
| `track/marketing-investor` | трек MKTG | маркетинг-материалы (`MKTG/`) |
| `checkpoint-78-small` | **удалена 2026-12-15** (локально и на origin, L3-14) | контент доступен из `main` и тегов |

Рабочее дерево: `git worktree list` — только корень (worktree `.worktrees/specs-rn` удалён 2026-12-15); для работ в других
трек-ветках worktree создаётся заново и не коммитится (`.gitignore` содержит `.worktrees/`).

## 7. Реестр переносов

| Перенос | Реестр-доказательство | Что нормативно после |
|---|---|---|
| Файлы в корень (Session 68, 2026-11-13): `docs/archive/rules-pre-reorg/TECHNICAL-DEBT-BACKLOG.md`, `RETROSPECTIVE-PHASE2.md`, `PRIVACY-POLICY.md`, `DPA-TEMPLATE.md`, `APP-STORE-IOS-PREP.md`, `APP-STORE-ANDROID-PREP.md`, `05-Risk-Register.md`, `COMPLIANCE-AUDIT-152FZ.md` (куда — из `docs/archive/legacy/navigators-2026-11/PROJECT-INDEX.md`, «File Move Log») | часть этих файлов позже ушла в `docs/archive/rules-pre-reorg/` и `docs/archive/legacy/` (см. ниже) | TD — `.gigacode/rules/70-techdebt.md`, дефекты — `.gigacode/rules/60-defects.md` |
| Реорганизация SDD v2.0.0 (Session 88, этапы E0–E7) | `docs/archive/reorg-2026-12/scope.md`, `docs/archive/legacy/README.md`, `docs/archive/legacy/MANIFEST.csv`, гейт `scripts/verify-legacy-archive.ps1` | правила `.gigacode/rules/`, профили `docs/agent-profiles/`, легаси reference-only |
| Правила до реорганизации, легаси-команда, метрик-файлы | `docs/archive/rules-pre-reorg/` (`docs/archive/rules-pre-reorg/GIGACODE.md`, `docs/archive/rules-pre-reorg/BUG-TRACKER.md`, `docs/archive/rules-pre-reorg/TECHNICAL-DEBT-BACKLOG.md`, `docs/archive/rules-pre-reorg/REGLAMENT-RABOTY-KOMANDY.md`, `docs/archive/rules-pre-reorg/ESCALATION-MATRIX-v1.0.md`, `docs/archive/rules-pre-reorg/retrospective-sprint-1.md`), `docs/archive/legacy/` (в т.ч. `multiagentnaya-komanda/`, `bak/`, `TOKEN-*.md`), `docs/archive/design-native-impl/` | `.gigacode/rules/00-project.md` RULE-1…15, `.gigacode/rules/10-roles.md`, `.gigacode/rules/13-runtime.md`, `.gigacode/rules/14-reglament.md`, `.gigacode/rules/60-defects.md`, `.gigacode/rules/70-techdebt.md`, `.gigacode/rules/80-escalation.md`, `TOKEN-METRICS.md` |
| Спецификации: ветка `specs` → `main` (E4, ADR-017) | `docs/archive/reorg-2026-12/scope.md` + `specs/INDEX.md` | `specs/` в `main`, `open-spec.json` v1.2.0 |
| Навигаторы → архив (Z6, план) | `docs/archive/reorg-2026-12/navigators-move.md` (создаётся в Z6) + `docs/archive/legacy/MANIFEST.csv` | этот хаб + RULE-7 |

## 8. Чем проверяется (машинный контур)

| Инструмент | Что доказывает | Где включён |
|---|---|---|
| `scripts/validate-spec-metadata.ps1` | структура `specs/` 9×4, frontmatter, RN-семантика, отсутствие нативных упоминаний | гейт `spec-validate` (`.gigacode/rules/50-testing.md` §CI-гейты) |
| `scripts/audit-rules-pointers.ps1` | целостность указателей и единство карты носителей (`-Hub`, `-Dup`, `-Baseline`, `-FailOnLiveDangling`) | baseline `docs/archive/reorg-2026-12/pointers-baseline-2026-12.md`; гейт `nav-audit` — зона Z7 |
| `scripts/audit-rn-native-mentions.ps1` | live-артефакты переведены на RN (violations = 0) | зона 9 плана RN (закрыта Session 88) |
| `scripts/verify-legacy-archive.ps1` | полнота архива легаси перед удалением live-копий (`-PostDat`, `-Navigators`) | гейт ADR-021 / E7, Z6 |
| `scripts/audit-agent-queue.ps1` + `scripts/queue-claim.ps1` / `scripts/queue-release.ps1` / `scripts/queue-close.ps1` | согласованность очереди, лок claim, корректное закрытие (гейты 13.2/13.3/13.5) | `.gigacode/rules/13-runtime.md` §13.1 |
| `scripts/parse-gigacode-to-csv.ps1` + `scripts/calculate-token-metrics.ps1` | метрики M1–M10, сигнал SOURCE FROZEN | RULE-13, финализация |
| `scripts/mirror-sync.ps1` | зеркало/бандл и восстановление (ADR-020) | `.gigacode/rules/13-runtime.md` §13.4 (гейт `mirror-backup`) |
| `scripts/create-checkpoint-backup.ps1` | снапшот чекпоинта перед финализацией | RULE-5, RULE-3 §3.1 |
| `scripts/diag-mcp-gitverse.ps1`, `scripts/diag-mcp-endpoint.ps1` | диагностика MCP GitVerse (B-BUG-56) | по запросу |

## 9. Что НЕ читать как норму

| Носитель | Статус |
|---|---|
| `docs/archive/**` (rules-pre-reorg, legacy, reorg-2026-12, design-native-impl, checkpoint-history) | история и аудиторский след: read-only / append-only |
| `Fazy/**` | детали анализа, дизайна и доказательства гейтов (live-ref); спецификацией управляет `specs/` |
| `src/mobile`, трек-ветки `specs`/`src/backend`/`src/web` | архив или снапшоты: читать можно, править — только своей трек-ветки по команде (RULE-1) |
| `docs/archive/legacy/navigators-2026-11/PROJECT-INDEX.md`, `docs/archive/legacy/navigators-2026-11/PROJECT-CONTEXT-HUB.md`, `docs/archive/legacy/navigators-2026-11/CROSS-REFERENCE.md` | устаревшие навигаторы: выведены из live зоной Z6 (2026-12-15), ценность — здесь; перенос сверен `docs/archive/reorg-2026-12/navigators-move.md` |
| `bz-conveyor-3.10.1/`, `skills/` | формат навыков и реестр навыков; навык не расширяет права агента (`.gigacode/rules/14-reglament.md` §14.3) |
| чат-сессии и память модели | не носитель: всё значимое фиксируется коммитом (40-workflow «правило трафика») |

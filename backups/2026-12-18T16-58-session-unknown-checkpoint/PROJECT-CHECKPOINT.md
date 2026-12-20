# PROJECT-CHECKPOINT — АвтоКулибин

**Версия чекпоинта:** v3.3 (Session 91 продолжение, 2026-12-17 — по указанию PO «работай»: **L3-18 принята**, **ADR-023 → Accepted** (интерактивный агент GigaCode переезжает на dev-ВМ в cloud.ru, JetBrains Gateway / Remote Development по SSH; отклонены вариант CLI-агента и «временная ВМ без записей в реестрах»); новые разрывы **G-43** (удалённое рабочее место, 5 SP) и **G-44** (DNS/TLS для **купленных, но неподключённых** доменов `antropych.ru`/`antropych.online`, 3 SP); доступы — строки 14–15 `SECRETS-REGISTRY.md`) · v3.2 (Session 91 FINAL, 2026-12-17 — **G-39 закрыт: L3-17 (архитектура контура утверждена PO), ADR-015 → Accepted условно, `PLAN-G39` → done, B-BUG-59 → VERIFIED (канал БЯМ живой); саммари и задачи следующей сессии — `docs/sessions/session-91.md`**) · v3.1 (Session 91, 2026-12-17 — указание PO: **A7b** (выбор бакета гит-зеркала + прогон `mirror-sync -ToS3`/`-Restore`) **отложен в конец очереди задач**; перенесён в плане G-39, `80-escalation.md` L3-12, истории чекпоинта); **зона C шаг 0** — видение PO сверено с нормой, создан DRAFT `infrastructure/DEPLOYMENT-ARCHITECTURE.md`; A5/A6 закрыты (`fed4c80`), **A9 закрыт (17.12)**: ключ перезаписан PO (`-WriteKey`), health-check БЯМ зелёный → **B-BUG-59 VERIFIED**; **решения PO 1–11 зафиксированы, `infrastructure/DEPLOYMENT-ARCHITECTURE.md` → APPROVED (L3-17)**: один проект + логическое разделение, дизайн доступов A, Container Apps, облачные раннеры, бакет `antropych-mirror` создан, мониторинг Prometheus/Grafana + Sentry, порог откатa SSE > 30 с, волна CI и G-40 → Sprint 25); **G-39 CLOSED (зона D): ADR-015 → Accepted условно, `PLAN-G39` → done (grade good, отчёт в `docs/agent-runs/`)**) · v3.0 (Session 90 FINAL — старт **G-39** (проект архитектуры развёртывания cloud.ru, план `1797424244730-lucky-island`): зона A — облако подключено официальным CLI **evo** (Evolution CMCP v1.9.2, профиль `agent` = сервисный аккаунт `gigacode-service`), read-only инвентарь `infrastructure/CLOUDRU-INVENTORY.md` (инфраструктура проекта «Антропыч» пуста; S3-бакеты `antropych-web`/`antropych-apk`; БЯМ: эндпоинт `foundation-models.api.cloud.ru/v1`, каталог 107 моделей, вкл. GigaChat-4-708B-A41 1M ctx); зона B — **RULE-16** «дешифровка идентификаторов» (L3-16, process-ярус 2.2.0); B-BUG-58 → VERIFIED; **B-BUG-59** (FM-ключ в чате при вводе без `-AsSecureString`) → RESOLVED ротацией PO; интервью зоны C — на паузе по решению PO) · v2.9 (Session 89 FINAL — трек SDD v2.1.0 Z1–Z6: хаб `NAVIGACIYA.md`, валидатор указателей, ADR-022, навигаторы в архиве; решения PO L3-10/12/14/15)
**Полная история:** `docs/archive/checkpoint-history.md` · **Детали сессий:** `docs/sessions/`
**Чтение по ярусам (RULE-3 §3.4):** сначала этот файл до конца раздела «Ветки» — глубже только при отсутствии данных
**Проект:** DTSNSSUM — AI-агент «Автоконсультант АвтоКулибин» | **Архитектура:** v16.0 (ADR-014 RN+Expo) | **Фреймворк:** `autokulibin-sdd` v2.0.0 — ярусы process **2.2.0** / spec 1.2.0 / runtime 1.0.0 (`.gigacode/framework.md`) | **План:** v9.0 RN (закрыт) + SDD v2.0.0 (`1797234206603-glowing-moon.plan.md`) + SDD v2.1.0 навигация (`1797319661290-swift-lagoon.plan.md`) + **G-39 архитектура (`1797424244730-lucky-island.plan.md`)**

---

## 📊 Executive Summary

| Параметр | Значение |
|----------|----------|
| **Всего сессий** | 91 |
| **Статус** | 🟡 **Session 91 — продолжение после финализации** (команда PO «работай»): **L3-18 / ADR-023 Accepted** — удалённое рабочее место на dev-ВМ cloud.ru (вариант A: JetBrains Gateway по SSH), заведены **G-43** и **G-44** (домены куплены, не подключены); тег `session-91-final` остаётся на `94e17f5` · ✅ Session 91 FINAL · **G-39 ЗАКРЫТ 2026-12-17** (задача `PLAN-G39` → `done/`, grade `good`, отчёт `docs/agent-runs/2026-12-17-PLAN-G39-architec.md`): зона A ✅ (A5 навыки, A6 границы облака, A9 канал БЯМ живой → **B-BUG-59 VERIFIED**; A7b — бакет `antropych-mirror` создан PO, прогон `-ToS3`/`-Restore` отложен), зона B ✅ (RULE-16/L3-16), зона C ✅ (видение PO сверено, ответы на вопросы 1–11), зона D ✅ (**ADR-015 → Accepted условно**: при неподтверждении приватного доступа Container Apps включается фолбэк §7.2) · SDD v2.1.0: остаток Z7 (блокер снят L3-17: cloud-раннер), Z8 · SDD v2.0.0: E0–E4/E7 ✅; хвост E5/E6/E8/E9 → Sprint 25–26 (L3-10), **E5 переизмерен 8 → 5 SP и разблокирован (L3-17)** · **L3-17: архитектура утверждена — монорепо `src/*`+`deploy/`, develop→stage/main→prod, Container Apps, один проект cloud.ru с дизайном доступов A, cloud-раннеры + S3-артефакты, мониторинг Prometheus/Grafana + Sentry, порог откатa SSE > 30 с** · RN: G-26…G-29 ждут G-31 |
| **Git HEAD (anchor)** | `b5b388d` docs(session) — последний контентный коммит Session 91; тег `session-91-final` = коммит чекпоинта v3.2; после него коммитов нет (RULE-3 §3.1, поз. C). Коммиты S91: `4b0cc61` (отсрочка A7b), `2a1195a` (A9 health-check), `fed4c80` (A5/A6), `3577e1f` (TD-19), `e2a1cf8`/`9bd2cff` (шаг 0 и L3-17), `db4ff9e`/`efbc7fd` (реестры и план), `890c7b6`/`47f59c2` (ответы интервью 5–11), `6fa692d`/`2ccc8b4`/`29c794d` (зона D, PLAN-G39 → done), `2f07dfd` (CI-секреты C-01…C-08), `b5b388d` (сессия+история). Коммиты S90: `ef3f322` (RULE-16/L3-16), `8f9afe3` (план), `62dd564` (claim PLAN-G39), `d068495` (подключение+инвентарь), `a914829` (S3, строки 12–13), `1e3fcf2` (B-BUG-59), `3dcffbd` (реестры финализации). Снимок до реорганизации — тег `pre-sdd-v2` @ `fda8e54` |
| **L3-14 (2026-12-15)** | исполнено Human PO вручную: worktree `.worktrees/specs-rn` и ветка `checkpoint-78-small` удалены (локально и на origin); потерь нет (`0491f64` — предок `main`, покрыт 11 тегами). Откат: `git branch checkpoint-78-small 0491f64` |
| **Remote** | `git@gitverse.ru:Peka2010/Avtokulibin.git` · main запушен с тегами (`--follow-tags`); теги: `session-90-final`, `session-89-final`, `session-88-final`, `pre-sdd-v2`, `specs-pre-rn`, `mobile-native-final`, `sprint-21-complete`, `session-81…87-final` |
| **Спринт** | Sprint 21 COMPLETE (25 SP); Sprint 22 не открыт · **Sprint 23 = 25 SP** · трек S23–25 (`30-planning.md`) + §Трек SDD v2.0.0 (E0…E9) + §Трек SDD v2.1.0 (Z1…Z8, Sprint 26–27) · **L3-10 решён PO:** RN-блок в Sprint 24, хвост SDD — carry-over Sprint 25–26 |
| **Gaps** | 43 = **15 CLOSED / 25 PENDING / 3 IN PROGRESS** (G-35 реестр задач, G-37 зеркало, G-38 навигация) — 205 SP; **новые G-43 (удалённое рабочее место, ADR-023) и G-44 (DNS/TLS доменов) по L3-18**; **G-39 (проект архитектуры развёртывания) закрыт 2026-12-17 по L3-17**; **новые G-40 (миграция в монорепо), G-41 (S3-артефакты CI), G-42 (OTA + RuStore) по L3-17** |
| **Tech Debt** | открыто 13 = 46 SP: TD-05/08/10/11/14/15 (15) + TD-16 (3) + TD-17 (2) + TD-18 (1) + TD-19 (1, сокращена: валидатор — в TD-22) + TD-20/TD-21 (4) + TD-22 (19, трек SDD v2.1.0) |
| **Дефекты** | B-BUG-54/56/57 **VERIFIED** · B-BUG-55 RESOLVED — закрытие по **TD-16** (L3-15; CLI не используется) · **B-BUG-58 VERIFIED (S90)** — `-SpecsRoot` исправлен; на финализации specs 36/9×4 OK, dangling=0 · **B-BUG-59 VERIFIED (S91, P2)** — значение FM-ключа в чате; PO перевыпустил ключ (16.12) и перезаписал файл скрытым вводом `-WriteKey` (17.12): health-check БЯМ зелёный (генерация `GigaChat-4-708B-A41`, 2154 мс) · урок в процедуры: ввод секретов только `-AsSecureString`/скрытый |
| **Навигация и RULE-16** | точка входа — `NAVIGACIYA.md`; карта носителей — RULE-7; **RULE-16 (новое, L3-16)**: идентификаторы реестров (G-/TD-/B-BUG-/ADR-/L3-/PLAN-/этапы/метрики/стыки) — при первом упоминании с расшифровкой ≤1 строки; rationale `docs/why/identifier-decoding.md`; контроль `audit-rules-pointers.ps1 -Hub -Dup -FailOnLiveDangling -Baseline …` → **dangling=0, hub=ok, carrier-maps=1** (дважды за S90) |
| **Метрики** | M1=27 505 226 · C1=178 783,97 ₽ — **SOURCE FROZEN подтверждён повторно 2026-12-17** (запись 2026-12-04 15:05, 13,1 дня) → токены S86…S91 = **N/A (data loss)**; привязка задач — `logs/session-task-registry.csv` (строка S91: `PLAN-G39,G-39,G-37,G-40,G-41,G-42,L3-17,B-BUG-59,TD-19,TD-20`); путь живого учёта — **TD-16** (M1-exact/M1-approx) и M11 из headless-джоб (ADR-016) |
| **Задачи на следующий вход** | 🔴 **L3-19 (18.12): уровень подписки cloud.ru не даёт квот на ВМ** — `docs/agent-runs`, `CLOUDRU-INVENTORY.md` §4: диски 0 ГБ, vCPU/RAM исчерпаны при пустом проекте, Shared/Balanced закрыты, заявка отклонена → **G-43 (рабочее место), G-36 (self-hosted runner) и опция VKS отложены**; нужны ответы PO: менять тариф или подтверждать PaaS-путь тестовым созданием Container App + managed PG (тест **разрешён 18.12**, исполнение по команде «старт»; сама агентская работа поставлена на паузу) · домена два — оба в деле, основной `antropych.ru` (G-44) · 🆕 **G-44 (DNS/TLS)** — DNS-зоны по команде, делегирование NS у регистратора `antropych.ru`/`antropych.online` — только ты ·✅ **зона C G-39 пройдена (шаг 0 + вопросы 1–11, ответы PO 17.12)**: монорепо `src/*` + `deploy/`, `develop`→stage / `main`→prod, Container Apps, облачные раннеры + S3-артефакты, один проект с логическим разделением и дизайном доступов A (БД приватно, вход = платформа); конфигурация — `infrastructure/DEPLOYMENT-ARCHITECTURE.md` (**APPROVED, L3-17**), G-39 → CLOSED; остаток передан: проверка приватного доступа Container Apps → AC G-30, стенд SLA и дашборды → G-33, волна CI → G-40/G-41 (Sprint 25) · ✅ **A9: канал БЯМ живой, B-BUG-59 VERIFIED**; выбор эталонной модели проекта — за PO (`docs/why/model-choice.md`: кандидаты `GigaChat/GigaChat-4-708B-A41` 1M ctx, эмбеддинги `ai-sage/Giga-Embeddings-instruct-3B`, `Qwen3-Embedding`) · ✅ A5 (`skills/cloudru-admin` v1.0.0), A6 (`13-runtime.md` §13.8 п.6) · ⏳ Z7/Z8 · ⏳ TD-16 (закрытие B-BUG-55), TD-19 (`moved=32`, `shortref=75` — снижено фиксом указателей PLAN-G39) · ⏳ G-31 → G-26…G-29 (Sprint 24); `untrack backups/` (L3-12) — за PO; роль evo-ключа `platform.project.admin` — решение PO 2026-12-16: оставить, раздельные сервисные роли позже · ⏸ **A7b — прогон `mirror-sync -ToS3`/`-Restore` ПОСЛЕДНИМ (указание PO 2026-12-17):** бакет уже создан PO 17.12 — `antropych-mirror` (вариант `avtokulibin-mirror` отклонён), облако рекомендует класс хранения **«Однозонный»** при загрузке; job `mirror-backup` по L3-17 исполняется в CI на облачном раннере без ожидания G-36 |

---

## 🌿 Ветки проекта

### `main` (Development Track)

| Параметр | Значение |
|----------|----------|
| **HEAD** | см. Executive Summary (anchor `3dcffbd`) |
| **Носители нормы** | `.gigacode/framework.md` (манифест ярусов, process 2.2.0) + `.gigacode/rules/00…90` + `13-runtime.md` + `14-reglament.md` |
| **Спецификации** | **`specs/` в `main`** (E4, ADR-017): 46 путей — `INDEX.md`, `api/01-API-Contract.yaml`, `data-model/` ×3, `screens/` 9×4 (36), 4 шаблона, `scripts/`; change requests — `specs/changes/` (`CR-TEMPLATE.md`); `open-spec.json` v1.2.0 |
| **Контур исполнения** | `.gitverse/workflows/` — 8 файлов (spec-validate, backend, web, mobile-rn, metrics, mirror-backup, release + легаси react.yaml); реестр задач `docs/agent-queue/{backlog,claimed,blocked,done}` (backlog: G-36, G-37, TD-19, TD-20, **G-40, G-41, G-42 (L3-17), G-43, G-44 (L3-18)**; claimed: — (пусто); done: **PLAN-G39** (закрыт 2026-12-17, grade good)); скрипты `queue-claim/release/close`, `audit-agent-queue.ps1`, `verify-legacy-archive.ps1`, `mirror-sync.ps1` |
| **Режим машины** | зеркало (ADR-020, направление принято): `scripts/mirror-sync.ps1` проверен циклом bundle→verify→restore; `backups/`, `.mirror/`, `*.bundle` — в `.gitignore`; **untrack `backups/` + расписание — команда PO (L3-12)** |
| **Инфра-контур (новое S90)** | cloud.ru подключён официальным CLI **evo** (Evolution CMCP) v1.9.2: `~\.local\bin\evo.exe` в PATH(user), профиль `agent` (SA `gigacode-service`, ключ до 2027-06-14, роль `platform.project.admin` — решение PO: оставить), S3-ключи выведены (`evo configure s3`, tenant `6546552f-…`); реестры: `infrastructure/CLOUDRU-INVENTORY.md`, SECRETS-REGISTRY строки 12–13, INTEGRATIONS I-8 |
| **Легаси** | `Multiagentnaya-komanda/`, корневые `*.bak`, `TOKEN-LOGS/HISTORY/SESSION-81`, `WORK-PROCESSES/ROLE-INSTRUCTIONS` — **удалены из live на E7 (L3-11)**; полная копия с sha256-манифестом в `docs/archive/legacy/` (гейт `-PostDat` → 83/83 с учётом навигаторов Z6), профили и процессы — в `docs/agent-profiles/` (18 профилей) |
| **Процесс** | RULE-15.1/15.2/15.3 действуют; **RULE-16 (L3-16)** — идентификаторы с расшифровкой; гейты 13.1–13.6, 14.1–14.6, 90.5/90.6; `12-binding.md` v1.6.0 |

**Окно сессий (последние 5; полные описания — `docs/sessions/` и архив):**
- **Session 91** (2026-12-17, FINAL) — G-39 закрыт: архитектура контура утверждена PO (L3-17: монорепо `src/*`+`deploy/`, develop→stage/main→prod, Container Apps, один проект с дизайном доступов A, облачные раннеры + S3-артефакты); ADR-024/025, gaps G-40…G-42; A5/A6/A9, B-BUG-59 VERIFIED. Детали и задачи: `docs/sessions/session-91.md`, план `1797424244730-lucky-island`
- **Session 90** (2026-12-16, FINAL) — старт G-39: cloud.ru подключён через `evo` (read-only инвентарь: инфраструктура пуста, S3-бакеты, БЯМ 107 моделей); RULE-16/L3-16; B-BUG-58 VERIFIED; B-BUG-59 (ключ в чате) RESOLVED ротацией. Детали: `docs/sessions/session-90.md`, план `1797424244730-lucky-island`
- **Session 89** (2026-12-15, FINAL) — трек SDD v2.1.0 Z1–Z6 (15 SP): хаб `NAVIGACIYA.md`, валидатор указателей, ADR-022, навигаторы в архиве; решения PO L3-10/12/14/15, G-39
- **Session 88** (2026-12-14, FINAL) — закрыта зона 9 плана RN; исполнен план `autokulibin-sdd` v2.0.0 (E0–E7: framework/13-runtime/14-reglament, ADR-017…021, правки 00…90, specs → main, подготовка CI и зеркала, DaT легаси)
- **Session 87** (2026-12-13, FINAL) — зона 6: `specs` → 9 экранов × RN-оверрайды (`57bca76`), валидатор 36 файлов OK; RULE-15.1/15.2/15.3 автономия (PO)

**Приоритеты:** ⏳ P10 Phase 2 (Procurement) PENDING · ⏳ P11 Phase 3 (MVP) PLANNED · 🟡 P12 Process Hygiene: SDD v2.1.0 (Sprint 26–27) + **G-39 архитектура (Sprint 25, зоны A/B сделаны)** · ✅ P0–P9 закрыты

**Рабочее дерево:** worktree `.worktrees/specs-rn` удалён 2026-12-15 (L3-14); для работ в других трек-ветках: `git worktree add .worktrees/<имя> <ветка>`. Внешние инструменты вне репозитория: `~\.local\bin\evo.exe` (cloud.ru CLI), конфиг `%APPDATA%\evo` (ACL только пользователь).

**Ключевые артефакты:**
- `.gigacode/framework.md` — манифест фреймворка · `.gigacode/rules/13-runtime.md` — реестр задач, статусы, Grade, SLA, границы автономии, раннеры · `.gigacode/rules/14-reglament.md` — активации, навыки, протокол конфликта, 4 контура ревизии
- `.gigacode/plans/1797424244730-lucky-island.plan.md` — **план G-39 (зоны A–D, активен)** · `1797234206603-glowing-moon` (SDD v2.0.0) · `1797319661290-swift-lagoon` (SDD v2.1.0) · `1797073988139-tidy-moon` (RN, чек-лист закрыт)
- `infrastructure/ENVIRONMENTS.md`, `INTEGRATIONS.md`, `SECRETS-REGISTRY.md`, **`CLOUDRU-INVENTORY.md`** (инвентарь облака, S90)
- `docs/archive/reorg-2026-12/scope.md` — реестр переноса · `docs/archive/legacy/README.md` + `MANIFEST.csv` — архив легаси и гейт DaT
- `ADR-INDEX.md` v1.6 (ADR-001…025: **ADR-023 Accepted — удалённое рабочее место (L3-18)**, ADR-024 монорепо+CI по путям, ADR-025 Container Apps MVP; **ADR-015 → Accepted условно (проверка приватного доступа Container Apps, фолбэк §7.2)**) · `specs/` (main) + `specs/changes/` · `docs/agent-profiles/` (18 профилей) · `docs/why/` (14 rationale-файлов)
- `NAVIGACIYA.md` — хаб навигации · `Sprints.md` (история S0–21) · `TOKEN-METRICS.md` + `logs/*.csv` · `scripts/` (метрики, валидаторы, аудиты, очередь, зеркало, диагностика MCP)

### Трековые ветки (HEAD на 2026-12-16)

| Ветка | HEAD | Дата | Примечание |
|-------|------|------|-----------|
| `specs` | `57bca76` | 2026-12-13 | **снапшот**: содержимое перенесено в `main` (E4); норму даёт `main/specs/`; откат блока B — `specs-pre-rn` |
| `src/backend` | `8658f1a` | 2026-11-26 | ⚠️ вход: `PLAN-TRIGGER-01` (171 vs 118), `PLAN-TRIGGER-02` (TD-14) |
| `src/web` | `6e835bf` | 2026-11-26 | snapshot-трек (каталога в main нет — фиксировано в RULE-7) |
| `src/mobile` | `be0e0b7` | 2026-11-26 | **ARCHIVED** (ADR-014, тег `mobile-native-final`); RN → `src/mobile-rn` (G-26, Sprint 24) |
| `track/marketing-investor` | `47002a9` | 2026-12-11 | MKTG: S0 NOT STARTED, план 218 SP; артефакты `main/MKTG/` — статус трека требует решения PO (H-6 плана SDD) |

---

## 🔄 Процедура обновления

> Единый источник — `.gigacode/rules/00-project.md` RULE-3:
> §3.1 финализация (контент → anchor → коммит чекпоинта → тег `session-{N}-final` → push --follow-tags)
> §3.2 индексация + сверка синхронности HEAD · §3.3 работа с чекпоинтом · §3.4 ярусное чтение
> В режиме зеркала (ADR-020, этап E6) снапшоты финализации уходят в S3/зеркало, а не в `backups/` внутри git.

**Инварианты структуры (RULE-11, v2.0+):**
- ✅ в файле — только состояние + окно 5 сессий; новые строки истории → `docs/archive/checkpoint-history.md`
- ✅ буллит сессии ≤ 2 строк; подробности → `docs/sessions/session-{N}.md`
- ✅ ВСЕ ветки проекта в ОДНОМ чекпоинте; разрозненные чекпоинты запрещены

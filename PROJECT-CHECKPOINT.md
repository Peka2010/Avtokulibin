# PROJECT-CHECKPOINT — АвтоКулибин

**Версия чекпоинта:** v2.7 (Session 88 FINAL — зона 9 плана RN закрыта; утверждён и исполняется план `autokulibin-sdd` v2.0.0: E0–E7; регламент клиента RULE-15.3 задокументирован)
**Полная история:** `docs/archive/checkpoint-history.md` · **Детали сессий:** `docs/sessions/`
**Чтение по ярусам (RULE-3 §3.4):** сначала этот файл до конца раздела «Ветки» — глубже только при отсутствии данных
**Проект:** DTSNSSUM — AI-агент «Автоконсультант АвтоКулибин» | **Архитектура:** v16.0 (ADR-014 RN+Expo) | **Фреймворк:** `autokulibin-sdd` v2.0.0 — ярусы process 2.0.0 / spec 1.2.0 / runtime 1.0.0 (`.gigacode/framework.md`) | **План:** v9.0 RN (закрыт) + план SDD v2.0.0 (`1797234206603-glowing-moon.plan.md`)

---

## 📊 Executive Summary

| Параметр | Значение |
|----------|----------|
| **Всего сессий** | 88 |
| **Статус** | ✅ Session 88 FINAL · план RN-миграции: зоны −1…9 **закрыты** (`audit-rn-native-mentions.ps1` → violations 0) · план SDD v2.0.0: **E0–E2 ✅, E3 ✅, E4 ✅ (specs в main), E5/E6-подготовка ✅, E7 ✅ (DaT легаси)**; остаток: E5/E6 исполнение, E8, E9 |
| **Git HEAD (anchor)** | `aa437b0` docs(sessions) — последний контентный; тег `session-88-final` = коммит чекпоинта v2.7; далее коммитов нет (RULE-3 §3.1, поз. C). Снимок до реорганизации — тег `pre-sdd-v2` @ `fda8e54` |
| **Remote** | `git@gitverse.ru:Peka2010/Avtokulibin.git` · main запущен до `1ec1f9c` в сессии; теги: `session-88-final`, `pre-sdd-v2`, `specs-pre-rn`, `mobile-native-final`, `session-87-final` |
| **Спринт** | Sprint 21 COMPLETE (25 SP); Sprint 22 не открыт · **Sprint 23 = 25 SP** · трек S23–25 (`30-planning.md` v1.9) + §Трек SDD v2.0.0 (E0…E9 ≈ 39 SP) — **коллизия объёма решается PO (L3-10)** |
| **Gaps** | 36 = **14 CLOSED / 20 PENDING / 2 IN PROGRESS** (G-35 реестр задач, G-37 зеркало) — 162 SP; новые: G-35, G-36, G-37 (ADR-018/019/020) |
| **Tech Debt** | открыто 12 = 27 SP: TD-05/08/10/11/14/15 (15 SP) + TD-16 (3) + TD-17 (CI-гейт, переформулирован) + TD-18 + **TD-19 указатели, TD-20 секреты, TD-21 mirror** (частично закрыты подготовкой) |
| **Дефекты** | B-BUG-54 **VERIFIED** · B-BUG-55 RESOLVED (VERIFIED по первой CLI-сессии с живым jsonl; S88 = N/A) · B-BUG-56 **VERIFIED** · **B-BUG-57 OPEN (P2)** — легаси-креденциалы в `docs/archive/rules-pre-reorg/GIGACODE.md` и снапшотах `backups/`; маскировка/purge истории отклонены PO, ротация за PO |
| **Метрики** | M1=27 505 226 · C1=178 783,97 ₽ — **SOURCE FROZEN подтверждён** (новейшая запись 2026-12-04, 10,1 дня) → токены S88 = **N/A (data loss)**; привязка задач — `logs/session-task-registry.csv` (5 строк S88); ADR-016/TD-16 = путь к exact-учёту от headless-джоб |
| **Открытый риск** | ⚠️ бюджет и ADR-015 (гейт 0.8 / L3-9) блокируют E5/E6 · ⏳ L3-10 (развоз +39 SP по S23–25) · ⏳ RN-блок G-26…G-29 не начат (`src/mobile-rn` отсутствует) · ⏳ 46 маркеров `TODO(rn)` в оверрайдах · ⏳ YAML пайплайнов не исполнялись (нет раннера) |

---

## 🌿 Ветки проекта

### `main` (Development Track)

| Параметр | Значение |
|----------|----------|
| **HEAD** | см. Executive Summary (anchor `aa437b0`) |
| **Носители нормы** | `.gigacode/framework.md` (манифест ярусов) + `.gigacode/rules/00…90` + `13-runtime.md` + `14-reglament.md` |
| **Спецификации** | **`specs/` в `main`** (E4, ADR-017): 46 путей — `INDEX.md`, `api/01-API-Contract.yaml`, `data-model/` ×3, `screens/` 9×4 (36), 4 шаблона, `scripts/`; change requests — `specs/changes/` (`CR-TEMPLATE.md`); `open-spec.json` v1.2.0 |
| **Контур исполнения** | `.gitverse/workflows/` — 8 файлов (spec-validate, backend, web, mobile-rn, metrics, mirror-backup, release + легаси react.yaml); реестр задач `docs/agent-queue/{backlog,claimed,blocked,done}` (4 задачи: G-36, G-37, TD-19, TD-20); скрипты `queue-claim/release/close`, `audit-agent-queue.ps1`, `verify-legacy-archive.ps1`, `mirror-sync.ps1` |
| **Режим машины** | зеркало (ADR-020, направление принято): `scripts/mirror-sync.ps1` проверен циклом bundle→verify→restore (2668 файлов, HEAD совпал); `backups/`, `.mirror/`, `*.bundle` — в `.gitignore`; **сам untrack `backups/` + расписание — команда PO (L3-12)** |
| **Легаси** | `Multiagentnaya-komanda/`, корневые `*.bak`, `TOKEN-LOGS/HISTORY/SESSION-81`, `WORK-PROCESSES/ROLE-INSTRUCTIONS` — **удалены из live на E7 (L3-11)**; полная копия с sha256-манифестом в `docs/archive/legacy/` (гейт `-PostDat` → 80/80), профили и процессы — в `docs/agent-profiles/` (18 профилей) |
| **Процесс** | RULE-15.1/15.2/15.3 действуют; регламент клиента зафиксирован в `docs/why/commit-autonomy-l1.md` (три места переключателей, рабочий набор шаблонов, 2 факта поведения); добавлены гейты 13.1–13.6 (runtime) и 14.1–14.6 (взаимодействие), 90.5/90.6 (ретро) |

**Окно сессий (последние 5; полные описания — `docs/sessions/` и архив):**
- **Session 88** (2026-12-14, FINAL) — закрыта зона 9 плана RN; утверждён и исполнен план `autokulibin-sdd` v2.0.0 (E0–E7: framework/13-runtime/14-reglament, ADR-017…021, правки 00…90, specs → main, подготовка CI и зеркала, DaT легаси). Детали: `docs/sessions/session-88.md`
- **Session 87** (2026-12-13, FINAL) — зона 6: `specs` → 9 экранов × RN-оверрайды (`57bca76`), валидатор 36 файлов OK; RULE-15.1/15.2/15.3 автономия (PO)
- **Session 86** (2026-12-12/13, FINAL) — MCP GitVerse рабочий контур (корень — IDE-флаг `enabled=false`), B-BUG-56 VERIFIED, TD-17/TD-18, метрики SOURCE FROZEN
- **Session 85** (2026-12-12, FINAL) — план RN зоны 3–5I+7; B-BUG-54 VERIFIED; B-BUG-55 (токены S80–S85 = N/A), ADR-016 → TD-16
- **Session 84** (2026-12-12, FINAL) — RN+Expo (ADR-014 Accepted, ADR-015 Proposed): L3-6…9, валидация v16.0 APPROVED, правила/роли v2.1, G-26…G-34, трек S23–25

**Приоритеты:** ⏳ P10 Phase 2 (Procurement) PENDING · ⏳ P11 Phase 3 (MVP) PLANNED · ✅ P0–P9 закрыты

**Ключевые артефакты:**
- `.gigacode/framework.md` — манифест фреймворка · `.gigacode/rules/13-runtime.md` — реестр задач, статусы, Grade, SLA, границы автономии, раннеры · `.gigacode/rules/14-reglament.md` — активации, навыки, протокол конфликта, 4 контура ревизии
- `.gigacode/plans/1797234206603-glowing-moon.plan.md` — план SDD v2.0.0 (этапы, правки, CI, верификация) · `.gigacode/plans/1797073988139-tidy-moon.plan.md` — план RN (чек-лист закрыт полностью)
- `docs/archive/reorg-2026-12/scope.md` — реестр переноса и счётчики · `docs/archive/legacy/README.md` + `MANIFEST.csv` — архив легаси и гейт DaT
- `infrastructure/ENVIRONMENTS.md`, `INTEGRATIONS.md`, `SECRETS-REGISTRY.md` (без значений, TD-20) · `ADR-INDEX.md` (ADR-014…021)
- `specs/` (main) + `specs/changes/` · `docs/agent-profiles/` (18 профилей) · `docs/why/` (11 rationale-файлов)
- `Sprints.md` (история S0–21) · `TOKEN-METRICS.md` + `logs/*.csv` · `scripts/` (метрики, валидаторы, аудиты, очередь, зеркало, диагностика MCP)

### Трековые ветки (HEAD на 2026-12-14, все есть на remote)

| Ветка | HEAD | Дата | Примечание |
|-------|------|------|-----------|
| `specs` | `57bca76` | 2026-12-13 | **снапшот**: содержимое перенесено в `main` (E4); норму даёт `main/specs/`; откат блока B — `specs-pre-rn` |
| `src/backend` | `8658f1a` | 2026-11-26 | ⚠️ вход: `PLAN-TRIGGER-01` (171 vs 118), `PLAN-TRIGGER-02` (TD-14) |
| `src/web` | `6e835bf` | 2026-11-26 | snapshot-трек (каталога в main нет — фиксировано в RULE-7) |
| `src/mobile` | `be0e0b7` | 2026-11-26 | **ARCHIVED** (ADR-014, тег `mobile-native-final`); RN → `src/mobile-rn` (G-26, Sprint 24) |
| `checkpoint-78-small` | `0491f64` | 2026-11-26 | ARCHIVED; удаление с remote — по команде PO |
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

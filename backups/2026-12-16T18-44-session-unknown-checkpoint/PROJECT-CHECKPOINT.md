# PROJECT-CHECKPOINT — АвтоКулибин

**Версия чекпоинта:** v2.9 (Session 89 FINAL — трек SDD v2.1.0: зоны **Z1–Z6 исполнены** (15 SP из 19): хаб `NAVIGACIYA.md`, валидатор `scripts/audit-rules-pointers.ps1` (dangling=0, hub=ok, carrier-maps=1), ADR-022, навигаторы выведены из live в `docs/archive/legacy/navigators-2026-11/`; решения PO по долгу: B-BUG-57 VERIFIED, L3-10 исполнено, L3-12 без untrack, L3-14 исполнено, L3-15 (B-BUG-55 → TD-16); B-BUG-58 исправлен; остаток Z7–Z8) · предыдущая v2.8 (ход Session 89)
**Полная история:** `docs/archive/checkpoint-history.md` · **Детали сессий:** `docs/sessions/`
**Чтение по ярусам (RULE-3 §3.4):** сначала этот файл до конца раздела «Ветки» — глубже только при отсутствии данных
**Проект:** DTSNSSUM — AI-агент «Автоконсультант АвтоКулибин» | **Архитектура:** v16.0 (ADR-014 RN+Expo) | **Фреймворк:** `autokulibin-sdd` v2.0.0 — ярусы process **2.1.0** / spec 1.2.0 / runtime 1.0.0 (`.gigacode/framework.md`) | **План:** v9.0 RN (закрыт) + план SDD v2.0.0 (`1797234206603-glowing-moon.plan.md`) + трек SDD v2.1.0 навигация (`1797319661290-swift-lagoon.plan.md`)

---

## 📊 Executive Summary

| Параметр | Значение |
|----------|----------|
| **Всего сессий** | 89 |
| **Статус** | ✅ Session 89 FINAL · трек SDD v2.1.0: **Z1–Z6 ✅** (`8661db5`, `b05a2e1`, `449b97c`, `b9505cc`, `eee6702`, `480c0d6`); остаток **Z7** (блокер — раннер G-36 из проекта G-39) и **Z8** (закрытие реестров, ретро) · план SDD v2.0.0: E0–E4, E7 ✅; хвост E5/E6/E8/E9 → Sprint 25–26 (L3-10) · план RN: зоны −1…9 закрыты (violations 0), G-26…G-29 не начаты (ждут G-31) |
| **Git HEAD (anchor)** | `96f7d2e` docs(sessions) — последний контентный коммит Session 89; тег `session-89-final` = коммит чекпоинта v2.9; после него коммитов нет (RULE-3 §3.1, поз. C). Снимок до реорганизации — тег `pre-sdd-v2` @ `fda8e54` |
| **L3-14 (2026-12-15)** | исполнено Human PO вручную (команды заблокированы политикой клиента в агентской консоли): `git worktree remove .worktrees/specs-rn` + `git worktree prune` → в `git worktree list` только корень; `git branch -d checkpoint-78-small` → «Deleted branch … (was 0491f64)»; `git push origin --delete checkpoint-78-small` → «[deleted]», `git ls-remote origin` без строки ветки. Потерь нет: `0491f64` — предок `main`, уникальных коммитов 0, покрыт тегами на origin. Откат: `git branch checkpoint-78-small 0491f64` |
| **Remote** | `git@gitverse.ru:Peka2010/Avtokulibin.git` · main запушен до коммита чекпоинта v2.9 с тегами (`--follow-tags`); теги: `session-89-final`, `session-88-final`, `pre-sdd-v2`, `specs-pre-rn`, `mobile-native-final`, `sprint-21-complete`, `session-81…87-final`; ветка `checkpoint-78-small` с origin удалена (L3-14) |
| **Спринт** | Sprint 21 COMPLETE (25 SP); Sprint 22 не открыт · **Sprint 23 = 25 SP** · трек S23–25 (`30-planning.md`) + §Трек SDD v2.0.0 (E0…E9) + **§Трек SDD v2.1.0 (Z1…Z8, 19 SP, Sprint 26–27)** · **L3-10 решён PO 2026-12-15:** RN-блок (21 SP) остаётся в Sprint 24, хвост SDD (≈16 SP) — carry-over в Sprint 25–26 |
| **Gaps** | 38 = **14 CLOSED / 21 PENDING / 3 IN PROGRESS** (G-35 реестр, G-37 зеркало, G-38 навигация) — 186 SP; новые: **G-38** (навигация, 19 SP) и **G-39** (проект архитектуры развёртывания, 5 SP) |
| **Tech Debt** | открыто 13 = 46 SP: TD-05/08/10/11/14/15 (15) + TD-16 (3) + TD-17 (2) + TD-18 (1) + TD-19 (1, сокращена: валидатор — в TD-22) + TD-20/TD-21 (4) + **TD-22 (19, трек SDD v2.1.0)** |
| **Дефекты** | B-BUG-54 **VERIFIED** · B-BUG-55 RESOLVED — **закрытие по TD-16** (решение PO 2026-12-15, L3-15; CLI не используется) · B-BUG-56 **VERIFIED** · B-BUG-57 **VERIFIED (2026-12-15)** — ротация подтверждена PO · **B-BUG-58 RESOLVED (P2)** — просроченный `-SpecsRoot` на удалённый worktree, исправлен на `specs` в `main` |
| **Навигация (новое)** | точка входа — `NAVIGACIYA.md`; карта носителей — RULE-7 (`.gigacode/rules/00-project.md`); контроль — `pwsh -File scripts/audit-rules-pointers.ps1 -Hub -Dup -FailOnLiveDangling -Baseline docs/archive/reorg-2026-12/pointers-baseline-2026-12.md` → **dangling=0, hub=ok, carrier-maps=1, exit 0**; устаревшие навигаторы — в `docs/archive/legacy/navigators-2026-11/` (сверка `verify-legacy-archive.ps1 -Navigators` → 3/3) |
| **Метрики** | M1=27 505 226 · C1=178 783,97 ₽ — **SOURCE FROZEN подтверждён** (новейшая запись `usage_record.jsonl` 2026-12-04 15:05, 10,8 дня; CLI не в PATH) → токены S86…S89 = **N/A (data loss)**; привязка задач — `logs/session-task-registry.csv`; путь живого учёта — **TD-16** (M1-exact / M1-approx раздельно) и M11 из headless-джоб (ADR-016, `13-runtime.md` §13.7) |
| **Открытый риск / задачи на 2026-12-16** | ⏳ **старт G-39** (проект архитектуры развёртывания с PO) → G-36 → Z7 и E5/E6/E8/E9 · ⏳ **Z8** (закрытие G-38/TD-22, finding в ретро) · ⏳ **TD-16** (закрытие B-BUG-55) · ⏳ **TD-19** (`moved=32`, `shortref=73`) · ⏳ G-31 → G-26…G-29 (Sprint 24), `untrack backups/` (L3-12) — за PO · ⏳ 46 маркеров `TODO(rn)` · ⏳ YAML пайплайнов не исполнялись (нет раннера) |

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
- **Session 89** (2026-12-15, FINAL) — трек SDD v2.1.0 Z1–Z6 (15 SP): хаб `NAVIGACIYA.md`, валидатор `scripts/audit-rules-pointers.ps1` (dangling=0, hub=ok, carrier-maps=1), ADR-022, навигаторы выведены в `docs/archive/legacy/navigators-2026-11/`; решения PO: B-BUG-57 VERIFIED, L3-10 carry-over, L3-12 без untrack, L3-14, L3-15 (B-BUG-55 → TD-16), G-39; остаток Z7–Z8. Детали: `docs/sessions/session-89.md`
- **Session 88** (2026-12-14, FINAL) — закрыта зона 9 плана RN; утверждён и исполнен план `autokulibin-sdd` v2.0.0 (E0–E7: framework/13-runtime/14-reglament, ADR-017…021, правки 00…90, specs → main, подготовка CI и зеркала, DaT легаси). Детали: `docs/sessions/session-88.md`
- **Session 87** (2026-12-13, FINAL) — зона 6: `specs` → 9 экранов × RN-оверрайды (`57bca76`), валидатор 36 файлов OK; RULE-15.1/15.2/15.3 автономия (PO)
- **Session 86** (2026-12-12/13, FINAL) — MCP GitVerse рабочий контур (корень — IDE-флаг `enabled=false`), B-BUG-56 VERIFIED, TD-17/TD-18, метрики SOURCE FROZEN
- **Session 85** (2026-12-12, FINAL) — план RN зоны 3–5I+7; B-BUG-54 VERIFIED; B-BUG-55 (токены S80–S85 = N/A), ADR-016 → TD-16

**Приоритеты:** ⏳ P10 Phase 2 (Procurement) PENDING · ⏳ P11 Phase 3 (MVP) PLANNED · 🟡 P12 Process Hygiene: единая навигация (SDD v2.1.0) — Sprint 26–27, зона Z1 закрыта · ✅ P0–P9 закрыты

**Рабочее дерево:** worktree `.worktrees/specs-rn` удалён 2026-12-15 (L3-14); в `git worktree list` только корень. Для работ в других трек-ветках worktree создаётся заново: `git worktree add .worktrees/<имя> <ветка>` (`.gitignore` содержит `.worktrees/`).

**Ключевые артефакты:**
- `.gigacode/framework.md` — манифест фреймворка · `.gigacode/rules/13-runtime.md` — реестр задач, статусы, Grade, SLA, границы автономии, раннеры · `.gigacode/rules/14-reglament.md` — активации, навыки, протокол конфликта, 4 контура ревизии
- `.gigacode/plans/1797234206603-glowing-moon.plan.md` — план SDD v2.0.0 (этапы, правки, CI, верификация) · `.gigacode/plans/1797073988139-tidy-moon.plan.md` — план RN (чек-лист закрыт полностью)
- `docs/archive/reorg-2026-12/scope.md` — реестр переноса и счётчики · `docs/archive/legacy/README.md` + `MANIFEST.csv` — архив легаси и гейт DaT
- `infrastructure/ENVIRONMENTS.md`, `INTEGRATIONS.md`, `SECRETS-REGISTRY.md` (без значений, TD-20) · `ADR-INDEX.md` (ADR-014…021)
- `specs/` (main) + `specs/changes/` · `docs/agent-profiles/` (18 профилей) · `docs/why/` (11 rationale-файлов)
- `Sprints.md` (история S0–21) · `TOKEN-METRICS.md` + `logs/*.csv` · `scripts/` (метрики, валидаторы, аудиты, очередь, зеркало, диагностика MCP)

### Трековые ветки (HEAD на 2026-12-15; `checkpoint-78-small` удалена локально и на origin — L3-14)

| Ветка | HEAD | Дата | Примечание |
|-------|------|------|-----------|
| `specs` | `57bca76` | 2026-12-13 | **снапшот**: содержимое перенесено в `main` (E4); норму даёт `main/specs/`; откат блока B — `specs-pre-rn` |
| `src/backend` | `8658f1a` | 2026-11-26 | ⚠️ вход: `PLAN-TRIGGER-01` (171 vs 118), `PLAN-TRIGGER-02` (TD-14) |
| `src/web` | `6e835bf` | 2026-11-26 | snapshot-трек (каталога в main нет — фиксировано в RULE-7) |
| `src/mobile` | `be0e0b7` | 2026-11-26 | **ARCHIVED** (ADR-014, тег `mobile-native-final`); RN → `src/mobile-rn` (G-26, Sprint 24) |
| `checkpoint-78-small` | `0491f64` | — | **УДАЛЕНА 2026-12-15** (`git branch -d` локально, `git push origin --delete` на origin; команда PO L3-14). Коммиты не потеряны: `0491f64` — предок `main`, уникальных коммитов 0, покрыт тегами. Восстановление: `git branch checkpoint-78-small 0491f64` |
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

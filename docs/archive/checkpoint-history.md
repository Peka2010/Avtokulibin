# CHECKPOINT-HISTORY — АвтоКулибин (archive, append-only)

> **Назначение:** полная история изменений `PROJECT-CHECKPOINT.md` и ключевые решения сессий.
> Перенесено из чекпоинта 2026-12-11 (Session 83, структура v2.0 «состояние + окно»; правка
> RULE-11, rationale — `docs/why/checkpoint-tiered-reading.md`).
> **Правила:** только добавление записей вниз новых секций; старые строки не редактируются.
> Чекпоинт содержит состояние и окно последних 5 сессий — остальное здесь и в git-истории.

---

## 📋 История изменений чекпоинта

| Версия | Дата | Описание |
|--------|------|----------|
| **v2.0-FINAL** | 2026-12-11 | Session 83 FINAL — финализация по новому регламенту: контентные коммиты (fix скрипта бэкапа `хардкод→-Session`, снапшот `2026-12-12T00-33-session-83-checkpoint`) → anchor `d1e5ac6` → коммит чекпоинта → тег `session-83-final` → push --follow-tags. Метрики без изменений (строка Session 83 — в jsonl после закрытия окна, верификация M3/M4 в Session 84) |
| **v2.0** | 2026-12-11 | Session 83 — структура «состояние + окно»: чекпоинт 21,1→5,7 KB; история перенесена в `docs/archive/checkpoint-history.md`; RULE-3 §3.4 (ярусы R1–R4), RULE-11 компакт-норма, `docs/sessions/session-83.md`; L3-2 решение PO, rationale `docs/why/checkpoint-tiered-reading.md` |
| **v1.14** | 2026-12-11 | Session 83 — «Сравнение с наймом» (₽/час ролей) отложено решением PO → `TD-15` (1 SP, Sprint 22, ожидает данных PO); TD-остаток: 6 open / 15 SP |
| **v1.13** | 2026-12-11 | Session 83 — ставка GigaCode принята PO: 65 ₽ за 10 000 токенов = 6,5 ₽/1K (`logs/pricing.csv`, default для source=GigaCode); калькулятор считает полный ₽-контур C1/C1a/C1b: **C1 = 178 783,97 ₽** lifetime (C1a GigaCode = 178 783,97; C1b Backend = 0 — строк source=Backend ещё нет) |
| **v1.12** | 2026-12-11 | Session 83 — финансовый контур метрик (решение PO «поиск в интернете»): `logs/pricing.csv` — единый источник тарифов (RULE-7, дубли в TOKEN-METRICS/TOKEN-LOGS свёрнуты); сведено с developers.sber.ru (юр. тариф, ₽/1K токенов): Lite 0,065/Pro 0,5/Max 0,65 sync, ×0,5 async, embedding 0,014, мин 600 ₽/мес; ⚠️ GigaChat API остановлен 2026-11-30 → цены last-known, обновление на cloud.ru при TD-14; GigaCode — публичного прайса нет (TBD от PO); калькулятор выдаёт C0/C1 (₽) |
| **v1.11** | 2026-12-11 | Session 83 — устранение дыр метрик (решения PO по очереди): M3/M6 — авто-извлечение task ID из git (`882e767`); M4/M5 — атрибуция ролей по scope коммитов + конвенция тегирования (`8fd591a`); M8-M10 — триггер `PLAN-TRIGGER-02` + `TD-14` (3 SP, Sprint 22). Очередь: финансовый блок (тарифы RUB/token) |
| **v1.10** | 2026-12-11 | Session 83 — применён фикс B-BUG-54 (решение PO A+B+C): RULE-3 §3.1 — финализация «контентные коммиты → коммит чекпоинта (HEAD=anchor) → тег session-{N}-final → push --follow-tags»; §3.2 — правило синхронности (tag/anchor/потомок); Гейт 90.4 согласован; rationale — `docs/why/checkpoint-head-anchor.md`. B-BUG-54: IN REVIEW |
| **v1.9** | 2026-12-11 | Session 83 — зарегистрирован дефект `B-BUG-54` (60-defects.md): HEAD в чекпоинте отстаёт на коммит финализации; RCA выполнен; варианты A/B/C к решению PO (L3-2) |
| **v1.8** | 2026-12-11 | Session 83 — наблюдения сверки → задачи `30-planning.md`: `PLAN-TASK-01` (строка «Итого» 20-scope.md), `PLAN-TRIGGER-01` (src/backend 171 vs 118) |
| **v1.7** | 2026-12-11 | Session 83 — сверка local ↔ GitVerse: HEAD-ы трек-веток (`specs` `00fb6f6`, `src/backend` `8658f1a`, `src/web` `6e835bf`, `src/mobile` `be0e0b7`, `checkpoint-78-small` `0491f64`); `track/marketing-investor` отсутствует на remote → воссоздана из main (решение PO, L3); локальные отслеживающие ветки; теги release-состояний (RULE-5 L3) |
| **v1.6** | 2026-12-11 | Session 83 — актуализация: HEAD `3e3759e`, индексация gaps (14/24 CLOSED по факту) и TD (4 open / 11 SP), артефакты → `.gigacode/rules/`, GIGACODE.md/BUG-TRACKER.md — архив, ROADMAP-18-MONTH.md удалён из списка (отсутствует в main), метрики RULE-13 пересчитаны |
| **v1.5** | 2026-12-11 | Session 82 FINAL — session end: RULE-3 expanded, RULE-13 metrics+checkpoint, RULE-15 diff, 12-binding, «Где живёт информация», session finalization. All 7 Session 81 tasks completed. SESSION-SUMMARY-2612111.md removed. |
| **v1.4** | 2026-12-11 | Session 82 — HEAD актуализация (`d46a67d`), инициализация parse-gigacode-to-csv, генерация token-consumption.csv |
| **v1.3** | 2026-12-11 | Session 81 — Сессия-цикл: триггеры завершения, индексация, финализация, метрики M1-M10. 6 задач перенесены (см. SESSION-SUMMARY-2612111.md) |
| **v1.2** | 2026-12-09 | Session 80 — RULE-11 добавлен, актуализация веток GitVerse (6 веток), GIGACODE.md → 11 Rules |
| **v1.1** | 2026-12-02 | Session 79 — unified PROJECT-CHECKPOINT.md, удалены дублирующие чекпоинты |
| **v1.0** | 2026-12-02 | Единый чекпоинт проекта (Session 79) — разделение по веткам |
| **Session 78** | 2026-11-26 | Cyrillic → Latin Transliteration (удалён из main) |
| **Session 77** | 2026-11-26 | ROOT audit, GitVerse migration, token capture |
| **Session 76** | 2026-11-25 | Repository Migration to GitVerse & RULE-9 Protocol |
| **Session 75** | — | Roadmap & Financial Plan (18-Month Strategy) |
| **Session 74** | 2026-11-19 | Sprint 21 COMPLETE (25 SP, UX Fixes & Alignment) |
| **Session 73** | 2026-11-19 | CSV pipeline + RULE-3 auto-capture |
| **Session 72** | 2026-11-19 | Token Metrics Framework (10 metrics M1-M10) |
| **Session 71** | 2026-11-13 | Retrospective, RULE-8 (20-40% TD), Master Plan v1.0 |

---

## 📌 Ключевые решения (Session 79)

1. **Единый чекпоинт проекта** — `PROJECT-CHECKPOINT.md` вместо `DEV-CHECKPOINT.md` + `MKTG-CHECKPOINT.md`
2. **Разделение по ветками** — каждая ветка имеет свой раздел с актуальным статусом
3. **История изменений** — все сессии проекта в одном месте
4. **Удаление Session 78** — Session 78 был "обрезанным" проектом для миграции, удалён из main
5. **Восстановление Session 77** — полный проект (~2700 файлов, ~104К строк)
6. **Удалены дублирующие чекпоинты** из git: `DEV-CHECKPOINT.md`, `MKTG-CHECKPOINT.md`, `MKTG/MKTG-CHECKPOINT.md`, `Multiagentnaya-komanda/CHECKPOINT.md`

## 📌 Ключевые решения (Session 80)

1. **RULE-11 добавлен в GIGACODE.md** — Project Checkpoint Maintenance (format, triggers, ownership)
2. **Все ветки GitVerse отражены в чекпоинте** — 6 веток: main, specs, src/backend, src/web, src/mobile, checkpoint-78-small
3. **GIGACODE.md обновлён** — 11 Rules (было 8)
4. **HEAD актуализирован** — `7d7f227` (Session 80)
5. **Версионирование чекпоинта** — v1.2

## 📌 Ключевые решения (Session 81)

1. **Сессия-цикл спроектирована** — полный цикл: триггер завершения → индексация → финализация → авто-чекпоинт → метрики
2. **RULE-3 расширен** — триггеры "заверши сессию", "заверши работу", "актуализируй чекпоинт", авто-чекпоинт при закрытии окна
3. **Спроектирована RULE-12** — Rule-to-Artifact Binding: каждое правило ↔ артефакт + роли, контроль каждую пятницу
4. **Финализация сессии** — коммиты по правилам, актуализация плана и техдолга, индексация
5. **Метрики M1-M10** — из TOKEN-METRICS.md, расчёт на первом сообщении, фиксация с чекпоинтом
6. **⚠️ 6 задач перенесены** — см. `SESSION-SUMMARY-2612111.md` — требуют редактирования файлов правил

## 📌 Ключевые решения (Session 83)

1. **HEAD актуализирован** — `2460f60` → `3e3759e` (Session 82 FINAL)
2. **Gaps пересчитаны по факту** — таблица `20-scope.md`: 14 CLOSED / 10 PENDING (строка «Итого» устарела — к исправлению Planner)
3. **Артефакты сверены с RULE-7** — правила только в `.gigacode/rules/`; GIGACODE.md, BUG-TRACKER.md — в `docs/archive/rules-pre-reorg/`
4. **ROADMAP-18-MONTH.md** — отсутствует в main (нет в рабочем дереве и в истории) — убран из ключевых артефактов
5. **Метрики** — пересчитаны по RULE-13, расхождений с v1.5 нет
6. **Сверка с GitVerse (v1.7)** — main 100% синхронен (`81daf2d`); трек-ветки specs/src/* заполнены фактическими HEAD (2026-11-26); `track/marketing-investor` удалена на remote, SHA невосстановим → ветка воссоздана из main по решению Human PO (L3)
7. **Локальные отслеживающие ветки** — созданы `specs`, `src/backend`, `src/web`, `src/mobile`, `checkpoint-78-small`, `track/marketing-investor` (RULE-1)
8. **Теги release-состояний** (RULE-5 Level 3): `session-81-final` → `794387a`, `session-82-final` → `3e3759e`, `sprint-21-complete` → `e2d6242`, `session-83-checkpoint-v1.7` → HEAD
9. **Финансовый контур метрик (v1.12–v1.14)** — `logs/pricing.csv` единый источник тарифов; GigaCode 6,5 ₽/1K (ставка PO); TD-15 — сравнение с наймом отложено
10. **B-BUG-54** — фикс финализации (anchor HEAD + тег-якорь + порядок коммитов), rationale `docs/why/checkpoint-head-anchor.md`

## 📝 Полные описания сессий (вынесены из окна чекпоинта)


- **Session 83** (2026-12-11) — (1) v1.6: актуализация чекпоинта: HEAD `2460f60` → `3e3759e`, индексация 20-scope.md (факт: 14 CLOSED / 10 PENDING) и 70-techdebt.md (4 open = 11 SP), артефакты сверены с `.gigacode/rules/` (RULE-7), ROADMAP-18-MONTH.md не найден в main — убран из списка, метрики пересчитаны (RULE-13). (2) v1.7: сверка local ↔ GitVerse: HEAD-ы трек-веток актуализированы, `track/marketing-investor` отсутствует на remote → воссоздана из main по решению PO, созданы локальные отслеживающие ветки, проставлены теги release-состояний. (3) v1.8–v1.14: B-BUG-54 (RCA + фикс A+B+C), дыры метрик M3–M10 (решения PO), финансовый контур ₽, ставка GigaCode 6,5 ₽/1K. (4) v2.0: структура «состояние + окно» (правка RULE-11).
- **Session 84** (2026-12-12, v2.1) — RULE-13 инициализация счетчиков на старте сессии: парсер+калькулятор запущены, значения без изменений с финализации S83 (строка S83 ещё не в jsonl); индексация §3.2 — синхронность HEAD без пере-актуализации (условие проверки закрытия B-BUG-54). Детали: `docs/sessions/session-84.md`
- **Session 84 (финал)** (2026-12-12, v2.2) — решение PO: мобильный трек → **React Native + Expo** (ADR-014 Accepted; ADR-015 инфраструктура cloud.ru/EAS/GitVerse — Proposed, бюджет L3-9). Исполнены зоны плана −1/1/1V/2: L3-6…L3-9; валидация v16.0 (§10-CrossFunctional §11, APPROVAL-RECORD-v16.0-MOBILE-RN; гейт 0.7 APPROVED); правила 00 (границы/RULE-6 оверрайды), 10 (v2.1: RN-Frontend, 006/007 Retired), 12 (v1.1), 20 (G-26…G-34; «Итого» 33/14/19 = закрытие PLAN-TASK-01), 30 (спринт-трек 23–25), 50 (Jest/RNTL + Maestro, порог прежний); профили AGENT-RN-018 + ROLE-ANALYSIS-v2.1. Коммиты `53b9532`…`54dfc17`. Остаток зон 3–9 — Session 85 (очередь в `docs/sessions/session-84.md`). `src/mobile` → ARCHIVED, тег `mobile-native-final` на `be0e0b7`.
- **Session 85** (2026-12-12, v2.3) — продолжение плана RN-миграции: зоны **3** (DEVELOPMENT-PROTOCOL v1.1, README, GLOSSARY v1.1: §3.1 RN / §3.2 Legacy), **4** (аддендумы V3 BT/ST, RTM v2.1), **5** (05-System-Architecture v3.0/v16.0, changelog v16.0 ACR-16.1–16.9, точечно 04/09/12/13/14/15/16/19 + QG), **5I** (`infrastructure/ENVIRONMENTS.md` + `INTEGRATIONS.md`, риски R-36…R-41, Resource-Allocation, Roadmap), **5I-C+7** (ENVIRONMENT-GUIDE v2.0 → RN+Expo/EAS, APP-STORE-*-PREP → eas build/submit); коммиты `8fac7bc`…`feb2ede`. Процесс: B-BUG-54 → VERIFIED, PLAN-TASK-01 → findings 90-retro (`e674387`). Гейты открыты: 0.3 (specs), 0.8 (ADR-015/бюджет L3-9). Очередь S86: зона 6, полный grep-аудит зоны 9, метрики закрытых окон. Детали: `docs/sessions/session-85.md`.
- **Session 85 (метрики)** (2026-12-12, v2.4) — замечание PO: метрики заморожены. **B-BUG-55** (P1, RESOLVED→VERIFIED по первой CLI-сессии): `usage_record.jsonl` пишет только CLI; GIGAIDE токены не логирует (проверены все хранилища); settings.json 04.12 испорчен — восстановлен; токены S80–S85 = N/A (data loss). Конвейер: SOURCE FROZEN-детект, дедуп sessionId, `logs/session-task-registry.csv` (S83→B-BUG-54, S85→B-BUG-55), конвенция task-ID в коммитах (40-workflow), RULE-13 контроль живости. **ADR-016 Accepted** (PO): IDE-независимый учёт — адаптеры exact/approx/billing; отклонены MITM/браузер-расширение; реализация — **TD-16 (3 SP, S23)**. Коммиты `9957178`→`65b9456`→`79bf9fb`.
- **Session 86 (финал)** (2026-12-12/13, v2.5) — инфраструктура агента + закрытие дефекта. **MCP GitVerse**: истинный корень «нет инструментов в чате» — IDE-флаг **`enabled=false`** (`gigacode.mcp.xml`, `fromCli=true`; `CliMcpSyncService` сохраняет флаг при импорте из CLI — рестарты не помогали), лечение — toggle в UI + новая сессия (подтверждено: `get_my_user_info` → `Peka2010`). Разбор официального рецепта (gitverse.ru/docs/ai/mcp) vs схема GigaCode — рабочий конфиг не менялся; 61 vs 68 инструментов. Диагностический контур: `scripts/diag-mcp-gitverse.ps1` (слои 1–3, 5–8, `$canPrompt`-гард), `scripts/diag-mcp-endpoint.ps1`; ловушка `gitverse.ru/api/*` (429/404) — не использовать. **B-BUG-56 → VERIFIED** (`9905209`): ротация токена завершена PO (отзыв старого, удаление учётки Windows — шаг 2, новый токен в storage 22:21); проверка закрытия: (1) `get_my_user_info` → Peka2010; (2) read-only `list_issues` + `actions_list` → 200 без 403 (скоупы); (3) факт отзыва подтверждён PO. **TD**: TD-17 (хук RULE-5 Level-1 отсутствует, 2 SP) + TD-18 (`.gigaide/` → gitignore + untrack, 1 SP) в бэклог → Sprint 23 = 25 SP (`34be230`, `827e47c`). **Метрики**: SOURCE FROZEN подтверждён (новейшая запись 8,4 дня), токены S86 = N/A. Коммиты `f94372f`…`6522d5c`. Переносы: зона 6 плана RN (гейт 0.3), grep-аудит зоны 9; B-BUG-55 VERIFIED — ожидает первую CLI-сессию с живым jsonl. Детали: `docs/sessions/session-86.md`.

## 🔌 Инфраструктура агента: MCP GitVerse (2026-12-12, Session 86, вне финализации)

**Подключён MCP-сервер GitVerse** (hosted, Streamable HTTP `https://mcp.gitverse.ru/`) — 68 инструментов для работы с репозиторием, PR, задачами, CI-логами и релизами прямо из сессии GigaCode.

1. **Обоснование / схема** — `docs/why/mcp-gitverse.md` (Гейт 90.2): транспорт определён пробой (`initialize` 200, `/mcp` и `/sse` → 404); ключ `httpUrl` (а не `url`) подтверждён классами плагина `gigacode-jetbrains` (`McpServerBean`, `CliMcpSettingsMapper`).
2. **Конфиг** — `~/.gigacode/settings.json` → `mcpServers.gitverse`, файл вне git; бэкап до правки `settings.json.bak-20261212-mcp-gitverse`; JSON провалидирован после записи (история B-BUG-55: файл уже портился невалидной записью).
3. **Секрет** — плагин вынес токен в `~/.gigacode/.protected-storage/mcp-secrets-v2.bin`, в JSON осталась ссылка `$secret:gitverse/Authorization`.
4. **Проверка** — `tools/call get_my_user_info` → 200, `login: Peka2010`; `tools/list` → 68 инструментов.
5. **Безопасность** — API-токен был передан в открытом виде в чате → зарегистрировано как **B-BUG-56** (P2, Process-Owner), требуется ротация; аудит копий: рабочее дерево и логи `~/.gigacode` чисты, копия осталась в шифрованном хранилище и в логе чата GIGAIDE.
6. **Не затронуто** — Node.js не устанавливался (hosted-сервер), git-доступ по SSH (`origin = git@gitverse.ru`), CI-секреты в репозитории отсутствуют.

## 📌 Финализация Session 87 (2026-12-13, чекпоинт v2.6)

1. **Зона 6 плана RN (L3-8) исполнена** — ветка `specs` `00fb6f6` → `57bca76` (6 коммитов): шаблоны `PLATFORM-TEMPLATE-IOS/ANDROID.md` переписаны как RN-оверрайды; 18 файлов `ios|android/spec.md` → оверрайды (Feature Notes по экранам, таблица «Аспект | RN base | Overlay», RN-чеклист, Jest + RNTL ≥80%, Maestro); 9 shared-спеков получили секцию `RN-реализация` (компоненты / состояния / API mapping); обновлены `INDEX.md`, `SHARED-TEMPLATE.md`, колонки design-токенов `iOS (SwiftUI)/Android (Compose)` → `iOS (RN)/Android (RN)`. Инвариант RULE-6 сохранён: 9 экранов × 4 файла. Откат — тег `specs-pre-rn` @ `00fb6f6` (запушен).
2. **main:** `open-spec.json` v1.1.0 (RN-семантика платформ + блок `rn_frontend_agent`); новые инструменты `scripts/convert-specs-to-rn-overlay.ps1` (dry-run / -Apply / -NotesFile) и `scripts/validate-spec-metadata.ps1` (порт python-валидатора — Python на машине отсутствует, потому проверка идёт PS-версией); `.gitignore` += `.worktrees/`, работа велась через `git worktree add .worktrees/specs-rn specs`.
3. **RULE-15 переписана (решение Human PO в этой сессии):** 15.1 — правки файлов, запуск команд и коммиты по зонам плана автономен; 15.2 — остановочные точки (L3-1…L3-4, push/удаление, финализация, чужая трек-ветка, смена объёма); 15.3 — диалоги «Сохранить изменения?» и подтверждений pwsh относятся к клиенту GigaCode и включаются Human PO. Rationale `docs/why/commit-autonomy-l1.md`; `12-binding.md` v1.3.0; `40-workflow.md`, `80-escalation.md` — ссылки.
4. **Метрики (RULE-13):** `SOURCE FROZEN` подтверждён повторно (новейшая запись `usage_record.jsonl` — 2026-12-04, 9 дней) → токены S86–S87 = **N/A (data loss)**; M1=27 505 226, M2=13 752 613, M7=611 185,74, C1=178 783,97 ₽ без изменений; `logs/token-consumption.csv` не менялся — коммита `chore(metrics)` нет by design. Привязка задач: `logs/session-task-registry.csv` (строка S87 → L3-8, ADR-014).
5. **Не закрыто:** зона 9 плана целиком (grep-аудит по всем live-артефактам main, не только specs); 46 маркеров `TODO(rn)` в оверрайд-таблицах — уточняются при реализации G-27/G-28 (Sprint 24); гейт 0.8 (ADR-015 Accepted + бюджет L3-9) и scaffold `src/mobile-rn` — вне объёма сессии.

## 📌 Финализация Session 88 (2026-12-14, чекпоинт v2.7)

1. **Закрыта зона 9 плана RN-миграции** (коммиты `895160b`, `963a7b6`, `301789b`, `9efeb12`): живые артефакты переведены на RN-слой — `Fazy/1-Design/Support-Feature-Design.md` (нативные implementation-секции вынесены в `docs/archive/design-native-impl/`, дизайн-слой не изменён — RULE-4), `Screen-Forms-Specification.md` v2.1, `Screen-Forms-Support-Feature.md`, `05-System-Architecture.md`, `APP-STORE-*-PREP.md` (снята ложная «код готов», добавлен RN-контур G-26…G-29), `project-plan-overview.md`, `MKTG/MASTER-PLAN.md`. Новый гейт-инструмент `scripts/audit-rn-native-mentions.ps1` (violations 0, легитимных 26), классы исключений зафиксированы в плане. План RN-миграции закрыт по всем зонам −1…9.
2. **Регламент клиента (RULE-15.3)**: найдены и задокументированы три места переключений в `gigacode-jetbrains 26.11.4` («Авто-подтверждение» — уровень проекта; «Заблокированные команды:» — уровень приложения; «Править автоматически» — панель чата), рабочий набор шаблонов, и два факта: матчинг по тексту команды агента (не по обёртке pwsh) и авто-staging при `write_file` → `docs/why/commit-autonomy-l1.md` (`fda8e54`).
3. **Утверждён и исполняется план SDD v2.0.0** (`.gigacode/plans/1797234206603-glowing-moon.plan.md`, PO: процесс + рантайм, гибрид IDE+headless, GitVerse + self-hosted CI в cloud.ru, машина = зеркало): E0 `3fbaff9` (тег `pre-sdd-v2`, `docs/archive/reorg-2026-12/scope.md`, **B-BUG-57**), E1 `c06f5c2` (18 профилей), E2 `19d4331` (`.gigacode/framework.md`, `13-runtime.md`, `14-reglament.md`, ADR-017…021, 5 why), E3 `f6b449c`/`2db0e7b`/`20fb570`/`1aae100`/`8fa1f61` (правки 00…90, G-35…G-37, TD-19…TD-21, L3-10…L3-13, ворота спринта, §CI-гейты, §Протокол конфликта, гейты 90.5/90.6), E4 `8193465` (L3-13: `specs/` в `main` 46 путей, `specs/changes/`, `open-spec.json` v1.2.0), E5-подготовка `62aed2d` (7 пайплайнов, `docs/agent-queue/` + скрипты, `infrastructure/SECRETS-REGISTRY.md`), E6-подготовка `fd99c40` (`scripts/mirror-sync.ps1`, проверен цикл bundle→verify→restore), E7 `0b35902` + `1ec1f9c` (L3-11: архив легаси + MANIFEST, затем DaT live-копий, −21 740 строк).
4. **Инциденты закреплены правилами:** (а) `git rm -- *.bak` удалил также архивные копии — выявлено гейтом `verify-legacy-archive.ps1 -PostDat`, восстановлено из `0b35902`, правило в `13-runtime.md` §13.8.4; (б) скрипты очереди коммитили весь индекс — 4 неопубликованных коммита схлопнуты `git reset --soft`, скрипты ограничены pathspec'ом; (в) битые символы в кириллице при массовых правках (+ предсуществующий в G-05) — введён построчный скан после каждой правки.
5. **Метрики (RULE-13):** `SOURCE FROZEN` подтверждён (новейшая запись 2026-12-04, 10,1 дня) → токены S88 = N/A; M1/M2/M7/C1 без изменений (27 505 226 / 13 752 613 / 611 185,74 / 178 783,97 ₽); `logs/token-consumption.csv` не изменился — коммита `chore(metrics)` нет by design; привязка задач — 5 строк S88 в `logs/session-task-registry.csv`; снапшот `backups/2026-12-14T18-06-…-checkpoint` создан локально и из-за `.gitignore += backups/` (ADR-020) в git не попадает.
6. **Не закрыто (следующий вход):** E5/E6 исполнение (G-36 раннер, расписание mirror, untrack `backups/` — L3-12) блоком стоит гейт 0.8 / бюджет L3-9; E8 (TD-16, M11–M14), E9 (`audit-rules-pointers.ps1`, `skills/`, `docs/agent-runs/`); L3-10 — развоз +39 SP по S23–25; B-BUG-55 VERIFIED и B-BUG-57 закрытие — за PO; RN-блок G-26…G-29 не начат. Детали: `docs/sessions/session-88.md`.

## 📌 Session 89 (2026-12-15, ход работ — чекпоинт не финализирован)

1. **Ревизия индексации и навигации (read-only).** Проверены все пути-кандидаты трёх корневых навигаторов: `CROSS-REFERENCE.md` v1.0 несёт уникальные тематические матрицы по живым файлам `Fazy/`; `PROJECT-INDEX.md` v1.1 — каталог живых корневых артефактов и единственный File Move Log (Session 68); `PROJECT-CONTEXT-HUB.md` v1.2 — метод частотности и ролевую матрицу. Все трое содержат десятки переехавших или несуществующих путей и дублируют норму RULE-7. Сверх них: висячая строка «Roadmap → ROADMAP-18-MONTH.md» внутри RULE-7; устаревшие блоки `README.md` (Session 76, «19/24», «TD 11+29 SP», `PROJECT-CONTEXT.md.bak`); ссылки на несуществующий `scripts/audit-rules-pointers.ps1` в `framework.md` и `14-reglament.md`.
2. **Заведён трек SDD v2.1.0:** план-график `.gigacode/plans/1797319661290-swift-lagoon.plan.md` (зоны Z1–Z8, 19 SP; хаб `NAVIGACIYA.md`; валидатор `scripts/audit-rules-pointers.ps1` + CI-гейт `nav-audit`; перенос навигаторов в `docs/archive/legacy/navigators-2026-11/`; реестры: gap G-38 + TD-22 + задачи PLAN-Z1…Z8). Стыковка с TD-19: валидатор создаётся один раз в TD-22, TD-19 сокращён до текстовых правок (2 → 1 SP).
3. **Решения PO по долгу записаны в реестры** (`817f72c`): B-BUG-57 → VERIFIED (ротация подтверждена PO; TD-20 освобождён от зависимости); L3-9 переосмыслен — бюджет фиксирует только PO, вместо него заведён gap G-39 и задача `docs/agent-queue/backlog/PLAN-G39-infra-arch.md` (`74c7fce`), ADR-015 остаётся Proposed; L3-10 исполнено — RN-блок остаётся в Sprint 24 без сдвига, хвост E5/E6/E8/E9 перенесён в Sprint 25–26 (`30-planning.md`); L3-12 уточнено — untrack `backups/` не исполняется (команды нет), расписание `mirror-backup` отложено до G-36; B-BUG-55 и G-31 не подтверждены, статусы сохранены.
4. **Счётчики сверены машинно:** 37 строк gaps в `20-scope.md` (14 CLOSED / 21 PENDING / 2 IN PROGRESS, 167 SP); `pwsh -File scripts/audit-agent-queue.ps1` → OK, 5 задач с Id.
5. **Заблокировано политикой клиента (L3-14):** команда PO на удаление `.worktrees/specs-rn` и ветки `checkpoint-78-small` выдана; сверка безопасности пройдена (ветка слита в `main`, покрыта 11 тегами, SHA на origin совпадает, worktree чист), но `git worktree remove` и `git branch -D` отклонены политикой безопасности клиента — исполняет Human PO вручную (`docs/sessions/session-89.md` раздел 5).
6. **Метрики (RULE-13):** SOURCE FROZEN подтверждён (новейшая запись 2026-12-04, возраст 10,8 дня) → токены S89 = N/A; M1/M2/M7/C1 без изменений (27 505 226 / 13 752 613 / 611 185,74 / 178 783,97 ₽); `logs/token-consumption.csv` не менялся — коммита `chore(metrics)` нет by design.
7. **L3-14 исполнено PO 2026-12-15 (итог):** worktree `.worktrees/specs-rn` удалён (`git worktree list` — только корень), ветка `checkpoint-78-small` удалена локально («Deleted branch … was 0491f64») и на origin («- [deleted]»); `0491f64` остаётся предком `main` и покрыт запушенными тегами, потерь нет. Чекпоинт обновлён до **v2.8**: HEAD anchor `5dfb4ff`, §Ветки и §L3-14, окно сессий 85–89, Gaps 38 / 186 SP, TD 13 / 46 SP, B-BUG-57 VERIFIED.
8. **L3-15 — условие закрытия B-BUG-55 переопределено PO:** CLI-путь недостижим (проверено: `Get-Command gigacode*` → пусто; `usage_record.jsonl` — 2510 байт, последняя запись 04.12.2026 15:05:35; содержимое не читалось). Носителем VERIFIED назначен TD-16 (адаптеры `scripts/collect-usage.ps1` + `logs/sources/`, раздельные M1-exact / M1-approx, SOURCE FROZEN по каждому источнику). Записи: `60-defects.md`, `70-techdebt.md` (TD-16: приоритет повышен, спринт 23–24), `docs/why/metrics-pipeline-2026-12.md` §Изменение условия закрытия (гейт 90.2), `80-escalation.md` L3-15; пороги и DoD не менялись.

## 📌 Финализация Session 89 (2026-12-15, чекпоинт v2.9)

1. **Трек SDD v2.1.0 закрыт в ядре: зоны Z1–Z6 исполнены (15 SP из 19).** Коммиты: `74c7fce` (план + PLAN-G39), `817f72c` (решения долга), `e136d2d` (сессия + история), `8661db5` + `e78a487` + `5dfb4ff` (Z1), `b05a2e1` + `58ffbf8` (Z2 — `scripts/audit-rules-pointers.ps1` и baseline), `dcf1b19` (B-BUG-58) + `449b97c` (Z3 — `NAVIGACIYA.md`), `b9505cc` (Z4 — RULE-7 / framework 2.1.0 / 50-testing / README), `eee6702` + `9cfc6e9` (Z5 — `docs/why/unified-navigation-hub.md`, ADR-022), `480c0d6` + `c02abaa` (Z6 — архив навигаторов). Остаток: Z7 (блокер — раннер G-36 из G-39), Z8 (закрытие реестров и ретро).
2. **Единый механизм навигации работает:** точка входа `NAVIGACIYA.md` (9 разделов, 14 ролей, тематические матрицы на `specs/`), источник нормы карты — RULE-7 (не переносился в хаб), машинный контроль `scripts/audit-rules-pointers.ps1` (`-Hub -Dup -Baseline -FailOnLiveDangling`) со снимком-журналом `docs/archive/reorg-2026-12/pointers-baseline-2026-12.md`; на финализации: **dangling=0, hub=ok, carrier-maps=1, exit 0** (было 3 dangling снимка Z2; попутно найден и исправлен собственный висячий указатель в ADR-022 — гейт поймал его на том же прогоне). Исторические 12+ live-документов и плановые носители — в allowlist (не правятся, не считаются).
3. **Легаси-навигаторы выведены из live (Z6, команда PO):** `git mv` `PROJECT-INDEX.md`, `PROJECT-CONTEXT-HUB.md`, `CROSS-REFERENCE.md` → `docs/archive/legacy/navigators-2026-11/` (renames без изменения содержимого), `MANIFEST.csv` +3 строки (83), новый режим гейта `scripts/verify-legacy-archive.ps1 -Navigators` → **3/3 sha256 OK, live-копий нет**, `-PostDat` → 83/83; потабличная сверка переноса ценности — `docs/archive/reorg-2026-12/navigators-move.md`; указатели переведены в README, хабе, RULE-7 и G-38.
4. **Решения PO по открытому долгу зафиксированы в реестрах:** L3-10 — RN-блок остаётся в Sprint 24, хвост SDD (E5/E6/E8/E9 ≈16 SP) → carry-over Sprint 25–26 (`30-planning.md` §Sprint 25–26, §Трек SDD v2.1.0); L3-9 — переосмыслен: бюджет фиксирует только PO, вместо него заведён gap **G-39** + задача `PLAN-G39-infra-arch.md`, ADR-015 остаётся Proposed; L3-12 — `untrack backups/` **не исполняется** (команды нет), расписание `mirror-backup` отложено до G-36; L3-14 — worktree и ветка `checkpoint-78-small` удалены (сверка merged + 11 тегов + совпадающий SHA на origin); L3-15 — закрытие B-BUG-55 перенесено на TD-16.
5. **Дефекты:** B-BUG-57 → **VERIFIED** (ротация подтверждена PO; значения не извлекались, purge истории отклонён ранее); **B-BUG-58 зарегистрирован и исправлен** (P2: `-SpecsRoot …\.worktrees\specs-rn\specs` в `validate-spec-metadata.ps1` / `convert-specs-to-rn-overlay.ps1` после удаления worktree — на specs в `main`, ADR-017; проверка 36 / 9×4 OK). Открытые: B-BUG-55 (RESOLVED, закрытие по TD-16).
6. **Реестры и счётчики:** `20-scope.md` — gaps **38** (14 CLOSED / 21 PENDING / 3 IN PROGRESS) = **186 SP** (новые G-38 19 SP, G-39 5 SP; сверка `git grep -c -E "^\| G-[0-9]+ "` → 38); `70-techdebt.md` — **13 записей = 46 SP** (TD-22 19 SP; TD-19 сокращена 2→1 SP, `depends_on: [PLAN-Z2]`); `12-binding.md` v1.5.0 (строки хаба и гейта); ярус `autokulibin-sdd/process` → **2.1.0**; `ADR-INDEX.md` — ADR-022, Total ADRs 22, версия документа 1.3; `README.md` без дублей состояния; `PROJECT-MASTER-PLAN-v1.0.md` — epic E-6, фаза P12/Sprint 26, правило 4 в §5.
7. **Метрики (RULE-13):** SOURCE FROZEN — возраст источника **11,1 дня** (запись 04.12 15:05; CLI не в PATH) → токены S89 = **N/A (data loss)**; M1 = 27 505 226, M2 = 13 752 613, M4 Process-Owner = 25 881 973, M7 = 611 185,74, C1 = 178 783,97 ₽; `logs/token-consumption.csv` не изменился → коммита `chore(metrics)` нет by design; привязка задач — строка S89 в `logs/session-task-registry.csv` (SP=15); следующий шаг учёта — TD-16 (L3-15).
8. **Бэкап:** `pwsh -File scripts/create-checkpoint-backup.ps1` — снапшот локально в `backups/` (в git не попадает: `.gitignore` + ADR-020, зеркалирование через S3/бандл после G-36).
9. **Не закрыто (следующий вход, 2026-12-16):** Z7 (после G-36 в рамках проекта G-39), Z8 (ретро и закрытие G-38/TD-22, пересчёт «Итого»), старт G-39 вместе с PO, TD-16 (носитель закрытия B-BUG-55), TD-19 по отчёту валидатора (`moved=32`, `shortref=73`), G-31 → G-26…G-29 (Sprint 24), `untrack backups/` (L3-12) — команда PO. План-график: `.gigacode/plans/1797319661290-swift-lagoon.plan.md`; детали сессии: `docs/sessions/session-89.md` раздел 8 «Задачи на завтра».

---

## 📌 Session 90 (2026-12-16, ход работ — чекпоинт не финализирован)

1. **Старт G-39 (проект архитектуры развёртывания инфраструктуры):** план-график `.gigacode/plans/1797424244730-lucky-island.plan.md`; формат работ — пошаговое интервью PO (зона C на паузе до команды PO); результаты проекта должны разлиться в задачи G-36 (self-hosted раннер), G-37 (зеркало/S3), TD-20 (секреты), PLAN-Z7 (CI-гейт) и уточнение ADR-015.
2. **Аудит каналов (зона A):** GitVerse MCP — рабочий (~68 инструментов); cloud.ru — подключения нет; официального Terraform-провайдера и MCP cloud.ru не обнаружено (registry 404; сторонние 0–2★ отклонены) → канал: REST API (`iam.api.cloud.ru` достижим) + S3-совместимый клиент; на машине нет terraform/s3-клиента/python; `mirror-sync.ps1 -ToS3` ждёт `S3_SYNC_CMD`/`S3_URI`. Ожидается шаг 0/1 PO: инвентарь кабинета, сервисный аккаунт `avtokulibin-agent-sa` (роль-читатель), ключи локально — значения в чат не вносятся (B-BUG-56/57).
3. **Введена RULE-16 «дешифровка идентификаторов»:** указание PO + **L3-16**; правки волны: `00-project.md`, `12-binding.md` v1.6.0, `80-escalation.md`, `NAVIGACIYA.md`, framework process-ярус **2.2.0**, rationale `docs/why/identifier-decoding.md` (гейт 90.2).
4. **Метрики (RULE-13):** SOURCE FROZEN подтверждён (источник 12 дней) → S90 токены N/A; M1=27 505 226, C1=178 783,97 ₽.
5. **Подключение cloud.ru исполнено (зона A):** официальный CLI `evo` v1.9.2 (Windows, sha256 сверен) → профиль `agent` (сервисный аккаунт `gigacode-service`, ключ до 2027-06-14, роль `platform.project.admin`); канал — после отказа от неподтверждённых Terraform/MCP-сторонних вариантов. Read-only инвентарь: **инфраструктура проекта «Антропыч» пуста** (только Default VPC + подсеть AZ-3 + авто-SG); потребление 46 дней ≈ 2 370 ₽ — серверless + БЯМ MiniMax M3 (кандидат замены GigaChat). Артефакты: `infrastructure/CLOUDRU-INVENTORY.md`, строка 12 SECRETS-REGISTRY, стык I-8 INTEGRATIONS.
6. **Ожидает PO:** ~~решение по сужению роли~~ → **решение 2026-12-16: оставить admin, раздельные роли позже**; ~~tenant_id~~ → дан (2026-12-16), `evo configure s3` выполнен, бакеты `antropych-web`/`antropych-apk` видны (SECRETS-REGISTRY строка 13 — API-ключ Foundation Models для LLM-канала); команда на продолжение интервью зоны C.

---

## 📌 Финализация Session 90 (2026-12-16, чекпоинт v3.0)

1. **Headline:** старт **G-39** (проект архитектуры развёртывания cloud.ru, план `.gigacode/plans/1797424244730-lucky-island.plan.md`): зона A — облако подключено официальным CLI **evo** (Evolution CMCP v1.9.2, sha256 сверен; профиль `agent` = сервисный аккаунт `gigacode-service`); зона B — введена **RULE-16** (дешифровка идентификаторов) по указанию PO = **L3-16**, process-ярус → 2.2.0.
2. **Инвентарь cloud.ru (read-only):** инфраструктура проекта «Антропыч» пуста (Default VPC, подсеть AZ-3, 3 авто-SG; ни ВМ/k8s/БД/AR/DNS); S3: бакеты `antropych-web` (`index.html` 338 КБ) и `antropych-apk`; потребление 01.11–16.12 ≈ 2 370 ₽ (serverless 1 365 ₽ + **БЯМ MiniMax M3 1 004 ₽**). Артефакт `infrastructure/CLOUDRU-INVENTORY.md`; строки 12–13 `SECRETS-REGISTRY`, стык I-8 `INTEGRATIONS`.
3. **LLM-канал:** эндпоинт `foundation-models.api.cloud.ru/v1` (OpenAI-совместимый); каталог 107 моделей доступен без ключа, включая `GigaChat/GigaChat-4-708B-A41` (1M ctx) и эмбеддинги (Giga-Embeddings, bge-m3, Qwen3) — кандидат закрытия «GigaChat остановлен» (ADR-005/ADR-015). health-check генерации — в следующей сессии после ввода нового ключа.
4. **Дефекты:** **B-BUG-58 → VERIFIED** (specs 36 OK + dangling=0); **B-BUG-59 зарегистрирован → RESOLVED** (FM-ключ в чате при вводе `Read-Host` без `-AsSecureString`; PO перевыпустил, старый удалён; VERIFIED после health-check). Урок вбит в процедуру: ввод секретов только `-AsSecureString`/скрытым вводом.
5. **Решения PO:** роль `platform.project.admin` у `gigacode-service` оставить (раздельные роли позже); формат работ по G-39 — пошаговое интервью (зона C на паузе); модель контура подтверждена: GitVerse — мастер, агенты в облаке (E5/G-36), локальная машина — зеркало + резерв в S3 (G-37); бакет гит-зеркала — ждёт команды.
6. **Реестры:** `20-scope.md` G-39 → 🟡 Частично (Итого: 14 CLOSED / 20 PENDING / 4 IN PROGRESS); очередь: `PLAN-G39` в `claimed/` (attempt 1); привязка токенов — строка S90 в `logs/session-task-registry.csv` (SP=3 частичное).
7. **Метрики (RULE-13):** SOURCE FROZEN (источник 12,1 дня; CLI не используется) → токены S90 = N/A; M1 = 27 505 226, C1 = 178 783,97 ₽ без изменений; `logs/token-consumption.csv` не изменился → коммита `chore(metrics)` нет by design; живой учёт — TD-16.
8. **Не закрыто (следующий вход):** health-check FM-ключа + `docs/why/model-choice.md`; запуск интервью зоны C (7 AC); A5 навыки `skills/`; A7b бакет `avtokulibin-mirror` + прогон ToS3/Restore; A6 отметка границ cloud.ru в `13-runtime.md` §13.8; Z7/Z8, TD-16/TD-19 — без изменений.

---

## 📌 Указание PO (2026-12-17, Session 91)

**A7b** (выбор бакета гит-зеркала `avtokulibin-mirror` vs `antropych-apk` + прогон `scripts/mirror-sync.ps1 -ToS3`/`-Restore`, часть G-37 (gap: режим зеркала + S3)) **отложен в конец очереди задач**: исполнение после A5 (`skills/`), A6 (границы cloud.ru в `13-runtime.md` §13.8), A9 (health-check FM-ключа), интервью зоны C и закрытия зоны D плана G-39. Носители: план `1797424244730-lucky-island`, `80-escalation.md` L3-12, `PROJECT-CHECKPOINT.md` v3.1.

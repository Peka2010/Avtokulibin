# PROJECT-CHECKPOINT — АвтоКулибин

**Версия чекпоинта:** v2.4 (Session 85 FINAL — зоны 3–7 плана RN + метрики B-BUG-55/ADR-016; структура v2.0 — Session 83)
**Полная история:** `docs/archive/checkpoint-history.md` · **Детали сессий:** `docs/sessions/`
**Чтение по ярусам (RULE-3 §3.4):** сначала этот файл до конца раздела «Ветки» (~60 строк) — глубже только при отсутствии данных
**Проект:** DTSNSSUM — AI-агент «Автоконсультант АвтоКулибин» | **Архитектура:** v16.0 (ADR-014 RN+Expo; design-артефакты — зона 5 плана, Session 85) | **План:** v9.0 (Mobile RN + Web; план-график `.gigacode/plans/1797073988139-tidy-moon.plan.md`)

---

## 📊 Executive Summary

| Параметр | Значение |
|----------|----------|
| **Всего сессий** | 84 |
| **Статус** | ✅ Session 85 FINAL (тег `session-85-final`) · план RN: зоны −1…5I, 7 исполнены; остаток: зона 6 (BLOCKED, команда 0.3), полный grep-аудит зоны 9 → S86 (очередь в `docs/sessions/session-85.md`) |
| **Git HEAD (anchor)** | `23f1be8` chore(backup) — финальный контентный; тег `session-85-final` = коммит чекпоинта v2.4; далее коммитов нет (RULE-3 §3.1, поз. C) |
| **Remote** | `git@gitverse.ru:Peka2010/Avtokulibin.git` · main синхронен с origin/main |
| **Спринт** | Sprint 21 COMPLETE (25 SP); Sprint 22 не открыт (TD 15→18 SP с TD-16 — в коридоре RULE-8 для S23: 22 SP) · трек S23–25 (`30-planning.md` v1.9) |
| **Метрики** | M1=27 505 226 · C1=178 783,97 ₽ — **заморожены с 04.12 (B-BUG-55)**: токены S80–S85 потеряны (GIGAIDE не логирует, кабинета нет); SOURCE FROZEN-детект активен; **ADR-016 Accepted** (TD-16, S23) — идеология: точность по method (exact/approx/billing) |
| **Открытый риск** | ⚠️ GigaChat API остановлен 2026-11-30 — миграция на cloud.ru решена архитектурно (ADR-015, Proposed), бюджет — гейт 0.8 / L3-9 · ⏳ план RN: зона 6 (specs-ветка) заблокирована командой 0.3 |

---

## 🌿 Ветки проекта

### `main` (Development Track)

| Параметр | Значение |
|----------|----------|
| **HEAD** | см. Executive Summary (anchor) |
| **Gaps** | 14/33 CLOSED, 19 PENDING — G-26…G-34 (RN/Infra, ADR-014/015); «Итого» пересчитана → **PLAN-TASK-01 закрыт окончательно** (перенос в 90-retro `e674387`, S85) |
| **Tech Debt** | 7 open = 18 SP: TD-05/08/10/11/14/15 (15 SP, S22) + **TD-16 (3 SP, ADR-016, S23)**; закрыто 8/16 |
| **Дефекты** | B-BUG-54 **VERIFIED**. **B-BUG-55** (P1): заморозка метрик 04.12–12.12, RESOLVED (`9957178`), VERIFIED — по первой CLI-сессии с живым jsonl. **B-BUG-56** (P2, OPEN): токен GitVerse передан в чате → ротация, см. `docs/why/mcp-gitverse.md` |
| **MCP** | ✅ `gitverse` (hosted, Streamable HTTP, 68 tools) — конфиг `~/.gigacode/settings.json` (вне git), секрет в `.protected-storage`; rationale `docs/why/mcp-gitverse.md` (S86, 2026-12-12) |

**Окно сессий (последние 5; полные описания — `docs/sessions/` и архив):**
- **Session 85** (2026-12-12, FINAL) — план RN зоны 3–5I+7; B-BUG-54 VERIFIED; **B-BUG-55**: токены S80–S85 = N/A (GIGAIDE не логирует, кабинет недоступен); фикс конвейера + **ADR-016 Accepted** (адаптеры exact/approx/billing) → **TD-16 (3 SP, S23)**. Детали: `docs/sessions/session-85.md`
- **Session 84** (2026-12-12, FINAL) — RN+Expo (ADR-014 Accepted, ADR-015 Proposed): L3-6…9, валидация v16.0 (гейт 0.7 APPROVED), правила 00/10 v2.1/12/20/30/50, AGENT-RN-018, G-26…G-34, трек S23–25
- **Session 83** (2026-12-11, FINAL) — B-BUG-54 (RCA+фикс A+B+C), сверка GitVerse, дыры метрик M3–M10 закрыты решениями PO, финансовый контур (C1=178,8k ₽), чекпоинт v2.0 «состояние+окно». Детали: `docs/sessions/session-83.md`
- **Session 82** (2026-12-11) — финализация сессии-цикла: RULE-3 triggers, RULE-13 metrics, RULE-15 diff, 12-binding. ✅ 7/7 задач Session 81
- **Session 81** (2026-12-11) — сессия-цикл: триггеры завершения, индексация, RULE-12, метрики M1-M10. ⚠️ 6 задач перенесены

**Приоритеты:** ⏳ P10: Phase 2 (Procurement) PENDING · ⏳ P11: Phase 3 (MVP) PLANNED · ✅ P0–P9 закрыты (см. архив)

**Ключевые артефакты:**
- `.gigacode/plans/1797073988139-tidy-moon.plan.md` — план-график RN-миграции (зоны 3–7 ✅ S85; остаток: 6, 9) · `ADR-INDEX.md` — ADR-014/015
- `infrastructure/ENVIRONMENTS.md` + `INTEGRATIONS.md` — реестр сред и стыков (ADR-015) · `Fazy/1-Design/07-Architecture-Change-Log-v16.0.md` — ACR-16.x
- `Fazy/2-Implementation/2.5-Design-Approval/APPROVAL-RECORD-v16.0-MOBILE-RN.md` — APPROVED 2026-12-12
- `.gigacode/rules/` — 11 файлов правил (единственный источник, RULE-7)
- `Sprints.md` — Sprint 0-21, 205 SP · `TOKEN-METRICS.md` + `logs/pricing.csv` — метрики и тарифы
- `docs/archive/checkpoint-history.md` — история чекпоинта (append-only)
- `docs/why/` — rationale изменений правил (Гейт 90.2): `checkpoint-head-anchor.md`, `checkpoint-tiered-reading.md`, `mcp-gitverse.md`
- `PROJECT-MASTER-PLAN-v1.0.md` — APPROVED

### Трековые ветки (HEAD на 2026-12-12, все есть на remote)

| Ветка | HEAD | Дата | Примечание |
|-------|------|------|-----------|
| `specs` | `00fb6f6` — OpenAPI, data-model, 9 экранов × 4 (46 файлов) | 2026-11-26 | snapshot-трек |
| `src/backend` | `8658f1a` — API + migrations + tests (118 файлов в дереве) | 2026-11-26 | ⚠️ вход: `PLAN-TRIGGER-01` (171 vs 118), `PLAN-TRIGGER-02` (TD-14 лог M8-M10) |
| `src/web` | `6e835bf` — UI code (53 файла) | 2026-11-26 | snapshot-трек |
| `src/mobile` | `be0e0b7` — iOS + Android нативные (120 файлов) | 2026-11-26 | **ARCHIVED** (ADR-014; тег `mobile-native-final`; RN → `src/mobile-rn`, создать в Sprint 24) |
| `checkpoint-78-small` | `0491f64` — src/ + backups/ | 2026-11-26 | ARCHIVED (Session 78) |
| `track/marketing-investor` | `47002a9` — ре-создана из main (исходная история утрачена: удалена с remote, SHA невосстановим; решение PO L3) | 2026-12-11 | MKTG: S0 NOT STARTED, план 218 SP; артефакты в `main/MKTG/` (7 файлов) |

---

## 🔄 Процедура обновления

> Единый источник — `.gigacode/rules/00-project.md` RULE-3:
> §3.1 финализация (контент → anchor-коммит чекпоинта → тег `session-{N}-final` → push --follow-tags)
> §3.2 индексация + сверка синхронности HEAD · §3.3 работа с чекпоинтом · **§3.4 ярусное чтение + диф-протокол**

**Инварианты структуры (RULE-11, v2.0):**
- ✅ в файле — только состояние + окно 5 сессий; новые строки истории → `docs/archive/checkpoint-history.md`
- ✅ буллит сессии ≤ 2 строк; подробности → `docs/sessions/session-{N}.md`
- ✅ ВСЕ ветки проекта в ОДНОМ чекпоинте; разрозненные чекпоинты запрещены

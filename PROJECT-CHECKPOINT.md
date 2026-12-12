# PROJECT-CHECKPOINT — АвтоКулибин

**Версия чекпоинта:** v2.1 (RULE-13 инициализация Session 84, 2026-12-12; структура v2.0 — Session 83)
**Полная история:** `docs/archive/checkpoint-history.md` · **Детали сессий:** `docs/sessions/`
**Чтение по ярусам (RULE-3 §3.4):** сначала этот файл до конца раздела «Ветки» (~60 строк) — глубже только при отсутствии данных
**Проект:** DTSNSSUM — AI-агент «Автоконсультант АвтоКулибин» | **Архитектура:** v15.2 | **План:** v8.0 (iOS + Android + Web)

---

## 📊 Executive Summary

| Параметр | Значение |
|----------|----------|
| **Всего сессий** | 84 |
| **Статус** | ▶ Session 84 открыта (RULE-13 init выполнен) · ✅ Session 83 FINAL (тег `session-83-final`) |
| **Git HEAD (anchor)** | `d1e5ac6` chore(backup) + финальный коммит чекпоинта = тег `session-83-final` (RULE-3 §3.1) |
| **Remote** | `git@gitverse.ru:Peka2010/Avtokulibin.git` · main синхронен с origin/main |
| **Спринт** | Sprint 21 COMPLETE (25 SP); Sprint 22 — не открыт (TD 15 SP, 20-24% — в норме RULE-8) |
| **Метрики** | M1=27 505 226 · M7=611 185.74/h · **C1=178 783,97 ₽** (GigaCode 6,5 ₽/1K — PO; RULE-13). Строка Session 83 появится в jsonl по закрытии окна → верификация M3/M4-тегирования на старте Session 84 |
| **Открытый риск** | ⚠️ GigaChat API остановлен 2026-11-30 (миграция на cloud.ru) — влияет на TD-14/продуктовый бэкенд |

---

## 🌿 Ветки проекта

### `main` (Development Track)

| Параметр | Значение |
|----------|----------|
| **HEAD** | см. Executive Summary (anchor) |
| **Gaps** | 14/24 CLOSED (58%), 10 PENDING — факт по таблице `20-scope.md` («Итого» устарела → `PLAN-TASK-01`) |
| **Tech Debt** | 6 open = 15 SP → Sprint 22 (TD-05, 08, 10, 11, 14, 15); закрыто 8/15 |
| **Дефекты** | B-BUG-54 IN REVIEW (VERIFIED на старте Session 84) — источник `60-defects.md` |

**Окно сессий (последние 5; полные описания — `docs/sessions/` и архив):**
- **Session 84** (2026-12-12, в работе) — RULE-13 init: M1=27 505 226 · M2=13 752 613 · M3=0 · M4=0 · M5=0 · M6=13 752 613 · M7=611 185.74/ч · M8–M10=N/A (TD-14) · C1=178 783.97 ₽. Детали: `docs/sessions/session-84.md`
- **Session 83** (2026-12-11, FINAL) — B-BUG-54 (RCA+фикс A+B+C), сверка GitVerse, дыры метрик M3–M10 закрыты решениями PO, финансовый контур (C1=178,8k ₽), чекпоинт v2.0 «состояние+окно». Детали: `docs/sessions/session-83.md`
- **Session 82** (2026-12-11) — финализация сессии-цикла: RULE-3 triggers, RULE-13 metrics, RULE-15 diff, 12-binding. ✅ 7/7 задач Session 81
- **Session 81** (2026-12-11) — сессия-цикл: триггеры завершения, индексация, RULE-12, метрики M1-M10. ⚠️ 6 задач перенесены
- **Session 80** (2026-12-09) — RULE-11 checkpoint maintenance, актуализация веток GitVerse, 11 Rules

**Приоритеты:** ⏳ P10: Phase 2 (Procurement) PENDING · ⏳ P11: Phase 3 (MVP) PLANNED · ✅ P0–P9 закрыты (см. архив)

**Ключевые артефакты:**
- `.gigacode/rules/` — 11 файлов правил (единственный источник, RULE-7)
- `Sprints.md` — Sprint 0-21, 205 SP · `TOKEN-METRICS.md` + `logs/pricing.csv` — метрики и тарифы
- `docs/archive/checkpoint-history.md` — история чекпоинта (append-only)
- `docs/why/` — rationale изменений правил (Гейт 90.2): `checkpoint-head-anchor.md`, `checkpoint-tiered-reading.md`
- `PROJECT-MASTER-PLAN-v1.0.md` — APPROVED

### Трековые ветки (HEAD на 2026-12-11, все есть на remote)

| Ветка | HEAD | Дата | Примечание |
|-------|------|------|-----------|
| `specs` | `00fb6f6` — OpenAPI, data-model, 9 экранов × 4 (46 файлов) | 2026-11-26 | snapshot-трек |
| `src/backend` | `8658f1a` — API + migrations + tests (118 файлов в дереве) | 2026-11-26 | ⚠️ вход: `PLAN-TRIGGER-01` (171 vs 118), `PLAN-TRIGGER-02` (TD-14 лог M8-M10) |
| `src/web` | `6e835bf` — UI code (53 файла) | 2026-11-26 | snapshot-трек |
| `src/mobile` | `be0e0b7` — iOS + Android (120 файлов) | 2026-11-26 | snapshot-трек |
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

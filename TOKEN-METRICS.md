# TOKEN-METRICS — Метрики потребления токенов GigaCode/GigaChat

> 📎 [📋 Project Index](PROJECT-INDEX.md) — Навигация по всем артефактам проекта

**Дата создания:** 2026-11-19
**Дата начала сбора данных:** 2026-11-19
**Проект:** DTSNSSUM — AI-агент «АвтоКулибин»
**Назначение:** Финансовый анализ, расчёт себестоимости, сравнение с наймом физических лиц

---

## 📊 Источник данных

**Файл:** `logs/token-consumption.csv`

**Формат CSV (10 колонок):**

| Колонка | Описание |
|---------|----------|
| `date` | Дата вызова (ISO 8601) |
| `source` | GigaCode (чат) / Backend (API) |
| `task_id` | ID задачи (FE-47-01, BE-21-03, или пусто) |
| `sp` | Story Points задачи |
| `role` | Роль агента (Frontend, Backend, Architect, Designer, QA) |
| `prompt_tokens` | Токены на вход (контекст + промпт) |
| `completion_tokens` | Токены на выход (ответ) |
| `total_tokens` | Сумма prompt + completion |
| `cached_tokens` | Использованный кэш (GigaCode) |
| `call_count` | Количество API-вызовов в сессии |

**Размер одной записи:** ~100 байт (CSV) — в 10 раз меньше JSONL.

---

## 🔗 Связь сессия→задача→SP (авто-извлечение из git, решение PO 2026-12-11)

Калькулятор `scripts/calculate-token-metrics.ps1` строит привязку автоматически:

1. Для каждой строки CSV берётся календарный день сессии;
2. Из сообщений коммитов `main` за этот день извлекаются ID: `FE/BE/IOS/AND/QA/DEVOPS/UI-XX-YY`, `G-NN`, `TD-NN`, `B-BUG-NNN`;
3. SP подтягиваются из реестров: `20-scope.md` (G-*), `70-techdebt.md` (TD-*), `60-defects.md` (SP Estimate у B-BUG-*);
4. M3 = токены тегированных сессий / суммарный SP уникальных задач; M6 = токены / уникальные задачи;
5. Аудит — `logs/session-task-map.csv` (пересоздаётся при каждом расчёте).

**Конвенция тегирования коммитов (обязательна с 2026-12-11):** любой коммит, продвигающий задачу/гэп/баг/TD, обязан содержать его ID в сообщении — формат `type(scope): … (ID)` или заголовок `fix(G-11): …`. Коммиты без ID при наличии активной задачи не учитываются в M3/M6 (попадут в «untagged» в аудите). Нерешённые исторические сессии (12-02, 12-04) не бэкфиллятся — артефакты коммитов тех дней не ссылались на задачи; M3 накапливается с момента введения конвенции.

**Метрика покрытия** (контроль Process-Owner): доля сессий с хотя бы одним найденным ID — `Session→task coverage` в выводе калькулятора; целевое значение 100% с Sprint 22.

**Второй источник привязки — реестр (B-BUG-55, 2026-12-12):** `logs/session-task-registry.csv` (`session_date,task_ids,note`) — заполняется Process-Owner на финализации, когда ID задачи не попали в сообщения коммитов (документ-сессии, planning-волны без рабочих коммитов задач). Роль — по префиксу ID; SP — из тех же реестров.

## ⚠️ Инцидент заморозки источника (2026-12-04 → 2026-12-12, B-BUG-55)

M1/M2/C1 не менялись три сессии: `usage_record.jsonl` пишется **только CLI** GigaCode; с 04.12 работа велась в **GIGAIDE** (токены потребления не логирует), плюс `~/.gigacode/settings.json` был повреждён 04.12. Токены S80–S85 невосстановимы — для периода значения считаются **N/A (data loss)**, не «старыми». Парсер теперь выдаёт `SOURCE FROZEN` при возрасте записей >3 суток. Rationale/фиксы: `docs/why/metrics-pipeline-2026-12.md`.

---

## 🎭 Атрибуция ролей (M4/M5) — маппинг по scope коммита (решение PO 2026-12-11)

Роль каждого коммита окна сессии определяется по приоритету: **1) scope коммита → таблица scopes; 2) префикс task-ID → таблица prefixes; 3) Unassigned**. Токены сессии делятся между ролями пропорционально числу коммитов роли; задача закреплена за ролью первого упомянувшего её коммита. `M4[role] = токены роли / SP задач роли`; `M5 = среднее ненулевых M4`. Реализация: `scripts/calculate-token-metrics.ps1` (таблицы `$scopeRole`/`$prefixRole`), аудит — колонка `role_split` в `logs/session-task-map.csv`.

**Scopes → роли (`10-roles.md`):**

| Scope коммита | Роль |
|---------------|------|
| checkpoint, repo, metrics, retro, process | Process-Owner (90) |
| rules, specs, api, data-model | Architect (00) |
| planning, scope, sprint, backlog | Planner (30) |
| backend, be, src/backend, mobile, ios, android | Implementer (40) |
| web, ui, frontend, src/web | Web-Frontend (40) |
| test, tests, qa, defects | Tester (50) |
| techdebt, debt | TechDebt-Owner (70) |
| infra, ci, deploy, scripts, config | SRE-Engineer (45) |
| release | Release-Manager (45) |
| perf | Performance-Engineer (50) |
| data, migration, kb | Data-Engineer (45) |

**Префиксы ID → роли:** `FE-` → Web-Frontend · `BE-/IOS-/AND-/G-` → Implementer · `QA-` → Tester · `DEVOPS-` → SRE-Engineer · `DB-/DATA-` → Data-Engineer · `TD-` → TechDebt-Owner · `B-BUG-` → Defect-Owner · `PLAN-` → Planner.

⚠️ Поддержание: при изменении таблиц править синхронно `$scopeRole/$prefixRole` здесь и в скрипте (RULE-7: определение — этот файл, код — реализация).

---

## 📈 Метрики (10 штук)

| # | ID | Название | Ед. изм. |
|---|-----|----------|----------|
| 1 | `M1::TOTAL_LIFETIME_TOKENS` | Общее потребление с начала проекта | tokens |
| 2 | `M2::TOKENS_PER_SESSION` | Потребление за одну сессию | tokens/session |
| 3 | `M3::TOKENS_PER_STORY_POINT` | Токены на один SP | tokens/SP |
| 4 | `M4::TOKENS_PER_AGENT_ROLE_PER_SP[role]` | Токены ролью на SP | tokens/role/SP |
| 5 | `M5::AVG_TOKENS_PER_AGENT_PER_SP` | Среднее на агента на SP | tokens/agent/SP |
| 6 | `M6::TOKENS_PER_TASK` | Токены на одну задачу | tokens/task |
| 7 | `M7::TOKENS_PER_HOUR` | Токены проекта в час | tokens/hour |
| 8 | `M8::TOKENS_PER_DIAGNOSIS_REQUEST` | Токены на запрос диагностики | tokens/req |
| 9 | `M9::TOKENS_PER_DIAGNOSIS_WITH_KB_CACHE` | Токены диагностики с KB | tokens/req |
| 10 | `M10::DATA_VOLUME_PER_DIAGNOSIS` | Объём данных на диагностику | bytes/req |

---

## 💰 Финансовый расчёт

> **Единый источник тарифов (RULE-7): `logs/pricing.csv`** — туда вносятся/обновляются цены; калькулятор читает его и добавляет строки `C1/C1a/C1b` (₽) в `logs/token-metrics-calculation.csv`. Дублирующая таблица в `TOKEN-LOGS.md` свёрнута в ссылку 2026-12-11.

**Сведено из официальной документации (developers.sber.ru, юр. тариф, вкл. НДС, ₽ за 1000 токенов; дата получения 2026-12-11):**

| Модель | Синхронно | Асинхронно |
|--------|----------:|-----------:|
| GigaChat-2-Lite | 0,065 | 0,0325 |
| GigaChat-2-Pro (default для диагностики) | 0,5 | 0,25 |
| GigaChat-2-Max | 0,65 | 0,325 |
| /embedding (RAG/KB) | 0,014 | — |
| /ai-check | 0,5 ₽/запрос | — |

**Минимальный платёж:** 600 ₽/мес (вкл. НДС).

⚠️ **Критично:** GigaChat API остановлен **2026-11-30** («после этой даты запросы к GigaChat API обрабатываться не будут»); модели, каталог и актуальные цены — на **cloud.ru**. Зафиксировано как last-known; обновление — при реализации `TD-14`/`PLAN-TRIGGER-02` (сверка с каталогом cloud.ru и договором).

### Себестоимость задачи

```
cost(task) = Σ(tokens / 1000 × price_rub_per_1k) — строки, привязанные к задаче
             через logs/session-task-map.csv
```

Автоматизация per-task — после закрытия `TD-14` и появления строк `source=Backend`.

### Сравнение с наймом

**GigaCode (IDE):** ставка принята Human PO 2026-12-11 — **65 ₽ за 10 000 токенов = 6,5 ₽ за 1000 токенов** (строка `GigaCode` в `pricing.csv`, default=1 для источника GigaCode). Публичного прайс-листа нет — ставка из условий договора/оценки PO; НДС не указан.

**₽/час ролей:** строки `role,*,hire_rate` в `pricing.csv` = `TBD` — отложено решением PO 2026-12-11, отслеживается как `TD-15` (Sprint 22).

---

## 🔄 Сбор данных

### Backend (GigaChat API)

```bash
# Включить логирование (один раз в .env)
echo "GIGACHAT_LOG_TOKENS=true" >> src/backend/.env

# Все API-вызовы автоматически пишутся в logs/token-consumption.csv
```

> **Статус (2026-12-11):** middleware не реализован, M8-M10 = N/A. Исполнение по триггеру `PLAN-TRIGGER-02` (`30-planning.md`), учтено как `TD-14` (3 SP, Sprint 22).

### GigaCode (чат с AI)

```bash
# Парсить usage_record.jsonl в CSV
# ⚠️ usage_record пишется ТОЛЬКО CLI-версией; GIGAIDE-сессии в нём отсутствуют (B-BUG-55)
bash scripts/parse-gigacode-to-csv.sh

# GIGAIDE НЕ пишет usage_record — источник только CLI (~/.gigacode/usage_record.jsonl)
# Скрипт преобразует в logs/token-consumption.csv
```

### Расчёт метрик

```bash
# Посчитать все 10 метрик из CSV
bash scripts/calculate-token-metrics.sh
```

---

## 📎 Связанные документы

| Документ | Связь |
|----------|-------|
| [TOKEN-LOGS.md](TOKEN-LOGS.md) | Описание CSV-формата и финансовый шаблон |
| [DEV-CHECKPOINT.md](DEV-CHECKPOINT.md) | Session tracking |
| [BUG-TRACKER.md](BUG-TRACKER.md) | B-BUG-49 (INFRA — token logging) |
| [PROJECT-MASTER-PLAN-v1.0.md](PROJECT-MASTER-PLAN-v1.0.md) | Бэклок задач для тегирования |

---

**Дата создания:** 2026-11-19
**Владелец метрик:** Product Owner, АвтоКулибин
**Кто обязан соблюдать:** Все члены мультиагентной команды (разработчики, QA, AI-агенты)
**Формат хранения:** `logs/token-consumption.csv` — компактный CSV с только счётчиками токенов

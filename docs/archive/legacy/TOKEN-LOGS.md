# TOKEN-LOGS — Потреблённые токены проекта АвтоКулибин

> 📎 [📋 Project Index](PROJECT-INDEX.md) — Навигация по всем артефактам проекта

**Проект:** DTSNSSUM — AI-агент «АвтоКулибин»  
**Начало сбора:** 2026-11-19  
**Источник:** `logs/token-consumption.csv`  
**Назначение:** Финансовый анализ, расчёт себестоимости, сравнение с наймом физических лиц

---

## 📊 Метрики для финансовой модели

| # | Поле | Описание |
|---|------|----------|
| 1 | `date` | Дата вызова (ISO 8601) |
| 2 | `source` | GigaCode (чат) / Backend (API) |
| 3 | `task_id` | ID задачи (FE-47-01, BE-21-03, или NULL для ad-hoc) |
| 4 | `sp` | Story Points задачи |
| 5 | `role` | Роль агента (Frontend, Backend, Architect, Designer, QA) |
| 6 | `prompt_tokens` | Токены на вход (контекст + промпт) |
| 7 | `completion_tokens` | Токены на выход (ответ) |
| 8 | `total_tokens` | Сумма prompt + completion |
| 9 | `cached_tokens` | Использованный кэш (GigaCode) |
| 10 | `call_count` | Количество API-вызовов в сессии |

---

## 💰 Целевой расчёт

> **Единый источник тарифов — `logs/pricing.csv`** (RULE-7, схлопнуто 2026-12-11; значения и источники — в `TOKEN-METRICS.md` §Финансовый расчёт). Себестоимость считается `scripts/calculate-token-metrics.ps1` в строки C1/C1a/C1b файла `logs/token-metrics-calculation.csv`.

---

**Дата создания:** 2026-11-19  
**Владелец данных:** Product Owner, АвтоКулибин  
**Кто обязан соблюдать:** Все AI-агенты мультиагентной команды

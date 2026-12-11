# Session 83 — детали (2026-12-11)

**Темы сессии:** актуализация чекпоинта · сверка local↔GitVerse · B-BUG-54 (RCA+фикс) · дыры метрик M3–M10 · финансовый контур ₽ · структура чекпоинта v2.0.

## Хронология (коммиты)

| Артефакт | Коммит/Решение |
|----------|----------------|
| v1.6: индексация (HEAD `3e3759e`, gaps 14/24 по факту, TD 4 open; артефакты → `.gigacode/rules/`; ROADMAP-18-MONTH.md удалён из списка — отсутствует в main) | `6d4a6d6` |
| v1.7: сверка с GitVerse: HEAD-ы трек-веток (`specs` `00fb6f6`, `src/backend` `8658f1a`, `src/web` `6e835bf`, `src/mobile` `be0e0b7`, `checkpoint-78-small` `0491f64`); `track/marketing-investor` удалена с remote (SHA невосстановим) → воссоздана из main (решение PO, L3); локальные отслеживающие ветки; теги `session-81-final`, `session-82-final`, `sprint-21-complete`, `session-83-checkpoint-v1.7` | `47002a9` |
| Наблюдения → задачи: `PLAN-TASK-01` (строка «Итого» 20-scope.md 17/7 vs факт 14/10), `PLAN-TRIGGER-01` (src/backend 171 vs 118 — при входе в трек) | `071fd1f` |
| B-BUG-54: HEAD в чекпоинте отстаёт на коммит финализации (структурно: коммит не содержит свой SHA). Фикс A+B+C (решение PO): anchor HEAD, тег-якорь `session-{N}-final`, запрет коммитов после чекпоинта; синхронность при сверке → без пере-актуализации | `26877b4`, rationale `docs/why/checkpoint-head-anchor.md` |
| M3/M6: авто-извлечение task ID из git log окон сессий; ID→SP из 20-scope/70-techdebt/60-defects; аудит `logs/session-task-map.csv`; конвенция тегирования коммитов | `882e767` |
| M4/M5: атрибуция ролей (13 ролей 10-roles.md) по приоритету ID-префикс > scope коммита; `role_split` в аудите | `8fd591a` |
| M8–M10: отложены триггером `PLAN-TRIGGER-02` + `TD-14` (3 SP, Sprint 22) | `5da2267` |
| Финансы: `logs/pricing.csv` — единый источник тарифов; официальные GigaChat (developers.sber.ru, юр., ₽/1K): Lite 0,065 / Pro 0,5 / Max 0,65 sync, async ×0,5, embedding 0,014, мин 600 ₽/мес; ⚠️ GigaChat API остановлен 2026-11-30 → cloud.ru; GigaCode: ставка PO 65 ₽/10K = 6,5 ₽/1K → **C1 = 178 783,97 ₽** lifetime | `918431f`, `cfab7ea` |
| TD-15 (сравнение с наймом, ₽/час ролей) — отложено решением PO | `d1f3851` |
| Структура чекпоинта v2.0 «состояние + окно» (пункты 1+3+4, утверждено PO): история → `docs/archive/checkpoint-history.md`, детали сессий → `docs/sessions/`, протокол ярусного чтения → RULE-3 §3.4 | этот коммит, rationale `docs/why/checkpoint-tiered-reading.md` |

## Итоги финализации

- Финализация впервые выполнена по новому регламенту RULE-3 §3.1 (B-BUG-54 fix): контентные коммиты → anchor `d1e5ac6` → коммит чекпоинта → тег `session-83-final` → push --follow-tags
- **Замечание (устранено в сессии):** `create-checkpoint-backup.ps1` был одноразовым с хардкодом имени — перотёр снапшот session-82 (восстановлен из git) → параметризован `-Session`
- **Проверки на старте Session 84:** (1) строка Session 83 появится в usage_record.jsonl после закрытия окна → калькулятор должен показать M3>0 и M4 с ролью Defect-Owner; (2) индексация §3.2 — синхронность без пере-актуализации → B-BUG-54 VERIFIED; (3) чтение чекпоинта по §3.4 — только ярус R1

## Изменённые правила
- `00-project.md`: RULE-3 §3.1/§3.2 (B-BUG-54), §3.4 (чтение), RULE-11 (структура v2.0)
- `90-retrospective.md`: Гейт 90.4 (порядок финализации)
- `30-planning.md`: PLAN-TASK-01, PLAN-TRIGGER-01/02
- `60-defects.md`: B-BUG-54 (IN REVIEW)
- `70-techdebt.md`: TD-14, TD-15
- `12-binding.md`: артефакты RULE-3/RULE-11
- `TOKEN-METRICS.md` / `TOKEN-LOGS.md`: связи сессия→задача→SP, атрибуция ролей, финансовый контур, RULE-7-схлопывание

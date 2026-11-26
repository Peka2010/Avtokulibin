# MKTG TRACK — Маркетинг & Инвесторские Материалы

**Ветка Git:** `track/marketing-investor`
**Цель:** Получение одобрения LPTD Сбера на продолжение и масштабирование
**Фаза:** 3.0 — Investor Readiness
**Спринты:** S0-S27 (218 SP)

---

## 👥 Маркетинговая Мультиагентная Команда (5 агентов)

### Структура

```
[Human PO / LPTD]
     │
     ▼
[Agent-Marketing-PM] ←───────────── Координатор (P0)
     │
     ├──→ [Agent-Market-Analyst] ←── Анализ рынка, TAM/SAM/SOM (P0)
     ├──→ [Agent-Brand-Promoter] ←── Pitch deck, demo, promo (P0)
     ├──→ [Agent-Business-Analyst] ←─ Business case, ROI (P1)
     └──→ [Agent-Content-Creator] ←── Демо-ролики, визуалы (P1)
```

### Документация команды

| Документ | Описание | Путь |
|----------|----------|------|
| **Архитектура** | Состав, роли, pipeline, контракты | [TEAM-ARCHITECTURE.md](TEAM-ARCHITECTURE.md) |
| **Должностные инструкции** | Обязанности, полномочия, запреты, QG | [AGENT-ROLES.md](AGENT-ROLES.md) |
| **Регламент работы** | Процессы, конфликты, форматы, phases | [WORK-REGULATIONS.md](WORK-REGULATIONS.md) |
| **Матрица эскалаций** | Уровни, SLA, templates, contacts | [ESCALATION-MATRIX.md](ESCALATION-MATRIX.md) |

### Cross-Track Interaction

Marketing агенты **читают** `track/development` для контекста:
- `PROJECT-CONTEXT.md` → vision, stack, architecture
- `DEV-CHECKPOINT.md` → текущий статус разработки
- `Fazy/1-Design/` → API contract, design specs
- `DESIGN-REVIEW-PROTOTYPE.html` → визуальные референсы

Marketing агенты **НЕ модифицируют** файлы `track/development` без явного запроса.

---

## 📁 Структура

```
MKTG/
├── INDEX.md                         ← Эта страница
├── 3.0-Investor-Deck/               ← Презентация для LPTD (54 SP, S0-S5)
├── 3.1-Demo-Materials/              ← Демо-материалы (52 SP, S6-S11)
├── 3.2-Business-Case/               ← Бизнес-кейс (34 SP, S12-S15)
├── 3.3-Market-Analysis/             ← Анализ рынка (26 SP, S16-S19)
├── 3.4-Risk-Register/               ← Реестр рисков (13 SP, S20-S22)
└── 3.5-Internal-Approvals/          ← Согласования (39 SP, S23-S27)
```

---

## 📊 Текущий статус

| Метрика | Значение |
|---------|----------|
| **Последний спринт** | S0 — Project Context Extraction ✅ |
| **Спринтов осталось** | 27 (S1-S27) |
| **SP осталось** | 213 |
| **Целевая дата LPTD** | ~2026-12-18 (W8 от старта) |
| **Следующий спринт** | S1 — Vision & Value Proposition (8 SP) |

---

## 📋 Спринты

| Спринт | SP | Фаза | Статус |
|--------|:--:|------|--------|
| **S0** | 5 | 3.0 Investor Deck | ✅ COMPLETE |
| **S1-S5** | 54 | 3.0 Investor Deck | ⬜ PENDING |
| **S6-S11** | 52 | 3.1 Demo Materials | ⬜ PENDING |
| **S12-S15** | 34 | 3.2 Business Case | ⬜ PENDING |
| **S16-S19** | 26 | 3.3 Market Analysis | ⬜ PENDING |
| **S20-S22** | 13 | 3.4 Risk Register | ⬜ PENDING |
| **S23-S27** | 39 | 3.5 Internal Approvals | ⬜ PENDING |

---

## 🎯 Ключевые deliverables

| Deliverable | Фаза | Статус |
|-------------|------|--------|
| 30-slide Pitch Deck | 3.0 | ⬜ |
| Demo Reel (3-min) | 3.1 | ⬜ |
| ROI Model | 3.2 | ⬜ |
| Market Analysis (TAM/SAM/SOM) | 3.3 | ⬜ |
| Risk Register | 3.4 | ⬜ |
| **LPTD Approval** | 3.5 | ⬜ |

---

## 🔗 Навигация

- **DEV Track:** [DEV/INDEX.md](../DEV/INDEX.md)
- **Мастер-план:** [MASTER-PLAN.md](MASTER-PLAN.md)
- **Чекпоинт:** [MKTG-CHECKPOINT.md](MKTG-CHECKPOINT.md)
- **Быстрый старт:** [QUICK-START.md](QUICK-START.md)
- **Переключение:** `git checkout master` (DEV) | `git checkout track/marketing-investor` (MKTG)

---

*Последнее обновление: 2026-10-29*

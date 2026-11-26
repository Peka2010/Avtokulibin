# MKTG WORK REGULATIONS — Регламент Работы Маркетинговой Мультиагентной Команды

**Ветка:** `track/marketing-investor`
**Версия:** 1.0.0
**Дата:** 2026-10-30
**Статус:** ✅ ОБЯЗАТЕЛЕН К ИСПОЛНЕНИЮ

---

## Оглавление

1. [Назначение документа](#1-назначение-документа)
2. [Структура проекта и слои](#2-структура-проекта-и-слои)
3. [Типовые сценарии взаимодействия](#3-типовые-сценарии-взаимодействия)
4. [Регламенты процессов](#4-регламенты-процессов)
5. [Протокол конфликтов](#5-протокол-конфликтов)
6. [Форматы передачи данных](#6-форматы-передачи-данных)
7. [Критерии перехода между фазами](#7-критерии-перехода-между-фазами)

---

## 1. Назначение документа

Этот документ определяет:

- **Как маркетинговые агенты взаимодействуют** друг с другом при создании investor materials
- **Какие данные передаются** между агентами и в каком формате
- **Как разрешаются конфликты** интересов и блокировки
- **Какие критерии** должны быть выполнены для перехода между фазами (3.0-3.5)
- **Что делать агенту**, когда он не может принять решение самостоятельно

**Обязательность:** Каждый агент обязан следовать этому регламенту. Нарушение = Quality Grade = FAILED.

---

## 2. Структура проекта и слои

```
Уровень 1: ПРОЕКТ (АвтоКулибин — DTSNSSUM)
  │
  ├── Уровень 2: ФАЗА (3.0-3.5 Marketing Track)
  │     │
  │     └── Уровень 3: СПРИНТ (1-2 недели, 3-5 задач)
  │           │
  │           └── Уровень 4: ЗАДАЧА (≤ 8 часов, один owner)
```

### 6 Фаз маркетинга

| Фаза | Номер | Спринты | Длительность | Результат |
|------|-------|---------|-------------|-----------|
| **Investor Deck** | 3.0 | S0-S5 | 6 спринтов | 30-slide pitch deck |
| **Demo Materials** | 3.1 | S6-S11 | 6 спринтов | Demo reel, screenshots |
| **Business Case** | 3.2 | S12-S15 | 4 спринта | ROI model, funding ask |
| **Market Analysis** | 3.3 | S16-S19 | 4 спринта | TAM/SAM/SOM, personas |
| **Risk Register** | 3.4 | S20-S22 | 3 спринта | Risk matrix, compliance |
| **Internal Approvals** | 3.5 | S23-S27 | 5 спринтов | LPTD approval |

> **Правило:** Фаза N+1 НЕ начинается, пока Quality Gate фазы N не вернёт `excellent` или `good`.

---

## 3. Типовые сценарии взаимодействия

### Сценарий 1: Создание Investor Deck (3.0)

```
[Marketing-PM]
     │
     ├─→ [Market-Analyst]: "Нужен TAM/SAM/SOM, competitors, personas"
     │        │
     │        ▼
     │   [MARKET-ANALYSIS.md] + [COMPETITIVE-LANDSCAPE.md]
     │
     ├─→ [Brand-Promoter]: "Создать pitch deck, value proposition"
     │        │
     │        ├─→ (читает из Market-Analyst output)
     │        ├─→ (читает DEV-CHECKPOINT.md для accuracy)
     │        │
     │        ▼
     │   [INVESTOR-DECK-v1.pptx] + [ONE-PAGER.md]
     │
     ├─→ [Business-Analyst]: "Funding ask, resource plan"
     │        │
     │        ▼
     │   [FUNDING-ASK-v1.md] + [RESOURCE-PLAN-v1.md]
     │
     ▼
[Marketing-PM] Consolidates → Quality Gate → LPTD Review
```

### Сценарий 2: Demo Materials (3.1)

```
[Marketing-PM]
     │
     └─→ [Brand-Promoter]: "Demo reel script, screenshot list"
              │
              ▼
          [DEMO-REEL-SCRIPT.md]
              │
              └─→ [Content-Creator]: "Create iOS/Android screenshots, demo reel"
                       │
                       ├─→ (читает DESIGN-REVIEW-PROTOTYPE.html из DEV track)
                       ├─→ (читает design tokens из Fazy/1-Design/)
                       │
                       ▼
                   [IOS-Screenshots/] + [ANDROID-Screenshots/]
                       + [DEMO-REEL-v1.mp4]
```

### Сценарий 3: Business Case (3.2)

```
[Marketing-PM]
     │
     └─→ [Business-Analyst]: "ROI model, infra budget, 3-year projection"
              │
              ├─→ (читает INFRASTRUCTURE-REQUIREMENTS.md из DEV track)
              ├─→ (читает TAM/SAM/SOM от Market-Analyst)
              │
              ▼
          [ROI-MODEL-v1.xlsx] + [INFRASTRUCTURE-BUDGET.md]
              + [RESOURCE-PLAN-v1.md]
```

---

## 4. Регламенты процессов

### Регламент 1: Quality Gate Process

Каждый агент проходит Quality Gate перед завершением задачи.

```
Quality Gate Process:
     │
     ├─ Шаг 1: Agent self-evaluation
     │   • Проверяет output по критериям quality gate
     │   • Если pass → quality_grade: EXCELLENT/GOOD
     │   • Если fail → quality_grade: NEEDS_REVISION/FAILED
     │
     ├─ Шаг 2: Если NEEDS_REVISION
     │   • Agent retry → выполняет node заново
     │   • Max retry: 3
     │   • После 3 fail → quality_grade: FAILED, эскалация
     │
     └─ Шаг 3: Если FAILED
         • Agent останавливает workflow
         • Publishing AgentResult со status: ERROR
         • Эскалация через Marketing-PM
```

### Регламент 2: Cross-Track Data Access

```
Cross-Track Data Access:
     │
     ├─ Marketing агенты МОГУТ читать:
     │   • Fazy/ (документация, дизайн, architecture)
     │   • DEV-CHECKPOINT.md (статус разработки)
     │   • PROJECT-CONTEXT.md (видение продукта)
     │   • DESIGN-REVIEW-PROTOTYPE.html (визуалы)
     │
     ├─ Marketing агенты НЕ МОГУТ:
     │   • Модифицировать файлы track/development
     │   • Делать git commits в другую ветку
     │   • Удалять файлы другой ветки
     │
     └─ Исключение:
         • Если Marketing-PM явно запрашивает: "перенеси X в DEV"
         • Только через явную команду от Human PO
```

### Регламент 3: Data Format Standards

**Sprint Backlog (Marketing-PM output):**
```json
{
  "sprint_backlog": [
    {
      "task_id": "MKTG-TASK-001",
      "title": "String",
      "assigned_to": "agent-market-analyst|agent-brand-promoter|...",
      "priority": "critical|high|medium|low",
      "estimated_sprint_points": 5,
      "phase": "3.0|3.1|3.2|3.3|3.4|3.5",
      "dependencies": ["MKTG-TASK-000"],
      "acceptance_criteria": ["Criterion 1", "Criterion 2"]
    }
  ],
  "phase": "3.0",
  "total_sprint_points": 30
}
```

**Market Analysis (Market-Analyst output):**
```json
{
  "market_size": {
    "TAM": 15000000000,
    "SAM": 3500000000,
    "SOM": 850000000,
    "currency": "USD",
    "year": 2026
  },
  "competitors": [
    {
      "name": "Competitor A",
      "features": ["feature1", "feature2"],
      "pricing": "$X/month",
      "market_share": "X%"
    }
  ],
  "personas": ["Persona 1", "Persona 2", "Persona 3"]
}
```

**Pitch Deck (Brand-Promoter output):**
```yaml
# Markdown slide spec
title: "Slide Title"
slide_number: 5
content:
  - headline: "Main message"
  - data_visualization: "Chart type + data"
  - bullet_points: ["Point 1", "Point 2"]
  - speaker_notes: "What presenter says"
```

---

## 5. Протокол конфликтов

### 5.1 Определение конфликта

**Конфликт** — ситуация, когда два или более маркетинговых агента имеют противоположные рекомендации или данные.

**Типы конфликтов:**

| Тип | Пример |
|-----|--------|
| **Data conflict** | Market-Analyst считает TAM=$15B, Business-Analyst использует $8B |
| **Positioning conflict** | Brand-Promoter хочет "premium", Market-Analyst говорит "mass market" |
| **Priority conflict** | Marketing-PM назначает S1 как critical, Brand-Promoter говорит S2 важнее |
| **Content conflict** | Brand-Promoter хочет 30 слайдов, Business-Analyst говорит нужно больше financial data |

### 5.2 Процесс разрешения конфликтов

```
┌──────────────────────────────────────────────────────────────────┐
│                    КОНФЛИКТ ВЫЯВЛЕН                              │
│                          │                                       │
│                          ▼                                       │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Шаг 1: Локальная эскалация (внутри агента)              │    │
│  │  • Agent проверяет: могу ли я решить сам?               │    │
│  │  • Если да → решает по регламенту                       │    │
│  │  • Если нет → Шаг 2                                     │    │
│  └─────────────────────────────────────────────────────────┘    │
│                          │                                       │
│                          ▼                                       │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Шаг 2: Cross-agent resolution                          │    │
│  │  • Agent A → Agent B: "У нас конфликт по X. Твоё       │    │
│  │    предложение?"                                        │    │
│  │  • Agent B отвечает с data/reasoning                   │    │
│  │  • Если согласны → resolve, log                       │    │
│  │  • Если нет → Шаг 3                                     │    │
│  └─────────────────────────────────────────────────────────┘    │
│                          │                                       │
│                          ▼                                       │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Шаг 3: Marketing-PM decision                           │    │
│  │  • Marketing-PM собирает input от обоих агентов         │    │
│  │  • Анализирует: data accuracy, business impact,        │    │
│  │    LPTD requirements                                    │    │
│  │  • Принимает решение → publishes resolution            │    │
│  │  • Log: conflict_id, resolution, date                  │    │
│  └─────────────────────────────────────────────────────────┘    │
│                          │                                       │
│                          ▼                                       │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Шаг 4: Если unresolved → Human PO                      │    │
│  │  • Marketing-PM эскалирует Human PO                     │    │
│  │  • Human PO принимает final decision                   │    │
│  │  • Log: escalation to human, resolution                 │    │
│  └─────────────────────────────────────────────────────────┘    │
└──────────────────────────────────────────────────────────────────┘
```

**Правила:**

1. Agent НЕ МОЖЕТ игнорировать конфликт — обязан эскалировать
2. Max time on cross-agent resolution: 24 часа
3. Если unresolved > 24h → эскалация Marketing-PM
4. Marketing-PM НЕ МОЖЕТ игнорировать эскалацию > 48 часов
5. Final decision → Human PO (если Marketing-PM не может решить)

---

## 6. Форматы передачи данных

### 6.1 Agent → Agent Handoff

```
Handoff Protocol:
     │
     ├─ Отдающий агент ОБЯЗАН:
     │   • Пройти свой Quality Gate
     │   • Публиковать output в shared state (файл)
     │   • Указывать: quality_grade, timestamp, author
     │
     ├─ Принимающий агент ОБЯЗАН:
     │   • Валидировать формат (JSON schema, markdown structure)
     │   • Проверить полноту (все required fields есть)
     │   • Если не валидно → return error + эскалация
     │
     └─ Shared state файлы:
         • MKTG/shared/[agent_id]/[output_name].json
         • MKTG/shared/[agent_id]/[output_name].md
```

### 6.2 Marketing ↔ Development Handoff

```
Cross-Track Data Flow:
     │
     ├─ Marketing ← DEV (read-only):
     │   • PROJECT-CONTEXT.md → vision, stack, architecture
     │   • DEV-CHECKPOINT.md → current sprint status
     │   • Fazy/1-Design/ → API contract, data model, design specs
     │   • DESIGN-REVIEW-PROTOTYPE.html → visual reference
     │
     └─ Marketing → DEV (write: never, unless requested):
         • Только через явную команду от Human PO
         • Log: all cross-track modifications
```

---

## 7. Критерии перехода между фазами

### Фаза 3.0 → 3.1 (Investor Deck → Demo Materials)

| Критерий | Статус |
|----------|--------|
| ✅ Pitch Deck ≥ 30 слайдов | [ ] |
| ✅ Value proposition ясен | [ ] |
| ✅ TAM/SAM/SOM рассчитаны | [ ] |
| ✅ Competitor matrix ≥ 5 items | [ ] |
| ✅ One-pager готов | [ ] |
| ✅ Quality Gate: EXCELLENT/GOOD | [ ] |

### Фаза 3.1 → 3.2 (Demo → Business Case)

| Критерий | Статус |
|----------|--------|
| ✅ Demo reel script готов | [ ] |
| ✅ ≥ 5 iOS screenshots | [ ] |
| ✅ ≥ 5 Android screenshots | [ ] |
| ✅ Architecture overview готов | [ ] |
| ✅ Quality Gate: EXCELLENT/GOOD | [ ] |

### Фаза 3.2 → 3.3 (Business Case → Market Analysis)

| Критерий | Статус |
|----------|--------|
| ✅ ROI model ≥ 3 years | [ ] |
| ✅ Funding ask чёткий | [ ] |
| ✅ Resource plan готов | [ ] |
| ✅ Infrastructure budget готов | [ ] |
| ✅ Quality Gate: EXCELLENT/GOOD | [ ] |

### Фаза 3.3 → 3.4 (Market Analysis → Risk Register)

| Критерий | Статус |
|----------|--------|
| ✅ TAM/SAM/SOM validated | [ ] |
| ✅ ≥ 3 personas | [ ] |
| ✅ Sber fit analysis готов | [ ] |
| ✅ Competitive landscape ≥ 5 | [ ] |
| ✅ Quality Gate: EXCELLENT/GOOD | [ ] |

### Фаза 3.4 → 3.5 (Risk Register → Internal Approvals)

| Критерий | Статус |
|----------|--------|
| ✅ Risk register ≥ 10 items | [ ] |
| ✅ Compliance checklist 100% | [ ] |
| ✅ Mitigation plans для critical risks | [ ] |
| ✅ Quality Gate: EXCELLENT/GOOD | [ ] |

### Фаза 3.5 COMPLETE (LPTD Ready)

| Критерий | Статус |
|----------|--------|
| ✅ All phases complete | [ ] |
| ✅ MKTG/ directory consolidated | [ ] |
| ✅ INVESTOR-PACKAGE-v1/ готов | [ ] |
| ✅ REVIEW-NOTES.md готов | [ ] |
| ✅ Human PO approval obtained | [ ] |
| ✅ LPTD review scheduled | [ ] |

---

## 8. Emergency Procedures

### 8.1 Agent Down / Unrecoverable Error

```
Agent не может выполнить задачу:
     │
     ├─ Логирует ошибку в: MKTG/shared/errors/[agent_id]-error-[date].md
     │
     ├─ Устанавливает статус: ERROR
     │
     ├─ Эскалирует Marketing-PM через MKTG-CHECKPOINT.md
     │
     └─ Marketing-PM:
         • Если retryable → retry (max 3)
         • Если unrecoverable → assign backup agent или эскалация Human PO
```

### 8.2 Data Loss / Corruption

```
Обнаружена потеря или порча данных:
     │
     ├─ Агент немедленно останавливает workflow
     │
     ├─ Логирует: MKTG/shared/errors/data-loss-[date].md
     │
     ├─ Эскалирует Marketing-PM
     │
     └─ Marketing-PM:
         • Проверяет git history: git log --all -- [file-path]
         • Если можно restore из git → restore
         • Если нет → recreate task, эскалация Human PO
```

---

## 9. Documentation Requirements

### 9.1 Обязательная документация

Каждый агент ОБЯЗАН создавать:

| Документ | Когда | Где |
|----------|-------|-----|
| `TASK-LOG.md` | При завершении задачи | `MKTG/shared/[agent_id]/` |
| `DECISION-LOG.md` | При принятии решения | `MKTG/shared/decisions/` |
| `ERROR-LOG.md` | При ошибке | `MKTG/shared/errors/` |
| `QUALITY-GATE-REPORT.md` | При завершении спринта | `MKTG/` |

### 9.2 Форматы логов

**Task Log:**
```markdown
# Task Log — [agent_id] — [date]

**Task ID:** MKTG-TASK-001
**Status:** COMPLETED
**Quality Grade:** EXCELLENT
**Output:** [path to output file]
**Dependencies Resolved:** [list]
**Notes:** [any observations]
```

**Decision Log:**
```markdown
# Decision Log — [date]

**Decision ID:** DEC-001
**Context:** [what led to this decision]
**Options Considered:** [A, B, C]
**Decision:** [chosen option]
**Rationale:** [why]
**Approved By:** [agent_id or Marketing-PM]
```

---

**Document version:** 1.0
**Last updated:** 2026-10-30
**Next review:** After Sprint 10 (Demo Materials COMPLETE)

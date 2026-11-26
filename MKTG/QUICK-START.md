# INVESTOR TRACK — Quick Start Guide

**Ветка:** `feature/investor-track`
**Создана:** 2026-10-29
**Цель:** Получение одобрения LPTD Сбера на продолжение проекта

---

## 🏁 Старт — С чего начать

### 1. Ознакомление с контекстом проекта

Все ключевые артефакты на `master` ветке:

| Документ | Путь | Что извлекать |
|----------|------|----------------|
| **PROJECT-CONTEXT.md** | `/PROJECT-CONTEXT.md` | Product vision, tech stack, team, architecture status |
| **DEV-CHECKPOINT.md** | `/DEV-CHECKPOINT.md` | Sprint status, test coverage, blockers, metrics |
| **Sprints.md** | `/Sprints.md` | Sprint backlog, 115 SP, timeline |
| **PROJECT-REPLAN-2026-10-21.md** | `/PROJECT-REPLAN-2026-10-21.md` | Team structure, resource needs |
| **CROSS-CODE-REVIEW-2026-10-21.md** | `/CROSS-CODE-REVIEW-2026-10-21.md` | Quality status, findings, fixes |

### 2. Визуальные артефакты для демо

| Ресурс | Путь | Назначение |
|--------|------|------------|
| **HTML Prototype** | `Fazy/2-Implementation/2.5-Design-Approval/DESIGN-REVIEW-PROTOTYPE-v3.0.html` | Screen capture интерфейсов |
| **iOS Screens** | `src/mobile/ios/AutoKulibin/Screens/` | Запуск на симуляторе |
| **Android Screens** | `src/mobile/android/app/src/main/java/ru/autokulibin/screens/` | Запуск на эмуляторе |
| **ASCII Wireframes** | `Fazy/1-Design/15-Screen-Specifications.md` | Reference при создании материалов |
| **User Flows** | `Fazy/1-Design/14-User-Flows.md` | Сценарии для демо |
| **Architecture** | `Fazy/1-Design/05-System-Architecture.md` | Визуализация backend |

### 3. Бизнес-логика для сценария

| Документ | Путь | Что использовать |
|----------|------|-------------------|
| **Business Logic** | `Fazy/2-Implementation/2.5-Design-Approval/BUSINESS-LOGIC-SIGNOFF.md` | 5 core flows для озвучки |
| **Data Attributes** | `Fazy/2-Implementation/2.5-Design-Approval/DATA-ATTRIBUTES-SPEC.md` | Детали работы с данными |
| **State Machines** | `Fazy/1-Design/03-State-Machines.md` | Логика переходов |
| **Product KB** | `Baza-znaniĭ-produkta/` | Vision, audience, strategy, metrics |

---

## 📋 План первых 3 спринтов (S0-S2)

### Sprint 0 (5 SP) — Project Context Extraction

**Задача:** Извлечь ключевую информацию из проектов документов для формирования основы pitch deck.

**Actions:**
1. Прочитать PROJECT-CONTEXT.md (1346 строк) — извлечь: vision, product overview, team, tech stack
2. Прочитать DEV-CHECKPOINT.md — извлечь: current sprint status, test coverage, achievements
3. Прочитать Sprints.md — извлечь: roadmap, completed sprints, future plans
4. Создать `INVESTOR-DECK-OUTLINE.md` — структуру 30-слайдовой презентации

**Deliverable:** Документ с извлеченными ключевыми данными для каждого слайда

### Sprint 1 (8 SP) — Vision & Value Proposition

**Задача:** Сформулировать ценностное предложение в формате, понятном инвесторам.

**Questions to answer:**
1. Какую проблему решает AutoKulibin? (Problem Statement)
2. Почему именно сейчас? (Market Timing)
3. Почему Sber? (Ecosystem Fit)
4. Почему эта команда? (Execution Capability)
5. Сколько возможностей на рынке? (TAM/SAM/SOM)

**Deliverable:** Document сформулированный Value Proposition Canvas

### Sprint 2 (13 SP) — Pitch Deck Creation (Slides 1-12)

**Задача:** Создать первую половину pitch deck.

**Slides 1-12:**
1. Title Slide
2. Problem Statement
3. Current State (Pain Points)
4. Solution Overview
5. Product Demo Preview
6. How It Works — User Flow
7. Core Features (5 flows)
8. Technology Stack
9. Architecture Overview
10. AI / GigaChat Integration
11. Current Status & Traction
12. User Personas & Market

**Deliverable:** `INVESTOR-DECK-v1.pptx` (first draft, slides 1-12)

---

## 🔧 Инструменты

| Инструмент | Назначение | Ссылка |
|------------|------------|--------|
| **PPTX** | Создание презентации | Skill: `pptx` |
| **HTML Prototype** | Screen capture | Открывается в браузере |
| **PlantUML** | Диаграммы | Skill: `plantuml` |
| **XLSX** | Financial model | Skill: `xlsx` |
| **Screen Recording** | Запись экранов | QuickTime / OBS |

---

## 💡 Советы

1. **Начинайте с HTML prototype** — это самый быстрый artifact для screen capture
2. **Используйте существующие данные** — все метрики, статусы, диаграммы уже есть
3. **Делайте pre-reviews рано** — покажите черновик 1-2 стейкхолдерам до финала
4. **Фокус на numbers** — инвесторы хотят видеть: рынок, деньги, команду, сроки
5. **Связывайте с Sber priorities** — покажите как AutoKulibin вписывается в стратегию Сбера

---

*Полный план: `MKTG/INVESTOR-TRACK-PLAN.md`*

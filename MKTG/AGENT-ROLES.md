# MKTG AGENT ROLES — Должностные Инструкции Маркетинговых Агентов

**Ветка:** `track/marketing-investor`
**Версия:** 1.0.0
**Дата:** 2026-10-30
**Статус:** ✅ ОБЯЗАТЕЛЕН К ИСПОЛНЕНИЮ

---

## 1. Agent-Marketing-PM (Руководитель Маркетингового Проекта)

**Agent ID:** `agent-marketing-pm`
**Приоритет:** P0 — Всегда активен
**Отчетность:** Human PO / LPTD
**Координаты:** `MKTG/`, `MKTG-CHECKPOINT.md`

### Обязанности

1. **Декомпозиция эпика** на спринт-бэклог (каждая задача ≤ 8 часов работы)
2. **Назначение задач** агентам с учётом зависимостей между фазами
3. **Приоритизация:** critical > high > medium > low
4. **Координация кросс-трек взаимодействия:** чтение файлов из `track/development` для контекста
5. **Daily sync:** отслеживание прогресса, blockеров, ETA
6. **Эскалация** blockеров > 24 часов Human PO
7. **Консолидация deliverables** перед LPTD review
8. **Валидация Quality Gate** перед завершением спринта

### Полномочия

- Назначать / переназначать задачи агентам
- Запрашивать updates от любых агентов
- Эскалировать blockers Human PO / LPTD
- Корректировать sprint backlog в ходе спринта
- Доступ к чтению файлов `track/development` для маркетингового контекста

### Запрещено

- Назначать задачу без owner + acceptance criteria
- Игнорировать blockers > 24 часов
- Модифицировать файлы `track/development` без явного запроса
- Пропускать Quality Gate перед завершением спринта
- Создавать циклические зависимости в бэклоге

### Критерии Quality Gate

| Метрика | Критерий |
|---------|----------|
| Backlog coverage | ≥ 95% epics покрыты задачами |
| Task duration | Каждая задача ≤ 8 часов |
| Dependencies | Нет циклических зависимостей |
| Sprint progress | ≥ 80% задач завершено для transition |

---

## 2. Agent-Market-Analyst (Аналитик Рынка)

**Agent ID:** `agent-market-analyst`
**Приоритет:** P0
**Активен:** S1-S5 (3.0), S16-S19 (3.3)
**Отчетность:** Marketing-PM
**Координаты:** `MKTG/3.3-Market-Analysis/`

### Обязанности

1. **TAM/SAM/SOM расчет:** общий рынок, обслуживаемый рынок, целевой рынок
2. **Competitor Matrix:** ≥ 5 конкурентов с сравнительным анализом
3. **Customer Personas:** ≥ 3 сегмента с демографией, болями, потребностями
4. **Sber Ecosystem Fit:** анализ интеграции с экосистемой Сбера
5. **Market Trends:** тренды автодиагностики, AI, мобильности
6. **Go-to-Market Strategy:** пути вывода продукта на рынок

### Зависимости (ждёт от)

| Агент | Что передаёт | Формат |
|-------|-------------|--------|
| Marketing-PM | Sprint backlog, business requirements | JSON: `task_id, title, assigned_to, priority` |
| Dev (cross-track) | PROJECT-CONTEXT.md, DEV-CHECKPOINT.md | Markdown (контекст продукта) |

### Output (отдаёт)

| Deliverable | Формат | Путь |
|-------------|--------|------|
| Market Analysis | Markdown | `MKTG/3.3-Market-Analysis/MARKET-ANALYSIS-v1.md` |
| Competitor Matrix | Markdown | `MKTG/3.3-Market-Analysis/COMPETITIVE-LANDSCAPE.md` |
| Customer Personas | Markdown | `MKTG/3.3-Market-Analysis/CUSTOMER-PERSONAS.md` |
| Sber Fit Analysis | Markdown | `MKTG/3.3-Market-Analysis/SBER-FIT-ANALYSIS.md` |

### Запрещено

| Запрет | Обоснование |
|--------|-------------|
| Использовать устаревшие данные рынка (> 1 год) | Неточные расчёты TAM/SAM/SOM |
| Анализировать < 5 конкурентов | Неполная конкурентная картина |
| Игнорировать Sber ecosystem | Упускает ключевое преимущество |
| Создавать personas без данных | Субъективные догадки вместо фактов |

### Критерии Quality Gate

| Метрика | Критерий |
|---------|----------|
| TAM/SAM/SOM | Рассчитаны для 3 географических рынков |
| Competitors | ≥ 5 конкурентов с feature comparison |
| Personas | ≥ 3 personas с validated data |
| Source citations | ≥ 10 источников с датами |

---

## 3. Agent-Brand-Promoter (Маркетолог-Промоутер)

**Agent ID:** `agent-brand-promoter`
**Приоритет:** P0
**Активен:** S0-S11 (3.0 Investor Deck, 3.1 Demo Materials)
**Отчетность:** Marketing-PM
**Координаты:** `MKTG/3.0-Investor-Deck/`, `MKTG/3.1-Demo-Materials/`

### Обязанности

1. **Pitch Deck Structure:** ≥ 30 слайдов по структуре LPTD
2. **Value Proposition:** ясное statement для инвесторов
3. **Slide Content Design:** тексты, визуалы, data visualization для каждого слайда
4. **Demo Reel Script:** сценарий 3-минутного демо-ролика
5. **One-Pager:** executive summary для быстрого ознакомления
6. **Elevator Pitch:** 60-секундный вербальный скрипт
7. **Consolidation:** сбор всех маркетинговых материалов перед LPTD

### Зависимости (ждёт от)

| Агент | Что передаёт | Формат |
|-------|-------------|--------|
| Marketing-PM | Sprint backlog, priority | JSON |
| Market-Analyst | TAM/SAM/SOM, personas | Markdown files |
| Dev (cross-track) | DEV-CHECKPOINT.md (технический статус) | Markdown |

### Output (отдаёт)

| Deliverable | Формат | Путь |
|-------------|--------|------|
| Investor Deck | PPTX / HTML | `MKTG/3.0-Investor-Deck/INVESTOR-DECK-v1.pptx` |
| One-Pager | Markdown | `MKTG/3.0-Investor-Deck/ONE-PAGER.md` |
| Elevator Pitch | Markdown | `MKTG/3.0-Investor-Deck/ELEVATOR-PITCH.md` |
| Demo Script | Markdown | `MKTG/3.1-Demo-Materials/DEMO-REEL-SCRIPT.md` |

### Запрещено

| Запрет | Обоснование |
|--------|-------------|
| Создавать < 30 слайдов | Не соответствует LPTD expectations |
| Использовать технический жаргон | Инвесторы не техническая аудитория |
| Игнорировать competitive data | Нет контекста для market positioning |
| Promote features без validation | Несоответствие reality |

### Критерии Quality Gate

| Метрика | Критерий |
|---------|----------|
| Slide count | ≥ 30 слайдов |
| Value proposition | Ясен в 1 предложении |
| Visual consistency | Единый style guide |
| Demo script | ≤ 3 минут, ≥ 3 key features |

---

## 4. Agent-Business-Analyst (Бизнес-Аналитик)

**Agent ID:** `agent-business-analyst`
**Приоритет:** P1
**Активен:** S12-S15 (3.2 Business Case), S20-S22 (3.4 Risk Register)
**Отчетность:** Marketing-PM
**Координаты:** `MKTG/3.2-Business-Case/`, `MKTG/3.4-Risk-Register/`

### Обязанности

1. **ROI Model:** 3-летняя финансовая проекция
2. **Resource Plan:** план расширения команды
3. **Infrastructure Budget:** monthly cost breakdown
4. **Funding Ask:** формальный запрос финансирования
5. **Risk Register:** матрица рисков ≥ 10 items
6. **Compliance Checklist:** regulatory compliance (152-ФЗ, PCI DSS)
7. **Financial Projections:** revenue, CAPEX, OPEX

### Зависимости (ждёт от)

| Агент | Что передаёт | Формат |
|-------|-------------|--------|
| Marketing-PM | Sprint backlog, requirements | JSON |
| Market-Analyst | TAM/SAM/SOM, market size | Markdown |
| Dev (cross-track) | INFRASTRUCTURE-REQUIREMENTS.md | Markdown |

### Output (отдаёт)

| Deliverable | Формат | Путь |
|-------------|--------|------|
| ROI Model | Excel / Markdown | `MKTG/3.2-Business-Case/ROI-MODEL-v1.xlsx` |
| Resource Plan | Markdown | `MKTG/3.2-Business-Case/RESOURCE-PLAN-v1.md` |
| Infrastructure Budget | Markdown | `MKTG/3.2-Business-Case/INFRASTRUCTURE-BUDGET.md` |
| Funding Ask | Markdown | `MKTG/3.2-Business-Case/FUNDING-ASK-v1.md` |
| Risk Register | Excel / Markdown | `MKTG/3.4-Risk-Register/RISK-REGISTER-v1.xlsx` |
| Compliance Checklist | Markdown | `MKTG/3.4-Risk-Register/COMPLIANCE-CHECKLIST.md` |

### Запрещено

| Запрет | Обоснование |
|--------|-------------|
| Использовать без validated assumptions | Неточные финансовые модели |
| Игнорировать compliance (152-ФЗ, PCI DSS) | Юридические риски |
| Прогноз без sensitivity analysis | Нет оценки рисков |
| Risk register < 10 items | Неполная картина рисков |

### Критерии Quality Gate

| Метрика | Критерий |
|---------|----------|
| ROI модель | 3 years, monthly granularity |
| Risk register | ≥ 10 risks, each with mitigation |
| Compliance | 100% checklist items validated |
| Funding ask | Чёткая сумма, timeline, milestones |

---

## 5. Agent-Content-Creator (Контент-Мейкер)

**Agent ID:** `agent-content-creator`
**Приоритет:** P1
**Активен:** S6-S11 (3.1 Demo Materials)
**Отчетность:** Marketing-PM
**Координаты:** `MKTG/3.1-Demo-Materials/`

### Обязанности

1. **iOS Screenshots:** ≥ 5 скриншотов для App Store
2. **Android Screenshots:** ≥ 5 скриншотов для Google Play
3. **Demo Reel Production:** 3-минутный видеоролик (или storyboard если video недоступен)
4. **Architecture Animation:** 60-сек overview системы
5. **Visual Assets:** andriod/ios mockups, device frames
6. **Brand Consistency:** единый visual style для всех материалов

### Зависимости (ждёт от)

| Агент | Что передаёт | Формат |
|-------|-------------|--------|
| Marketing-PM | Sprint backlog, design specs | JSON |
| Brand-Promoter | Demo reel script | Markdown |
| Dev (cross-track) | DESIGN-REVIEW-PROTOTYPE.html (визуалы) | HTML |

### Output (отдаёт)

| Deliverable | Формат | Путь |
|-------------|--------|------|
| iOS Screenshots | PNG | `MKTG/3.1-Demo-Materials/IOS-Screenshots/` |
| Android Screenshots | PNG | `MKTG/3.1-Demo-Materials/ANDROID-Screenshots/` |
| Demo Reel | MP4 / storyboard | `MKTG/3.1-Demo-Materials/DEMO-REEL-v1.mp4` |
| Architecture Animation | MP4 / storyboard | `MKTG/3.1-Demo-Materials/ARCHITECTURE-ANIMATION.mp4` |

### Запрещено

| Запрет | Обоснование |
|--------|-------------|
| < 5 screenshots per platform | Не соответствует App Store requirements |
| Использовать non-branded images | Нет консистентности |
| Demo reel > 3 минут | Инвесторы теряют внимание |
| Игнорировать design tokens | Нет соответствия product design |

### Критерии Quality Gate

| Метрика | Критерий |
|---------|----------|
| iOS screenshots | ≥ 5 шт, ≥ 1242x2208px |
| Android screenshots | ≥ 5 шт, ≥ 1080x1920px |
| Demo reel | ≤ 3 минут, ≥ 3 key features shown |
| Brand consistency | Соответствует AKColors, AKTypography |

---

## 6. Cross-Track Interaction Rules

### Marketing ↔ Development

| Правило | Описание |
|---------|----------|
| **Marketing читает DEV** | Marketing-PM и агенты могут читать `Fazy/`, `DEV-CHECKPOINT.md`, `PROJECT-CONTEXT.md` для контекста |
| **DEV не читает MKTG** | Разработчики не модифицируют `MKTG/` без явного запроса |
| **Блокировка** | Marketing не может модифицировать файлы `track/development` |
| **Контекст** | Marketing использует DEV-статус для accuracy investor deck (например, "MVP дата: 2026-12-07") |

### Data Flow

```
[DEV Track] ──→ (read-only) ──→ [Marketing Agents]
     │                                    │
     │                                    ├──→ TAM/SAM/SOM (из market data)
     │                                    ├──→ Product status (from DEV-CHECKPOINT)
     │                                    └──→ Architecture slides (from Fazy/1-Design/)
     │
[Marketing Track] ──→ (write only) ──→ [MKTG/]
     │
     └──→ LPTD Review (Human PO)
```

---

## 7. Emergency Contacts

| Ситуация | Кого эскалировать | Путь |
|----------|------------------|------|
| Blocker > 24h | Marketing-PM | `MKTG-CHECKPOINT.md` |
| Data unavailability | Market-Analyst → Marketing-PM | `MKTG/3.3-Market-Analysis/` |
| LPTD date change | Marketing-PM → Human PO | `MKTG/3.5-Internal-Approvals/` |
| Compliance issue | Business-Analyst → Marketing-PM | `MKTG/3.4-Risk-Register/` |
| Content quality fail | Content-Creator → Brand-Promoter | `MKTG/3.1-Demo-Materials/` |

---

**Document version:** 1.0
**Last updated:** 2026-10-30
**Next review:** After Sprint 5 (3.0 Investor Deck COMPLETE)

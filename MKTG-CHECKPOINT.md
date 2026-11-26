# MKTG-CHECKPOINT — Маркетинг & Инвесторские Материалы

**Проект:** DTSNSSUM — AI-агент «Автоконсультант АвтоКулибин»
**Ветка:** `track/marketing-investor` (MKTG Track)
**Параллельная ветка:** `master` (DEV Track — разработка приложения)
**Фаза:** 3.0 (Marketing & Investor Readiness)
**Дата ревизии:** 2026-11-24
**Дата создания:** 2026-10-29

---

## ⚠️ ВАЖНО: Два независимых трека — Уникальные имена артефактов

> **Правило:** Все артефакты между треками имеют уникальные имена — никаких одинаковых filenames.
> **Цель:** Исключить путаницу при навигации, grep-поиске, коммитах.

### Матрица уникальных имён

| Трек | Ветка | Артефакт | Полное имя файла |
|------|-------|----------|-----------------|
| **DEV Track** | `master` | Чекпоинт | `DEV-CHECKPOINT.md` |
| **MKTG Track** | `track/marketing-investor` | Чекпоинт | `MKTG/MKTG-CHECKPOINT.md` |
| **DEV Track** | `master` | Спринты | `Sprints.md` |
| **MKTG Track** | `track/marketing-investor` | Спринты | `MKTG/MKTG-SPRINTS.md` (будущее) |
| **DEV Track** | `master` | Контекст проекта | `PROJECT-CONTEXT.md` |
| **MKTG Track** | `track/marketing-investor` | План трека | `MKTG/INVESTOR-TRACK-PLAN.md` |
| **Оба трека** | — | Мастер-план | `MKTG/MASTER-PLAN.md` |
| **Оба трека** | — | Глоссарий | `GLOSSARY.md` |

**Переключение веток:**
```bash
# В разработку
git checkout master

# В маркетинг
git checkout track/marketing-investor
```

---

## 📊 Executive Summary

### Цель трека
Получение одобрения LPTD (лиц, принимающих решения) внутри экосистемы Сбера на:
1. Продолжение разработки проекта
2. Выделение инженерных ресурсов (Backend, iOS, Android, QA)
3. Выделение инфраструктуры (SberCloud K8s, Redis, PostgreSQL)
4. Утверждение бюджета и roadmap (Sprint 8+)
5. Расширение команды (+4 человека)

### Текущий статус

| Метрика | Значение |
|---------|----------|
| **Фаза** | Pre-Sprint 0 (структура создана) |
| **Sprints всего** | 28 (S0-S27) |
| **SP всего** | 218 |
| **Фаза 3.0** | Не начата (S0-S5, 54 SP) |
| **Фаза 3.1** | Не начата (S6-S11, 52 SP) |
| **Фаза 3.2** | Не начата (S12-S15, 34 SP) |
| **Фаза 3.3** | Не начата (S16-S19, 26 SP) |
| **Фаза 3.4** | Не начата (S20-S22, 13 SP) |
| **Фаза 3.5** | Не начата (S23-S27, 39 SP) |
| **Следующий спринт** | S0 — Project Context Extraction (5 SP) |

### Зависимости от DEV Track

| MKTG Artifact | Зависимость от master | Статус зависимости |
|---------------|----------------------|-------------------|
| Investor Deck slides 1-2 | PROJECT-CONTEXT.md | ✅ Available |
| Investor Deck slides 7-8 | DEV-CHECKPOINT.md (master) | ✅ Available |
| Demo reel | HTML Prototype + iOS/Android | ✅ Available |
| Architecture slides | Фазы/1-Design/05-System-Architecture.md | ✅ Available |
| Risk Register | CROSS-CODE-REVIEW-2026-10-21.md | ✅ Available |
| ROI Model | База-знаний-продукта/ | ✅ Available |
| Sprint 8+ roadmap | Approval от LPTD | ⬜ Blocking |

**Ключевой вывод:** Все артефакты для старта S0 доступны. Зависимость только от чтения документации с master.

---

## 📋 Архитектура маркетинговых артефактов

### Иерархия документов (от высшего к низшему)

```
MKTG/
├── MKTG-CHECKPOINT.md               ← Этот файл. Высокоуровневый статус трека
├── MASTER-PLAN.md                   ← Мастер-план: управление обоими треками
├── BRANCH-INDEX.md                  ← Индекс всех маркетинговых артефактов
├── QUICK-START.md                   ← Быстрый старт для S0-S2
│
├── 3.0-Investor-Deck/               ← Фаза 3.0: Презентация (54 SP, S0-S5)
│   ├── INVESTOR-DECK-v1.pptx        ← 30-slide pitch deck
│   ├── INVESTOR-DECK-OUTLINE.md     ← Сценарий каждого слайда
│   ├── ONE-PAGER.md                 ← Executive summary (1 страница)
│   ├── ELEVATOR-PITCH.md            ← 60-sec verbal script
│   ├── SLIDE-01-12-DRAFT.md         ← Черновик первой половины
│   ├── SLIDE-13-24-DRAFT.md         ← Черновик второй половины
│   ├── SLIDE-25-30-DRAFT.md         ← Черновик команды и ask
│   └── DECK-REVIEW-NOTES.md         ← Фидбек от pre-reviews
│
├── 3.1-Demo-Materials/              ← Фаза 3.1: Демо-материалы (52 SP, S6-S11)
│   ├── DEMO-REEL-PLAN.md            ← План записей
│   ├── HTML-CAPTURE-GUIDE.md        ← Как захватить экраны прототипа
│   ├── IOS-RECIPES.md               ← Сценарии для iOS simulator
│   ├── ANDROID-RECIPES.md           ← Сценарии для Android emulator
│   ├── DEMO-REEL-v1.mp4             ← Итоговый ролик
│   ├── IOS-Screenshots/             ← 5 скриншотов
│   ├── ANDROID-Screenshots/         ← 5 скриншотов
│   └── ARCHITECTURE-ANIMATION.mp4   ← Анимация архитектуры
│
├── 3.2-Business-Case/               ← Фаза 3.2: Бизнес-кейс (34 SP, S12-S15)
│   ├── ROI-MODEL-v1.xlsx            ← 3-year financial projection
│   ├── RESOURCE-PLAN-v1.md          ← Team expansion plan
│   ├── INFRASTRUCTURE-BUDGET.md     ← Monthly/annual cost breakdown
│   └── FUNDING-ASK-v1.md            ← Formal request document
│
├── 3.3-Market-Analysis/             ← Фаза 3.3: Анализ рынка (26 SP, S16-S19)
│   ├── MARKET-ANALYSIS-v1.md        ← TAM/SAM/SOM
│   ├── COMPETITIVE-LANDSCAPE.md     ← Competitor matrix
│   ├── SBER-FIT-ANALYSIS.md         ← Ecosystem positioning
│   └── CUSTOMER-PERSONAS.md         ← 3-5 personas
│
├── 3.4-Risk-Register/               ← Фаза 3.4: Реестр рисков (13 SP, S20-S22)
│   ├── RISK-REGISTER-v1.xlsx        ← Risk matrix
│   └── COMPLIANCE-CHECKLIST.md      ← Regulatory compliance
│
└── 3.5-Internal-Approvals/          ← Фаза 3.5: Согласования (39 SP, S23-S27)
    ├── INVESTOR-PACKAGE-v1/         ← Полный пакет
    ├── REVIEW-NOTES.md              ← Фидбек стейкхолдеров
    ├── APPROVAL-DECISION.md         ← Формальное решение
    └── NEXT-PHASE-PLAN.md           ← Sprint 8+ plan
```

### Принцип изоляции

- **MKTG-CHECKPOINT.md** — только маркетинговые метрики, статусы, решения
- **DEV-CHECKPOINT.md** — только dev метрики, статусы, технические артефакты
- **MASTER-PLAN.md** — связующее звено между двумя треками

**Ни один чекпоинт не содержит информацию из другого трека в деталях.**

---

## 🔗 Связь с DEV Track (DEV-CHECKPOINT.md)

### Что MKTG Track читает из DEV-CHECKPOINT.md

| Данные | Где на master | Как используется в MKTG |
|--------|---------------|------------------------|
| Sprint status | DEV-CHECKPOINT.md, секция "Session 38" | Slide 11: Current Status & Traction |
| Test coverage | DEV-CHECKPOINT.md, секция "Sprint 7 Coverage Analysis" | Slide 8: Technology & Quality |
| Test passing | DEV-CHECKPOINT.md, "595 passing, 0 failures" | Slide 11: Quality Metrics |
| Coverage trend | DEV-CHECKPOINT.md, "77.8% → 88%" | Slide 12: Roadmap |
| Mock objects | DEV-CHECKPOINT.md, "FAKE-REGISTRY.md" | Slide 11: Implementation Status |
| Infrastructure | DEV-CHECKPOINT.md, "SberCloud K8s ready" | Slide 9: Architecture |

### Что DEV Track читает из MKTG-CHECKPOINT.md

| Данные | Где в MKTG | Как используется в DEV |
|--------|------------|----------------------|
| LPTD Timeline | MKTG-CHECKPOINT.md, секция "Спринты S23-S27" | Планирование Sprint 7+ (когда нужен демо) |
| Demo deadlines | MKTG-CHECKPOINT.md, секция S6-S11 | Определение когда фиксить баги в UI |
| Funding Ask date | MKTG-CHECKPOINT.md, S15 | Когда нужен готовый Resource Plan |

---

## 📈 Спринт-уровень статус

### Спринты S0-S5 — ✅ Phase 3.0 Investor Deck (54 SP) — ✅ COMPLETE

> **Session 75 Update (2026-11-24):** Financial metrics integrated from FINANCIAL-MODEL-3YEAR.xlsx, UNIT-ECONOMICS-MODEL.xlsx, SENSITIVITY-ANALYSIS.xlsx. Investor financial summary created and synced to DEV branch.

### Sprint 0 — Project Context Extraction (5 SP) — ✅ COMPLETE

| Task | SP | Описание | Зависимость | Статус |
|------|:--:|----------|-------------|--------|
| **S0-01** | 2 | Извлечь vision/product overview из PROJECT-CONTEXT.md | none | ✅ |
| **S0-02** | 2 | Извлечь current status/metrics из DEV-CHECKPOINT.md | none | ✅ |
| **S0-03** | 1 | Создать INVESTOR-DECK-OUTLINE.md | S0-01, S0-02 | ✅ |

### Sprint 1 — Vision & Value Proposition (8 SP) — ⬜ PENDING

| Task | SP | Описание | Зависимость | Статус |
|------|:--:|----------|-------------|--------|
| **S1-01** | 3 | Сформулировать Problem Statement | S0-03 | ⬜ |
| **S1-02** | 3 | Сформулировать Value Proposition | S1-01 | ⬜ |
| **S1-03** | 2 | Определить Sber Ecosystem Fit | S1-02 | ⬜ |

### Sprint 2 — Pitch Deck Slides 1-12 (13 SP) — ⬜ PENDING

| Task | SP | Описание | Зависимость | Статус |
|------|:--:|----------|-------------|--------|
| **S2-01** | 5 | Slides 1-6: Title → Solution | S1-03 | ⬜ |
| **S2-02** | 5 | Slides 7-12: Features → Market | S2-01 | ⬜ |
| **S2-03** | 3 | Review & Refine Slides 1-12 | S2-01, S2-02 | ⬜ |

### Остальные спринты — см. MKTG/INVESTOR-TRACK-PLAN.md

---

## 🎯 Definition of Done — MKG Track

| # | Критерий | Метрика | Статус |
|---|----------|---------|--------|
| 1 | Pitch Deck Ready | 30 slides approved by project lead | ⬜ |
| 2 | Demo Video Quality | 3-min video shows all 5 core flows | ⬜ |
| 3 | Financial Model | 3-year projection with sensitivity analysis | ⬜ |
| 4 | Resource Plan | Detailed team expansion plan with costs | ⬜ |
| 5 | Infrastructure Budget | Monthly run-rate documented and validated | ⬜ |
| 6 | Market Validation | TAM/SAM/SOM with credible sources | ⬜ |
| 7 | Risk Assessment | All P0/P1 risks identified with mitigations | ⬜ |
| 8 | Compliance Check | 152-ФЗ + automotive data compliance confirmed | ⬜ |
| 9 | Pre-Reviews | ≥3 stakeholder pre-review sessions completed | ⬜ |
| 10 | **LPTD Approval** | Formal decision: APPROVED / CONDITIONAL / REJECTED | ⬜ |

---

## 📅 График vs DEV Track (со-спарклин)

| Неделя | DEV Track (master) | MKTG Track (track/marketing-investor) | Общая веха |
|--------|-------------------|---------------------------------------|------------|
| **W1** | Sprint 7: S28-S29 (+8% coverage) | S0-S2: Context extraction + Deck start | — |
| **W2** | Sprint 7: S30-S31 (+8% coverage) | S3-S5: Deck completion + review | — |
| **W3** | Sprint 7: S32-S33 (+8% coverage) | S6-S8: Demo recordings | — |
| **W4** | Sprint 7: S34-S35 (+8% coverage) | S9-S11: Demo reel assembly | — |
| **W5** | Sprint 7: S36-S37 (+8% coverage) | S12-S15: Business Case | — |
| **W6** | Sprint 7: S38-S39 (+8% coverage) | S16-S19: Market Analysis | — |
| **W7** | Sprint 7: S40-S41 (+8% coverage) | S20-S22: Risk Register | — |
| **W8** | Sprint 7: S42-S43 (coverage **88%**) | S23-S25: Investor Package + LPTD Review | 🎯 LPTD Present |
| **W9** | Sprint 8 planning | S26-S27: Post-review + Sign-off | 🎯 Approval |

---

## 📌 Ключевые решения

| Решение | Когда | Кто | Статус |
|---------|-------|-----|--------|
| **Название ветки маркетинга** | 2026-10-29 | — | ✅ `track/marketing-investor` |
| **Целевая покрытие в Sprint 7** | 2026-10-28 | DEV Team | ✅ 88% |
| **LPTD Target Date** | 2026-12-18 (W8) | MKTG Team | ⬜ |
| **Уникальные имена артефактов** | 2026-10-29 | — | ✅ DEV-CHECKPOINT.md / MKTG-CHECKPOINT.md |
| **Два независимых чекпоинта** | 2026-10-29 | — | ✅ Создано |
| **Financial Metrics Integration** | 2026-11-24 | Session 75 | ✅ INVESTOR-FINANCIAL-SUMMARY.md created |
| **Cross-branch Sync** | 2026-11-24 | Session 75 | ✅ MKTG financial data readable from DEV branch |

---

## Session 75 — Financial Metrics Integration & Cross-Branch Sync (2026-11-24)

**Дата:** 2026-11-24 | **Статус:** ✅ COMPLETE

### Ключевые результаты

1.  **Анализ финансовых моделей:**
    *   `FINANCIAL-MODEL-3YEAR.xlsx` — 3-year projection (234.4M RUB total revenue)
    *   `UNIT-ECONOMICS-MODEL.xlsx` — LTV/CAC 53x, Gross Margin 87%
    *   `SENSITIVITY-ANALYSIS.xlsx` — NPV sensitivity tornado chart

2.  **Создан артефакт:**
    *   `MKTG/3.2-Business-Case/INVESTOR-FINANCIAL-SUMMARY.md` — краткая сводка для инвесторов

3.  **Синхронизация с DEV branch:**
    *   DEV-CHECKPOINT.md обновлён: Financial Plan Status = INTEGRATED
    *   MKTG-CHECKPOINT.md обновлён: Session 75 update added

### Финансовые метрики (для ссылок из DEV)

| Метрика | Значение |
|---------|----------|
| **Seed Round** | 50 млн руб. |
| **NPV (10% discount)** | +42.9M RUB |
| **ROI (3 года)** | +34.1% |
| **Payback Month** | 29 мес. |
| **LTV/CAC** | 53x (corrected) |
| **Gross Margin** | 87% |
| **CAC Payback** | 1.2 мес. |

### Следующие шаги

1.  ✅ Financial metrics integrated into both checkpoints
2.  **LPTD Presentation** — подготовить слайды на основе INVESTOR-FINANCIAL-SUMMARY.md
3.  **Demo Reel** — записать видео для Investor Deck
4.  **Sprint 3.1** — продолжить работу над бизнес-кейсом

---

*Последнее обновление: 2026-11-24*
*Авторы: MKTG Track Team + Session 75*
*Связь с DEV Track: DEV-CHECKPOINT.md*
*Мастер-план: MKTG/MASTER-PLAN.md*

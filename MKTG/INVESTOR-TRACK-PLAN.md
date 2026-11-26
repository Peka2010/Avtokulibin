# INVESTOR TRACK — Маркетинг и Инвесторские Материалы

**Проект:** DTSNSSUM — AI-агент «Автоконсультант АвтоКулибин»
**Ветка:** `feature/investor-track` (параллельная `master`)
**Фаза:** 3.0 (Marketing & Investor Readiness)
**Архитектура:** v14.5 (SberCloud K8s + Local Docker Compose)
**Цель:** Получение разрешения лиц, принимающих решения (LPTD) внутри экосистемы Сбера на продолжение развития проекта и выделение ресурсов
**Дата создания:** 2026-10-29

---

## 🎯 Стратегическая Цель

Подготовить и провести **Investor Readiness Review** внутри экосистемы Сбера для получения:

1. ✅ **Ресурсное одобрение** — выделение инженерных ресурсов (Backend, iOS, Android, QA)
2. ✅ **Инфраструктурное одобрение** — SberCloud K8s кластер, Redis, PostgreSQL, pgvector, Vault
3. ✅ **Бюджетное одобрение** — утверждение monthly run-rate (est. 32₽/mo базовая инфраструктура)
4. ✅ **Roadmap sign-off** — утверждение Sprint 8+ и Post-MVP плана
5. ✅ **Team expansion authorization** — расширение команды +2 → +4 (AI, DevOps, PM)

---

## 📐 Структура Ветки

```
feature/investor-track (Marketing Track)
├── MKTG/
│   ├── 3.0-Investor-Deck/       # Презентация для LPTD
│   ├── 3.1-Demo-Materials/      # Демо-материалы (видео, скриншоты)
│   ├── 3.2-Business-Case/       # Бизнес-кейс и ROI
│   ├── 3.3-Market-Analysis/     # Анализ рынка и конкурентов
│   ├── 3.4-Risk-Register/       # Реестр рисков
│   └── 3.5-Internal-Approvals/  # Внутренние согласования
│
master (Development Track)
├── Fazy/0-Analiz/
├── Fazy/1-Design/
├── Fazy/2-Implementation/
│   ├── Sprint 0-7 artifacts
│   ├── Test coverage (77.8% → 88% target)
│   └── Infrastructure (SberCloud K8s)
```

**Параллельность:** Marketing Track runs independently of Development Track.
Dev Team continues Sprint 7 coverage expansion; Marketing Team prepares investor materials.

---

## 📋 Фазовая Структура

### Phase 3.0 — Investor Deck (Основа презентации)

| Sprint | SP | Задачи | Статус |
|--------|:--:|--------|--------|
| **S0** | 5 | Project Context Extraction — извлечение ключевой информации из PROJECT-CONTEXT.md, DEV-CHECKPOINT.md, PROJECT-REPLAN-2026-10-21.md | ⬜ PENDING |
| **S1** | 8 | Vision & Value Proposition — formulation of product vision, target users, core value prop, Sber ecosystem fit | ⬜ PENDING |
| **S2** | 13 | Pitch Deck Creation (slides 1-12) — Title, Problem, Solution, Demo Preview, Product Overview, How It Works | ⬜ PENDING |
| **S3** | 13 | Pitch Deck Creation (slides 13-24) — Business Model, Market Size, Competitive Landscape, Traction, Roadmap | ⬜ PENDING |
| **S4** | 8 | Pitch Deck Creation (slides 25-30) — Team, Ask, Budget, Resources, Next Steps, Appendix | ⬜ PENDING |
| **S5** | 5 | Internal Review & Revision — review by project leads, refine messaging | ⬜ PENDING |

**Итого S0-S5:** 54 SP

#### Deliverables Phase 3.0:
- [ ] `INVESTOR-DECK-v1.pptx` — 30-slide pitch deck
- [ ] `ONE-PAGER.md` — executive summary (1 page)
- [ ] `ELEVATOR-PITCH.md` — 60-second verbal pitch script

---

### Phase 3.1 — Demo Materials (Визуальное демо)

| Sprint | SP | Задачи | Статус |
|--------|:--:|--------|--------|
| **S6** | 8 | HTML Prototype Screen Capture — record navigation through DESIGN-REVIEW-PROTOTYPE-v3.0.html (15 key screens) | ⬜ PENDING |
| **S7** | 13 | iOS Simulator Recording — launch iOS app, record core flow: Login → Garage → Diagnosis → Results | ⬜ PENDING |
| **S8** | 13 | Android Simulator Recording — same core flow on Android | ⬜ PENDING |
| **S9** | 8 | Backend Architecture Animation — animate C4 diagrams and system flow from 05-System-Architecture.md | ⬜ PENDING |
| **S10** | 5 | Demo Reel Assembly — combine all recordings into 3-minute demo video | ⬜ PENDING |
| **S11** | 5 | App Store Screenshots — generate 5 key screenshots per platform (iOS + Android = 10) | ⬜ PENDING |

**Итого S6-S11:** 52 SP

#### Deliverables Phase 3.1:
- [ ] `DEMO-REEL-v1.mp4` — 3-minute product demo (prototype + simulator)
- [ ] `IOS-Screenshots/` — 5 screenshots (6.5" and 6.7" sizes)
- [ ] `ANDROID-Screenshots/` — 5 screenshots (various device sizes)
- [ ] `ARCHITECTURE-ANIMATION.mp4` — 60-second system overview animation

---

### Phase 3.2 — Business Case (Экономическое обоснование)

| Sprint | SP | Задачи | Статус |
|--------|:--:|--------|--------|
| **S12** | 8 | ROI Analysis Model — build financial model with assumptions (revenue streams, cost structure, break-even) | ⬜ PENDING |
| **S13** | 13 | Resource Plan — detail team composition, hiring plan, salary budgets, contractor needs | ⬜ PENDING |
| **S14** | 8 | Infrastructure Budget — SberCloud K8s cost breakdown (CPU/RAM/storage, external services, monitoring) | ⬜ PENDING |
| **S15** | 5 | Funding Ask Document — formal request for resources, budget, timeline | ⬜ PENDING |

**Итого S12-S15:** 34 SP

#### Deliverables Phase 3.2:
- [ ] `ROI-MODEL-v1.xlsx` — 3-year financial projection
- [ ] `RESOURCE-PLAN-v1.md` — team expansion plan (current → target)
- [ ] `INFRASTRUCTURE-BUDGET.md` — monthly/annual cost breakdown
- [ ] `FUNDING-ASK-v1.md` — formal request document

---

### Phase 3.3 — Market Analysis (Анализ рынка)

| Sprint | SP | Задачи | Статус |
|--------|:--:|--------|--------|
| **S16** | 8 | TAM/SAM/SOM Analysis — automotive service market, Sber ecosystem reach, addressable segments | ⬜ PENDING |
| **S17** | 8 | Competitive Landscape — analyze competitors (auto diagnostics, Sber services, external solutions) | ⬜ PENDING |
| **S18** | 5 | Sber Ecosystem Fit — how AutoKulibin fits into Sber's product portfolio, cross-sell opportunities | ⬜ PENDING |
| **S19** | 5 | Customer Personas — detailed profiles of 3-5 target user segments | ⬜ PENDING |

**Итого S16-S19:** 26 SP

#### Deliverables Phase 3.3:
- [ ] `MARKET-ANALYSIS-v1.md` — TAM/SAM/SOM with sources
- [ ] `COMPETITIVE-LANDSCAPE.md` — competitor matrix
- [ ] `SBECR-FIT-ANALYSIS.md` — ecosystem positioning
- [ ] `CUSTOMER-PERSONAS.md` — 3-5 detailed personas

---

### Phase 3.4 — Risk Register (Реестр рисков)

| Sprint | SP | Задачи | Статус |
|--------|:--:|--------|--------|
| **S20** | 5 | Technical Risks — identify, assess, mitigate (AI accuracy, scalability, data security) | ⬜ PENDING |
| **S21** | 5 | Business Risks — market adoption, regulatory, competitive threats | ⬜ PENDING |
| **S22** | 3 | Compliance & Security Review — GDPR/152-ФЗ, automotive data handling, Sber security standards | ⬜ PENDING |

**Итого S20-S22:** 13 SP

#### Deliverables Phase 3.4:
- [ ] `RISK-REGISTER-v1.xlsx` — risk matrix (likelihood × impact × mitigation)
- [ ] `COMPLIANCE-CHECKLIST.md` — regulatory compliance status

---

### Phase 3.5 — Internal Approvals (Согласования)

| Sprint | SP | Задачи | Статус |
|--------|:--:|--------|--------|
| **S23** | 5 | Package Review Package — compile all artifacts, format for internal review | ⬜ PENDING |
| **S24** | 8 | Pre-Review Meetings — one-on-one sessions with key stakeholders before formal presentation | ⬜ PENDING |
| **S25** | 13 | **Investor Readiness Review** — formal presentation to LPTD | ⬜ PENDING |
| **S26** | 8 | Post-Review Action Items — address feedback, iterate materials | ⬜ PENDING |
| **S27** | 5 | Final Approval & Sign-Off — obtain formal authorization for resource allocation | ⬜ PENDING |

**Итого S23-S27:** 39 SP

#### Deliverables Phase 3.5:
- [ ] `INVESTOR-PACKAGE-v1/` — complete folder with all materials
- [ ] `REVIEW-NOTES.md` — stakeholder feedback log
- [ ] `APPROVAL-DECISION.md` — formal decision record
- [ ] `NEXT-PHASE-PLAN.md` — Sprint 8+ plan based on approval

---

## 📊 Общая Сводка

| Фаза | Sprints | SP | Ключевые Deliverables |
|------|---------|:--:|----------------------|
| **3.0 — Investor Deck** | S0-S5 | 54 | 30-slide pitch deck, one-pager, elevator pitch |
| **3.1 — Demo Materials** | S6-S11 | 52 | Demo reel, screenshots, architecture animation |
| **3.2 — Business Case** | S12-S15 | 34 | ROI model, resource plan, budget, funding ask |
| **3.3 — Market Analysis** | S16-S19 | 26 | Market analysis, competitive landscape, personas |
| **3.4 — Risk Register** | S20-S22 | 13 | Risk matrix, compliance checklist |
| **3.5 — Internal Approvals** | S23-S27 | 39 | Investor package, approval decision |
| **ВСЕГО** | **S0-S27** | **218 SP** | |

---

## 🎯 Критерии Успеха (Definition of Done)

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

## 🔗 Взаимодействие с Development Track

```
feature/investor-track          ← Marketing Team
├── Uses DEV-CHECKPOINT.md from master for project status
├── Uses PROJECT-CONTEXT.md for product vision
├── Uses 2-Implementation/ for demo materials
├── Uses Fazy/1-Design/ for UI screenshots
├── Uses Fazy/0-Analiz/ for business requirements
└── Feeds back: approved roadmap → Sprint 8+ plan

master                          ← Development Team
├── Continues Sprint 7 coverage (77.8% → 88%)
├── Implements approved Sprint 8+ features
├── Provides status updates to Marketing Track
└── Delivers production-ready code for investor demos
```

**Каналы коммуникации между треками:**
1. **Weekly Sync** — Marketing Lead + Tech Lead status alignment
2. **DEV-CHECKPOINT.md sync** — Marketing pulls latest checkpoint every 2 sprints
3. **Demo artifacts** — Marketing captures from feature/develop branches post-Sprint completion

---

## 📅 Рекомендуемый График

| Неделя | Development Track (master) | Marketing Track (feature/investor-track) |
|--------|---------------------------|------------------------------------------|
| **W1** | Sprint 7: S28-S29 (coverage +8%) | S0-S2: Context extraction + Deck creation |
| **W2** | Sprint 7: S30-S31 (coverage +8%) | S3-S5: Deck completion + internal review |
| **W3** | Sprint 7: S32-S33 (coverage +8%) | S6-S8: Demo recordings (HTML + iOS + Android) |
| **W4** | Sprint 7: S34-S35 (coverage +8%) | S9-S11: Demo reel assembly + screenshots |
| **W5** | Sprint 7: S36-S37 (coverage +8%) | S12-S15: Business Case + Resource Plan |
| **W6** | Sprint 7: S38-S39 (coverage +8%) | S16-S19: Market Analysis + Personas |
| **W7** | Sprint 7: S40-S41 (coverage +8%) | S20-S22: Risk Register + Compliance |
| **W8** | Sprint 7: S42-S43 (coverage **88%**) | S23-S25: Investor Package + LPTD Review |
| **W9** | Sprint 8 planning | S26-S27: Post-review actions + Sign-off |

**Итого:** ~9 недель от старта до LPTD approval
**Параллельность:** Development Track достигает 88% coverage, Marketing Track готовит материалы

---

## 🚀 Next Steps (Immediate Actions)

1. **[ ] S0: Project Context Extraction** — Извлечь ключевые данные из PROJECT-CONTEXT.md и DEV-CHECKPOINT.md
2. **[ ] S1: Vision & Value Proposition** — Сформулировать ценностное предложение для инвесторов
3. **[ ] S2: Pitch Deck Outline** — Создать структуру 30-слайдовой презентации
4. **[ ] S6: HTML Prototype Capture** — Начать захват экранов прототипа (самый быстрый artifact)

---

## 📌 Заметки

- **Технический долг:** Marketing Track не зависит от статуса Development Track. Можно начинать S0 немедленно.
- **Критический путь:** S6-S11 (Demo Materials) — зависит от наличия работающих симуляторов.
- **Буфер:** Рекомендуется 10% буфер времени на итерации после pre-reviews.
- **RACI:** 
  - **R**esponsible: Marketing Team (вы)
  - **A**ccountable: Project Lead
  - **C**onsulted: Tech Lead, PM
  - **I**nformed: LPTD, Stakeholders

---

*Последнее обновление: 2026-10-29*
*Авторы: Marketing Track Team*

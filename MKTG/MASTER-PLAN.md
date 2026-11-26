# MASTER PLAN — АвтоКулибин: DEV Track + MKTG Track

**Проект:** DTSNSSUM — AI-агент «Автоконсультант АвтоКулибин»
**Дата создания:** 2026-10-29
**Статус:** Active — Sprint 7 (DEV) + Pre-Sprint 0 (MKTG)

---

## 🏛️ Архитектура Управления Проектом

### Два параллельных трека

```
Проект "АвтоКулибин"
├── DEV Track (master)
│   ├── Цель: Разработка и доставка MVP приложения
│   ├── Чекпоинт: DEV-CHECKPOINT.md (корень репозитория)
│   ├── Спринты: Sprint 0 — Sprint 7+ (master)
│   └── KPI: Test coverage 88%, Bug count, Sprint velocity
│
└── MKTG Track (track/marketing-investor)
    ├── Цель: Получение одобрения LPTD для продолжения и масштабирования
    ├── Чекпоинт: MKTG/MKTG-CHECKPOINT.md
    ├── Спринты: S0 — S27 (внутри ветки)
    └── KPI: LPTD Approval (APPROVED / CONDITIONAL), Deck quality
```

### Переключение между треками

```bash
# Посмотреть текущую ветку
git branch
# * track/marketing-investor   ← Вы в маркетинге
#   master                     ← Разработка

# Переключиться в разработку
git checkout master

# Переключиться в маркетинг
git checkout track/marketing-investor
```

### Правило уникальных имён артефактов

> **Никаких одинаковых filenames между треками.** Каждый артефакт имеет уникальный путь.

| Трек | Артефакт | Полное имя |
|------|----------|------------|
| DEV | Чекпоинт | `DEV-CHECKPOINT.md` |
| MKTG | Чекпоинт | `MKTG/MKTG-CHECKPOINT.md` |
| DEV | Спринты | `Sprints.md` |
| MKTG | План трека | `MKTG/INVESTOR-TRACK-PLAN.md` |
| Оба | Мастер-план | `MKTG/MASTER-PLAN.md` |

---

## 📊 Текущее состояние обоих треков

### DEV Track (master) — на 2026-10-29

| Метрика | Значение |
|---------|----------|
| **Последний спринт** | Session 38 (SberCloud K8s, Fake Registry) |
| **Тесты passing** | 595 |
| **Покрытие** | 77.8% → цель 88% |
| **Оставшиеся спринты** | S28-S43 (16 сессий, ~111 SP) |
| **Недель до 88%** | ~4 недели (Sprint 7) |
| **Следующая веха** | Sprint 7 COMPLETE (88% coverage) |
| **Post-Sprint 7** | Sprint 8 (new features) + Sprint 9 (Post-MVP) |
| **Архитектура** | v14.5 (SberCloud K8s plan + Local Docker Compose) |
| **Миграции БД** | 14 (M000-M012 + M016 pgvector + M017 PII) |
| **Мобильные экраны** | 20 iOS + 18 Android |
| **Роутеров на DB** | 5 (collections, kb_entries, techcards, billing, parts) |

### MKTG Track (track/marketing-investor) — на 2026-10-29

| Метрика | Значение |
|---------|----------|
| **Последний статус** | Pre-Sprint 0 (структура создана) |
| **Спринтов всего** | 28 (S0-S27) |
| **SP всего** | 218 |
| **Следующий спринт** | S0 (Project Context Extraction, 5 SP) |
| **Целевая дата LPTD** | ~2026-12-18 (W8 от старта) |
| **Критический путь** | S6-S11 (Demo Materials — нужен работающий симулятор) |

---

## 🔗 Матрица Зависимостей между Треками

### DEV → MKTG (что маркетинг получает от разработки)

| MKTG Deliverable | Что нужно от DEV | откуда на master | Когда нужно |
|------------------|-----------------|------------------|-------------|
| Slide 11: Current Status | Sprint status, test coverage, metrics | DEV-CHECKPOINT.md | Sprint 2 (W2) |
| Slide 8: Quality Metrics | Test passing count, coverage | DEV-CHECKPOINT.md | Sprint 2 (W2) |
| Slide 9: Architecture | System architecture diagrams | Fazy/1-Design/05-System-Architecture.md | Sprint 2 (W2) |
| Slide 12: Roadmap | Sprint 8+ план (после approval) | Будущий DEV-CHECKPOINT.md | Sprint 2 (W2) |
| Demo Reel | Работающие iOS/Android симуляторы | src/mobile/ios/, src/mobile/android/ | Sprint 6-8 (W3-4) |
| Screenshots | 5 key screens per platform | Симуляторы | Sprint 10-11 (W4) |
| Architecture Animation | PlantUML диаграммы | Fazy/1-Design/14-User-Flows.md | Sprint 9 (W3-4) |
| Risk Register | findings из Code Review | CROSS-CODE-REVIEW-2026-10-21.md | Sprint 20 (W7) |
| Resource Plan | Текущий состав команды | PROJECT-CONTEXT.md | Sprint 13 (W5-6) |

### MKTG → DEV (что разработка получает от маркетинга)

| DEV Deliverable | Что нужно от MKTG | Когда нужно |
|-----------------|-------------------|-------------|
| Sprint 8+ План | URGENT: LPTD Approval (APPROVED/CONDITIONAL/REJECTED) | Sprint 25 (W8) |
| Приоритеты Sprint 8+ | Фидбек LPTD о приоритетах бизнес-фич | Sprint 26 (W8-9) |
| Бюджет на инфраструктуру | Утвержденный Infrastructure Budget (S14) | Sprint 14 (W5-6) |
| Командное расширение | Authorization на hiring (S27) | Sprint 27 (W9) |

---

## 📅 Сводный График (8 недель от старта MKTG)

### Неделя 1

| День | DEV Track (master) | MKTG Track (track/marketing-investor) | Совместные митинги |
|------|-------------------|---------------------------------------|-------------------|
| **Пн** | S28: Redis + Core fixes (+4% coverage) | **S0 START:** Извлечь контекст из PROJECT-CONTEXT.md | — |
| **Вт** | S28: Continue test fixes | S0: Извлечь метрики из DEV-CHECKPOINT.md | — |
| **Ср** | S28: Coverage → ~79% | S0: Создать INVESTOR-DECK-OUTLINE.md | — |
| **Чт** | S29: Crypto + Diagnosis fixes | S0: Review & Commit | Weekly Sync (15 min) |
| **Пт** | S29: Coverage → ~80% | S0: **COMPLETE** (5 SP) | — |

**Веха W1:** DEV 80% coverage, MKTG S0 done, Deck outline ready

### Неделя 2

| День | DEV Track (master) | MKTG Track (track/marketing-investor) | Совместные митинги |
|------|-------------------|---------------------------------------|-------------------|
| **Пн** | S30: Billing + Auth fixes | **S1 START:** Problem Statement | — |
| **Вт** | S30: Coverage → ~81% | S1: Value Proposition | — |
| **Ср** | S31: HMAC + Conftest fixes | S1: Sber Ecosystem Fit | — |
| **Чт** | S31: Coverage → ~82% | **S1 COMPLETE** (8 SP) | — |
| **Пт** | S32: Collections refactor | **S2 START:** Slides 1-6 | Weekly Sync (15 min) |

**Веха W2:** DEV 82% coverage, MKTG S1-S2 started

### Неделя 3

| День | DEV Track (master) | MKTG Track (track/marketing-investor) | Совместные митинги |
|------|-------------------|---------------------------------------|-------------------|
| **Пн** | S32: Coverage → ~83% | S2: Slides 7-12 | — |
| **Вт** | S33: Route collision fixes | S2: Slides 1-12 review | — |
| **Ср** | S33: Coverage → ~84% | **S2 COMPLETE** (13 SP) | — |
| **Чт** | S34: Fix 7 failures | **S3 START:** Slides 13-18 | — |
| **Пт** | S34: Coverage → ~85% | S3: Market size + competitors | Weekly Sync (15 min) |

**Веха W3:** DEV 85% coverage, MKTG S2 done, Pitch deck half-complete

### Неделя 4

| День | DEV Track (master) | MKTG Track (track/marketing-investor) | Совместные митинги |
|------|-------------------|---------------------------------------|-------------------|
| **Пн** | S35: Parts tests | **S4 START:** Slides 19-24 | — |
| **Вт** | S35: Coverage → ~86% | S4: Team slide + Tech stack | — |
| **Ср** | S36: PII/Security infra | **S5 START:** Internal review | — |
| **Чт** | S36: Coverage → ~87% | S5: Pre-review с Project Lead | — |
| **Пт** | S36: Coverage → **87.8%** | S5: Fix по фидбеку | Weekly Sync (15 min) |

**Веха W4:** DEV 88% coverage (Sprint 7 почти закончен), MKTG S3-S5 done, **Pitch Deck 1-24 COMPLETE**

### Неделя 5

| День | DEV Track (master) | MKTG Track (track/marketing-investor) | Совместные митинги |
|------|-------------------|---------------------------------------|-------------------|
| **Пн** | S37: Android SSE + Collections | **S6 START:** HTML Prototype capture | — |
| **Вт** | S37: Coverage → 87.8% | S6: Screen capture прототипа | — |
| **Ср** | S37: **COMPLETE** | S7 START: iOS Simulator recording | — |
| **Чт** | **Sprint 7: 88% ✅ COMPLETE** | S7: iOS demo recording | — |
| **Пт** | Sprint 8 planning | **S8 START:** Android recording | Weekly Sync (30 min) |

**Веха W5:** 🎯 **DEV Sprint 7 COMPLETE (88% coverage)**, MKTG S6-S8 in progress, **iOS/Android demo recorded**

### Неделя 6-9

| Неделя | DEV Track | MKTG Track | Веха |
|--------|-----------|------------|------|
| **W6** | Sprint 8: New features | S9-S11: Demo reel + screenshots | Demo reel ready |
| **W7** | Sprint 8: Continue | S12-S15: Business Case | ROI + Budget ready |
| **W8** | Sprint 8: Continue | S16-S19: Market Analysis + S20-S22: Risks | **LPTD Presentation (S25)** |
| **W9** | Sprint 8: Continue | S23-S27: Approvals + Sign-off | 🎯 **LPTD Approval** |

---

## 🚦 Decision Matrix: Кто что решает

### DEV Track решения

| Решение | Ответственный | Консультанты | Утверждает |
|---------|--------------|-------------|-----------|
| Технический стек | Tech Lead | Backend/iOS/Android Leads | — |
| Code Review | Senior Dev | Peer Review | Tech Lead |
| Архитектурные изменения | Arch | Tech Lead + Team | — |
| Приоритеты Sprint | Tech Lead | Team | MKTG (deadline demo) |
| Bug fix priority | Tech Lead | QA Lead | — |
| Test coverage target | QA Lead | Tech Lead | — |

### MKTG Track решения

| Решение | Ответственный | Консультанты | Утверждает |
|---------|--------------|-------------|-----------|
| Слайды Pitch Deck | MKTG Lead | Project Lead | — |
| Demo Reel сценарий | MKTG Lead | Tech Lead | — |
| Бизнес-кейс / ROI | MKTG Lead | PM | — |
| Market Analysis | MKTG Lead | PM | — |
| Risk Register | MKTG Lead | Tech Lead + Security | — |
| LPTD Presentation | MKTG Lead | Project Lead + Tech Lead | Project Lead |

### Кросс-трек решения (требуют обоих Lead)

| Решение | DEV Lead | MKTG Lead | Совместное решение |
|---------|----------|-----------|-------------------|
| **LPTD Approval** | ✅ | ✅ | Решение LPTD |
| **Sprint 8+ приоритеты** | ✅ | ✅ | На основе фидбека LPTD |
| **Инфраструктурный бюджет** | ✅ | ✅ | Tech Lead estimate → MKTG present |
| **Командное расширение** | ✅ | ✅ | Tech Lead skills matrix → MKTG budget |
| **Демо дата** | ✅ | ✅ | Совместный commit |

---

## 📊 Сводная Матрица Статуса

### Текущий статус по спринтам

| Спринт | Трек | SP | Статус | Связь |
|--------|------|:--:|--------|-------|
| **Sprint 7** | DEV | 111 | ~88% complete | — |
| **S0-S5** | MKTG | 54 | ⬜ Pending | Ждет старта |
| **S6-S11** | MKTG | 52 | ⬜ Pending | Зависит от W5 (demo ready) |
| **S12-S15** | MKTG | 34 | ⬜ Pending | — |
| **S16-S19** | MKTG | 26 | ⬜ Pending | — |
| **S20-S22** | MKTG | 13 | ⬜ Pending | — |
| **S23-S27** | MKTG | 39 | ⬜ Pending | Ключевой: S25 LPTD Review |

### Критический путь

```
W1-S0 (MKTG) 
  → W2-S2 (MKTG)
    → W4-S5 (MKTG) — Pitch Deck 1-24 COMPLETE
      → W5-Sprint 7 (DEV) — 88% coverage ✅
        → W5-S6 (MKTG) — Demo recording START
          → W4-S11 (MKTG) — Demo reel COMPLETE
            → W6-S15 (MKTG) — Business Case COMPLETE
              → W8-S25 (MKTG) — 🎯 LPTD PRESENTATION
                → W9-S27 (MKTG) — 🎯 LPTD APPROVAL
```

**Блокеры критического пути:**
1. **S6-S11** — нужен работающий iOS/Android симулятор (зависит от Sprint 7 completion)
2. **S25** — дата LPTD зависит от внутреннего графика Сбера

---

## 📁 Файловая структура проекта

```
АвтоКулибин/
│
├── DEV-CHECKPOINT.md                  ← DEV Track статус (master)
├── PROJECT-CONTEXT.md                 ← Оба трека (исходный контекст)
├── Sprints.md                         ← DEV Track спринты
├── DEVELOPMENT-PROTOCOL.md            ← DEV Track
├── GLOSSARY.md                        ← Оба трека
│
├── Fazy/
│   ├── 0-Analiz/                      ← DEV (и MKTG как источник)
│   ├── 1-Design/                      ← DEV (и MKTG как источник)
│   ├── 2-Implementation/              ← DEV (Sprint 0-7)
│   │
│   └── 3-Marketing/                   ← MKTG Track
│       ├── MKTG-CHECKPOINT.md         ← MKTG Track статус
│       ├── BRANCH-INDEX.md            ← Индекс маркетинговых артефактов
│       ├── QUICK-START.md             ← Быстрый старт S0-S2
│       ├── INVESTOR-TRACK-PLAN.md     ← Полный план MKTG (218 SP)
│       ├── 3.0-Investor-Deck/
│       ├── 3.1-Demo-Materials/
│       ├── 3.2-Business-Case/
│       ├── 3.3-Market-Analysis/
│       ├── 3.4-Risk-Register/
│       └── 3.5-Internal-Approvals/
│
├── src/
│   ├── backend/                       ← DEV: Backend (FastAPI)
│   ├── mobile/
│   │   ├── ios/                       ← DEV: iOS (SwiftUI)
│   │   └── android/                   ← DEV: Android (Compose)
│   └── ...
│
├── infrastructure/                    ← DEV: K8s, Helm, Docker
├── scripts/                           ← DEV: seed, migration helpers
└── Baza-znaniĭ-produkta/              ← Оба трека
```

---

## 📞 Коммуникация

### Еженедельные ритуалы

| Ритуал | Частота | Участники | Длительность | Целе |
|--------|---------|-----------|-------------|------|
| **Weekly Sync** | Пн 10:00 | DEV Lead + MKTG Lead | 15 min | Синхронизация статусов, выявление блокеров |
| **DEV Standup** | Пн-Пт утро | DEV Team | 10 min | Sprint progress |
| **MKTG Sync** | Пт 16:00 | MKTG Lead | 10 min | Sprint progress |
| **Pre-Review** | По мере готовности | MKTG Lead + Stakeholder | 30 min | Фидбек до LPTD |

### Каналы коммуникации

| Канал | Назначение | Треки |
|-------|------------|-------|
| Git Commits | Артефакты, история | Оба |
| DEV-CHECKPOINT.md | Технический статус | DEV |
| MKTG-CHECKPOINT.md | Маркетинговый статус | MKTG |
| **MASTER-PLAN.md** | Сводный статус | Оба |
| /review (skill) | Code Review | DEV |

---

## 🎯 Критерии Успеха Проекта (Оба Трека)

### DEV Track DoD

| # | Критерий | Метрика | Статус |
|---|----------|---------|--------|
| 1 | Sprint 7 Complete | 88% test coverage | ⬜ |
| 2 | Zero critical bugs | 0 P0 bugs | ⬜ |
| 3 | Infrastructure Ready | SberCloud K8s deployable | ⬜ |
| 4 | Mobile Apps | 20 iOS + 18 Android screens | ✅ |
| 5 | Backend API | 39 endpoints, 5 wired to DB | ✅ |

### MKTG Track DoD

| # | Критерий | Метрика | Статус |
|---|----------|---------|--------|
| 1 | Pitch Deck | 30 slides, reviewed by Lead | ⬜ |
| 2 | Demo Reel | 3-min video, 5 flows shown | ⬜ |
| 3 | Business Case | ROI model, budget, resource plan | ⬜ |
| 4 | Market Validation | TAM/SAM/SOM with sources | ⬜ |
| 5 | Risk Assessment | All P0/P1 risks documented | ⬜ |
| 6 | **LPTD Approval** | Formal decision: APPROVED / CONDITIONAL | ⬜ |

---

## 📌 Ключевые решения проекта

| Решение | Дата | Кто | Статус |
|---------|------|-----|--------|
| Два независимых трека | 2026-10-29 | — | ✅ Принято |
| DEV Branch: `master` | 2026-10-29 | — | ✅ |
| MKTG Branch: `track/marketing-investor` | 2026-10-29 | — | ✅ |
| Два независимых чекпоинта | 2026-10-29 | — | ✅ |
| Целевая покрытие DEV | 2026-10-28 | DEV Team | ✅ 88% |
| Целевая дата LPTD | 2026-10-29 | MKTG | ⬜ ~2026-12-18 |
| Еженедельный Sync | 2026-10-29 | DEV+MKTG Leads | ✅ Пн 10:00 |

---

*Последнее обновление: 2026-10-29*
*Авторы: DEV Track Lead + MKTG Track Lead*
*Связанные документы:*
- *DEV CHECKPOINT: DEV-CHECKPOINT.md*
- *MKTG CHECKPOINT: MKTG/MKTG-CHECKPOINT.md*
- *MKTG План: MKTG/INVESTOR-TRACK-PLAN.md*

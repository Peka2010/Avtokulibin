# Дорожная карта — АвтоКулибин (DTSNSSUM)

**Дата:** 2026-09-28  
**Версия:** 2.0 (mock-first strategy)

---

## Горизонт планирования

```
2026 Q4                          2027 Q1              2027 Q2              2027 Q3
├──────────────────┤──────────────┤──────────────────┤──────────────────┤
  Sprint 0-5       Sprint 6       Post-MVP           Phase 2
  MVP (mock)       Release + GC   Community/Video/Voice  Growth
  ~120K/мес        ~620K/мес
```

---

## Тема 1: MVP Launch (Q4 2026)

### Цели периода (OKR)

**Objective:** Запустить MVP AI-агента «Автоконсультант АвтоКулибин» и подтвердить ценность для владельцев автомобилей.

**Key Results:**
| # | Key Result | Target | Measurement |
|---|-----------|--------|-------------|
| KR-1 | Успешный запуск на iOS и Android с рабочим AI-агентом | Release to App Store + Google Play | Store approval |
| KR-2 | Фактическая диагностика по текстовому описанию с tech card DOCX | ≥ 85% accuracy | Eval framework |
| KR-3 | Подбор запчастей с артикулами и аналогами по марке/моделі/году | ≥ 90% match rate | User feedback |
| KR-4 | Накопление БЗ с классифицированными случаями | ≥ 500 кейсов в KB | KB analytics |
| KR-5 | Реализованная монетизация для пользователей без ЛК | Payment flow live | Billing metrics |

### Sprint → Deliverable Map

| Sprint | Timeline | Deliverable |
|--------|----------|-------------|
| 0 | Oct 12 | K8s + CI/CD + PostgreSQL + SMS Auth Foundation |
| 1 | Oct 26 | User Registration + Vehicle Management |
| 2 | Nov 9 | AI Diagnosis Chat + Confidence Scores |
| 3 | Nov 23 | Parts Catalog + Tech Card DOCX Generation |
| 4 | Dec 7 | Offline Mode + Tech Card Sharing + Anti-Injection |
| 5 | Dec 21 | Monetization (SBP/Card) + Third-party Login |
| 6-7 | Jan 18 | Security Audit + App Store Release |

---

## Тема 2: Monetization and Growth (Q1-Q2 2027)

### Цели

| # | Цель | Metric |
|---|------|--------|
| 1 | Интеграция с онлайн-магазинами запчастей | D3.2 — переходы в магазины |
| 2 | Расширение БЗ по маркам/моделям | 2000+ кейсов |
| 3 | A/B тестирование платежного флоу | Conversion rate +15% |
| 4 | Advanced analytics dashboard | Cohort analysis, funnels |

### Epic → Sprint Map

| Epic | Sprint | Agent | Priority |
|------|--------|-------|----------|
| Shop Integration (US-10-01) | Sprint 8 | Backend + Designer | P2 |
| KB Expansion (1000→2000 cases) | Sprint 8-9 | AI | P1 |
| Payment optimization + A/B | Sprint 8 | Backend | P1 |
| Analytics dashboard | Sprint 9 | Backend + Designer | P1 |

---

## Фаза: Post-MVP (Q2-Q3 2027)

### Новые агенты продукта

| Agent | Описание | Sprint | Приоритет |
|-------|----------|--------|-----------|
| Community | Форумные функции, отзывы, рейтинги после 10K DAU | Sprint 10 | P2 |
| Video | Видео-диагностика, how-to гайды | Sprint 11 | P2 |
| Voice | Голосовой ввод/вывод, голосовые команды | Sprint 12 | P2 |
| Reminder | Напоминания о ТО, замене масла, шин | Sprint 10 | P2 |

### Epic → Sprint Map

| Epic | Sprint | Agent | Priority |
|------|--------|-------|----------|
| Community Agent | Sprint 10 | Backend + AI + Designer | P2 |
| Video Agent | Sprint 11 | AI + iOS + Android | P2 |
| Voice Agent | Sprint 12 | AI + iOS + Android | P2 |
| Reminder Agent | Sprint 10 | Backend + Designer | P2 |

---

## Зависимости между темами

```
Тема 1 (MVP)
    │
    ├── Тема 2 (Monetization & Growth)
    │       ├── Shop Integration ← Тема 1 Parts
    │       ├── KB Expansion ← Тема 1 KB
    │       └── Analytics ← Тема 1 Data
    │
    └── Post-MVP
            ├── Community ← Тема 2 Growth
            ├── Video ← Тема 1 Diagnosis
            ├── Voice ← Тема 1 Diagnosis
            └── Reminder ← Тема 1 Cars
```

---

## Критерии перехода между темами

| Переход | Критерий | Owner |
|---------|----------|-------|
| Тема 1 → Тема 2 | MVP released, ≥ 1000 DAU, NPS ≥ 30 | PM + PO |
| Тема 2 → Post-MVP | ≥ 10K DAU, revenue positive, KB ≥ 2000 cases | PM + PO |
| Каждый Sprint → Следующий | Quality Gate фазы пройден, Blockers = 0 | PM |

---

## Инфраструктурная зависимость темы 1 (ADR-015, 2026-12-12)

Параллельно MVP-треку: аренда cloud.ru (dev/stage/prod) + Expo EAS + аккаунты сторов — статья ресурсной модели (06-Resource-Allocation) и фаза P10 Procurement; трек спринтов 23–25 (30-planning v1.9, G-30…G-34). Без закрытия гейта 0.8 (L3-9) stage/prod-контур в дорожной карте не активизируется.

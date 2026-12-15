# PROJECT MASTER PLAN — AutoKulibin (v1.0)

**Дата создания:** 2026-11-13
**Версия:** 1.0 (Master Plan for PROМ MVP)
**Статус:** ✅ Approved / Ready for Execution
**Цель:** Выпустить Production MVP Web + iOS + Android

> 📎 [📋 Project Index](PROJECT-INDEX.md) — Навигация по всем артефактам проекта

---

## 1. Executive Summary (Итог стратегии)

Проект разделен на 3 фазы для максимизации автономности разработки и минимизации зависимости от решений Product Owner (PO).

| Фаза | Название | Статус | Требуемые решения PO |
|:----:|----------|:------:|---------------------|
| **1** | **Local Mocks** | ✅ **COMPLETE** (100%) | Нет (разработка идет на моках) |
| **2** | **Procurement** | ⚠️ **PENDING** (0%) | Ключи API (SMS, SberPay, GigaChat), Хостинг, Домен, Мобильные аккаунты |
| **3** | **PROМ MVP** | 🔴 **NOT STARTED** | Решение "Go/No-Go" на релиз |

**Сводка по бэклогу:**
- **Gaps:** 17/24 закрыто (71%). Осталось 7 (все MEDIUM).
- **Tech Debt:** 11 SP Legacy + 29 SP Preventive (созданы задачи TD-14..18).
- **Правило:** RULE-8 (30% спринта резервируется на Tech Debt).

---

## 2. Master Task List & Dependencies

| ID | Задача | SP | Тип задачи | Зависимости | Тип завис. | Sprint |
|:--:|--------|:--:|:----------:|------------|:-----------:|:------:|
| **E-1** | **UX Fixes (Web)** | | | | | |
| | G-23 | 5 | Fix | Specs | NONE | 21 |
| | G-24 | 5 | Fix | Specs, E-1 | INTERNAL | 21 |
| | B-BUG-41..48 | 3 | Fix | E-1 | INTERNAL | 21 |
| | UX Polish (Loading/Empty) | 6 | Feature | E-1 | INTERNAL | 21 |
| **E-2** | **Backend Hardening** | | | | | |
| | TD-11 | 2 | Tech Debt | None | NONE | 22 |
| | TD-8 | 2 | Tech Debt | None | NONE | 22 |
| | G-19, G-20, G-21 | 6 | Fix | None | NONE | 22 |
| | Analytics Wiring | 4 | Feature | None | NONE | 22 |
| | Billing Sandbox Integration | 4 | Feature | None | NONE | 22 |
| **E-3** | **Test Automation** | | | | | |
| | TD-15 | 8 | Tech Debt | None | NONE | 23 |
| | TD-16 | 3 | Tech Debt | None | NONE | 23 |
| | Backend Tests (4 Routers) | 12 | QA | E-2 | DATA | 23 |
| | Playwright Expansion (to 60%) | 3 | QA | E-1 | INTERNAL | 23 |
| **E-4** | **Infra & CI/CD** | | | | | |
| | TD-14 | 5 | Tech Debt | None | NONE | 24 |
| | TD-17 | 8 | Tech Debt | None | NONE | 24 |
| | Helm Pipeline & Vault | 8 | Infra | PO-1 | EXTERNAL | 24 |
| **E-5** | **Production Release** | | | | | |
| | PROМ Deployment & Rollback | 10 | Infra | E-4 | DATA | 25 |
| | Load & Security Testing | 10 | QA | E-3 | DATA | 25 |
| | Final QA & Mobile Release | 6 | QA | E-1, PO-1 | EXTERNAL | 25 |
| **E-6** | **Process: единая навигация и индексы (SDD v2.1.0, Session 89)** | | | | | |
| | **G-39:** проект архитектуры развёртывания (cloud.ru, раннер, контур) | 5 | Infra | None | EXTERNAL (PO) | 25 |
| | **G-38 / TD-22:** трек SDD v2.1.0, зоны Z1–Z8 (хаб `NAVIGACIYA.md`, валидатор, гейт `nav-audit`, архив навигаторов) | 19 | Tech Debt | TD-19, E-4 (G-36) | INTERNAL | 26–27 |

**Легенда типов зависимостей:**
- `NONE`: Задача независима.
- `INTERNAL`: Зависит от предыдущего шага в рамках одного спринта.
- `DATA`: Зависит от стабильности или готовности предыдущей фазы (Backend).
- `EXTERNAL`: Зависит от внешних ресурсов (Procurement/PO).

---

## 3. Sprint Plan (Autonomous Execution)

### Sprint 21 — UX Foundation & Core Alignment
**Суммарная сложность:** 25 SP

| Категория | Задача | SP | Примечание |
|:---------:|--------|:--:|:-----------|
| **Tech Debt / Gaps** | **G-23:** Nav shell (sidebar → tabs) | 5 | P0 (RULE-8 §8.2) |
| | **G-24:** Diagnosis chips (static → dynamic) | 5 | P0 (Core UX) |
| | **B-BUG-41..48:** Dashboard bugs | 3 | P1 |
| **Business Features** | UX Polish (Loading, Empty, Error states) | 6 | Стандарт |
| | Navigation & Router fixes | 3 | Стандарт |
| | Cleanup & Refactoring | 3 | Стандарт |
| **Итого Sprint 21** | | **25** | **37% на Tech Debt/Gaps** |

---

### Sprint 22 — Backend Hardening & Compliance
**Суммарная сложность:** 25 SP

| Категория | Задача | SP | Примечание |
|:---------:|--------|:--:|:-----------|
| **Tech Debt / Gaps** | **TD-11:** Rate limiting (follow-up) | 2 | P1 |
| | **TD-8:** i18n (SSE strings) | 2 | P2 |
| | **G-19, G-20, G-21:** Field/Enum alignment | 6 | P1 |
| **Business Features** | Analytics Dashboard integration | 4 | Standard |
| | Billing Sandbox Integration | 4 | Standard |
| | PII Audit & Hardening | 3 | Standard |
| **Итого Sprint 22** | | **25** | **32% на Tech Debt/Gaps** |

---

### Sprint 23 — Test Automation & Quality Gates
**Суммарная сложность:** 26 SP

| Категория | Задача | SP | Примечание |
|:---------:|--------|:--:|:-----------|
| **Tech Debt / Gaps** | **TD-15:** API Contract Enforcement | 8 | P1 |
| | **TD-16:** State Machine Validator | 3 | P2 |
| **Business Features** | **Backend Tests:** cars, diagnosis, parts, techcards | 12 | QA Priority |
| | Playwright expansion (Coverage ≥ 60%) | 3 | QA Priority |
| **Итого Sprint 23** | | **26** | **42% на Tech Debt/Gaps + QA** |

---

### Sprint 24 — Infrastructure & CI/CD Pipeline
**Суммарная сложность:** 26 SP

| Категория | Задача | SP | Примечание |
|:---------:|--------|:--:|:-----------|
| **Tech Debt / Gaps** | **TD-14:** Spec ↔ Migration Compliance | 5 | P1 |
| | **TD-17:** Definition of Done (Coverage) | 8 | P1 |
| **Business Features** | Helm Charts & K8s Pipeline setup | 8 | Requires PO-1 |
| | Secrets Management (Vault) | 5 | Standard |
| **Итого Sprint 24** | | **26** | **50% на Tech Debt/Gaps** |

---

### Sprint 25 — PROМ Go-Live
**Суммарная сложность:** 26 SP

| Категория | Задача | SP | Примечание |
|:---------:|--------|:--:|:-----------|
| **Tech Debt / Gaps** | (Все закрыты в Sprints 21-24) | 0 | - |
| **Business Features** | PROМ Deployment & Rollback Drill | 10 | High Priority |
| | Load & Security Testing | 10 | High Priority |
| | Final QA & Mobile Release (APK/TestFlight) | 6 | Final Step |
| **Итого Sprint 25** | | **26** | **100% на PROМ** |

---

### Sprint 26 — Process: единая навигация и индексы (SDD v2.1.0)
**Суммарная сложность трека:** 19 SP (ядро Z1–Z5 = 13 SP в Sprint 26, хвост Z6–Z8 = 6 SP в Sprint 27)

| Категория | Задача | SP | Примечание |
|:---------:|--------|:--:|:-----------|
| **Tech Debt / Gaps** | **G-38 / TD-22** зоны Z1–Z2: реестры + валидатор `scripts/audit-rules-pointers.ps1` | 4 | основание — ревизия 2026-12-15 |
| | **Z3** хаб `NAVIGACIYA.md` + перенос ценности навигаторов | 5 | P1 |
| | **Z4–Z5** правки RULE-7 / framework 2.1.0 / README + `docs/why/` и ADR-022 | 4 | RULE-15.2 (правка правил) |
| **Sprint 27 (carry-over)** | **Z6–Z8** архивирование навигаторов, гейт `nav-audit`, закрытие | 6 | Z7 требует G-36 (E5) |
| **Итого Sprint 26** | | **13** | доля TD/Quality — по RULE-8 |

---

## 4. External Requirements (Product Owner)

Эти задачи должны быть решены до начала **Sprint 24**, иначе Фаза 3 будет заблокирована.

| ID | Требование | Источник | Статус |
|---|---|---|---|
| **PO-1** | Ключи API (SMS, SberPay, GigaChat) | Procurement | 🔴 PENDING |
| **PO-2** | Аккаунты Apple Developer, Google Play | Procurement | 🔴 PENDING |
| **PO-3** | Доменное имя + SSL сертификаты | Procurement | 🔴 PENDING |
| **PO-4** | Выделение ресурсов SberCloud K8s | Procurement | 🔴 PENDING |

---

## 5. Execution Rules

1.  **Autonomy:** Разработка Sprint 21-23 полностью автономна и опирается только на существующие `specs` (RULE-4).
2.  **Quality Gates:** Перед переходом в PROМ (Sprint 25) должны пройти все проверки TD-14..TD-18.
3.  **Rollback:** В Sprint 25 обязательно провести drill отката (Rollback drill) перед релизом.
4.  **Process track (SDD v2.1.0, 2026-12-15):** Sprint 26–27 (G-38/TD-22) не конкурирует с RN-блоком Sprint 24 и не стартует впрок: Z1–Z6 дожидаются команды PO на зоны, Z7 — раннера (G-36 по проекту G-39). Носитель плана-графика — `30-planning.md` §Трек SDD v2.1.0, этот файл даёт только фазовый срез.

---

*Создано: 2026-11-13 (Session 71)*
*Владелец плана: Product Owner*
*Исполнитель: Architect Agent (AI) + Team*

# Технический Долг — Бэклог и Приоритезация

**Дата создания:** 2026-10-19
**Дата обновления:** 2026-11-13 (Session 68 — Sprint 21+ audit)
**Источник findings:** Cross-code-review (CODE-REVIEW-PHASE2.md) + Retrospective + PROJECT-AUDIT
**Период:** Sprint 3 → Sprint 21+ (актуализация)
**Сравнение:** Sprint 3 baseline = 78 SP (план), 25 SP техдолг задокументировано

> 📎 [📋 Project Index](PROJECT-INDEX.md) — Навигация по всем артефактам проекта

> **Moved:** `Fazy/2-Implementation/TECHNICAL-DEBT-BACKLOG.md` → `TECHNICAL-DEBT-BACKLOG.md` (root, Session 68)

---

## Актуализация Sprint 68 (2026-11-13)

**Проведена проверка TD-01…TD-13 против текущего кода (Sprint 21+, 15+ спринтов позже):**

| ID | Статус | Обоснование |
|----|:------:|-------------|
| TD-01 | ✅ Закрыт | `billing.py:384` — ownership validation есть |
| TD-02 | ✅ Закрыт | `billing.py:39` — `_WEBHOOK_SECRET` из env |
| TD-03 | ✅ Закрыт | `auth_utils.py` существует, используется |
| TD-04 | ✅ Закрыт | `_verify_webhook_hmac()` реализован |
| TD-05 | 🟡 Частично | 10 test файлов, покрытие 31/49 endpoints (63%) |
| TD-06 | ✅ Закрыт | Status mapping в webhook есть (строки 246,253,255) |
| TD-07 | ✅ Закрыт | `require_admin` в parts.py используется |
| TD-08 | 🔴 Не закрыт | Hardcoded RU strings в SSE (`diagnosis.py:567,578,590,600,617,861`) |
| TD-09 | ✅ Закрыт | PostgreSQL миграция, in-memory удалён |
| TD-10 | 🟡 Частично | `conftest.py` есть, но DB fixtures не стандартизированы |
| TD-11 | 🔴 Не закрыт | Rate limiting только для SMS, follow-up без ограничения |
| TD-12 | ✅ Закрыт | `POST /parts/search` удалён, только GET |
| TD-13 | 🔵 N/A | Performance не критично, mock-first |

**Итого:** 8/13 закрыто, 2 частично, 2 не закрыто, 1 N/A

---

## Приоритетированный бэклог технического долга

### P0 — MUST FIX (если не закрыт)

| # | ID | Debt Item | SP | Статус Sprint 68 |
|---|----|-----------|:--:|:----------------:|
| — | TD-01 | B-07: ownership validation `GET /billing/payments/{id}` | 2 | ✅ Закрыт |
| — | TD-02 | B-07: Валидация `BILLING_WEBHOOK_SECRET` | 1 | ✅ Закрыт |

**Итого P0:** 0 SP remaining (было 3 SP)

### P1 — SHOULD FIX

| # | ID | Debt Item | SP | Статус Sprint 68 |
|---|----|-----------|:--:|:----------------:|
| — | TD-03 | Shared auth module extraction | 2 | ✅ Закрыт |
| — | TD-04 | Биллинг: реальный HMAC verification | 3 | ✅ Закрыт |
| **TD-05** | **Тестовое покрытие: fastapi TestClient tests для всех endpoints** | **5** | **🟡 Частично** |
| — | TD-06 | Billing: server-side status validation | 1 | ✅ Закрыт |

**Итого P1:** 5 SP remaining (было 11 SP)

### P2 — SHOULD FIX после текущих спринтов

| # | ID | Debt Item | SP | Статус Sprint 68 |
|---|----|-----------|:--:|:----------------:|
| — | TD-07 | Admin role enforcement parts.py | 1 | ✅ Закрыт |
| **TD-08** | **i18n: вынести hardcoded Russian strings из SSE streaming** | **2** | **🔴 Не закрыт** |
| — | TD-09 | Race condition asyncio.Lock (in-memory) | 2 | ✅ Закрыт |
| **TD-10** | **Mock-to-DB migration: pytest.fixture для инициализации mock DB** | **2** | **🟡 Частично** |

**Итого P2:** 4 SP remaining (было 7 SP)

### P3 — BACKLOG (nice-to-have, после MVP)

| # | ID | Debt Item | SP | Статус Sprint 68 |
|---|----|-----------|:--:|:----------------:|
| **TD-11** | **Rate limiting на follow-up endpoint (防 spam)** | **2** | **🔴 Не закрыт** |
| — | TD-12 | Deprecation: удалить legacy `POST /parts/search` | 1 | ✅ Закрыт |
| — | TD-13 | LRU cache для `_compute_compatibility_score` | 1 | 🔵 N/A |

**Итого P3:** 2 SP remaining (было 4 SP)

---

## Сводка

| Приоритет | Items | SP (initial) | SP remaining | Статус |
|-----------|:-----:|:------------:|:------------:|:------:|
| **P0** | 2 | 3 | **0** | ✅ Complete |
| **P1** | 4 | 11 | **5** | 🟡 In Progress |
| **P2** | 4 | 7 | **4** | 🟡 In Progress |
| **P3** | 3 | 4 | **2** | 🔴 Open |
| **Итого** | **13** | **25** | **11** | **56% закрыто** |

---

## Архитектурный техдолг (G-04 — Shop Integration)

> G-04 (Shop Integration) перенесён из gap-бэклога (PROJECT-AUDIT + GAP-FIX-PLAN).
> **СТАТУС:** ⬜ Additional Feature / Technical Debt — deferred to post-MVP.
> **ОСНОВАНИЕ:** Не является критическим барьером для релиза. Требует PO решений по: источнику данных магазинов, модели pricing, логистике.
> **СП:** 8 SP (не включён в sprint-план как gap, реализуется по решению PO).

---

## Примечание

Этот файл — ЕДИНСТВЕННЫЙ регистр технического долга по code-review findings (TD-01…TD-13).
Для архитектурных deferred features (G-04 и далее) см. `TECH-DEBT.md`.

---

## Preventive Technical Debt (Retrospective Session 71 — 2026-11-13)

> Сессия 71: Ретроспектива показала, что 24 gaps накапливались ~65 сессий из-за отсутствия замкнутого цикла между spec и code.
> Ниже — превентивные задачи для автоматизации обнаружения расхождений и предотвращения будущих gaps.

### Preventive Gaps (TD-14…TD-18)

| ID | Задача | SP | Sprint | Причина (Root Gap Pattern) | Скринт |
|----|--------|:--:|--------|---------------------------|:------:|
| **TD-14** | Spec ↔ Migration Compliance Check | 5 | 22 | G-19, G-20, G-21 (поля spec ≠ поля migration) | `specs/scripts/validate-migration-compliance.py` |
| **TD-15** | API Contract Enforcement (FE → BE) | 8 | 23 | G-02 (frontend вызывает эндпоинты без backend route) | `specs/scripts/validate-api-contract.py` |
| **TD-16** | State Machine Validator | 3 | 22 | G-01 (состояния spec ≠ состояния DB) | `specs/scripts/validate-state-machines.py` |
| **TD-17** | Definition of Done (Spec Coverage) | 8 | 23 | G-05, G-06 (фичи без полного покрытия spec) | `specs/scripts/validate-screen-coverage.py` + pre-commit hook |
| **TD-18** | Continuous Gap Detection Trigger | 5 | 23 | Накопление gaps >1 сессия без обнаружения | `specs/scripts/quick-gap-scan.sh` |
| **TOTAL** | | **29** | | | |

### Rationale (ROI)

| Метрика | Значение |
|---------|----------|
| Средний cost исправления gap post-factum | 4 SP |
| Всего gaps закрыто (до Session 71) | 17 |
| Потеряно на исправление последствий | ~68 SP |
| Cost превентивных задач (TD-14..18) | 29 SP (одноразово) |
| **Ожидаемая экономия** | **~39 SP на будущих спринтах** |

**Влияние на процессы:**
- Скорость обнаружения расхождений: ~65 сессий → <5 коммитов
- Механизм обнаружения: автоматическая валидация в CI (pre-commit hooks)
- Ответственный: Architect Agent + QA Agent

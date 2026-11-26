# Приоритизация и Sprint Plan — АвтоКулибин (DTSNSSUM)

**Дата:** 2026-09-28  
**Версия:** 2.0 (mock-first strategy)  
**Метод:** RICE (Reach, Impact, Confidence, Effort)  
**Длительность спринта:** 2 недели  
**Макс. задач на спринт:** ~15 (≤ 8h каждая)  
**Стратегия:** Mock-first — GigaChat подключается только при blocking-триггере

---

## Метод RICE

| Параметр | Описание | Шкала |
|----------|----------|-------|
| **R**each | Сколько пользователей затронет за спринт | 1-100 |
| **I**mpact | Влияние на ключевые метрики | 0.25 / 0.5 / 1 / 2 / 3 |
| **C**onfidence | Уверенность в оценке | 100% / 80% / 50% |
| **E**ffort | Человеко-недели (агентов) | в спринт-поинтах |

**RICE Score = (Reach × Impact × Confidence) / Effort**

---

## Sprint 0: Foundation (2026-09-29 → 2026-10-12)

**Цель:** Инфраструктура, авторизация, база данных — фундамент для всех последующих спринтов.

| # | Task ID | Задача | Agent | Est (sp) | RICE | Dependencies | Приоритет |
|---|---------|--------|-------|----------|------|-------------|-----------|
| 1 | TASK-001 | Настроить K8s кластер (dev), Helm chart deploy | DevOps | 8 | 100 × 3 × 100% / 1 = 300 | — | critical |
| 2 | TASK-002 | Настроить CI/CD pipeline (lint → test → security → build) | DevOps | 8 | 100 × 3 × 100% / 1 = 300 | TASK-001 | critical |
| 3 | TASK-003 | Настроить мониторинг (Prometheus + Grafana dashboards) | DevOps | 5 | 100 × 2 × 100% / 1 = 200 | TASK-001 | high |
| 4 | TASK-004 | PostgreSQL schema: users, cars, auth_sessions | DB | 8 | 100 × 3 × 100% / 1 = 300 | — | critical |
| 5 | TASK-005 | Alembic migrations: initial + versioning | DB | 3 | 100 × 2 × 100% / 0.5 = 400 | TASK-004 | high |
| 6 | TASK-006 | Phone number validation (E.164) | Backend | 3 | 100 × 3 × 100% / 0.5 = 600 | — | critical |
| 7 | TASK-007 | SMS verification service (integration with SMS gateway) | Backend | 8 | 100 × 3 × 100% / 1 = 300 | TASK-006 | critical |
| 8 | TASK-008 | Password auth with complexity policy | Backend | 3 | 80 × 3 × 100% / 0.5 = 480 | — | high |
| 9 | TASK-009 | Account lockout after 5 failed attempts | Backend | 3 | 100 × 2 × 100% / 0.5 = 400 | TASK-007, TASK-008 | high |
| 10 | TASK-010 | JWT auth with refresh tokens | Backend | 5 | 100 × 3 × 100% / 1 = 300 | TASK-007, TASK-008 | critical |
| 11 | TASK-011 | FastAPI scaffold + config + middleware | Backend | 5 | 100 × 3 × 100% / 1 = 300 | — | critical |
| 12 | TASK-012 | Design tokens + WCAG 2.1 AA spec | Designer | 5 | 60 × 2 × 80% / 1 = 96 | — | high |

**Sprint 0 Total:** 61 story points  
**Agents active:** DevOps, DB, Backend, Designer  
**Blockers:** None  
**GigaChat dependency:** None — mock не нужен на этом этапе

**Sprint 0 Quality Gate:**
- [ ] Helm chart deploys to dev cluster successfully
- [ ] CI/CD pipeline runs green on every push
- [ ] Prometheus dashboards show cluster health
- [ ] PostgreSQL running with users/cars/auth_sessions schema
- [ ] SMS verification flow works end-to-end (mock gateway)
- [ ] JWT auth issue + refresh cycle tested

---

## Sprint 1: Core Auth + User Management (2026-10-13 → 2026-10-26)

**Цель:** Пользователь может зарегистрироваться, авторизоваться, добавить автомобиль.

| # | Task ID | Задача | Agent | Est (sp) | RICE | Dependencies | Приоритет |
|---|---------|--------|-------|----------|------|-------------|-----------|
| 1 | TASK-013 | User CRUD API (register, login, profile) | Backend | 8 | 100 × 3 × 100% / 1 = 300 | TASK-010 | critical |
| 2 | TASK-014 | Car CRUD API (add, list, delete, details) | Backend | 5 | 100 × 3 × 100% / 1 = 300 | TASK-013 | critical |
| 3 | TASK-015 | iOS: Registration screen (phone + SMS code) | iOS | 8 | 100 × 3 × 100% / 1 = 300 | TASK-013 | critical |
| 4 | TASK-016 | Android: Registration screen (phone + SMS code) | Android | 8 | 100 × 3 × 100% / 1 = 300 | TASK-013 | critical |
| 5 | TASK-017 | iOS: Add Vehicle screen | iOS | 5 | 100 × 2 × 80% / 1 = 160 | TASK-014 | high |
| 6 | TASK-018 | Android: Add Vehicle screen | Android | 5 | 100 × 2 × 80% / 1 = 160 | TASK-014 | high |
| 7 | TASK-019 | iOS: My Vehicles list screen | iOS | 3 | 80 × 2 × 80% / 0.5 = 256 | TASK-014 | high |
| 8 | TASK-020 | Android: My Vehicles list screen | Android | 3 | 80 × 2 × 80% / 0.5 = 256 | TASK-014 | high |
| 9 | TASK-021 | DB: Car model catalog (make/model/year table) | DB | 5 | 100 × 3 × 100% / 1 = 300 | TASK-005 | high |
| 10 | TASK-022 | Unit tests: Auth module (≥80% coverage) | Backend | 5 | 100 × 2 × 100% / 1 = 200 | TASK-013 | high |
| 11 | TASK-023 | Unit tests: User/Car modules | Backend | 3 | 100 × 2 × 100% / 0.5 = 400 | TASK-014 | high |
| 12 | TASK-024 | Integration tests: Full auth flow | QA | 5 | 100 × 3 × 100% / 1 = 300 | TASK-013 | critical |

**Sprint 1 Total:** 63 story points  
**Agents active:** Backend, DB, iOS, Android, QA  
**GigaChat dependency:** None

**Sprint 1 Quality Gate:**
- [ ] User can register via phone + SMS (mock gateway)
- [ ] User can add/delete/view vehicles
- [ ] Auth API: 80%+ unit test coverage
- [ ] Auth integration tests pass
- [ ] iOS + Android registration screens functional
- [ ] Security: JWT tokens validated, no hardcoded secrets

---

## Sprint 2: Diagnosis Foundation + AI Eval Framework (2026-10-27 → 2026-11-09)

**Цель:** Биометрия, история ремонтов, AI-диагностика на mock, eval framework для валидации.

> **Изменение v2:** Добавлен eval framework (TASK-028). Mock-ответы валидируются структурой, real GigaChat — качеством. Когда GigaChat подключится, eval framework покажет расхождение mock vs real.

| # | Task ID | Задача | Agent | Est (sp) | RICE | Dependencies | Приоритет |
|---|---------|--------|-------|----------|------|-------------|-----------|
| 1 | TASK-025 | Biometric auth integration (iOS FaceID/TouchID) | iOS | 5 | 60 × 2 × 80% / 1 = 96 | TASK-019 | high |
| 2 | TASK-026 | Biometric auth integration (Android fingerprint) | Android | 5 | 60 × 2 × 80% / 1 = 96 | TASK-020 | high |
| 3 | TASK-027 | Diagnosis API endpoint (/api/v1/diagnose) | Backend | 8 | 100 × 3 × 100% / 1 = 300 | TASK-011 | critical |
| 4 | TASK-028 | **NEW:** Eval framework для AI ответов | AI | 5 | 100 × 3 × 100% / 1 = 300 | TASK-027 | critical |
| 5 | TASK-029 | Diagnosis history API + storage | Backend | 5 | 80 × 2 × 100% / 1 = 160 | TASK-027 | high |
| 6 | TASK-030 | iOS: Diagnosis chat screen | iOS | 8 | 100 × 3 × 100% / 1 = 300 | TASK-027 | critical |
| 7 | TASK-031 | Android: Diagnosis chat screen | Android | 8 | 100 × 3 × 100% / 1 = 300 | TASK-027 | critical |
| 8 | TASK-032 | iOS: Diagnosis history screen | iOS | 3 | 80 × 2 × 80% / 0.5 = 256 | TASK-029 | high |
| 9 | TASK-033 | Android: Diagnosis history screen | Android | 3 | 80 × 2 × 80% / 0.5 = 256 | TASK-029 | high |
| 10 | TASK-034 | pgvector setup + initial KB seeding | DB | 5 | 100 × 2 × 80% / 1 = 160 | TASK-005 | high |
| 11 | TASK-035 | KB embedding pipeline (case → vector) | AI | 5 | 80 × 2 × 80% / 1 = 128 | TASK-034 | high |
| 12 | TASK-036 | API tests: Diagnosis endpoint | QA | 3 | 100 × 3 × 100% / 0.5 = 600 | TASK-027 | critical |

**Sprint 2 Total:** 65 story points  
**Agents active:** Backend, iOS, Android, AI, DB, QA  
**GigaChat dependency:** TASK-028 — eval framework готов до подключения GigaChat

**Sprint 2 Quality Gate:**
- [ ] Biometric login works on both platforms
- [ ] Diagnosis API returns structured response with confidence
- [ ] Chat UI supports streaming AI responses
- [ ] pgvector query returns relevant KB matches
- [ ] Eval framework validates mock responses (structure check)
- [ ] Diagnosis tests pass (positive + negative scenarios)

---

## Sprint 3: Parts + Tech Cards + Anti-Injection (2026-11-10 → 2026-11-23)

**Цель:** Подбор запчастей, генерация техкарт в DOCX, anti-injection guardrails.

| # | Task ID | Задача | Agent | Est (sp) | RICE | Dependencies | Приоритет |
|---|---------|--------|-------|----------|------|-------------|-----------|
| 1 | TASK-037 | Parts catalog API (/api/v1/parts/search) | Backend | 8 | 100 × 3 × 100% / 1 = 300 | TASK-027 | critical |
| 2 | TASK-038 | Parts analogs API (/api/v1/parts/{id}/analogs) | Backend | 5 | 100 × 2 × 100% / 1 = 200 | TASK-037 | high |
| 3 | TASK-039 | Tech card generation API (/api/v1/techcards) | Backend | 8 | 100 × 3 × 100% / 1 = 300 | TASK-027 | critical |
| 4 | TASK-040 | DOCX template design (repair procedure) | Designer | 5 | 100 × 2 × 80% / 1 = 160 | TASK-039 | high |
| 5 | TASK-041 | Parts search UI (iOS) | iOS | 8 | 100 × 3 × 100% / 1 = 300 | TASK-037 | critical |
| 6 | TASK-042 | Parts search UI (Android) | Android | 8 | 100 × 3 × 100% / 1 = 300 | TASK-037 | critical |
| 7 | TASK-043 | Parts analogs UI (iOS) | iOS | 5 | 80 × 2 × 80% / 1 = 128 | TASK-038 | high |
| 8 | TASK-044 | Parts analogs UI (Android) | Android | 5 | 80 × 2 × 80% / 1 = 128 | TASK-038 | high |
| 9 | TASK-045 | Tech card download UI (iOS) | iOS | 3 | 100 × 2 × 100% / 0.5 = 400 | TASK-039 | high |
| 10 | TASK-046 | Tech card download UI (Android) | Android | 3 | 100 × 2 × 100% / 0.5 = 400 | TASK-039 | high |
| 11 | TASK-047 | Save parts collection feature | Backend | 3 | 80 × 2 × 100% / 0.5 = 320 | TASK-037 | high |
| 12 | TASK-048 | Integration tests: Parts + Tech Card | QA | 5 | 100 × 3 × 100% / 1 = 300 | TASK-037, TASK-039 | critical |
| 13 | TASK-049 | Anti-injection guardrails | AI | 5 | 100 × 3 × 100% / 1 = 300 | TASK-028 | critical |

**Sprint 3 Total:** 73 story points  
**Agents active:** Backend, iOS, Android, Designer, AI, QA  
**GigaChat dependency:** None — anti-injection работает с mock

**Sprint 3 Quality Gate:**
- [ ] Parts search returns relevant results by vehicle
- [ ] Analog parts with ≥ 90% compatibility shown
- [ ] DOCX generation completes in ≤ 5 seconds
- [ ] DOCX opens correctly in Word/Google Docs
- [ ] Parts collection save/load works
- [ ] Integration tests pass
- [ ] Anti-injection guardrails pass stress-test

---

## Sprint 4: Offline + KB Expansion + GigaChat Readiness (2026-11-24 → 2026-12-07)

**Цель:** Оффлайн режим, шеринг техкарт, расширение БЗ, подготовка к GigaChat подключению.

> **Изменение v2:** Добавлена задача GigaChat Readiness (TASK-055). Проверка: "Mock vs Potential Real" — eval framework запускается на mock, документированы expected real behavior. Когда GigaChat станет blocking — known gap.

| # | Task ID | Задача | Agent | Est (sp) | RICE | Dependencies | Приоритет |
|---|---------|--------|-------|----------|------|-------------|-----------|
| 1 | TASK-050 | Offline caching: Core Data layer (iOS) | iOS | 8 | 60 × 2 × 80% / 1 = 96 | TASK-019 | high |
| 2 | TASK-051 | Offline caching: Room DB layer (Android) | Android | 8 | 60 × 2 × 80% / 1 = 96 | TASK-020 | high |
| 3 | TASK-052 | Share tech card via email/messenger (iOS) | iOS | 5 | 50 × 2 × 80% / 1 = 80 | TASK-045 | medium |
| 4 | TASK-053 | Share tech card via email/messenger (Android) | Android | 5 | 50 × 2 × 80% / 1 = 80 | TASK-046 | medium |
| 5 | TASK-054 | Tech card history API + UI | Backend + iOS + Android | 8 | 60 × 2 × 80% / 1 = 96 | TASK-029 | high |
| 6 | TASK-055 | KB classification by make/model/symptom | AI | 5 | 70 × 2 × 80% / 1 = 112 | TASK-035 | high |
| 7 | TASK-056 | **NEW:** GigaChat Readiness: eval mock vs real behavior | AI | 3 | 80 × 2 × 100% / 0.5 = 320 | TASK-028 | critical |
| 8 | TASK-057 | Admin API: Add KB cases | Backend | 5 | 30 × 2 × 80% / 1 = 48 | TASK-034 | medium |
| 9 | TASK-058 | RAG pipeline optimization | AI | 5 | 80 × 2 × 80% / 1 = 128 | TASK-034 | high |
| 10 | TASK-059 | Performance tests: API latency benchmarks | QA | 3 | 100 × 2 × 100% / 0.5 = 400 | — | high |

**Sprint 4 Total:** 62 story points  
**Agents active:** iOS, Android, Backend, AI, QA  
**GigaChat dependency:** TASK-056 — readiness check. Если eval покажет что mock ≈ expected real → можно продолжать. Если нет → documented gap, но development не блокируется.

**Sprint 4 Quality Gate:**
- [ ] Offline mode works: diagnosis history accessible without network
- [ ] Tech card sharing opens native share sheet
- [ ] KB classification covers all MVP makes
- [ ] RAG pipeline optimized
- [ ] GigaChat Readiness: mock behavior documented vs expected real
- [ ] Performance: API p95 ≤ 500ms

---

## Sprint 5: Monetization + Third-party Login + KB Scale (2026-12-08 → 2026-12-21)

**Цель:** Оплата для пользователей без ЛК, Google/Apple login, масштабирование БЗ.

| # | Task ID | Задача | Agent | Est (sp) | RICE | Dependencies | Приоритет |
|---|---------|--------|-------|----------|------|-------------|-----------|
| 1 | TASK-060 | Billing API: payment processing | Backend | 8 | 50 × 2 × 80% / 1 = 80 | — | medium |
| 2 | TASK-061 | SBP + card payment integration | Backend | 8 | 50 × 2 × 80% / 1 = 80 | TASK-060 | medium |
| 3 | TASK-062 | Payment flow UI (iOS, non-LK users) | iOS | 5 | 40 × 2 × 80% / 1 = 64 | TASK-060 | medium |
| 4 | TASK-063 | Payment flow UI (Android, non-LK users) | Android | 5 | 40 × 2 × 80% / 1 = 64 | TASK-060 | medium |
| 5 | TASK-064 | Google OAuth integration | Backend | 5 | 40 × 2 × 80% / 1 = 64 | — | low |
| 6 | TASK-065 | Apple ID integration (iOS) | iOS | 5 | 40 × 2 × 80% / 1 = 64 | TASK-064 | low |
| 7 | TASK-066 | Transaction storage + audit log | Backend | 3 | 50 × 2 × 100% / 0.5 = 200 | TASK-060 | high |
| 8 | TASK-067 | PCI DSS compliance check | Security | 5 | 100 × 3 × 100% / 1 = 300 | TASK-060 | critical |
| 9 | TASK-068 | KB scale: 500+ classified cases | AI | 5 | 70 × 2 × 80% / 1 = 112 | TASK-055 | high |

**Sprint 5 Total:** 54 story points  
**Agents active:** Backend, iOS, Android, Security, AI

**Sprint 5 Quality Gate:**
- [ ] Payment flow works (mock payment gateway)
- [ ] Google + Apple OAuth works
- [ ] PCI DSS compliance checked
- [ ] KB has 500+ classified cases

---

## Sprint 6: Release Preparation + GigaChat Validation (2026-12-22 → 2027-01-04)

**Цель:** Финальная валидация, security hardening, GigaChat production validation, App Store prep.

> **Изменение v2:** Sprint 6 включает GigaChat validation. Это первый спринт, где real GigaChat может стать blocking-фактором. Если GigaChat подключился и quality = OK → release. Если quality ≠ mock → eval framework покажет gap, итерация. Если GigaChat недоступен → mock в prod как interim.

| # | Task ID | Задача | Agent | Est (sp) | Приоритет |
|---|---------|--------|-------|----------|-----------|
| 1 | TASK-069 | BusTester: full BRD→R traceability validation | BusTester | 8 | P0 |
| 2 | TASK-070 | BusTester: Gherkin scenarios for all MVP stories | BusTester | 8 | P0 |
| 3 | TASK-071 | BusTester: Gap analysis (implemented vs BRD) | BusTester | 5 | P0 |
| 4 | TASK-072 | Security: Penetration test | Security | 8 | P0 |
| 5 | TASK-073 | 152-ФЗ compliance audit | Security | 5 | P0 |
| 6 | TASK-074 | **GigaChat Production: connect & validate** | AI | 8 | P0 |
| 7 | TASK-075 | **GigaChat Production: eval real vs mock (TASK-056)** | AI | 5 | P0 |
| 8 | TASK-076 | **GigaChat Production: fix gaps (if any)** | AI | 5 | P0
| 9 | TASK-077 | App Store listing prep (screenshots, descriptions) | Designer | 5 | P0 |
| 10 | TASK-078 | Google Play listing prep | Designer | 5 | P0 |
| 11 | TASK-079 | Production deploy (canary → full) | DevOps | 8 | P0 |
| 12 | TASK-080 | Monitoring baseline + alert rules | DevOps | 5 | P0 |
| 13 | TASK-081 | User documentation + API docs | Backend + Designer | 5 | P1 |
| 14 | TASK-082 | Regression test suite | QA | 8 | P0 |

**Sprint 6 Total:** 80 story points  
**Agents active:** All

**Sprint 6 Quality Gate:**
- [ ] BusTester gap analysis: coverage ≥ 95%
- [ ] Security: 0 critical/high vulns
- [ ] 152-ФЗ compliance: passed
- [ ] **GigaChat connected and validated (TASK-074-076)**
- [ ] App Store + Google Play listings ready
- [ ] Regression tests pass
- [ ] Production monitoring active

---

## Sprint Summary

| Sprint | Dates | Theme | Tasks | Agents | Key Deliverable |
|--------|-------|-------|-------|--------|----------------|
| 0 | 09.29 → 10.12 | Foundation | 12 | DevOps, DB, Backend, Designer | Infra + Auth foundation |
| 1 | 10.13 → 10.26 | Auth + Users | 12 | Backend, DB, iOS, Android, QA | Register/Login/Cars |
| 2 | 10.27 → 11.09 | Diagnosis + Eval | 12 | Backend, iOS, Android, AI, DB, QA | AI Diagnosis + Chat + Eval |
| 3 | 11.10 → 11.23 | Parts + AntiInject | 13 | Backend, iOS, Android, Designer, AI, QA | Parts + DOCX + Guardrails |
| 4 | 11.24 → 12.07 | Offline + Readiness | 10 | iOS, Android, Backend, AI, QA | Offline + GigaChat Readiness |
| 5 | 12.08 → 12.21 | Monetization | 9 | Backend, iOS, Android, Security, AI | Payments + KB Scale |
| 6 | 12.22 → 01.04 | Release + GC | 14 | All | MVP Release + GigaChat Validation |

**Total MVP Sprints:** 7  
**Total Tasks:** ~82 (+4 new от mock-first strategy)  
**Total Story Points:** ~445 (+25)

---

## Mock-First: Impact on Plan

### Что НЕ изменилось
- Sprint 0-1: полностью без GigaChat (infra, auth)
- Sprint 3: Parts + Tech Cards (не зависят от AI)
- Sprint 5: Monetization (не зависит от AI quality)

### Что изменилось
| Элемент | Было | Стало |
|---------|------|-------|
| GigaChat deadline | Sprint 3 | Sprint 6 |
| R-01 критичность | Critical | Low |
| eval framework | TASK-056 (Sprint 4) | TASK-028 (Sprint 2, +2sp) |
| Anti-injection | Sprint 4 | Sprint 3 (раньше, critical) |
| GigaChat Readiness | — | TASK-056 (Sprint 4, +3sp) |
| GigaChat Production | Sprint 6 | TASK-074-076 (Sprint 6, +18sp) |
| Total tasks | 78 | 82 |
| Total SP | 420 | 445 |

### Когда GigaChat становится blocking (Sprint 6)
1. Реальные AI-ответы ≠ mock-ответы (eval framework покажет)
2. Real latency > SLA (3s p95)
3. Real throughput < required
4. Пользователи жалуются на качество

Если GigaChat не нужен для release — app работает на mock (временно).

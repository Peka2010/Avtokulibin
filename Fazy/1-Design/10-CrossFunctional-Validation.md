# Cross-Functional Architecture Validation — АвтоКулибин (Phase 1.2+1.3)

**Дата:** 2026-09-29  
**Фаза:** 1.2 (Security) → 1.3 (Designer)  
**Участники:** Architect Agent, Security Agent, Designer Agent  
**Рецензируемые документы:** 01-05, 07-08 (7 файлов, архитектура v12)

---

## 1. Сводка результатов

| Агент | Оценка | Найдено issues | Critical | High | Medium | Low |
|-------|--------|---------------|----------|------|--------|-----|
| **Architect** | **3/5** | 24 | 0 | 5 | 11 | 8 |
| **Security** | **3/5** | 20 | 0 | 5 | 10 | 5 |
| **Designer** | **2/5** | 12 | 3 | 2 | 5 | 2 |
| **Combined** | **3/5** | **38 unique** | **3** | **10** | **21** | **12** |

---

## 2. Cross-Cutting Issues (найдены 2+ агентами)

Эти проблемы затрагивают несколько аспектов архитектуры одновременно:

### [CROSS-01] Streaming / Real-time UX для AI-диагностики
**Агенты:** Designer (Critical), Architect (Medium), Security (implicit)  
**Влияние:** UX, Scalability, Reliability

**Суть проблемы:**
- Designer: Нет streaming endpoint (SSE/WebSocket) для diagnosis — пользователь ожидает 2-3s без обратной связи
- Architect: Circuit Breaker QUEUES requests when OPEN, clients get "queued" response without degradation visibility
- Security: Webhook endpoint missing from API contract

**Рекомендация:** Добавить `POST /api/v1/diagnose/stream` (SSE) или `GET /api/v1/diagnose/{id}/status` (polling). Добавить `x-mock-mode` header.

---

### [CROSS-02] State visibility — UI не знает о фоновых переходах
**Агенты:** Designer (Critical ×2), Architect (High)  
**Влияние:** UX, Consistency

**Суть проблемы:**
- Designer: Нет poll endpoint для tech card progress; archived diagnoses скрыты от UI
- Architect: TechCard status enum mismatch — state machine references non-DB states
- Дизайнер: Clarifying follow-up questions нет dedicated endpoint

**Рекомендация:** Добавить `/techcards/{id}/status` endpoint. Добавить `?include_archived=true` фильтр. Добавить `POST /diagnose/{id}/follow-up`.

---

### [CROSS-03] Redis graceful degradation inconsistent
**Агенты:** Architect (Medium), Security (Medium)  
**Влияние:** Reliability, Security

**Суть проблемы:**
- 04-Integration-Specs §7.4.7: in-memory fallback (безопасно)
- 05-System-Architecture §2.3.4: "allow all" (небезопасно)
- Security note в DR Plan §4.4: "Monitor for SMS bombing during Redis outages"

**Рекомендация:** Гармонизировать оба документа на более безопасный вариант (in-memory fallback). Исправить 05-System-Architecture §2.3.4.

---

### [CROSS-04] Secrets in K8s Secrets (not Vault)
**Агенты:** Architect (Low), Security (High ×2)  
**Влияние:** Security, Compliance

**Суть проблемы:**
- Security: PGP key stored as env var in K8s Secret — readable via /proc
- Security: Backup S3 credentials same pattern
- Architect: Vault migration timeline exists (Sprint 6+) but not implemented
- Security: SEC-03 verified "WITH CONDITION" — planned, not delivered

**Рекомендация:** До Sprint 6: использовать etcd encryption-at-rest для K8s Secrets. Включить backup S3 credentials в Vault migration scope.

---

### [CROSS-05] Data model ↔ API schema mismatches
**Агенты:** Architect (High ×3), Designer (High ×2), Security (High)  
**Влияние:** Consistency, Data Protection, UX

**Суть проблем:**
- Architect: kb_entries.status missing from API schema
- Architect: payments.idempotency_key missing from API response
- Architect: phone_index plaintext vs encrypted contradiction
- Designer: docx_url_expires_at missing from TechCard response
- Security: PaymentRequest accepts user_id (mass assignment risk)

**Рекомендация:** Полный audit API schema vs Data Model ENUMs и constraints. Добавить missing fields.

---

## 3. Conflicting Perspectives

### Security vs Designer: Rate Limiting Visibility
| Агент | Позиция | Обоснование |
|-------|---------|-------------|
| **Security** | `X-RateLimit-Remaining` header достаточно | Header read by any HTTP client, mobile can parse |
| **Designer** | Нужны body fields `remaining_attempts` + `retry_after_seconds` | Headers are inconsistent across mobile platforms; body is explicit and testable |

**Компромисс:** Добавить оба — header для стандарта, body fields для explicit UX control.

---

### Architect vs Security: PII in phone_index
| Агент | Позиция | Обоснование |
|-------|---------|-------------|
| **Architect** | phone_index = plaintext, protected by disk encryption | Functional requirement: UNIQUE constraint + LIKE search require plaintext |
| **Security** | Plaintext PII in DB = 152-ФЗ violation risk | Even with disk encryption, backup dumps, log files, or pg_dump would expose phone numbers |

**Компромисс:** Хранить phone_index как plaintext (для UNIQUE), но:
1. Зашифровать backup bucket (уже есть — MinIO SSE-S3)
2. Санитизировать логи от PII (SEC-20)
3. Добавить audit logging на доступ к phone_index
4. Документировать risk acceptance для 152-ФЗ

---

### Architect vs Designer: Mock-first latency
| Агент | Позиция | Обоснование |
|-------|---------|-------------|
| **Architect** | Factory pattern обеспечивает seamless switch | Mock и prod return same schema, UI should not care |
| **Designer** | Latency variance (100ms vs 2-3s) требует разного UI feedback | Без `is_mock` indicator UI не может оптимизировать loading states |

**Компромисс:** Добавить `x-mock-mode` header к ответам. UI всегда показывает loading state для 500ms+ запросов (defensive design).

---

## 4. Priority Matrix (по кросс-функциональному влиянию)

### 🔴 Blocking (до начала Sprint 0)

| ID | Finding | Агенты | Fix Location |
|----|---------|--------|--------------|
| **CROSS-01** | Streaming endpoint для diagnosis | D+ | API Contract |
| **ARCH-11** | PgBouncer health check — неверная команда | A | 05-System-Architecture |
| **SEC-08** | PaymentRequest mass assignment (user_id) | S | 01-API-Contract |
| **SEC-10** | Webhook endpoint missing + no signature verification | S | 01-API-Contract |

### 🟡 High (до начала Sprint 1)

| ID | Finding | Агенты | Fix Location |
|----|---------|--------|--------------|
| **SEC-07** | Password hash algorithm unspecified | S | 02-Data-Model |
| **SEC-06** | PGP key as env var (/proc exposure) | S | 05-System-Architecture |
| **DES-4** | docx_url_expires_at missing from API | D | 01-API-Contract |
| **DES-5** | User lock/suspension states missing from schema | D | 01-API-Contract |
| **CROSS-03** | Redis fallback inconsistent docs | A+S | 04-Integration, 05-Arch |
| **CROSS-05** | kb_entries.status not in API | A+D | 01-API-Contract |
| **ARCH-6** | phone_index encryption contradiction | A | 02-Data-Model |

### 🟢 Medium (Sprint 0-2)

| ID | Finding | Агенты | Fix Location |
|----|---------|--------|--------------|
| **DES-1** | Archived diagnoses invisible | D | 01-API-Contract |
| **DES-3** | No tech card progress tracking | D | 01-API-Contract |
| **DES-7** | Confidence labels (color/level) computed client-side | D | 01-API-Contract |
| **DES-8** | Clarifying follow-up no dedicated endpoint | D | 01-API-Contract |
| **ARCH-8** | PgBouncer pool sizing not validated | A | 04-Integration |
| **ARCH-13** | Circuit breaker state not in health check | A | 01-API-Contract |
| **ARCH-14** | Cron jobs partially defined | A | 03-State-Machines |
| **SEC-09** | /metrics exposed without auth | S | 05-System-Architecture |
| **SEC-11** | TLS for internal communication unspecified | S | 05-System-Architecture |
| **SEC-15** | Token refresh missing security scheme | S | 01-API-Contract |
| **SEC-19** | JWT claims not specified | S | 01-API-Contract |
| **CROSS-04** | Vault migration scope needs expansion | S | 05-System-Architecture |

### 🔵 Low (Sprint 2-4 или backlog)

| ID | Finding | Агенты | Fix Location |
|----|---------|--------|--------------|
| **ARCH-10** | pgvector HNSW migration plan | A | 02-Data-Model |
| **ARCH-17** | Helm values not documented | A | 05-System-Architecture |
| **ARCH-20** | API versioning strategy | A | 01-API-Contract |
| **ARCH-21** | RBAC model missing | A | 02-Data-Model |
| **ARCH-22** | Data retention policy | A | Новый документ |
| **DES-10** | Mock-first latency variance | D | 04-Integration |
| **DES-11** | Empty states not addressed | D | 01-API-Contract |
| **SEC-13** | Redis backup missing | S | 07-Backup-Strategy |
| **SEC-17** | PII breach recovery runbook | S | 08-DR-Plan |
| **SEC-20** | Log sanitization for PII | S | 05-System-Architecture |

---

## 5. Changes Required to Existing Documents

| Document | Changes Needed | Owner | Priority |
|----------|---------------|-------|----------|
| **01-API-Contract.yaml** | +streaming endpoint, +techcard/status, +diagnose/follow-up, +docx_url_expires_at, remove user_id from PaymentRequest, add webhook, add user status fields, add confidence_label, fix token refresh security, fix JWT claims | Architect | 🔴🟡 |
| **02-Data-Model.md** | +password_hash algorithm (bcrypt/argon2id), clarify phone_index approach, add RBAC table, add data retention policy reference | Architect + Security | 🟡 |
| **04-Integration-Specs.md** | Harmonize Redis fallback docs, add x-mock-mode header spec, add streaming impl | Architect | 🟡🟢 |
| **05-System-Architecture.md** | Fix PgBouncer probes (pg_isready), add circuit breaker health, add Vault scope for S3, add TLS policy, add log sanitization | Architect + Security | 🔴🟡 |
| **07-Backup-Strategy.md** | Add Redis backup section | Architect + Security | 🟢 |
| **08-DR-Plan.md** | Add PII breach recovery runbook | Security | 🟢 |

---

## 6. Final Cross-Functional Scores

| Attribute | Architect | Security | Designer | **Combined** |
|-----------|-----------|----------|----------|--------------|
| **Scalability** | 3/5 | — | — | **3/5** |
| **Reliability** | 2/5 | — | — | **2/5** |
| **Security** | — | 3/5 | — | **3/5** |
| **Maintainability** | 3/5 | — | — | **3/5** |
| **UX Feasibility** | — | — | 2/5 | **2/5** |
| **Consistency** | 3/5 | — | — | **3/5** |
| **Observability** | 3/5 | — | — | **3/5** |
| **Data Protection** | — | 3/5 | — | **3/5** |
| **Access Control** | — | 3/5 | — | **3/5** |
| **Secrets Mgmt** | — | 2/5 | — | **2/5** |
| **Attack Surface** | — | 3/5 | — | **3/5** |
| **COMBINED** | **2.8/5** | **2.8/5** | **2.0/5** | **2.8/5** |

> ⚠️ **Общая оценка снижена с 4.7/5 до 2.8/5** благодаря новым findings, обнаруженным cross-functional review.

---

## 7. Decision Log

| # | Decision | Options | Chosen | Rationale | Owner |
|---|----------|---------|--------|-----------|-------|
| D1 | phone_index storage | (a) Encrypted + separate lookup column (b) Plaintext + disk encryption | **(b)** | UNIQUE constraint + LIKE search require plaintext. Disk encryption + encrypted backups mitigate risk. 152-ФЗ допускает шифрование на уровне хранилища. | Architect + Security |
| D2 | Streaming for diagnosis | (a) SSE endpoint (b) Polling endpoint (c) WebSocket | **(a) SSE** | Simplest to implement, works with existing REST pattern, no additional infrastructure vs polling | Architect |
| D3 | Redis fallback | (a) In-memory limiter (b) Allow all | **(a) In-memory limiter** | Security-first approach. Per-process, less accurate but prevents abuse. Documented in 04-Integration-Specs §7.4.7 | Architect + Security |
| D4 | Password hashing | (a) bcrypt (cost 12) (b) argon2id | **(b) argon2id** | More resistant to GPU attacks, recommended by OWASP for new implementations | Security |
| D5 | Vault migration scope | (a) PGP key only (b) All secrets (PGP + S3 + API keys) | **(b) All secrets** | Consistent approach, reduces attack surface | Security |
| D6 | API versioning | (a) Path-based (v1/v2) (b) Header-based | **(a) Path-based** | Simpler for mobile clients, explicit deprecation path | Architect |

---

## 8. Updated Architecture Score

| Metric | Before | After | Delta |
|--------|--------|-------|-------|
| Consistency | 3/5 | **3/5** | 0 |
| Scalability | 3/5 | **3/5** | 0 |
| Reliability | 4/5 → **2/5** | ⬇️ -2 | PgBouncer probe critical |
| Security | 4/5 | **3/5** | ⬇️ -1 | New findings (env var key, webhooks) |
| Maintainability | 4/5 → **3/5** | ⬇️ -1 | Alembic incomplete |
| UX Feasibility | — | **2/5** | ⬇️ NEW | Streaming missing |
| Observability | 4/5 → **3/5** | ⬇️ -1 | No distributed tracing |
| **Overall** | **4.7/5** | **2.8/5** | ⬇️ **-1.9** |

---

## 9. Go/No-Go Decision

### Sprint 0 — **GO with conditions** ✅

**Условия перед стартом Sprint 0:**
1. [ ] Fix PgBouncer health check (ARCH-11) — 🔴 blocking
2. [ ] Add streaming/polling for diagnosis (CROSS-01) — 🔴 blocking
3. [ ] Remove user_id from PaymentRequest + add webhook security (SEC-08, SEC-10) — 🔴 blocking
4. [ ] Add security scheme to payment + token refresh endpoints (SEC-08, SEC-15) — 🔴 blocking
5. [ ] Mandate password hashing algorithm (SEC-07) — 🟡
6. [ ] Add docx_url_expires_at to TechCard response (DES-4) — 🟡
7. [ ] Add user status fields to User schema (DES-5) — 🟡
8. [ ] Harmonize Redis fallback docs (CROSS-03) — 🟡
9. [ ] Add kb_entries.status to API (CROSS-05) — 🟡
10. [ ] Clarify phone_index approach (ARCH-6) — 🟡, decision D1 accepted

**Без выполнения условий #1-4 Sprint 0 не начинается.**

---

## 10. Action Items by Owner

### Architect (10 items)
| # | Item | Priority |
|---|------|----------|
| A1 | Fix PgBouncer liveness/readiness probes (pg_isready) | 🔴 |
| A2 | Add streaming endpoint for diagnosis | 🔴 |
| A3 | Add `/techcards/{id}/status` endpoint | 🟡 |
| A4 | Add `POST /diagnose/{id}/follow-up` endpoint | 🟡 |
| A5 | Add `?include_archived=true` to diagnosis history | 🟡 |
| A6 | Add `docx_url_expires_at` to TechCard schema | 🟡 |
| A7 | Add `confidence_level` + `stc_warning_message` to DiagnoseResponse | 🟡 |
| A8 | Add `x-mock-mode` header spec | 🟡 |
| A9 | Harmonize Redis fallback in 05-System-Architecture | 🟡 |
| A10 | Add `kb_entries.status` to API schema | 🟡 |

### Security (8 items)
| # | Item | Priority |
|---|------|----------|
| S1 | Remove user_id from PaymentRequest, derive from JWT | 🔴 |
| S2 | Add webhook endpoint to API with HMAC signature verification | 🔴 |
| S3 | Mandate argon2id for password hashing | 🟡 |
| S4 | Add security scheme to token refresh endpoint | 🟡 |
| S5 | Expand Vault migration to include S3 credentials | 🟡 |
| S6 | Add CORS policy documentation | 🟢 |
| S7 | Add JWT claims specification | 🟡 |
| S8 | Add log sanitization policy for PII | 🟢 |

### Designer (5 items)
| # | Item | Priority |
|---|------|----------|
| D1 | Prepare for streaming response UI (SSE chunks) | 🔴 |
| D2 | Design user lock/suspension states | 🟡 |
| D3 | Design tech card expiry UI (docx_url_expires_at) | 🟡 |
| D4 | Design error states for auth (locked, suspended, rate-limited) | 🟡 |
| D5 | Prepare for confidence_level/stc_warning_message from API | 🟡 |

---

**Архитектура v12 имеет фундаментальные пробелы в UX и reliability, которые должны быть закрыты до начала разработки.**  
**Security posture умеренная — STRIDE fixes верны, но new findings показывают необходимость улучшения secrets management.**  
**Рекомендация: закрыть все 🔴 и 🟡 items → пересчитать оценку → начать Sprint 0.**

---

## 11. Раунд валидации v16.0 — Mobile: React Native + Expo (ADR-014/015, Session 84)

**Дата:** 2026-12-12  
**Триггер:** L3-6/L3-7/L3-8/L3-9 (`.gigacode/rules/80-escalation.md`), решение Human PO о переходе мобильного трека на RN+Expo  
**Рецензируемые артефакты:** `ADR-014`, `ADR-015`, `docs/why/react-native-mobile-stack.md`, `docs/why/spec-platform-files-rn.md`, проект изменений зон 2–8 (`.gigacode/plans/1797073988139-tidy-moon.plan.md`)  
**Формат раунда:** целевой impact-обход (не полный аудит v12-раунда)

| # | Валидатор | Зона | Аспект | Вердикт | Находки / условия |
|---|-----------|------|--------|---------|-------------------|
| V1 | Architect (00) | 00 | Границы и контракты: API-контракт и SSE (ADR-013) **не меняются**; client layer 05/04/19 → RN | ✅ PASS | Условие: правки §Границы (зона 2) и архитектуры (зона 5) — одной волной, иначе — расхождение по RULE-7 |
| V2 | Designer (10) | 10 | RULE-4 impact: UI-логика, экраны, пользовательские сценарии **не меняются**; переосмысляются только implementation-секции `ios/`/`android/` (оверрайды RN) | ✅ PASS | Условие: исполнение в ветке `specs` — по отдельной команде PO (L3-8, блок зоны 6); замерыженные web/shared спеки не трогаются |
| V3 | Security | 10 | Токены: expo-secure-store (без PII в plaintext); deep link — те же URI-schemes (AASA/assetlinks на стороне домена); push APNs/FCM — ключи в EAS credentials; 152-ФЗ: ПДн только cloud.ru (РФ) | ✅ PASS | Условие: в EAS — секреты сборки, не ПДн пользователей; фиксируется в `infrastructure/ENVIRONMENTS.md` |
| V4 | Tester (50) | 50 | Порог coverage ≥80% сохранён; инструмент — Jest + RNTL; E2E Maestro — требует stage-среды | ✅ PASS с зависимостью | Условие: G-32 (stage) в спринт-плане предшествует e2e-гейту мобильных релизов; Playwright-web без изменений |
| V5 | SRE-Engineer (45) | 45 | Сборочно-релизный контур: EAS cloud вместо macOS-раннера; CI backend/web — GitVerse; секреты/доступы — матрица стыков | 🟡 PENDING | Блок: ADR-015 и бюджет аренды — гейт 0.8 (L3-9); до утверждения мобильный CI считается проектно |
| V6 | Performance-Engineer (50) | 50 | Нагрузочный контур k6/Locust — от клиента не зависит (REST/SSE те же) | ✅ PASS | Профили RN-клиента (latency perception) — не вход гейта |
| V7 | **Human PO** | L3 | Итоговое утверждение раунда | ✅ **APPROVED 2026-12-12** | Гейт 0.7 закрыт (команда «утверждаю») |

### Итог раунда

**CONDITIONAL PASS → APPROVED** — кросс-функциональных блокеров нет; условия V1–V4 фиксируются в зонах 2–8 плана, V5 — гейт 0.8. **Подпись PO: 2026-12-12, гейт 0.7 закрыт — переход к зоне 2 (правила) разрешён.**

**Официальная запись:** `Fazy/2-Implementation/2.5-Design-Approval/APPROVAL-RECORD-v16.0-MOBILE-RN.md`

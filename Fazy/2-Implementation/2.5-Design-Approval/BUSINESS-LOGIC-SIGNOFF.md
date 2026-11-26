# Business Logic Sign-Off — АвтоКулибин

**Дата:** 2026-10-02
**Версия:** 1.0
**Спринт:** 2.5 (Design Approval + Data Attributes)
**Задачи:** 2.5-19 (Client-Server Mapping), 2.5-20 (Business Logic Flow)
**Статус:** 📋 Для утверждения Human PO

---

## 📋 Цель

Этот документ подтверждает:
1. **2.5-19:** Каждый атрибут имеет корректное место хранения (DB / Redis / Client) и правильный уровень шифрования
2. **2.5-20:** Все бизнес-логические потоки описаны, валидированы и одобрены

**Gate Criteria:** Без подписи Human PO — Sprint 3 (Mobile Screens) не начинается.

---

## 2.5-19: Client-Server Mapping Review

### Mapping Summary

| Атрибут | DB | Redis | Client | Шифрование | Обоснование |
|---------|----|-------|--------|------------|-------------|
| **phone** | ✅ (encrypted) | ❌ | ❌ (masked only) | 🔒 pgcrypto AES-256 | PII, не хранить на клиенте plaintext |
| **phone_masked** | ❌ | ✅ | ✅ | — | Только для отображения, безопасен |
| **vin** | ✅ (encrypted) | ❌ | ❌ NEVER | 🔒 pgcrypto AES-256 + OS-level disk | PII, строгая защита |
| **display_name** | ✅ | ❌ | ✅ | — | Не-sensitive данные |
| **avatar_url** | ✅ | ❌ | ✅ | — | URL, не-sensitive |
| **JWT access_token** | ❌ | ✅ (TTL 2h) | ✅ (Secure Enclave) | JWT signed | Временный, Secure Enclave |
| **JWT refresh_token** | ✅ (SHA-256 hash) | ❌ | ✅ (Secure Enclave) | 🔒 SHA-256 | Hash stored, raw in secure storage |
| **password_hash** | ✅ (argon2id) | ❌ | ❌ NEVER | 🔒 argon2id | Never transmitted, never cached |
| **query_text** (diagnosis) | ✅ | ❌ | ✅ (24h TTL) | — | User input, не-sensitive |
| **causes** (diagnosis) | ✅ (GIN) | ❌ | ✅ (24h TTL) | — | Результат AI, не-sensitive |
| **docx_url** (techcard) | ✅ | ❌ | ❌ (memory only) | Presigned URL | 7d TTL, не кэшируется |
| **parts** | ✅ (GIN) | ❌ | ✅ (30min TTL) | — | Catalog data, ephemeral |
| **amount_snapshot** | ✅ | ❌ | ✅ (persistent) | — | Payment amount, auditable |
| **hmac** | ✅ | ❌ | ❌ | 🔒 HMAC-SHA256 | Security token |

### ✅ Security Review (2.5-19)

| Проверка | Результат |
|----------|-----------|
| **Phone plaintext на клиенте?** | ❌ НЕТ — только masked |
| **VIN plaintext на клиенте?** | ❌ НЕТ — never stored |
| **Raw refresh token в DB?** | ❌ НЕТ — SHA-256 hash |
| **Password plaintext?** | ❌ НЕТ — argon2id hash |
| **JWT в client storage?** | ✅ Secure Enclave / Android Keystore |
| **docx_url кэшируется?** | ❌ НЕТ — memory only, 7d TTL |
| **Все sensitive поля в DB encrypted?** | ✅ pgcrypto (PG), Fernet (app) |

---

## 2.5-20: Business Logic Flow Sign-Off

### Flow 1: Auth (Login / SMS / Lock / Suspend)

```
[Start: User opens app]
    │
    ├─► Has active session (JWT in Secure Enclave)?
    │   ├─ Yes → Check expiry (2h)
    │   │   ├─ Valid → Direct to My Cars
    │   │   └─ Expired → Try refresh
    │   │       ├─ Success → New JWT pair → My Cars
    │   │       └─ Failed → Auth Flow
    │   └─ No → Auth Flow
    │
    ├─► Auth Flow
    │   ├─ Enter phone (E.164: +7XXXXXXXXXX)
    │   │   └─ Validate: 10 digits, E.164 format
    │   │
    │   ├─► Check rate limit (3 req / 5 min / phone)
    │   │   ├─ Rate limited → Show countdown (disable button)
    │   │   └─ OK → Send SMS via gateway
    │   │
    │   ├─► Enter 6-digit SMS code
    │   │   ├─ Auto-detect from clipboard ✅
    │   │   ├─ Validate: 6 digits
    │   │   ├─ Submit to /auth/sms/verify
    │   │   │   ├─ Valid → Store JWT pair in Secure Enclave/Keystore
    │   │   │   │   ├─ Create auth_session record (status: active)
    │   │   │   │   └─ Navigate to Add Car / My Cars
    │   │   │   └─ Invalid → Increment failed_attempts
    │   │   │       ├─ Attempts < 5 → Show "Неверный код" + remaining attempts
    │   │   │       └─ Attempts >= 5 → LOCK account 30 min
    │   │   │           └─ Show countdown "Повторная отправка через 15 мин"
    │   │   └─ Resend cooldown: 30s after code sent
    │   │
    │   └─► Token Refresh
    │       ├─ Concurrency: SETNX dedup (Redis)
    │       ├─ Rotation: NEW refresh stored FIRST, then OLD revoked
    │       ├─ Idempotency: same key → same tokens
    │       └─ TokenRevoked → Clear Secure Enclave → Force re-auth
    │
    └─► Logout
        ├─ Revoke ALL auth_sessions for user
        ├─ Clear JWT from Secure Enclave/Keystore
        └─ Navigate to Auth Flow
```

#### Validation Gates

| Gate | Rule | Source |
|------|------|--------|
| Phone format | E.164, `[+][1-9][0-9]{6,14}` | Client + Server |
| SMS code | 6 digits, `[0-9]{6}` | Client + Server |
| Rate limit SMS | 3 req / 5 min | Redis (phone + 300s TTL) |
| Rate limit AI | 3 req / 5 min | Redis (phone + 300s TTL) |
| Lock after fails | 5 failures → 30 min lock | DB (is_locked + locked_until) |
| Max code age | 300s (5 min) | Redis code TTL |
| Resend cooldown | 30s | Client countdown |
| Token expiry | 2h access, 30d refresh | JWT + DB |
| Token rotation | New FIRST, then revoke | Redis SETNX + DB |

#### ✅ Human PO Approval (Auth Flow)
- [ ] E.164 validation (10 digits, RU format) → ✅
- [ ] SMS code: 6 digits, auto-detect, 30s resend cooldown → ✅
- [ ] Lock after 5 fails → 30 min countdown → ✅
- [ ] Token rotation: new FIRST, then revoke old → ✅
- [ ] SETNX dedup for concurrent refresh → ✅
- [ ] TokenRevoked → force re-auth → ✅
- [ ] Logout revokes ALL sessions → ✅

---

### Flow 2: Diagnosis (State Machine + Confidence + STC)

```
[User selects car → enters symptom text]
    │
    ├─► Validate query_text: 10-2000 chars
    │   └─ < 10 → "Опишите проблему подробнее"
    │   └─ > 2000 → "Максимум 2000 символов"
    │
    ├─► POST /api/v1/diagnose
    │   ├─ Body: {car_id, query_text}
    │   ├─ Auth: Bearer JWT
    │   └─ Response: {diagnosis_id, status: "pending"}
    │
    ├─► SSE Streaming
    │   ├─ GET /api/v1/diagnose/stream/{diagnosis_id}
    │   ├─ Heartbeat: every 15s
    │   ├─ Max timeout: 120s
    │   ├─ Retry: exponential backoff 1s → 30s
    │   └─ Chunks: {id, type, text, is_final}
    │
    ├─► DB State Machine (trigger enforced)
    │   ├─ pending → analyzing (POST /diagnose)
    │   ├─ analyzing → analyzing (AI processing)
    │   ├─ analyzing → complete (AI done)
    │   ├─ analyzing → failed (error/timeout)
    │   ├─ failed → pending (retry_count < 3)
    │   ├─ complete → confirmed (POST /confirm)
    │   ├─ complete → clarified (clarifying questions, rounds < 3)
    │   ├─ clarified → analyzing (rounds + 1)
    │   └─ complete → archived
    │
    ├─► Confidence Scoring
    │   ├─ computed on: diagnosis.complete
    │   ├─ HIGH: confidence >= 0.8 → green
    │   ├─ MEDIUM: 0.6 <= confidence < 0.8 → yellow
    │   └─ LOW: confidence < 0.6 → red
    │
    ├─► STC Warning
    │   └─ confidence < 0.7 → needs_stc = true
    │       └─ Show banner: "Требуется подтверждение на СТО"
    │       └─ Hide "Download tech card" button
    │
    └─► Result Display
        ├─ Causes list (sorted by probability DESC)
        ├─ Each cause: name, description, probability, confidence
        ├─ Action buttons: confirm, share, save to collection
        └─ If confirmed → auto-create techcard (trigger)
```

#### Validation Gates

| Gate | Rule | Source |
|------|------|--------|
| Query text | 10-2000 chars | Client + Server (CHECK constraint) |
| State transitions | DB trigger `trg_diagnosis_transition` | Server (DB) |
| Retry limit | retry_count < 3 | Server (CHECK constraint) |
| Confidence range | 0.00–1.00 | Server (CHECK constraint) |
| STC auto-set | confidence < 0.7 → needs_stc = true | Server logic |
| Confirm once | complete → confirmed only once | Server (CHECK constraint) |
| Archive | confirmed → archived | Server |

#### ✅ Human PO Approval (Diagnosis Flow)
- [ ] Query validation (10-2000 chars) → ✅
- [ ] SSE streaming: heartbeat 15s, timeout 120s, retry exponential → ✅
- [ ] State machine via DB trigger → ✅
- [ ] Valid transitions enforced → ✅
- [ ] Retry limit (3) → ✅
- [ ] Confidence color coding (≥0.8 green, 0.6-0.8 yellow, <0.6 red) → ✅
- [ ] STC auto-warning when confidence < 0.7 → ✅
- [ ] Confirm once → ✅
- [ ] Archive confirmed diagnoses → ✅

---

### Flow 3: Parts (Compatibility + Search + Analogs)

```
[User searches for parts]
    │
    ├─► POST /api/v1/parts/search
    │   ├─ Body: {keyword, brand, car_ids: [...]}
    │   └─ Auth: Bearer JWT
    │
    ├─► Compatibility Scoring
    │   ├─ car_id match → +100%
    │   ├─ brand match → +50%
    │   └─ article match → +30%
    │   └─ Combined: weighted average
    │
    ├─► Analog Detection
    │   ├─ Same function/category
    │   ├─ Different brands
    │   └─ Same car compatibility
    │
    ├─► Results
    │   ├─ Sorted by compatibility DESC
    │   ├─ Each: name, article, brand, price, compatibility_score
    │   └─ Paginated: cursor-based
    │
    └─► Save to Collection
        └─ POST /api/v1/collections/save
            └─ Body: {name, items: [{type: "part", id: "..."}]}
```

#### Validation Gates

| Gate | Rule | Source |
|------|------|--------|
| Search params | keyword, brand optional; car_ids required | Client + Server |
| Compatibility scoring | Weighted average (100% + 50% + 30%) | Server |
| Pagination | Cursor-based | Server |
| Owner-only | user_id == JWT.user_id | Server (FK + WHERE) |

#### ✅ Human PO Approval (Parts Flow)
- [ ] Search: keyword + brand + car_id → ✅
- [ ] Compatibility scoring algorithm → ✅
- [ ] Analog detection → ✅
- [ ] Cursor-based pagination → ✅
- [ ] Owner-only collections → ✅

---

### Flow 4: Payments (HMAC + Idempotency + Anonymous)

```
[User selects payment method]
    │
    ├─► POST /api/v1/billing/payment
    │   ├─ Body: {amount_snapshot, payment_method, diagnosis_id, techcard_id}
    │   ├─ Headers: X-Idempotency-Key: <uuid>
    │   └─ Auth: optional (anonymous flow)
    │
    ├─► Server-Side Validation
    │   ├─ amount_snapshot > 0
    │   ├─ amount_snapshot matches service_prices table
    │   └─ idempotency_key unique (UNIQUE constraint)
    │
    ├─► Payment Gateway
    │   ├─ SBP → QR code generated
    │   ├─ CARD → 3D Secure flow
    │   ├─ WALLET → native payment sheet
    │   └─ Apple Pay / Google Pay → native sheet
    │
    ├─► Webhook
    │   ├─ Gateway sends POST /billing/webhook
    │   ├─ Verify HMAC-SHA256 signature
    │   └─ Update payment status: pending → completed/failed
    │
    └─► Result
        ├─ completed → Generate techcard (trigger)
        ├─ failed → Show error, retry allowed
        └─ refunded → Admin or auto-refund
```

#### Validation Gates

| Gate | Rule | Source |
|------|------|--------|
| Idempotency | Same key → same result, not double-charged | DB UNIQUE constraint |
| Amount validation | Server-side, matches service_prices | Server |
| HMAC verification | HMAC-SHA256 on webhook | Server |
| Anonymous flow | user_id can be NULL | DB (nullable FK) |
| Status transitions | pending → completed/failed | Server |
| Refund | completed → refunded | Admin/Auto |

#### ✅ Human PO Approval (Payment Flow)
- [ ] Idempotency keys prevent double-charge → ✅
- [ ] Amount server-side validation → ✅
- [ ] HMAC-SHA256 webhook verification → ✅
- [ ] Anonymous user flow (user_id nullable) → ✅
- [ ] Status: pending → completed/failed → refunded → ✅

---

### Flow 5: TechCard (Auto-Creation + Archival + Download)

```
[Trigger: Diagnosis confirmed]
    │
    ├─► Trigger: trg_techcard_on_diagnosis_confirmed
    │   └─ Auto-create techcard with status: pending
    │
    ├─► Report Designer Service
    │   ├─ POST /report-designer/generate
    │   │   └─ Body: {techcard_id, car_data, diagnosis_data, parts_list}
    │   ├─ Generate DOCX (python-docx template)
    │   ├─ Store in MinIO
    │   └─ Generate presigned URL (7d TTL)
    │
    ├─► Update techcard status
    │   ├─ generating → ready
    │   ├─ Set docx_url (presigned, 7d)
    │   ├─ Set docx_url_expires_at = NOW() + 7d
    │   └─ Set is_confirmed = true
    │
    ├─► User Downloads
    │   ├─ GET /api/v1/techcards/{id}/download
    │   ├─ Set downloaded_at
    │   ├─ Set status: ready → downloaded
    │   └─ Redirect to presigned URL
    │
    ├─► TechCard Expires
    │   └─ After 7d: docx_url_expires_at passed
    │       └─ status → expired
    │       └─ Show "Сгенерировать заново" button
    │
    └─► Archive
        ├─ User action: confirmed → archived
        ├─ Trigger: reset_is_confirmed_on_archive()
        └─ status: ready → archived
```

#### Validation Gates

| Gate | Rule | Source |
|------|------|--------|
| Auto-creation | Trigger on diagnosis.confirmed | DB trigger |
| Transition validation | validate_techcard_transition trigger | DB trigger |
| Presigned URL | 7d TTL from generation | Server |
| Download tracking | Set downloaded_at, update status | Server |
| Expiry detection | docx_url_expires_at check | Server |
| Regenerate | expired → generating → ready | Server |
| Archive resets is_confirmed | Trigger: reset_is_confirmed_on_archive() | DB trigger |

#### ✅ Human PO Approval (TechCard Flow)
- [ ] Auto-creation on diagnosis confirmed → ✅
- [ ] Validate_techcard_transition trigger → ✅
- [ ] Presigned URL expiry (7d) + regenerate flow → ✅
- [ ] Download tracking → ✅
- [ ] Archive resets is_confirmed → ✅

---

## Offline Behavior Validation

### Flow Offline Scenarios

| Flow | Offline Action | Online Sync | Data Loss? |
|------|---------------|-------------|------------|
| **Auth** | Cannot login (requires network) | — | N/A (no cached credentials) |
| **Diagnosis** | View cached diagnoses | Push new diagnoses to device | ❌ No |
| **Parts** | View cached search results | Push new results, invalidate stale | ❌ No (30min TTL) |
| **Collections** | Create/edit offline | Merge: last-write-wins | ❌ No (synced on reconnect) |
| **TechCards** | View cached techcards | Push new techcards | ❌ No (24h TTL) |
| **Payments** | Cannot pay (requires network) | Show queued payment UI | ❌ No (payment intent saved) |

### Offline Cache TTL Summary

| Entity | TTL | Rationale |
|--------|-----|-----------|
| Cars | Persistent | Rarely changes |
| Diagnoses | 24h | Time-sensitive, needs refresh |
| Parts | 30min | Prices/availability change |
| Collections | 1h | User-created, moderate change rate |
| TechCards | 24h | Generated, rarely changes |

---

## ✅ Final Human PO Sign-Off

### 2.5-19: Client-Server Mapping
- [ ] Все атрибуты имеют корректное место хранения
- [ ] PII (phone, VIN) НЕ хранится на клиенте в plaintext
- [ ] JWT в Secure Enclave / Keystore
- [ ] Шифрование: pgcrypto (DB), SHA-256 (tokens), argon2id (passwords)
- [ ] Подпись Human PO: _________________ Дата: ___________

### 2.5-20: Business Logic Flows
- [ ] Auth flow: lock/suspension, rate limits, token rotation
- [ ] Diagnosis flow: state machine, confidence, STC, streaming
- [ ] Parts flow: compatibility scoring, analogs, collections
- [ ] Payment flow: idempotency, HMAC, amount validation, anonymous
- [ ] TechCard flow: auto-creation, expiry, regenerate, archive
- [ ] Offline behavior: no data loss, TTL-based cache, last-write-wins
- [ ] Подпись Human PO: _________________ Дата: ___________

---

**Document version:** 1.0
**Last updated:** 2026-10-02
**Owner:** PM Agent
**Approver:** Human PO
**Gate Status:** ⬜ NOT APPROVED (awaiting Human PO signature)

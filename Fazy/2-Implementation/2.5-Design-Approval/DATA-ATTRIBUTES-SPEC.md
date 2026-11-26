# Data Attributes Specification — АвтоКулибин MVP

**Дата:** 2026-10-02
**Версия:** 1.0
**Спринт:** 2.5 (Design Approval + Data Attributes)
**Планы:** `01-API-Contract.yaml`, `02-Data-Model.md`, Migrations m000-m014
**Статус:** 📋 Для утверждения Human PO

---

## 📋 Как использовать этот документ

Каждая сущность содержит:
1. **Table Schema** — полная схема таблицы (поле, тип, nullable, default, constraints)
2. **API Attributes** — какие поля возвращаются в API (request/response)
3. **Client Cache Attributes** — какие поля кэшируются на клиенте
4. **Validation Rules** — правила валидации для каждого атрибута
5. **Business Logic** — бизнес-правила и трансформации
6. **Encryption** — какие поля шифруются и как
7. **Storage Location** — где хранится каждый атрибут (DB, Redis, Client)
8. **Data Binding** — биндинг к UI-экранам

**Утверждение:** Human PO проверяет каждый атрибут и подтверждает:
- [ ] Атрибут необходим
- [ ] Тип данных корректен
- [ ] Хранение (сервер/клиент) определено правильно
- [ ] Шифрование достаточно
- [ ] Бизнес-логика корректна

---

## 🔑 Условные обозначения

| Символ | Значение |
|--------|----------|
| 🔒 | Шифруется (pgcrypto / Fernet / SHA-256) |
| 🏷️ | Индексируется (B-tree, GIN, GiST) |
| 📡 | Кэшируется в Redis |
| 📱 | Кэшируется на клиенте |
| 🔄 | Синхронизируется (offline-first) |
| 🗑️ | Soft delete (is_deleted flag) |

---

## 1. Users Entity (2.5-09)

### Table Schema

| Field | Type | Nullable | Default | Constraints | Index |
|-------|------|----------|---------|-------------|-------|
| `user_id` | UUID | NO | gen_random_uuid() | PRIMARY KEY | BTREE |
| `phone` | VARCHAR(20) | NO | — | UNIQUE (encrypted) | BTREE (encrypted) |
| `phone_index` | INTEGER | YES | — | Disk-encrypted (first 4 digits) | BTREE |
| `display_name` | VARCHAR(100) | YES | — | CHECK: no HTML injection | — |
| `avatar_url` | TEXT | YES | — | — | — |
| `password_hash` | TEXT | YES | — | NULL (SMS-only auth) | — |
| `biometric_flag` | BOOLEAN | NO | false | — | — |
| `is_locked` | BOOLEAN | NO | false | — | BTREE (partial: WHERE is_locked) |
| `locked_until` | TIMESTAMP | YES | — | — | — |
| `is_suspended` | BOOLEAN | NO | false | — | BTREE (partial: WHERE is_suspended) |
| `suspended_reason` | VARCHAR(500) | YES | — | — | — |
| `created_at` | TIMESTAMP | NO | NOW() | — | — |
| `updated_at` | TIMESTAMP | NO | NOW() | — | — |

### API Attributes

| Field | Request | Response | Storage | Encryption |
|-------|---------|----------|---------|------------|
| `user_id` | — | ✅ | DB | Plain |
| `phone` | ✅ (POST /auth/sms/request) | — | DB | 🔒 pgcrypto AES-256 |
| `phone_masked` | — | ✅ (GET /auth/me) | Computed | Partial: +7 (*** *)-**-45-67 |
| `display_name` | ✅ (PUT /users/me) | ✅ (GET /users/me) | DB | Plain (validated: no HTML) |
| `avatar_url` | ✅ (PUT /users/me) | ✅ (GET /users/me) | DB | Plain (MinIO URL) |
| `is_locked` | — | ✅ (GET /auth/me) | DB | Plain |
| `locked_until` | — | — | DB | Plain |
| `is_suspended` | — | ✅ (GET /auth/me) | DB | Plain |
| `suspended_reason` | — | — | DB | Plain |
| `biometric_flag` | ✅ (POST /auth/biometric) | ✅ (GET /auth/me) | DB | Plain |
| `created_at` | — | ✅ (GET /auth/me) | DB | Plain |
| `updated_at` | — | ✅ (GET /auth/me) | DB | Plain |

### Client Cache Attributes

| Field | Storage | TTL | Sync |
|-------|---------|-----|------|
| `phone_masked` | Secure storage | Persistent | Server → Client |
| `display_name` | Secure storage | Persistent | Server → Client |
| `avatar_url` | Secure storage | Persistent | Server → Client |
| `is_locked` | Memory | Session | Server → Client |
| `is_suspended` | Memory | Session | Server → Client |

### Validation Rules

| Field | Rule | Min | Max | Error |
|-------|------|-----|-----|-------|
| `phone` | E.164 format, `[+][1-9][0-9]{6,14}` | 10 digits | 15 chars | "Неверный формат номера" |
| `display_name` | Alphanumeric + spaces + hyphens | 1 | 100 chars | "Имя от 1 до 100 символов" |
| `display_name` | No HTML tags, no `<script>` | — | — | "Недопустимые символы" |
| `avatar_url` | Valid URL, MinIO domain | — | 2048 chars | "Неверный URL" |

### Business Logic

| Rule | Description | Trigger |
|------|-------------|---------|
| **Account lock** | 5 failed SMS verification attempts → lock 30 min | `failed_attempts >= 5` |
| **Lock reset** | After `locked_until` passes, `is_locked = false` | Cron job or on login attempt |
| **Suspension** | Admin sets `is_suspended = true` with reason | Admin action only |
| **Session invalidation** | On suspension, all `auth_sessions` set to `revoked` | `is_suspended` changes |
| **Biometric toggle** | Enables/disables FaceID/TouchID on device | User action |
| **Password hash** | argon2id, never stored plain | `POST /auth/password/set` |

### Encryption

| Field | Method | Key |
|-------|--------|-----|
| `phone` | 🔒 pgcrypto `pgp_sym_encrypt(phone, key)` | DB master key |
| `phone` (decrypt) | 🔒 pgcrypto `pgp_sym_decrypt(phone, key)` | `decrypt_pii()` function (M000) |
| `display_name` | — | Plain (sanitized) |

### Storage Location

| Attribute | DB | Redis | Client |
|-----------|----|-------|--------|
| `user_id` | ✅ | — | — |
| `phone` | 🔒 encrypted | — | — |
| `phone_masked` | — | — | ✅ cached |
| `display_name` | ✅ | — | ✅ cached |
| `avatar_url` | ✅ | — | ✅ cached |
| `is_locked` | ✅ | ✅ (TTL 30m) | ✅ memory |
| `is_suspended` | ✅ | — | ✅ memory |

### Data Binding (UI Screens)

| Screen | Field | Element |
|--------|-------|---------|
| MS-01 (Login) | phone | TextField (input) |
| MS-02 (SMS) | phone_masked | Text (masked display) |
| MS-16 (Profile) | display_name | TextField (editable) |
| MS-16 (Profile) | avatar_url | Image view |
| MS-16 (Profile) | biometric_flag | Toggle |
| All screens | is_suspended | Block navigation + show message |

### ✅ Human PO Approval
- [ ] Все атрибуты необходимы
- [ ] Шифрование phone (pgcrypto AES-256) → ✅
- [ ] Хранение phone_index (disk encrypted) → ✅
- [ ] Валидация E.164 → ✅
- [ ] Logic: lock after 5 fails → 30 min → ✅
- [ ] Suspended sessions → revoked → ✅
- [ ] Клиент кэширует только masked phone (no plaintext) → ✅

---

## 2. AuthSessions Entity (2.5-10)

### Table Schema

| Field | Type | Nullable | Default | Constraints | Index |
|-------|------|----------|---------|-------------|-------|
| `session_id` | UUID | NO | gen_random_uuid() | PRIMARY KEY | BTREE |
| `user_id` | UUID | NO | — | FK → users(user_id) ON DELETE CASCADE | BTREE |
| `refresh_token_hash` | VARCHAR(64) | NO | — | SHA-256 hash of raw token | BTREE (UNIQUE) |
| `access_token_expiry` | TIMESTAMP | NO | — | — | — |
| `refresh_token_expiry` | TIMESTAMP | NO | — | — | BTREE |
| `ip_address` | VARCHAR(45) | YES | — | IPv4/IPv6 | — |
| `user_agent` | TEXT | YES | — | — | — |
| `status` | auth_session_status | NO | 'active' | ENUM: active/revoked/expired | BTREE |
| `created_at` | TIMESTAMP | NO | NOW() | — | — |

### API Attributes

| Field | Request | Response | Storage | Encryption |
|-------|---------|----------|---------|------------|
| `session_id` | — | — | DB | Plain |
| `user_id` | — | — | DB | FK only |
| `refresh_token_hash` | ✅ (POST /auth/token/refresh body) | — | DB | 🔒 SHA-256 |
| `access_token` | — | ✅ (POST /auth/sms/verify) | Memory | JWT |
| `refresh_token` | — | ✅ (POST /auth/sms/verify) | Memory | Stored Secure Enclave/Keystore |
| `status` | — | — | DB | Plain |

### Client Cache Attributes

| Field | Storage | TTL | Sync |
|-------|---------|-----|------|
| `access_token` | Secure enclave (iOS) / Keystore (Android) | 2h (per JWT expiry) | Server → Client |
| `refresh_token` | Secure enclave (iOS) / Keystore (Android) | 30d | Server → Client |

### Validation Rules

| Field | Rule | Error |
|-------|------|-------|
| `refresh_token` | Must be valid JWT, not expired | "Токен истёк" |
| `refresh_token` | Must be unique in DB (before hashing) | "Токен уже использован" |

### Business Logic

| Rule | Description | Trigger |
|------|-------------|---------|
| **Token rotation** | New refresh token generated on every refresh; old token revoked AFTER new stored | `POST /auth/token/refresh` |
| **SETNX dedup** | Concurrent refresh requests deduplicated via Redis SETNX lock | `POST /auth/token/refresh` |
| **Revocation** | Logout revokes ALL sessions for user | `POST /auth/logout` |
| **Cleanup cron** | Expired/revoked sessions cleaned every hour | Cron job |
| **Idempotency key** | Same idempotency_key on refresh → returns same tokens | POST body |

### Encryption

| Field | Method | Key |
|-------|--------|-----|
| `refresh_token_hash` | 🔒 SHA-256 | Server-side |

### Storage Location

| Attribute | DB | Redis | Client |
|-----------|----|-------|--------|
| `refresh_token_hash` | ✅ (SHA-256) | — | — |
| `access_token` | — | ✅ (TTL 2h) | ✅ Secure Enclave |
| `refresh_token` | — | — | ✅ Secure Enclave/Keystore |

### Data Binding (UI Screens)

| Screen | Field | Element |
|--------|-------|---------|
| All | access_token | Auth header (AutoBearer) |
| All | refresh_token | TokenRefresher (auto-rotate) |
| MS-16 | sessions list | "Активные сессии" screen |

### ✅ Human PO Approval
- [ ] Все атрибуты необходимы
- [ ] Refresh token hashed (SHA-256), не stored plain → ✅
- [ ] Token rotation (new FIRST, then revoke old) → ✅
- [ ] SETNX dedup for concurrent refresh → ✅
- [ ] Клиент хранит в Secure Enclave/Keystore → ✅

---

## 3. Cars Entity (2.5-11)

### Table Schema

| Field | Type | Nullable | Default | Constraints | Index |
|-------|------|----------|---------|-------------|-------|
| `car_id` | UUID | NO | gen_random_uuid() | PRIMARY KEY | BTREE |
| `user_id` | UUID | NO | — | FK → users(user_id) ON DELETE CASCADE | BTREE |
| `make` | VARCHAR(100) | NO | — | — | BTREE |
| `model` | VARCHAR(100) | NO | — | — | BTREE |
| `year` | SMALLINT | NO | — | CHECK: 1900 ≤ year ≤ 2026 | — |
| `vin` | TEXT | YES | — | pgcrypto encrypted, partial unique | BTREE (encrypted) |
| `vin_encrypted` | TEXT | YES | — | Same as vin (alias for clarity) | — |
| `vin_index` | INTEGER | YES | — | Disk-encrypted first 4 digits of VIN | BTREE (encrypted) |
| `color` | VARCHAR(50) | YES | — | — | — |
| `trim` | VARCHAR(100) | YES | — | — | — |
| `attachment_photo_url` | TEXT | YES | — | MinIO presigned URL | — |
| `is_primary` | BOOLEAN | NO | false | — | BTREE (partial: WHERE is_primary AND user_id) |
| `is_deleted` | BOOLEAN | NO | false | — | BTREE (partial: WHERE is_deleted = false) |
| `created_at` | TIMESTAMP | NO | NOW() | — | — |
| `updated_at` | TIMESTAMP | NO | NOW() | — | — |

### API Attributes

| Field | Request | Response | Storage | Encryption |
|-------|---------|----------|---------|------------|
| `car_id` | — | ✅ | DB | Plain |
| `make` | ✅ (POST /cars) | ✅ (GET /cars) | DB | Plain |
| `model` | ✅ (POST /cars) | ✅ (GET /cars) | DB | Plain |
| `year` | ✅ (POST /cars) | ✅ (GET /cars) | DB | Plain |
| `vin` | ✅ (POST /cars) | — (never returned) | DB | 🔒 pgcrypto AES-256 |
| `color` | ✅ (POST /cars) | ✅ (GET /cars) | DB | Plain |
| `trim` | ✅ (POST /cars) | ✅ (GET /cars) | DB | Plain |
| `is_primary` | — | ✅ (GET /cars) | DB | Plain |
| `attachment_photo_url` | ✅ (PUT /cars/{id}) | ✅ (GET /cars/{id}) | DB | Plain (MinIO URL) |

### Client Cache Attributes

| Field | Storage | TTL | Sync |
|-------|---------|-----|------|
| `car_id` | Core Data / Room DB | Persistent | Server → Client |
| `make` | Core Data / Room DB | Persistent | Server → Client |
| `model` | Core Data / Room DB | Persistent | Server → Client |
| `year` | Core Data / Room DB | Persistent | Server → Client |
| `color` | Core Data / Room DB | Persistent | Server → Client |
| `is_primary` | Core Data / Room DB | Persistent | Server → Client |
| `vin` | ❌ NEVER on client | — | — |

### Validation Rules

| Field | Rule | Min | Max | Error |
|-------|------|-----|-----|-------|
| `make` | Alphanumeric + spaces | 1 | 100 | "Неверная марка" |
| `model` | Alphanumeric + spaces | 1 | 100 | "Неверная модель" |
| `year` | Integer, 1900–2026 | 1900 | 2026 | "Неверный год" |
| `vin` | Exactly 17 chars, A-Z + 0-9 | 17 | 17 | "VIN должен содержать 17 символов" |
| `color` | Alphanumeric + spaces | 1 | 50 | "Неверный цвет" |
| Max cars per user | 10 | — | 10 | "Максимум 10 автомобилей" |

### Business Logic

| Rule | Description | Trigger |
|------|-------------|---------|
| **Ownership** | All operations validate `user_id == JWT.user_id` | All /cars endpoints |
| **VIN encryption** | VIN encrypted at rest via pgcrypto, never returned in API | POST /cars |
| **VIN index** | First 4 digits encrypted separately for lookup | POST /cars |
| **Primary car** | Only one car can be primary per user | PUT /cars/{id} is_primary |
| **Soft delete** | Cars marked `is_deleted = true`, not removed | DELETE /cars/{id} |
| **Catalog sync** | make/model/year matched via catalog search endpoint | GET /cars/catalog/search |

### Encryption

| Field | Method | Key |
|-------|--------|-----|
| `vin` | 🔒 pgcrypto `pgp_sym_encrypt(vin, key)` | DB master key |
| `vin_index` | 🔒 Disk-encrypted first 4 digits | OS-level |

### Storage Location

| Attribute | DB | Redis | Client |
|-----------|----|-------|--------|
| `car_id` | ✅ | — | ✅ Core Data/Room |
| `make` | ✅ | — | ✅ Core Data/Room |
| `model` | ✅ | — | ✅ Core Data/Room |
| `year` | ✅ | — | ✅ Core Data/Room |
| `color` | ✅ | — | ✅ Core Data/Room |
| `vin` | 🔒 encrypted | — | ❌ NEVER |

### Data Binding (UI Screens)

| Screen | Field | Element |
|--------|-------|---------|
| MS-03 (My Cars) | make, model, year, is_primary | Car card |
| MS-04 (Add Car) | make, model, year, vin | Form fields |
| MS-05 (Diagnosis Start) | car_id (selected car) | Selection context |
| MS-17 (Diagnosis History) | car filter | Dropdown filter |

### ✅ Human PO Approval
- [ ] Все атрибуты необходимы
- [ ] VIN never stored on client → ✅
- [ ] VIN encrypted at rest (pgcrypto) → ✅
- [ ] Ownership validation on all operations → ✅
- [ ] Soft delete, not hard delete → ✅
- [ ] Max 10 cars per user → ✅

---

## 4. Diagnoses Entity (2.5-12)

### Table Schema

| Field | Type | Nullable | Default | Constraints | Index |
|-------|------|----------|---------|-------------|-------|
| `diagnosis_id` | UUID | NO | gen_random_uuid() | PRIMARY KEY | BTREE |
| `user_id` | UUID | NO | — | FK → users(user_id) ON DELETE CASCADE | BTREE |
| `car_id` | UUID | NO | — | FK → cars(car_id) ON DELETE CASCADE | BTREE |
| `query_text` | TEXT | NO | — | CHECK: length(query_text) BETWEEN 10 AND 2000 | BTREE |
| `status` | diagnosis_status | NO | 'pending' | ENUM: pending/analyzing/complete/confirmed/clarified/failed/archived | BTREE |
| `confidence` | DECIMAL(3,2) | YES | — | CHECK: 0.00 ≤ confidence ≤ 1.00 | — |
| `confidence_level` | VARCHAR(10) | YES | — | ENUM: HIGH/MEDIUM/LOW | — |
| `needs_stc` | BOOLEAN | YES | false | — | — |
| `result_summary` | TEXT | YES | — | — | — |
| `causes` | JSONB | YES | '[]'::jsonb | CHECK: jsonb_array_length(causes) > 0 | GIN |
| `retry_count` | INTEGER | NO | 0 | CHECK: retry_count ≤ 3 | — |
| `created_at` | TIMESTAMP | NO | NOW() | — | BTREE |
| `updated_at` | TIMESTAMP | NO | NOW() | — | — |
| `archived_at` | TIMESTAMP | YES | — | — | — |
| `confirmed_at` | TIMESTAMP | YES | — | — | — |

### API Attributes

| Field | Request | Response | Storage | Encryption |
|-------|---------|----------|---------|------------|
| `diagnosis_id` | — | ✅ | DB | Plain |
| `query_text` | ✅ (POST /diagnose) | ✅ (GET /diagnose/{id}) | DB | Plain |
| `status` | — | ✅ (GET /diagnose/{id}) | DB | Plain |
| `confidence` | — | ✅ (GET /diagnose/{id}) | DB | Plain |
| `confidence_level` | — | ✅ (GET /diagnose/{id}) | DB | Computed |
| `needs_stc` | — | ✅ (GET /diagnose/{id}) | DB | Auto-computed |
| `result_summary` | — | ✅ (GET /diagnose/{id}) | DB | Plain |
| `causes` | — | ✅ (GET /diagnose/{id}) | DB | JSONB |

### Client Cache Attributes

| Field | Storage | TTL | Sync |
|-------|---------|-----|------|
| `diagnosis_id` | Core Data / Room DB | Persistent | Server → Client |
| `query_text` | Core Data / Room DB | 24h | Server → Client |
| `status` | Core Data / Room DB | 24h | Server → Client |
| `confidence` | Core Data / Room DB | 24h | Server → Client |
| `confidence_level` | Core Data / Room DB | 24h | Server → Client |
| `result_summary` | Core Data / Room DB | 24h | Server → Client |
| `causes` | Core Data / Room DB | 24h | Server → Client |

### Validation Rules

| Field | Rule | Min | Max | Error |
|-------|------|-----|-----|-------|
| `query_text` | Min 10 chars, max 2000 | 10 | 2000 | "Опишите проблему подробнее" |
| `confidence` | 0.00 to 1.00 | 0.00 | 1.00 | — (enforced server-side) |

### Business Logic

| Rule | Description | Trigger |
|------|-------------|---------|
| **State machine** | DB trigger `trg_diagnosis_transition` enforces valid transitions | Any status change |
| **Valid transitions** | pending→analyzing→complete→(confirmed/clarified/failed), failed→pending (retry<3), complete→archived | Status change |
| **STC warning** | `needs_stc = true` when `confidence < 0.7` | Diagnosis complete |
| **Confidence level** | HIGH ≥ 0.8, MEDIUM ≥ 0.6, LOW < 0.6 | Computed on save |
| **Retry limit** | `retry_count < 3` guard on failed→pending transition | Retry attempt |
| **Archive** | `confirmed` diagnoses can be archived | User action or cron |
| **Confirm** | `complete` → `confirmed` only once | POST /diagnose/{id}/confirm |

### Encryption

No PII in diagnoses table. `query_text` contains symptom description (user-provided), not sensitive data.

### Storage Location

| Attribute | DB | Redis | Client |
|-----------|----|-------|--------|
| `diagnosis_id` | ✅ | — | ✅ Core Data/Room |
| `query_text` | ✅ | — | ✅ 24h TTL |
| `status` | ✅ | — | ✅ 24h TTL |
| `confidence` | ✅ | — | ✅ 24h TTL |
| `causes` | ✅ (GIN indexed) | — | ✅ 24h TTL |

### Data Binding (UI Screens)

| Screen | Field | Element |
|--------|-------|---------|
| MS-06 (Diagnosis Input) | query_text | Text area |
| MS-07 (Streaming) | status, result_summary | Streaming UI |
| MS-08 (Result) | confidence, confidence_level, needs_stc, causes | Confidence banner + cause cards |
| MS-17 (History) | status, confidence, car (FK) | History list |

### ✅ Human PO Approval
- [ ] Все атрибуты необходимы
- [ ] State machine via DB trigger → ✅
- [ ] STC auto-computed when confidence < 0.7 → ✅
- [ ] Confidence color coding (HIGH/MEDIUM/LOW) → ✅
- [ ] Retry guard (retry_count < 3) → ✅
- [ ] Client cache TTL 24h → ✅
- [ ] query_text validation (10-2000 chars) → ✅

---

## 5. TechCards Entity (2.5-13)

### Table Schema

| Field | Type | Nullable | Default | Constraints | Index |
|-------|------|----------|---------|-------------|-------|
| `techcard_id` | UUID | NO | gen_random_uuid() | PRIMARY KEY | BTREE |
| `user_id` | UUID | NO | — | FK → users(user_id) ON DELETE CASCADE | BTREE |
| `car_id` | UUID | NO | — | FK → cars(car_id) ON DELETE CASCADE | BTREE |
| `diagnosis_id` | UUID | NO | — | FK → diagnoses(diagnosis_id) ON DELETE CASCADE | BTREE |
| `status` | techcard_status | NO | 'pending' | ENUM: pending/generating/ready/downloaded/expired/archived | BTREE |
| `docx_url` | TEXT | YES | — | Presigned MinIO URL, expires in 7 days | — |
| `docx_url_expires_at` | TIMESTAMP | YES | — | generation_time + 7 days | BTREE (partial: WHERE status = 'ready') |
| `is_confirmed` | BOOLEAN | NO | false | — | BTREE |
| `parts_list` | JSONB | YES | '[]'::jsonb | — | GIN |
| `generated_at` | TIMESTAMP | YES | — | — | BTREE |
| `downloaded_at` | TIMESTAMP | YES | — | — | — |
| `created_at` | TIMESTAMP | NO | NOW() | — | — |
| `updated_at` | TIMESTAMP | NO | NOW() | — | — |

### API Attributes

| Field | Request | Response | Storage | Encryption |
|-------|---------|----------|---------|------------|
| `techcard_id` | — | ✅ | DB | Plain |
| `status` | — | ✅ | DB | Plain |
| `docx_url` | — | ✅ (GET /techcards/{id}/download) | DB | Presigned (7d TTL) |
| `is_confirmed` | — | ✅ | DB | Plain |
| `parts_list` | — | ✅ | DB | JSONB |
| `generated_at` | — | ✅ | DB | Plain |
| `downloaded_at` | — | ✅ | DB | Plain |

### Client Cache Attributes

| Field | Storage | TTL | Sync |
|-------|---------|-----|------|
| `techcard_id` | Core Data / Room DB | Persistent | Server → Client |
| `status` | Core Data / Room DB | 24h | Server → Client |
| `parts_list` | Core Data / Room DB | 24h | Server → Client |
| `generated_at` | Core Data / Room DB | 24h | Server → Client |
| `docx_url` | Memory only | 7d (same as presigned URL) | — |

### Validation Rules

| Field | Rule | Min | Max | Error |
|-------|------|-----|-----|-------|
| `parts_list` | JSON array, each item must have: part_id, name, article, price, quantity | 1 | — | "Техкарта должна содержать хотя бы одну запчасть" |

### Business Logic

| Rule | Description | Trigger |
|------|-------------|---------|
| **Auto-creation** | Trigger `trg_techcard_on_diagnosis_confirmed` creates techcard when diagnosis confirmed | Diagnosis status → confirmed |
| **Transition validation** | Trigger `validate_techcard_transition` enforces valid state changes | Any status change |
| **Presigned URL expiry** | `docx_url` valid for 7 days from generation | Generation complete |
| **Regenerate** | Expired techcard can be regenerated | User action |
| **Archive reset** | Archive clears `is_confirmed` | Status → archived |
| **Download tracking** | `downloaded_at` set on first download | GET /techcards/{id}/download |

### Encryption

No PII in techcards table. `docx_url` is presigned, not stored permanently.

### Storage Location

| Attribute | DB | Redis | Client |
|-----------|----|-------|--------|
| `techcard_id` | ✅ | — | ✅ Core Data/Room |
| `status` | ✅ | — | ✅ 24h TTL |
| `parts_list` | ✅ (GIN) | — | ✅ 24h TTL |
| `docx_url` | ✅ | — | ❌ Memory only (presigned) |

### Data Binding (UI Screens)

| Screen | Field | Element |
|--------|-------|---------|
| MS-12 (TechCard List) | status, generated_at, is_confirmed | Card list |
| MS-13 (TechCard View) | parts_list, status | Work list + parts list |
| MS-13 (TechCard View) | docx_url | Download button |

### ✅ Human PO Approval
- [ ] Все атрибуты необходимы
- [ ] Auto-creation on diagnosis confirmed → ✅
- [ ] Presigned URL expiry (7d) + regenerate flow → ✅
- [ ] Archive resets is_confirmed → ✅
- [ ] Client cache TTL 24h → ✅

---

## 6. Parts Entity (2.5-14)

### Table Schema

| Field | Type | Nullable | Default | Constraints | Index |
|-------|------|----------|---------|-------------|-------|
| `part_id` | UUID | NO | gen_random_uuid() | PRIMARY KEY | BTREE |
| `brand` | VARCHAR(100) | NO | — | — | BTREE |
| `article` | VARCHAR(50) | NO | — | UNIQUE per brand | BTREE, BTREE(brand, article) |
| `name` | VARCHAR(255) | NO | — | — | — |
| `description` | TEXT | YES | — | — | — |
| `compatibility_json` | JSONB | NO | `'{}'::jsonb` | — | GIN (car_ids, makes, models, years) |
| `price` | DECIMAL(10,2) | NO | — | CHECK: price > 0 | — |
| `original_price` | DECIMAL(10,2) | YES | — | CHECK: original_price ≥ price | — |
| `availability` | VARCHAR(20) | NO | 'IN_STOCK' | ENUM: IN_STOCK/LOW/OUT_OF_STOCK | BTREE |
| `is_active` | BOOLEAN | NO | true | — | BTREE (partial: WHERE is_active) |
| `created_at` | TIMESTAMP | NO | NOW() | — | — |
| `updated_at` | TIMESTAMP | NO | NOW() | — | — |

### API Attributes

| Field | Request | Response | Storage | Encryption |
|-------|---------|----------|---------|------------|
| `part_id` | — | ✅ | DB | Plain |
| `brand` | ✅ (POST /parts/search) | ✅ (GET /parts/{id}) | DB | Plain |
| `article` | — | ✅ (GET /parts/{id}) | DB | Plain |
| `name` | ✅ (POST /parts/search) | ✅ (GET /parts/{id}) | DB | Plain |
| `description` | — | ✅ (GET /parts/{id}) | DB | Plain |
| `compatibility_json` | — | — (computed) | DB | Plain (GIN indexed) |
| `price` | — | ✅ (GET /parts/{id}) | DB | Plain |
| `original_price` | — | ✅ (GET /parts/{id}) | DB | Plain |
| `availability` | — | ✅ (GET /parts/{id}) | DB | Plain |

### Client Cache Attributes

| Field | Storage | TTL | Sync |
|-------|---------|-----|------|
| `part_id` | Core Data / Room DB | Persistent | Server → Client |
| `name` | Core Data / Room DB | 30min | Server → Client |
| `article` | Core Data / Room DB | 30min | Server → Client |
| `brand` | Core Data / Room DB | 30min | Server → Client |
| `price` | Core Data / Room DB | 30min | Server → Client |
| `availability` | Core Data / Room DB | 30min | Server → Client |

### Validation Rules

| Field | Rule | Min | Max | Error |
|-------|------|-----|-----|-------|
| `brand` | Alphanumeric + spaces | 1 | 100 | "Неверный бренд" |
| `article` | Alphanumeric + hyphens | 3 | 50 | "Неверный артикул" |
| `name` | Alphanumeric + punctuation | 1 | 255 | "Неверное название" |
| `price` | Positive decimal | 0.01 | 99999999.99 | "Цена должна быть > 0" |

### Business Logic

| Rule | Description | Trigger |
|------|-------------|---------|
| **Compatibility scoring** | Score based on car_id match (100%), brand match (50%), article match (30%) | POST /parts/search |
| **Analog detection** | Same function/category, different brands, same compatibility | POST /parts/search |
| **Cursor pagination** | `cursor`-based for infinite scroll | GET /parts catalog |
| **Active filter** | Only `is_active = true` parts returned | All API calls |

### Encryption

No PII in parts table.

### Storage Location

| Attribute | DB | Redis | Client |
|-----------|----|-------|--------|
| `part_id` | ✅ | — | ✅ Core Data/Room |
| `name` | ✅ | — | ✅ 30min TTL |
| `article` | ✅ | — | ✅ 30min TTL |
| `brand` | ✅ | — | ✅ 30min TTL |
| `price` | ✅ | — | ✅ 30min TTL |
| `compatibility_json` | ✅ (GIN) | — | ❌ Computed only |

### Data Binding (UI Screens)

| Screen | Field | Element |
|--------|-------|---------|
| MS-09 (Parts Search) | brand, name, price, availability | Search results |
| MS-09 (Parts Search) | compatibility_json (computed) | Compatibility score bar |
| MS-10 (Part Detail) | article, description, brand, original_price | Detail view |
| MS-10 (Part Detail) | compatibility_json (computed) | Compatibility bar |

### ✅ Human PO Approval
- [ ] Все атрибуты необходимы
- [ ] GIN index on compatibility_json → ✅
- [ ] Compatibility scoring algorithm → ✅
- [ ] Analog detection → ✅
- [ ] Cursor pagination → ✅
- [ ] Client cache TTL 30min → ✅
- [ ] Table m015 needs to be created (NEW) → ✅

---

## 7. Collections Entity (2.5-15)

### Table Schema

| Field | Type | Nullable | Default | Constraints | Index |
|-------|------|----------|---------|-------------|-------|
| `collection_id` | UUID | NO | gen_random_uuid() | PRIMARY KEY | BTREE |
| `user_id` | UUID | NO | — | FK → users(user_id) ON DELETE CASCADE | BTREE |
| `name` | VARCHAR(100) | NO | — | — | BTREE |
| `description` | TEXT | YES | — | — | — |
| `items` | JSONB | NO | '[]'::jsonb | CHECK: jsonb_array_length(items) > 0 | GIN |
| `created_at` | TIMESTAMP | NO | NOW() | — | — |
| `updated_at` | TIMESTAMP | NO | NOW() | — | — |

### API Attributes

| Field | Request | Response | Storage | Encryption |
|-------|---------|----------|---------|------------|
| `collection_id` | — | ✅ | DB | Plain |
| `user_id` | — | — | DB | FK only |
| `name` | ✅ (POST /collections) | ✅ (GET /collections) | DB | Plain |
| `description` | ✅ (POST /collections) | ✅ (GET /collections) | DB | Plain |
| `items` | ✅ (POST /collections) | ✅ (GET /collections) | DB | JSONB |

### Client Cache Attributes

| Field | Storage | TTL | Sync |
|-------|---------|-----|------|
| `collection_id` | Core Data / Room DB | Persistent | Server → Client |
| `name` | Core Data / Room DB | 1h | Server → Client |
| `description` | Core Data / Room DB | 1h | Server → Client |
| `items` | Core Data / Room DB | 1h | Server → Client |

### Business Logic

| Rule | Description | Trigger |
|------|-------------|---------|
| **Owner-only** | `user_id == JWT.user_id` enforced on all operations | All /collections endpoints |
| **Items types** | `{type: diagnosis|part|techcard, id: uuid}` | POST /collections/save |
| **Sync** | Last-write-wins conflict resolution | Offline → online sync |
| **TTL** | 1h for cached collections | Client cache |

### Data Binding (UI Screens)

| Screen | Field | Element |
|--------|-------|---------|
| MS-11 (Collections) | name, items count, updated_at | Collection cards |
| MS-11 (Collections) | items | Detail view |

### ✅ Human PO Approval
- [ ] Все атрибуты необходимы
- [ ] Owner-only enforcement → ✅
- [ ] Sync: last-write-wins → ✅
- [ ] Client cache TTL 1h → ✅

---

## 8. Payments Entity (2.5-16)

### Table Schema

| Field | Type | Nullable | Default | Constraints | Index |
|-------|------|----------|---------|-------------|-------|
| `payment_id` | UUID | NO | gen_random_uuid() | PRIMARY KEY | BTREE |
| `user_id` | UUID | YES | — | FK → users(user_id) ON DELETE SET NULL | BTREE |
| `diagnosis_id` | UUID | YES | — | FK → diagnoses(diagnosis_id) ON DELETE SET NULL | BTREE |
| `techcard_id` | UUID | YES | — | FK → techcards(techcard_id) ON DELETE SET NULL | BTREE |
| `amount_snapshot` | DECIMAL(10,2) | NO | — | CHECK: amount_snapshot > 0 | BTREE |
| `currency` | VARCHAR(3) | NO | 'RUB' | CHECK: currency = 'RUB' | — |
| `payment_method` | VARCHAR(20) | NO | — | ENUM: SBP/CARD/WALLET | BTREE |
| `status` | payment_status | NO | 'pending' | ENUM: pending/completed/failed/refunded | BTREE |
| `idempotency_key` | VARCHAR(64) | NO | — | UNIQUE | BTREE (UNIQUE) |
| `webhook_hmac` | VARCHAR(128) | YES | — | — | — |
| `created_at` | TIMESTAMP | NO | NOW() | — | — |
| `updated_at` | TIMESTAMP | NO | NOW() | — | — |

### API Attributes

| Field | Request | Response | Storage | Encryption |
|-------|---------|----------|---------|------------|
| `payment_id` | — | ✅ | DB | Plain |
| `amount_snapshot` | ✅ (POST /billing/payment) | ✅ (GET /billing/history) | DB | Plain |
| `payment_method` | ✅ (POST /billing/payment) | ✅ (GET /billing/history) | DB | Plain |
| `status` | — | ✅ (GET /billing/history) | DB | Plain |
| `idempotency_key` | ✅ (POST /billing/payment header) | — | DB | Plain (UNIQUE) |
| `webhook_hmac` | — | — | DB | 🔒 HMAC-SHA256 verified |

### Client Cache Attributes

| Field | Storage | TTL | Sync |
|-------|---------|-----|------|
| `payment_id` | Core Data / Room DB | Persistent | Server → Client |
| `amount_snapshot` | Core Data / Room DB | Persistent | Server → Client |
| `payment_method` | Core Data / Room DB | Persistent | Server → Client |
| `status` | Core Data / Room DB | Persistent | Server → Client |

### Business Logic

| Rule | Description | Trigger |
|------|-------------|---------|
| **HMAC-SHA256 webhook** | Webhook payload signed, verified on server | Payment gateway webhook |
| **Amount server-side validation** | `amount_snapshot` validated against `service_prices` table on server | POST /billing/payment |
| **Idempotency** | Same idempotency_key → same result, not double-charged | POST /billing/payment |
| **Anonymous user flow** | `user_id` can be NULL for anonymous payments | POST /billing/payment (no auth) |
| **Refund** | `completed` → `refunded` transition | Admin action or auto-refund |

### Encryption

| Field | Method | Key |
|-------|--------|-----|
| `webhook_hmac` | 🔒 HMAC-SHA256 | Server secret key |

### Storage Location

| Attribute | DB | Redis | Client |
|-----------|----|-------|--------|
| `payment_id` | ✅ | — | ✅ Core Data/Room |
| `amount_snapshot` | ✅ | — | ✅ Core Data/Room |
| `payment_method` | ✅ | — | ✅ Core Data/Room |
| `status` | ✅ | — | ✅ Core Data/Room |
| `idempotency_key` | ✅ | — | — |

### Data Binding (UI Screens)

| Screen | Field | Element |
|--------|-------|---------|
| MS-14 (Payment) | amount_snapshot, payment_method | Amount display + method selection |
| MS-15 (Payment Result) | status, amount_snapshot, payment_method | Success/fail screen |

### ✅ Human PO Approval
- [ ] Все атрибуты необходимы
- [ ] HMAC-SHA256 webhook verification → ✅
- [ ] Amount server-side validation → ✅
- [ ] Idempotency keys → ✅
- [ ] Anonymous user flow (user_id nullable) → ✅
- [ ] Client cache persistent → ✅

---

## 9. KnowledgeBase Entity (2.5-17)

### Table Schema

| Field | Type | Nullable | Default | Constraints | Index |
|-------|------|----------|---------|-------------|-------|
| `entry_id` | UUID | NO | gen_random_uuid() | PRIMARY KEY | BTREE |
| `title` | VARCHAR(255) | NO | — | — | BTREE |
| `content` | TEXT | NO | — | — | — |
| `category` | VARCHAR(50) | NO | — | ENUM: diagnosis_guide/parts_catalog/repair_manual/troubleshooting | BTREE |
| `car_compatibility_json` | JSONB | NO | `'{}'::jsonb` | — | GIN (makes, models, years) |
| `embedding` | VECTOR(1536) | YES | — | — | IVFFlat |
| `relevance_score` | DECIMAL(3,2) | YES | — | CHECK: 0.00 ≤ relevance_score ≤ 1.00 | — |
| `status` | VARCHAR(20) | NO | 'draft' | ENUM: draft/published/archived/deleted | BTREE |
| `created_by` | UUID | NO | — | FK → users(user_id) | BTREE |
| `created_at` | TIMESTAMP | NO | NOW() | — | — |
| `updated_at` | TIMESTAMP | NO | NOW() | — | — |

### API Attributes

| Field | Request | Response | Storage | Encryption |
|-------|---------|----------|---------|------------|
| `entry_id` | — | ✅ | DB | Plain |
| `title` | ✅ | ✅ | DB | Plain |
| `content` | ✅ | ✅ | DB | Plain |
| `category` | ✅ | ✅ | DB | Plain |
| `car_compatibility_json` | ✅ | ✅ | DB | Plain (GIN indexed) |
| `embedding` | — | — (internal) | DB | Plain (pgvector) |
| `relevance_score` | — | ✅ (RAG search) | DB | Computed |
| `status` | ✅ | — | DB | Plain |
| `created_by` | — | ✅ | DB | FK |

### Business Logic

| Rule | Description | Trigger |
|------|-------------|---------|
| **Admin CRUD** | Only admin users can create/edit/delete entries | Admin API |
| **Status workflow** | draft → published → archived → deleted | Admin action |
| **RAG search** | pgvector IVFFlat query with relevance threshold ≥ 0.7 | RAG pipeline |
| **Redis cache** | KB search results cached 30min | Cache miss → populate |

### Storage Location

| Attribute | DB | Redis | Client |
|-----------|----|-------|--------|
| `entry_id` | ✅ | — | — |
| `title` | ✅ | ✅ 30min | — |
| `content` | ✅ | — | — |
| `embedding` | ✅ (pgvector) | — | — |
| `car_compatibility_json` | ✅ (GIN) | — | — |

### ✅ Human PO Approval
- [ ] Все атрибуты необходимы
- [ ] pgvector IVFFlat indexing → ✅
- [ ] RAG search ≥ 0.7 threshold → ✅
- [ ] Redis cache 30min TTL → ✅
- [ ] Admin CRUD with status workflow → ✅

---

## 10. Client-Side Cache Attribute Spec (2.5-18)

### Cached Entities Schema

Each cached entity mirrors its DB schema with additional sync metadata:

```
CachedEntity (abstract)
├── _server_timestamp: TIMESTAMP (for conflict resolution)
├── _is_dirty: BOOLEAN (pending sync flag)
├── _synced_at: TIMESTAMP (last successful sync)
└── _conflict_resolved: BOOLEAN
```

### Per-Entity Cache Specs

#### CachedCar
| Field | Type | TTL | Notes |
|-------|------|-----|-------|
| car_id | UUID | Persistent | Primary key |
| make | VARCHAR(100) | Persistent | Indexed |
| model | VARCHAR(100) | Persistent | Indexed |
| year | SMALLINT | Persistent | — |
| color | VARCHAR(50) | Persistent | — |
| is_primary | BOOLEAN | Persistent | — |
| attachment_photo_url | TEXT | Persistent | MinIO URL |
| _server_timestamp | TIMESTAMP | Persistent | Last sync time |
| _is_dirty | BOOLEAN | Persistent | Pending changes |

#### CachedDiagnosis
| Field | Type | TTL | Notes |
|-------|------|-----|-------|
| diagnosis_id | UUID | 24h | Primary key |
| query_text | TEXT | 24h | Symptom description |
| status | diagnosis_status ENUM | 24h | Current state |
| confidence | DECIMAL | 24h | For display |
| confidence_level | HIGH/MEDIUM/LOW | 24h | Color coding |
| result_summary | TEXT | 24h | Diagnosis result |
| causes | JSONB | 24h | Causes array |
| _server_timestamp | TIMESTAMP | 24h | Last sync |
| _is_dirty | BOOLEAN | 24h | — |

#### CachedCollection
| Field | Type | TTL | Notes |
|-------|------|-----|-------|
| collection_id | UUID | 1h | Primary key |
| name | VARCHAR(100) | 1h | — |
| description | TEXT | 1h | — |
| items | JSONB | 1h | {type, id} array |
| _server_timestamp | TIMESTAMP | 1h | Last sync |
| _is_dirty | BOOLEAN | 1h | — |

#### CachedTechCard
| Field | Type | TTL | Notes |
|-------|------|-----|-------|
| techcard_id | UUID | 24h | Primary key |
| status | techcard_status ENUM | 24h | — |
| parts_list | JSONB | 24h | Parts array |
| generated_at | TIMESTAMP | 24h | — |
| _server_timestamp | TIMESTAMP | 24h | Last sync |
| _is_dirty | BOOLEAN | 24h | — |

#### CachedPart
| Field | Type | TTL | Notes |
|-------|------|-----|-------|
| part_id | UUID | 30min | Primary key |
| name | VARCHAR(255) | 30min | — |
| article | VARCHAR(50) | 30min | — |
| brand | VARCHAR(100) | 30min | — |
| price | DECIMAL | 30min | — |
| availability | ENUM | 30min | IN_STOCK/LOW/OUT_OF_STOCK |
| _server_timestamp | TIMESTAMP | 30min | Last sync |
| _is_dirty | BOOLEAN | 30min | — |

### Sync Strategy

| Parameter | Value |
|-----------|-------|
| **Strategy** | Last-write-wins |
| **Conflict resolution** | `_server_timestamp` comparison; server wins on mismatch |
| **Dirty flags** | `_is_dirty = true` when local change made; cleared on successful sync |
| **Retry queue** | Failed syncs queued; exponential backoff (1s, 2s, 4s, 8s, max 60s) |
| **Background sync** | iOS: background fetch + push. Android: WorkManager |
| **Stale indicators** | UI shows "Last updated: X ago" + "Tap to refresh" when stale > TTL |
| **Network detect** | Online/offline state via Reachability (iOS) / ConnectivityManager (Android) |

### Stale Cache UI Indicators

| Condition | UI |
|-----------|----|
| Cache age < 50% TTL | Normal display |
| Cache age 50-90% TTL | Subtle "X ago" indicator |
| Cache age > 90% TTL | "Обновить" button prominent |
| No network + dirty cache | "Сохранено локально. Ожидание сети..." |
| Sync failed | "Ошибка синхронизации. [Повторить]" |

### ✅ Human PO Approval
- [ ] TTLs для каждой сущности корректны
- [ ] Strategy: last-write-wins → ✅
- [ ] Conflict resolution: server wins → ✅
- [ ] Dirty flags for pending sync → ✅
- [ ] Retry queue with exponential backoff → ✅
- [ ] Background sync (WorkManager / background fetch) → ✅
- [ ] Stale cache UI indicators → ✅
- [ ] VIN NEVER cached on client → ✅

---

## 📋 Full Client-Server Attribute Mapping Summary

| Entity | DB Fields | Client Cache Fields | Encrypted Fields | Redis Cached |
|--------|-----------|---------------------|------------------|--------------|
| **Users** | 12 | 3 (masked phone, display_name, avatar) | phone (pgcrypto) | phone (masked) |
| **AuthSessions** | 8 | 2 (tokens in Secure Enclave) | refresh_token_hash (SHA-256) | access_token (JWT) |
| **Cars** | 12 | 5 (make, model, year, color, is_primary) | vin (pgcrypto) | — |
| **Diagnoses** | 14 | 6 (query_text, status, confidence_level, causes, result_summary) | — | — |
| **TechCards** | 12 | 4 (status, parts_list, generated_at) | — | — |
| **Parts** | 10 | 5 (name, article, brand, price, availability) | — | — |
| **Collections** | 6 | 4 (name, description, items) | — | — |
| **Payments** | 11 | 4 (payment_id, amount_snapshot, payment_method, status) | webhook_hmac (HMAC-SHA256) | — |
| **KnowledgeBase** | 11 | 0 (server-only) | — | search results (30min) |
| **Client Cache** | — | 5 entities + sync metadata | — | — |

### Security Critical: No PII on Client

| PII Type | DB Storage | Client Storage | Encryption |
|----------|-----------|----------------|------------|
| Phone number | 🔒 pgcrypto AES-256 | Masked only (+7 (*** *)-**-45-67) | ✅ |
| VIN | 🔒 pgcrypto AES-256 | ❌ Never | ✅ |
| JWT access token | — | Secure Enclave (iOS) / Keystore (Android) | ✅ |
| JWT refresh token | 🔒 SHA-256 hash | Secure Enclave (iOS) / Keystore (Android) | ✅ |
| Password hash | 🔒 argon2id | ❌ Never | ✅ |

---

**Document version:** 1.0
**Last updated:** 2026-10-02
**Owner:** PM Agent + Architect Agent
**Approver:** Human PO

### ✅ Full Human PO Approval Checklist

| Section | Status | Signature |
|---------|--------|-----------|
| 1. Users Entity | ⬜ | |
| 2. AuthSessions Entity | ⬜ | |
| 3. Cars Entity | ⬜ | |
| 4. Diagnoses Entity | ⬜ | |
| 5. TechCards Entity | ⬜ | |
| 6. Parts Entity | ⬜ | |
| 7. Collections Entity | ⬜ | |
| 8. Payments Entity | ⬜ | |
| 9. KnowledgeBase Entity | ⬜ | |
| 10. Client Cache Spec | ⬜ | |
| **Client-Server Mapping** | ⬜ | |
| **Security: No PII on Client** | ⬜ | |

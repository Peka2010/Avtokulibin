# Data Model — АвтоКулибин (DTSNSSUM)

**Дата:** 2026-09-29
**Версия:** 3.2 (v14.2)  # pgcrypto unified (CF-12), diagnosis transition trigger (CF-13), techcard ENUM (CF-15/26), argon2id flexible (CF-25), payment snapshot (CF-28), pgvector migration (CF-19),
# session single-revoke (CF-SESSION-01), data persistence layer (CF-PERSIST-01)
# Updated: 2026-10-21 — Cross-Code-Review CCR-01 architectural fixes
**Engine:** PostgreSQL 15+ with pgvector + pgcrypto
**Migrations:** Alembic
**Owner:** Architect Agent (Phase 1.2)

---

## Содержание

1. [ERD — Entity Relationship Diagram](#1-erd-entity-relationship-diagram)
2. [Таблицы — DDL](#2-таблицы-ddl)
3. [Индексы](#3-индексы)
4. [JSON Schemas для API](#4-json-schemas-для-api)
5. [Constraints и Integrity](#5-constraints-и-integrity)
6. [Alembic Migration Plan](#6-alembic-migration-plan)

---

## 1. ERD — Entity Relationship Diagram

```mermaid
erDiagram
    users ||--o{ cars : "owns"
    users ||--o{ diagnoses : "creates"
    users ||--o{ techcards : "creates"
    users ||--o{ collections : "creates"
    users ||--o{ auth_sessions : "has"
    users ||--o{ payments : "makes"
    
    cars ||--o{ diagnoses : "has"
    cars ||--o{ techcards : "has"
    cars ||--o{ collections : "has"
    
    diagnoses ||--o{ techcards : "generates"
    
    techcards }o--|| {techcard_parts}parts : "contains"
    collections }o--|| {collection_parts}parts : "contains"
    
    kb_entries ||--o{ diagnosis_kb_refs : "referenced-by"
    
    users {
        uuid id PK
        text phone_encrypted "pgcrypto encrypted"
        text phone_index UK "E.164 (indexed)"
        text password_hash NULL
        boolean has_password
        boolean has_biometric
        timestamptz created_at
        timestamptz updated_at
    }
    
    auth_sessions {
        uuid id PK
        uuid user_id FK
        text refresh_token
        jsonb device_info
        text status "active|revoked|expired"
        timestamptz created_at
        timestamptz expires_at
    }
    
    cars {
        uuid id PK
        uuid user_id FK
        text make
        text model
        int year
        text vin_encrypted "pgcrypto"
        text vin_index UK "17 chars"
        text body_type
        text engine
        timestamptz created_at
    }
    
    diagnoses {
        uuid id PK
        uuid user_id FK
        uuid car_id FK
        text query
        jsonb causes "Array of diagnosisCause"
        float8 confidence
        boolean needs_stc
        boolean parts_needed
        boolean is_confirmed "user confirmation flag"
        text status "pending|analyzing|complete|confirmed|clarified|failed|archived"
        int retry_count "max 3"
        uuid techcard_id FK "CF-15: FK to auto-created techcard"
        timestamptz created_at
        timestamptz updated_at "status transitions, confirmation"
    }

    techcards {
        uuid id PK
        uuid user_id FK
        uuid car_id FK
        uuid diagnosis_id FK
        text docx_url
        text status "pending|generating|ready|failed|expired|downloaded|archived"
        timestamptz created_at
        timestamptz updated_at
    }
    
    techcard_parts {
        uuid techcard_id FK PK
        uuid part_id FK PK
        text part_name
        text article
        float8 price
    }
    
    collections {
        uuid id PK
        uuid user_id FK
        uuid car_id FK NULL
        text name
        timestamptz created_at
    }
    
    collection_parts {
        uuid collection_id FK PK
        uuid part_id FK PK
        text part_name
        text article
        float8 price
    }
    
    kb_entries {
        uuid id PK
        text make
        text model
        int year
        jsonb symptoms "Array of strings"
        text diagnosis
        text solution
        jsonb parts_refs "Array of part IDs"
        vector embedding "1536 dims"
        timestamptz created_at
        timestamptz updated_at
    }
    
    payments {
        uuid id PK
        uuid user_id FK NULL
        float8 amount
        float8 amount_snapshot "CF-28: immutable historical record"
        text currency "RUB"
        text payment_method "SBP|card|wallet"
        text status "pending|processing|paid|failed|refunded"
        text transaction_id
        timestamptz created_at
        timestamptz paid_at
    }
    
    diagnosis_kb_refs {
        uuid diagnosis_id FK PK
        uuid kb_entry_id FK PK
        float8 relevance_score
    }
```

---

## 2. Таблицы — DDL

### 2.1 users

> **v5 Update:** Added pgcrypto encryption for PII (152-ФЗ compliance). `phone` is stored encrypted; `phone_index` is a separate indexed column for lookups.
> **v13 Update (FIX #10):** Clarified `phone_index` as plaintext (see Consensus Fix List).
> **v13 Update (FIX #5):** Mandated argon2id for password hashing (OWASP recommendation).
> **v14 Update (FIX-Blocking #1):** Added user lock/suspension columns matching API schema (01-API-Contract.yaml User fields).
> **v14 Update (CF-25):** Flexible argon2id CHECK — parameterized via regex prefix (not full string match).

```sql
-- pgcrypto extension for PII encryption (152-ФЗ compliance)
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Encryption key stored in K8s Secrets, injected as env var
-- v13 (SEC-06): All secrets (PGP, S3, API keys) → Vault migration Sprint 6+
-- etcd encryption-at-rest REQUIRED for K8s Secrets until Vault is live
-- In production: use Hashicorp Vault with dynamic secrets (Sprint 6+)

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    phone_encrypted BYTEA NOT NULL,  -- pgcrypto encrypted phone number
    phone_index TEXT NOT NULL UNIQUE,  -- PLAINTEXT E.164 for UNIQUE + index lookup
    -- CF-25 (v14): Flexible argon2id CHECK — matches prefix only, allowing
    -- parameter changes (m, t, p) without DDL. Actual params stored in metadata.
    password_hash TEXT NULL CHECK (password_hash IS NULL OR password_hash LIKE '$argon2id$%'),
    has_password BOOLEAN NOT NULL DEFAULT FALSE,
    has_biometric BOOLEAN NOT NULL DEFAULT FALSE,
    first_login_at TIMESTAMPTZ NULL,  -- для предотвращения "зомби-аккаунтов"
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    -- v14 Blocking Fix #1: lock/suspension fields matching API User schema (01-API-Contract.yaml)
    is_locked BOOLEAN NOT NULL DEFAULT FALSE,
    locked_until TIMESTAMPTZ NULL,
    is_suspended BOOLEAN NOT NULL DEFAULT FALSE,
    suspended_reason TEXT NULL
);

-- Helper functions for PII encryption
-- v6 Fix: Key passed as function parameter to work with PgBouncer transaction pooling mode.
-- In transaction pooling, SET session-level does NOT persist between connections.
-- Solution: application injects decrypted key as function argument.

CREATE OR REPLACE FUNCTION encrypt_pii(data TEXT, key TEXT)
RETURNS BYTEA AS $$
BEGIN
    -- Encrypt with AES-256, key passed as parameter
    RETURN pgp_sym_encrypt(data, key);
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

CREATE OR REPLACE FUNCTION decrypt_pii(data BYTEA, key TEXT)
RETURNS TEXT AS $$
BEGIN
    -- Decrypt with AES-256, key passed as parameter
    RETURN pgp_sym_decrypt(data, key);
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- v5 Original functions (for reference — use parameter-based versions with PgBouncer):
-- CREATE OR REPLACE FUNCTION encrypt_pii(data TEXT, key_env TEXT)
-- RETURNS BYTEA AS $$
-- BEGIN
--     -- WARNING: current_setting() does NOT work with PgBouncer transaction pooling
--     -- because SET session-level is not preserved between connections.
--     -- Use encrypt_pii(data, key) with key passed as parameter instead.
--     RETURN pgp_sym_encrypt(data, current_setting(key_env, TRUE));
-- END;
-- $$ LANGUAGE plpgsql SECURITY DEFINER;

COMMENT ON TABLE users IS 'Пользователи системы (152-ФЗ compliant)';
COMMENT ON COLUMN users.phone_encrypted IS 'Зашифрованный номер телефона (pgcrypto AES-256). Расшифровка только через API service account';
COMMENT ON COLUMN users.phone_index IS 'PLAINTEXT E.164 number for UNIQUE constraint + index lookup. Protected by PG disk encryption / volume encryption (not pgcrypto). Requires audit logging on access.';
COMMENT ON COLUMN users.password_hash IS 'NULL если только SMS-аутентификация';
COMMENT ON COLUMN users.first_login_at IS 'Первый успешный login (null = аккаунт создан, но не авторизован)';

-- Trigger: auto-update updated_at на каждое обновление
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_users_updated_at
    BEFORE UPDATE ON users
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- GIN index for partial text search on phone_index (pg_trgm)
-- NOTE: phone_index stores E.164 plaintext for UNIQUE constraint + index lookup.
-- pg_trgm enables LIKE '%123%' searches on phone numbers.
-- Optional: remove if partial phone search is not needed in MVP.
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE INDEX idx_users_phone_trgm ON users USING gin(phone_index gin_trgm_ops);
```

### 2.2 auth_sessions

> **v5 Update:** Added `status` ENUM replacing `is_revoked` boolean. Full lifecycle tracking.

```sql
-- auth_session_status ENUM type
CREATE TYPE auth_session_status AS ENUM (
    'active',   -- Session is active and valid
    'revoked',  -- User explicitly revoked (logout)
    'expired'   -- TTL expired (30 days)
);

CREATE TABLE auth_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    refresh_token TEXT NOT NULL,  -- SHA-256 hash of actual refresh token
    device_info JSONB NULL,
    status auth_session_status NOT NULL DEFAULT 'active',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMPTZ NOT NULL
);

CREATE INDEX idx_auth_sessions_user_id ON auth_sessions(user_id);
CREATE INDEX idx_auth_sessions_status ON auth_sessions(user_id, status);
CREATE INDEX idx_auth_sessions_expires_at ON auth_sessions(expires_at)
    WHERE status = 'active';
COMMENT ON TABLE auth_sessions IS 'Сессии аутентификации (refresh tokens)';
COMMENT ON COLUMN auth_sessions.refresh_token IS 'SHA-256 хэш токена для хранения';
COMMENT ON COLUMN auth_sessions.status IS 'Лайфцикл сессии: active → revoked/expired';
COMMENT ON COLUMN auth_sessions.expires_at IS 'TTL: 30 дней';

-- Cleanup cron: revoke old active sessions
-- DELETE FROM auth_sessions WHERE expires_at < NOW() - INTERVAL '30 days';

### Session Management Model (v14.2 — NEW)

> **v14.2 Update (CF-SESSION-01):** Session logout changed from "revoke ALL" to "single-session revoke".

| Operation | Behavior | SQL |
|-----------|----------|-----|
| `POST /auth/logout` | Revokes only the current session (matching access token) | `UPDATE auth_sessions SET status='revoked' WHERE id = :session_id AND user_id = :user_id` |
| `POST /auth/logout-all` | Revokes ALL sessions for user (optional, user-initiated) | `UPDATE auth_sessions SET status='revoked' WHERE user_id = :user_id` |
| Server-initiated revocation | Revokes ALL sessions except current (e.g., suspicious activity) | `UPDATE auth_sessions SET status='revoked' WHERE user_id = :user_id AND id != :current_session_id` |

**Rationale:**
- **UX:** Logout с телефона не должен выходить из планшета
- **Security:** Server-side revocation (suspicious activity) — revoke all
- **User Control:** User can explicitly "logout from all devices"

**Data model support:**
- `auth_sessions.id` — PK, используется для single-session revoke
- `auth_sessions.user_id` — FK, используется для global revoke
- `auth_sessions.status` — ENUM, обновляется при logout
```

### 2.3 cars

> **v5 Update:** Added pgcrypto encryption for VIN (152-ФЗ compliance for PII linked to vehicle).

```sql
CREATE TABLE cars (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    make TEXT NOT NULL,
    model TEXT NOT NULL,
    year INT NOT NULL CHECK (year BETWEEN 1950 AND 2030),
    vin_encrypted BYTEA NULL,  -- pgcrypto encrypted VIN
    vin_index TEXT NULL,       -- For indexed lookups (17 chars)
    body_type TEXT NULL CHECK (body_type IN (
        'sedan', 'suv', 'hatchback', 'wagon',
        'coupe', 'minivan', 'truck', 'other'
    )),
    engine TEXT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- UNIQUE constraint: cars без VIN — unique по (user_id, make, model, year)
CREATE UNIQUE INDEX idx_cars_unique_no_vin ON cars(user_id, make, model, year) WHERE vin_index IS NULL;
-- UNIQUE constraint: cars с VIN — unique по (user_id, vin)
CREATE UNIQUE INDEX idx_cars_unique_vin ON cars(user_id, vin_index) WHERE vin_index IS NOT NULL;
-- Regular index for catalog search
CREATE INDEX idx_cars_make_model ON cars(make, model, year);

COMMENT ON TABLE cars IS 'Автомобили пользователей (152-ФЗ compliant)';
COMMENT ON COLUMN cars.vin_encrypted IS 'Зашифрованный VIN (pgcrypto AES-256). NULL если VIN не указан';
COMMENT ON COLUMN cars.vin_index IS 'VIN для индексации и проверки уникальности';
COMMENT ON COLUMN cars.vin IS 'VIN-код (опционально, 17 символов, [A-HJ-NPR-Z0-9]), храниется в зашифрованном виде';
```

### 2.4 diagnoses

```sql
-- diagnosis_status ENUM type
CREATE TYPE diagnosis_status AS ENUM (
    'pending',    -- Request received, waiting for AI
    'analyzing',  -- AI processing started
    'complete',   -- AI response ready, awaiting user confirmation
    'confirmed',  -- User accepted the diagnosis
    'clarified',  -- Follow-up round requested
    'failed',     -- AI error, retry or final failure
    'archived'    -- 30 days inactivity, moved to archive
);

CREATE TABLE diagnoses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    car_id UUID NOT NULL REFERENCES cars(id) ON DELETE CASCADE,
    query TEXT NOT NULL CHECK (length(query) >= 10 AND length(query) <= 2000),
    causes JSONB NOT NULL DEFAULT '[]'::jsonb
        CHECK (jsonb_array_length(causes) > 0),
    confidence FLOAT8 NOT NULL DEFAULT 0.0 CHECK (confidence BETWEEN 0.0 AND 1.0),
    needs_stc BOOLEAN NOT NULL DEFAULT FALSE,
    parts_needed BOOLEAN NOT NULL DEFAULT FALSE,
    is_confirmed BOOLEAN NOT NULL DEFAULT FALSE
        CHECK (is_confirmed IN (TRUE, FALSE)),
    -- CF-13 (v14): Full status ENUM matching CHECK constraint.
    -- State machine enforced via trg_diagnosis_transition trigger.
    status diagnosis_status NOT NULL DEFAULT 'pending',
    retry_count INT NOT NULL DEFAULT 0 CHECK (retry_count >= 0 AND retry_count <= 3),
    -- CF-15 (v14): FK to techcard created on diagnosis confirmed (auto via trigger).
    techcard_id UUID REFERENCES techcards(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Trigger: auto-update updated_at на каждое обновление
CREATE TRIGGER trg_diagnoses_updated_at
    BEFORE UPDATE ON diagnoses
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE INDEX idx_diagnoses_user_id ON diagnoses(user_id);
CREATE INDEX idx_diagnoses_car_id ON diagnoses(car_id);
CREATE INDEX idx_diagnoses_status ON diagnoses(status) WHERE status != 'archived';
CREATE INDEX idx_diagnoses_confirmed ON diagnoses(user_id, created_at DESC)
    WHERE is_confirmed = TRUE;
CREATE INDEX idx_diagnoses_created_at ON diagnoses(created_at DESC);
-- CF-24 (v14): Composite indexes for diagnosis history query patterns
CREATE INDEX idx_diagnoses_user_status ON diagnoses(user_id, status, created_at DESC);
CREATE INDEX idx_diagnoses_techcard ON diagnoses(techcard_id) WHERE techcard_id IS NOT NULL;

-- Check: сумма вероятностей ≤ 1.0
CREATE OR REPLACE FUNCTION check_diagnosis_probabilities()
RETURNS TRIGGER AS $$
BEGIN
    IF jsonb_array_length(NEW.causes) > 0 THEN
        IF (SELECT SUM((elem->>'probability')::float)
            FROM jsonb_array_elements(NEW.causes) AS elem) > 1.0001 THEN
            RAISE EXCEPTION 'Сумма вероятностей в causes не может превышать 1.0';
        END IF;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_check_diagnosis_probabilities
    BEFORE INSERT OR UPDATE ON diagnoses
    FOR EACH ROW
    EXECUTE FUNCTION check_diagnosis_probabilities();

-- CF-13 (v14): Diagnosis state machine DB enforcement — valid transition validation.
-- This trigger prevents application-level state machine bypass via direct DB manipulation.
CREATE OR REPLACE FUNCTION validate_diagnosis_transition()
RETURNS TRIGGER AS $$
BEGIN
    -- pending → analyzing OR failed
    IF OLD.status = 'pending' AND NEW.status NOT IN ('analyzing', 'failed') THEN
        RAISE EXCEPTION 'Invalid transition: pending -> %', NEW.status;
    END IF;

    -- analyzing → complete OR failed
    IF OLD.status = 'analyzing' AND NEW.status NOT IN ('complete', 'failed') THEN
        RAISE EXCEPTION 'Invalid transition: analyzing -> %', NEW.status;
    END IF;

    -- complete → confirmed OR clarified
    IF OLD.status = 'complete' AND NEW.status NOT IN ('confirmed', 'clarified') THEN
        RAISE EXCEPTION 'Invalid transition: complete -> %', NEW.status;
    END IF;

    -- clarified → analyzing (only)
    IF OLD.status = 'clarified' AND NEW.status != 'analyzing' THEN
        RAISE EXCEPTION 'Invalid transition: clarified -> %', NEW.status;
    END IF;

    -- confirmed → archived (only)
    IF OLD.status = 'confirmed' AND NEW.status NOT IN ('archived') THEN
        RAISE EXCEPTION 'Invalid transition: confirmed -> %', NEW.status;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_diagnosis_transition
    BEFORE UPDATE ON diagnoses
    FOR EACH ROW
    WHEN (OLD.status IS DISTINCT FROM NEW.status)
    EXECUTE FUNCTION validate_diagnosis_transition();

-- CF-15 (v14): TechCard auto-creation trigger on diagnosis confirmed.
-- When diagnosis transitions to 'confirmed', automatically create a pending techcard.
CREATE OR REPLACE FUNCTION create_techcard_on_diagnosis_confirmed()
RETURNS TRIGGER AS $$
DECLARE
    v_techcard_id UUID;
BEGIN
    IF NEW.status = 'confirmed' AND NEW.techcard_id IS NULL THEN
        INSERT INTO techcards (user_id, car_id, diagnosis_id, status)
        VALUES (NEW.user_id, NEW.car_id, NEW.id, 'pending')
        RETURNING id INTO v_techcard_id;

        -- Update the diagnosis with the created techcard reference
        UPDATE diagnoses SET techcard_id = v_techcard_id, updated_at = NOW()
        WHERE id = NEW.id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_techcard_on_diagnosis_confirmed
    AFTER UPDATE ON diagnoses
    FOR EACH ROW
    WHEN (NEW.status = 'confirmed')
    EXECUTE FUNCTION create_techcard_on_diagnosis_confirmed();

COMMENT ON TABLE diagnoses IS 'Результаты AI-диагностики';
COMMENT ON COLUMN diagnoses.causes IS 'JSON array: [{"description": "...", "probability": 0.5, "recommended_action": "..."}]';
COMMENT ON COLUMN diagnoses.is_confirmed IS 'Подтверждена ли диагностика пользователем (для state machine)';
COMMENT ON COLUMN diagnoses.status IS 'Статус lifecycle: pending→analyzing→complete→{confirmed|clarified|failed|archived}';
COMMENT ON COLUMN diagnoses.retry_count IS 'Количество retry AI-запроса (max 3)';
COMMENT ON COLUMN diagnoses.updated_at IS 'Обновляется при каждом изменении status или is_confirmed';
COMMENT ON COLUMN diagnoses.techcard_id IS 'CF-15 (v14): FK to created techcard after diagnosis confirmed. Auto-populated by trigger trg_techcard_on_diagnosis_confirmed.';
```

### 2.5 techcards

> **v14 Update (CF-15/26):** Created `techcard_status` ENUM type (previously TEXT CHECK).
> Added `pending` initial status to support auto-creation trigger from confirmed diagnosis.
> CF-15: TechCard lifecycle is separate from Diagnosis lifecycle.

```sql
-- techcard_status ENUM type (CF-26: was TEXT CHECK, now proper ENUM)
CREATE TYPE techcard_status AS ENUM (
    'pending',     -- Auto-created from confirmed diagnosis, not yet generating
    'generating',  -- DOCX generation in progress
    'ready',       -- DOCX available for download
    'failed',      -- Generation error
    'expired',     -- TTL 7 days elapsed (docx_url invalid)
    'downloaded',  -- User downloaded DOCX
    'archived'     -- 30+ days inactive
);

CREATE TABLE techcards (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    car_id UUID NOT NULL REFERENCES cars(id) ON DELETE CASCADE,
    diagnosis_id UUID NOT NULL REFERENCES diagnoses(id) ON DELETE RESTRICT,
    docx_url TEXT NOT NULL DEFAULT '',
    docx_url_expires_at TIMESTAMPTZ NULL,  -- TTL 7 дней с момента готовности
    status techcard_status NOT NULL DEFAULT 'pending',
    download_count INT NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_techcards_user_id ON techcards(user_id);
CREATE INDEX idx_techcards_car_id ON techcards(car_id);
CREATE INDEX idx_techcards_diagnosis_id ON techcards(diagnosis_id);
CREATE INDEX idx_techcards_status ON techcards(status) WHERE status IN ('ready', 'generating', 'pending');

-- Trigger: auto-update updated_at
CREATE TRIGGER trg_techcards_updated_at
    BEFORE UPDATE ON techcards
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

COMMENT ON TABLE techcards IS 'Технологические карты ремонта (DOCX)';
COMMENT ON COLUMN techcards.docx_url IS 'URL для скачивания DOCX. Пустая строка при status=pending/generating.';
COMMENT ON COLUMN techcards.docx_url_expires_at IS 'TTL 7 дней: после этой даты ссылка инвалидируется';
COMMENT ON COLUMN techcards.download_count IS 'Счётчик скачиваний для аналитики (D2.3)';
COMMENT ON COLUMN techcards.status IS 'Лайфцикл техкарты: pending→generating→{ready|failed}→{downloaded|expired}→archived';
```

### 2.6 techcard_parts

```sql
CREATE TABLE techcard_parts (
    techcard_id UUID NOT NULL REFERENCES techcards(id) ON DELETE CASCADE,
    part_id UUID NOT NULL,
    part_name TEXT NOT NULL,
    article TEXT NOT NULL,
    price FLOAT8 NOT NULL CHECK (price >= 0),
    PRIMARY KEY (techcard_id, part_id)
);

CREATE INDEX idx_techcard_parts_part_id ON techcard_parts(part_id);
COMMENT ON TABLE techcard_parts IS 'Запчасти в техкарте (хранит snapshot)';
```

### 2.7 collections

```sql
CREATE TABLE collections (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    car_id UUID NULL REFERENCES cars(id) ON DELETE SET NULL,
    name TEXT NOT NULL CHECK (length(name) <= 200),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_collections_user_id ON collections(user_id);
COMMENT ON TABLE collections IS 'Сохранённые подборки запчастей';
```

### 2.8 collection_parts

```sql
CREATE TABLE collection_parts (
    collection_id UUID NOT NULL REFERENCES collections(id) ON DELETE CASCADE,
    part_id UUID NOT NULL,
    part_name TEXT NOT NULL,
    article TEXT NOT NULL,
    price FLOAT8 NOT NULL CHECK (price >= 0),
    PRIMARY KEY (collection_id, part_id)
);

CREATE INDEX idx_collection_parts_part_id ON collection_parts(part_id);
COMMENT ON TABLE collection_parts IS 'Запчасти в подборке (хранит snapshot)';
```

### 2.9 kb_entries (Knowledge Base)

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE kb_entries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    make TEXT NOT NULL,
    model TEXT NOT NULL,
    year INT NOT NULL CHECK (year BETWEEN 1950 AND 2030),
    status TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'published', 'archived', 'deleted')),
    symptoms JSONB NOT NULL DEFAULT '[]'::jsonb,
    diagnosis TEXT NOT NULL,
    solution TEXT NOT NULL,
    parts_refs JSONB NOT NULL DEFAULT '[]'::jsonb,
    embedding vector(1536) NULL,  -- GigaChat embeddings (model: gigachat:default, 1536 dims)
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Trigger: auto-update updated_at
CREATE TRIGGER trg_kb_entries_updated_at
    BEFORE UPDATE ON kb_entries
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE INDEX idx_kb_entries_make_model ON kb_entries(make, model, year);
CREATE INDEX idx_kb_entries_embedding ON kb_entries USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 100);
COMMENT ON TABLE kb_entries IS 'База знаний: классифицированные кейсы';
COMMENT ON COLUMN kb_entries.embedding IS '1536-мерный вектор от GigaChat (gigachat:default). При смене модели — миграция через ALTER TABLE ALTER COLUMN embedding TYPE vector(new_dim)';
```

### 2.10 diagnosis_kb_refs

```sql
CREATE TABLE diagnosis_kb_refs (
    diagnosis_id UUID NOT NULL REFERENCES diagnoses(id) ON DELETE CASCADE,
    kb_entry_id UUID NOT NULL REFERENCES kb_entries(id) ON DELETE RESTRICT,
    relevance_score FLOAT8 NOT NULL CHECK (relevance_score >= 0.0 AND relevance_score <= 1.0),
    PRIMARY KEY (diagnosis_id, kb_entry_id)
);

CREATE INDEX idx_diag_kb_diag ON diagnosis_kb_refs(diagnosis_id);
CREATE INDEX idx_diag_kb_kb ON diagnosis_kb_refs(kb_entry_id);
COMMENT ON TABLE diagnosis_kb_refs IS 'Связь диагностики с кейсами БЗ (RAG result)';
```

### 2.11 payments

> **v14 Update (CF-28):** Added `amount_snapshot` column for historical payment amount tracking.

```sql
CREATE TABLE payments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NULL REFERENCES users(id) ON DELETE SET NULL,
    amount FLOAT8 NOT NULL CHECK (amount > 0),
    -- CF-28 (v14): Snapshot of amount at payment initiation time.
    -- Server-side validation ensures amount matches service_prices catalog.
    amount_snapshot FLOAT8 NOT NULL CHECK (amount_snapshot > 0),
    currency TEXT NOT NULL DEFAULT 'RUB' CHECK (currency = 'RUB'),
    payment_method TEXT NOT NULL CHECK (payment_method IN ('SBP', 'card', 'wallet')),
    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'processing', 'paid', 'failed', 'refunded')),
    -- CF-14 (v14): VARCHAR instead of UUID to support SBP non-UUID provider IDs.
    transaction_id TEXT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    paid_at TIMESTAMPTZ NULL
);

CREATE INDEX idx_payments_user_id ON payments(user_id);
CREATE INDEX idx_payments_status ON payments(status);
CREATE INDEX idx_payments_created_at ON payments(created_at DESC);
COMMENT ON TABLE payments IS 'Платежи (монетизация для без ЛК)';
COMMENT ON COLUMN payments.amount IS 'Actual paid amount (may differ from snapshot after provider processing)';
COMMENT ON COLUMN payments.amount_snapshot IS 'CF-28 (v14): Amount at payment initiation — immutable historical record for reconciliation.';
```

### 2.12 service_prices (Server-side price validation)

> **Security Fix (v11):** Added for server-side payment amount validation (F-005).

```sql
CREATE TABLE service_prices (
    service_type TEXT PRIMARY KEY CHECK (service_type IN ('diagnosis_without_lk')),
    amount FLOAT8 NOT NULL CHECK (amount > 0),
    currency TEXT NOT NULL DEFAULT 'RUB' CHECK (currency = 'RUB'),
    description TEXT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Seed data — MVP pricing
INSERT INTO service_prices (service_type, amount, currency, description) VALUES
    ('diagnosis_without_lk', 500.00, 'RUB', 'AI diagnosis for anonymous users (without login)');

COMMENT ON TABLE service_prices IS 'Service price catalog — server-side validation for payments';
COMMENT ON COLUMN service_prices.service_type IS 'Service identifier, matches PaymentRequest.service_type';
COMMENT ON COLUMN service_prices.amount IS 'Price in RUB — backend validates payment.amount against this';
```

### 2.13 audit_log

```sql
CREATE TABLE audit_log (
    id BIGINT PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    entity_type TEXT NOT NULL,
    entity_id UUID NOT NULL,
    action TEXT NOT NULL CHECK (action IN ('create', 'update', 'delete', 'read')),
    actor_id UUID NULL,  -- user_id or system
    metadata JSONB NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_audit_log_entity ON audit_log(entity_type, entity_id);
CREATE INDEX idx_audit_log_actor ON audit_log(actor_id);
CREATE INDEX idx_audit_log_created ON audit_log(created_at DESC);
COMMENT ON TABLE audit_log IS 'Аудит действий пользователей';
```

### 2.13 payments (idempotency support)

```sql
-- Добавляем idempotency_key для предотвращения дублирования платежей
ALTER TABLE payments ADD COLUMN idempotency_key TEXT NULL;
CREATE UNIQUE INDEX idx_payments_idempotency_key ON payments(idempotency_key) WHERE idempotency_key IS NOT NULL;
COMMENT ON COLUMN payments.idempotency_key IS 'Ключ идемпотентности: гарантирует, что двойной нажатие кнопки оплаты не создаст два платежа';
```

---

## 3. Индексы — Итоговая сводка

| Таблица | Индекс | Тип | Назначение |
|---------|--------|-----|------------|
| `users` | `phone_index` | B-tree, UNIQUE | Поиск/уникальность по E.164 (152-ФЗ) |
| `users` | `phone_trgm` | GIN, pg_trgm | Partial-match поиск по E.164 (опционально, зависит от need) |
| `auth_sessions` | `user_id` | B-tree | Сессии пользователя |
| `auth_sessions` | `status` | B-tree | Фильтрация по статусу |
| `auth_sessions` | `expires_at` | B-tree, partial | Поиск неистёкших сессий |
| `cars` | `user_id` | B-tree | Автомобили пользователя |
| `cars` | `make_model` | B-tree | Поиск по каталогу |
| `cars` | `vin_unique_vin` | B-tree, partial | Уникальность VIN |
| `cars` | `vin_unique_no_vin` | B-tree, partial | Уникальность без VIN |
| `diagnoses` | `user_id` | B-tree | История пользователя |
| `diagnoses` | `car_id` | B-tree | Диагностки авто |
| `diagnoses` | `created_at DESC` | B-tree | Сортировка по дате |
| `techcards` | `user_id` | B-tree | Техкарты пользователя |
| `techcards` | `car_id` | B-tree | Техкарты авто |
| `techcards` | `diagnosis_id` | B-tree | Связь с диагностикой |
| `techcards` | `status` | B-tree, partial | Готовые техкарты |
| `techcard_parts` | `part_id` | B-tree | Поиск по запчасти |
| `collections` | `user_id` | B-tree | Подборки пользователя |
| `collection_parts` | `part_id` | B-tree | Поиск по запчасти |
| `kb_entries` | `make_model_year` | B-tree | Фильтрация по авто |
| `kb_entries` | `embedding` | IVFFLAT, cosine | Семантический поиск |
| `diagnosis_kb_refs` | `diagnosis_id` | B-tree | Связь диагностика→БЗ |
| `diagnosis_kb_refs` | `kb_entry_id` | B-tree | Связь БЗ→диагностика |
| `payments` | `user_id` | B-tree | Платежи пользователя |
| `payments` | `status` | B-tree | Статусы платежей |
| `payments` | `created_at DESC` | B-tree | Сортировка |
| `audit_log` | `entity` | B-tree | Поиск по сущности |
| `audit_log` | `actor_id` | B-tree | Аудит по пользователю |
| `audit_log` | `created_at DESC` | B-tree | Сортировка |

### pgvector indexing strategy

```sql
-- Для 1536-мерных векторов:
-- < 10K записей: HNSW (accurate)
-- 10K-100K записей: IVFFlat (balanced)
-- > 100K записей: HNSW (accurate)

-- Для MVP (~500 кейсов): IVFFlat с 100 списками
CREATE INDEX idx_kb_entries_embedding ON kb_entries
    USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);

-- Для будущих 1000+ кейсов:
-- ALTER INDEX idx_kb_entries_embedding SET (lists = 200);
```

### pgvector migration plan (CF-19, v14)

> **Problem:** If embedding model changes (e.g., GigaChat updates from 1536 to 3072 dims),
> the existing IVFFlat index becomes invalid. Requires careful migration to avoid downtime.

**Migration procedure for vector dimension change:**

```sql
-- Step 1: Create new vector column with new dimension
ALTER TABLE kb_entries ADD COLUMN embedding_new vector(3072) NULL;

-- Step 2: Create new index on new column (builds without blocking reads)
CREATE INDEX idx_kb_entries_embedding_new ON kb_entries
    USING ivfflat (embedding_new vector_cosine_ops) WITH (lists = 200);

-- Step 3: Backfill data — regenerate embeddings from source
-- This is a long-running operation; run via migration script with batching
-- Example batch update (run in transactions):
-- UPDATE kb_entries SET embedding_new = (SELECT regenerate_embedding(text_column))
-- WHERE embedding_new IS NULL;

-- Step 4: Switch column atomically (via Alembic migration)
-- Option A (zero downtime): Rename columns
ALTER TABLE kb_entries RENAME COLUMN embedding TO embedding_old;
ALTER TABLE kb_entries RENAME COLUMN embedding_new TO embedding;

-- Option B (quick downtime): ALTER COLUMN TYPE
-- ALTER TABLE kb_entries ALTER COLUMN embedding TYPE vector(3072);
-- (This locks the table — only for maintenance windows)

-- Step 5: Drop old index and column (after verification)
DROP INDEX idx_kb_entries_embedding_old;
ALTER TABLE kb_entries DROP COLUMN embedding_old;

-- Step 6: Update API contract — new embedding dimension
-- Update 04-Integration-Specs.md §1.2: EmbeddingResponse.embedding = List[float] (3072 dims)
```

**Rollback plan:**
```sql
-- If migration fails: revert column names
ALTER TABLE kb_entries RENAME COLUMN embedding TO embedding_new;
ALTER TABLE kb_entries RENAME COLUMN embedding_old TO embedding;
ALTER TABLE kb_entries DROP COLUMN embedding_new;
```

**Alembic migration file:** `M010_pgvector_dimension_migration.py`
- `upgrade()`: Run steps 1-4 in a transaction
- `downgrade()`: Revert column names, drop new index

---

## 4. JSON Schemas для API

### Diagnosis Causes (stored in diagnoses.causes)

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "array",
  "items": {
    "type": "object",
    "required": ["description", "probability"],
    "properties": {
      "description": {
        "type": "string",
        "description": "Описание вероятной причины",
        "minLength": 5,
        "maxLength": 500
      },
      "probability": {
        "type": "number",
        "minimum": 0.0,
        "maximum": 1.0,
        "description": "Вероятность (сумма по всем причинам ≤ 1.0)"
      },
      "recommended_action": {
        "type": "string",
        "description": "Рекомендуемое действие",
        "maxLength": 1000
      }
    }
  },
  "minItems": 1,
  "description": "Список вероятных причин неисправности"
}
```

### KB Entry Symptoms (stored in kb_entries.symptoms)

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "array",
  "items": {
    "type": "string",
    "minLength": 1,
    "maxLength": 200
  },
  "minItems": 1,
  "maxItems": 10,
  "description": "Список симптомов"
}
```

### KB Entry Parts (stored in kb_entries.parts_refs)

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "array",
  "items": {
    "type": "string",
    "format": "uuid"
  },
  "description": "IDs связанных запчастей"
}
```

### Audit Log Metadata

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "description": "Метаданные аудита",
  "properties": {
    "old_values": { "type": "object" },
    "new_values": { "type": "object" },
    "ip_address": { "type": "string", "format": "ipv4" },
    "user_agent": { "type": "string" }
  }
}
```

---

## 5. Constraints и Integrity

### Foreign Key Policies

| Родитель | Ребёнок | ON DELETE | ON UPDATE | Причина |
|----------|---------|-----------|-----------|---------|
| users | cars | CASCADE | — | Без пользователя → нет авто |
| users | diagnoses | CASCADE | — | Без пользователя → нет диагностик |
| users | techcards | CASCADE | — | Без пользователя → нет техкарт |
| users | collections | CASCADE | — | Без пользователя → нет подборок |
| users | auth_sessions | CASCADE | — | Без пользователя → нет сессий |
| users | payments | SET NULL | — | Без пользователя → платежи сохраняются |
| cars | diagnoses | CASCADE | — | Без авто → нет диагностик |
| cars | techcards | CASCADE | — | Без авто → нет техкарт |
| diagnoses | techcards | RESTRICT | — | Техкарта не должна висеть без диагностики |
| techcards | techcard_parts | CASCADE | — | Без техкарты → нет деталей |
| collections | collection_parts | CASCADE | — | Без подборки → нет деталей |
| kb_entries | diagnosis_kb_refs | RESTRICT | — | Кейс БЗ не удалять при связи |

### Check Constraints Summary

| Таблица | Column | Constraint |
|---------|--------|------------|
| users | phone_encrypted | pgcrypto AES-256 encrypted |
| users | phone_index | UNIQUE, E.164 format |
| cars | year | 1950–2030 |
| cars | vin_encrypted | pgcrypto AES-256 encrypted (NULL allowed) |
| cars | body_type | enum constraint |
| diagnoses | query | 10–2000 chars |
| diagnoses | causes | JSON array, min 1 item |
| diagnoses | confidence | 0.0–1.0 |
| diagnoses | is_confirmed | boolean, default FALSE |
| diagnoses | status | ENUM: pending/analyzing/complete/confirmed/clarified/failed/archived |
| diagnoses | retry_count | 0–3 |
| techcards | status | ENUM: pending/generating/ready/failed/expired/downloaded/archived |
| techcard_parts | price | >= 0 |
| collection_parts | price | >= 0 |
| kb_entries | year | 1950–2030 |
| kb_entries | status | enum: draft/published/archived/deleted |
| payments | amount | > 0 |
| payments | amount_snapshot | > 0 (immutable historical record) |
| payments | status | enum: pending/processing/paid/failed/refunded |
| payments | currency | = 'RUB' |
| service_prices | service_type | PRIMARY KEY, enum constraint |
| service_prices | amount | > 0 (server-side validation reference) |
| auth_sessions | status | enum: active/revoked/expired |

### DB-Level Triggers (v14)

| Trigger | Table | Type | Purpose |
|---------|-------|------|---------|
| `trg_users_updated_at` | users | BEFORE UPDATE | Auto-update timestamp |
| `trg_diagnoses_updated_at` | diagnoses | BEFORE UPDATE | Auto-update timestamp |
| `trg_check_diagnosis_probabilities` | diagnoses | BEFORE INSERT/UPDATE | Validate probability sum ≤ 1.0 |
| **`trg_diagnosis_transition`** | diagnoses | BEFORE UPDATE | **CF-13: Enforce valid state transitions** |
| **`trg_techcard_on_diagnosis_confirmed`** | diagnoses | AFTER UPDATE | **CF-15: Auto-create pending techcard** |
| `trg_techcards_updated_at` | techcards | BEFORE UPDATE | Auto-update timestamp |
| `trg_kb_entries_updated_at` | kb_entries | BEFORE UPDATE | Auto-update timestamp |

---

## 6. Alembic Migration Plan

| # | Файл | Описание | Фазы |
|---|------|----------|------|
| M001 | `add_users.py` | users, auth_sessions, first_login_at, updated_at trigger | Sprint 1 |
| M002 | `add_cars.py` | cars, partial unique indexes (VIN vs no-VIN) | Sprint 1 |
| M003 | `add_diagnoses.py` | diagnoses, causes JSONB, retry_count, probability trigger | Sprint 2 |
| M004 | `add_kb_extension.py` | pgvector extension, kb_entries, update trigger | Sprint 2 |
| M005 | `add_techcards.py` | techcards (ENUM status), techcard_parts, docx_url_expires_at, download_count | Sprint 3 |
| M006 | `add_collections.py` | collections, collection_parts | Sprint 3 |
| M007 | `add_payments.py` | payments, idempotency_key, amount_snapshot, partial unique index | Sprint 5 |
| M008 | `add_kb_refs.py` | diagnosis_kb_refs (RAG) | Sprint 4 |
| M009 | `add_audit_log.py` | audit_log | Sprint 6 |
| M010 | `pgvector_dimension_migration.py` | CF-19: vector dimension change procedure (see § pgvector migration plan) | Sprint 9+ |
| M011 | `diagnosis_state_enforcement.py` | CF-13: trg_diagnosis_transition trigger, techcard_id FK. CF-25: argon2id CHECK flexible. | Sprint 0 |
| M012 | `techcard_enum_migration.py` | CF-15/26: techcard_status ENUM, pending status, trg_techcard_on_diagnosis_confirmed | Sprint 0 |

### Migration strategy

- **Reversible:** Каждая миграция содержит `upgrade()` и `downgrade()`
- **Data-safe:** DDL без lock (CONCURRENTLY для индексов в prod)
- **Idempotent:** `IF NOT EXISTS` для extension, tables check

```python
# Пример M004 — pgvector extension
def upgrade():
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.create_table(...)
    op.create_index(...)

def downgrade():
    op.drop_index(...)
    op.drop_table(...)
    # Extension не удаляем — может использоваться другими таблицами
```

---

## 7. Data Persistence Architecture (v14.2 — NEW)

> **v14.2 Update (CF-PERSIST-01):** All routers must use real database queries via `DatabaseManager`.
> In-memory data stores (mock-first during development) are NOT acceptable for production.

### Architecture Pattern

```
┌─────────────────────────────────────────────────┐
│                  API Router                      │
│  (parts.py, techcards.py, billing.py, etc.)     │
├─────────────────────────────────────────────────┤
│                  Service Layer                   │
│  (service methods with DB queries)              │
├─────────────────────────────────────────────────┤
│              DatabaseManager (singleton)         │
│  (asyncpg connection pool, DI-injected)         │
├─────────────────────────────────────────────────┤
│            PostgreSQL 15 (pgvector + pgcrypto)   │
└─────────────────────────────────────────────────┘
```

### Required State (v14.2)

| Router | Data Store | Implementation |
|--------|-----------|----------------|
| `parts.py` | `parts` table (m015) | `SELECT ... FROM parts WHERE ...` |
| `techcards.py` | `techcards` + `techcard_parts` tables | `SELECT ... FROM techcards JOIN techcard_parts ...` |
| `billing.py` | `payments` table (m007) | `SELECT ... FROM payments WHERE user_id = ...` |
| `collections.py` | `collections` + `collection_parts` tables (m005) | `SELECT ... FROM collections WHERE user_id = ...` |
| `kb_entries.py` | `kb_entries` table (m006) | `SELECT ... FROM kb_entries WHERE ...` |

### Migration Steps

1. **Phase 1:** Remove in-memory dicts, add `DatabaseManager` dependency to each router
2. **Phase 2:** Implement CRUD operations using `DatabaseManager.execute()`
3. **Phase 3:** Add integration tests (no more mock-first for these routers)

**Root Cause:** CCR-01 TD-14 — 5 routers use in-memory dicts → data loss on restart.
**Document Change Log:** `07-Architecture-Change-Log-v14.2.md` §3.2

---

**Document Version:** 3.2 (v14.2) — 2026-10-21

### Technical Debt

| Item | Priority | Notes |
|------|----------|-------|
| `audit_log` партиционирование | Low (Sprint 8+) | При > 1M записей |
| PG TDE / pgcrypto | Medium (Sprint 6) | `PG TDE` доступен только в SberPG Enterprise. Для OSS PG — `pgcrypto` для sensitive columns |
| `kb_entries` vector dimension | Low (Sprint 9+) | При смене GigaChat модели → `ALTER TABLE kb_entries ALTER COLUMN embedding TYPE vector(new_dim)` |
| `diagnoses.archived` статус | Medium (Sprint 7) | Добавить `archived_at` и cron job для archival (30 дней) |

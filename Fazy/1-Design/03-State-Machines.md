# State Machines — АвтоКулибин (DTSNSSUM)

**Дата:** 2026-09-28
**Версия:** 1.1 (v14)  # TechCard ENUM (CF-15/26), diagnosis transition trigger (CF-13), techcard auto-creation
**Owner:** Architect Agent (Phase 1.3)

---

## Содержание

1. [User Lifecycle](#1-user-lifecycle)
2. [Diagnosis Lifecycle](#2-diagnosis-lifecycle)
3. [Payment Lifecycle](#3-payment-lifecycle)
4. [TechCard Lifecycle](#4-techcard-lifecycle)
5. [Auth Session Lifecycle](#5-auth-session-lifecycle)
6. [KbEntry Lifecycle](#6-kbentry-lifecycle)
7. [Cross-State Transitions](#7-cross-state-transitions)

---

## 1. User Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Pending : Registration requested
    
    Pending --> Verified : SMS code verified, user created
    Pending --> [*] : Verification expired (5 min) — no user created
    
    Verified --> Active : First login (first_login_at = NOW())
    Verified --> Archived : first_login_at is null after 24h — cleanup job
    
    Active --> Locked : 5 failed auth attempts
    Active --> Suspended : Admin action
    
    Locked --> Active : Password reset via SMS
    Locked --> Suspended : Admin review
    
    Suspended --> Active : Admin reinstated
    Suspended --> [*] : Account deletion
    
    note right of Pending
        Пользователь ввёл номер
        SMS код отправлен
        TTL: 5 минут
        user НЕ создан на этом этапе
    end note
    
    note right of Archived
        "Зомби-аккаунт" cleanup
        first_login_at IS NULL
        Создан > 24h назад
    end note
    
    note right of Locked
        Блокировка после 5
        неудачных попыток
        Разблокировка через SMS
    end note
    
    note right of Suspended
        Ручная модерация админом
        Требуется эскалация
    end note
```

### Переходы

| Состояние 1 | Переход | Состояние 2 | Триггер | Действие |
|-------------|---------|-------------|---------|----------|
| `[*]` | → | Pending | `POST /auth/sms/request` | Генерация SMS-кода, создание auth_session, user НЕ создаётся |
| Pending | → | Verified | `POST /auth/sms/verify` (код верен) | Создание user, phone verified |
| Pending | → | `[*]` | TTL истёк (5 мин) | Удаление auth_session, user НЕ был создан |
| Verified | → | Active | Первый successful login | Установка first_login_at = NOW() |
| Verified | → | Archived | 24h без login | Cleanup job удаляет user |
| Verified | → | Locked | 5 failed auth attempts | Блокировка, запрет login до SMS |
| Active | → | Locked | 5 failed auth attempts | Блокировка, уведомление на email/SMS |
| Active | → | Suspended | Admin action | Ручная блокировка |
| Locked | → | Active | SMS reset (код верен) | Разблокировка, сброс failed_attempts |
| Locked | → | Suspended | Admin review | Ручная эскалация |
| Suspended | → | Active | Admin reinstated | Восстановление |
| Suspended | → | `[*]` | Account deletion | soft delete, purge PII |

### Бизнес-правила

- **TTL SMS-кода:** 5 минут (auth_sessions.expires_at)
- **Max failed attempts:** 5 (блокируется на 30 минут автоматически)
- **Password policy:** min 8 chars, 1 upper, 1 lower, 1 digit, 1 special
- **Biometric:** FaceID/TouchID (iOS), Fingerprint (Android) — опционально
- **Zombie cleanup cron:** `DELETE FROM users WHERE first_login_at IS NULL AND created_at < NOW() - INTERVAL '24 hours'`

### Data model support

- `users.first_login_at TIMESTAMPTZ NULL` — **добавлено в Data Model v2**
- `users.updated_at TIMESTAMPTZ` с trigger `trg_users_updated_at` — **добавлено в Data Model v2**

---

## 2. Diagnosis Lifecycle

> **v3 Update:** Added `status` ENUM and `is_confirmed` BOOLEAN to diagnoses table.
> The state machine is now fully supported by the data model.

```mermaid
stateDiagram-v2
    [*] --> Pending : POST /diagnose

    Pending --> Analyzing : AI processing started

    Analyzing --> Complete : Diagnosis ready
    Analyzing --> Failed : AI error / timeout

    Complete --> Confirmed : User accepts (POST /diagnose/{id}/confirm)
    Complete --> Clarified : User asks follow-up

    Clarified --> Analyzing : Follow-up response ready

    Confirmed --> TechCardReady : TechCard generated
    Confirmed --> PartsReady : Parts selected
    Confirmed --> Archived : After 30 days of inactivity

    TechCardReady --> Archived : User satisfied
    PartsReady --> Archived : User satisfied

    Failed --> Pending : Retry (retry_count < 3)
    Failed --> Failed : Retry count >= 3

    note right of Pending
        Запрос принят,
        статус='pending'
        Ожидание AI response
        is_confirmed=FALSE
    end note

    note right of Analyzing
        GigaChat processing
        статус='analyzing'
        Streaming response
        Timeout: 30s
    end note

    note right of Complete
        AI response ready
        статус='complete'
        is_confirmed=FALSE
        Пользователь видит результат
    end note

    note right of Confirmed
        Пользователь
        подтвердил диагноз
        статус='confirmed'
        is_confirmed=TRUE
        Может скачать техкарту
    end note

    note right of Clarified
        Follow-up round
        статус='clarified'
        is_confirmed=FALSE
        Back to Analyzing
    end note

    note right of Failed
        AI error / timeout
        статус='failed'
        Авто-retry max 3
        retry_count > 3 → final
    end note

    note right of Archived
        30 дней без активности
        статус='archived'
        Скрыт из основного UI
        Сохранён для истории
    end note
```

### Переходы

| Состояние 1 | Переход | Состояние 2 | DB UPDATE | Триггер | Действие |
|-------------|---------|-------------|-----------|---------|----------|
| `[*]` | → | `pending` | `INSERT diagnoses (status='pending', is_confirmed=FALSE, retry_count=0)` | `POST /diagnose` | Создание записи, возврат pending |
| `pending` | → | `analyzing` | `UPDATE diagnoses SET status='analyzing' WHERE id=? AND status='pending'` | Backend started AI call | Старт GigaChat, streaming |
| `analyzing` | → | `complete` | `UPDATE diagnoses SET status='complete', causes=?, confidence=?, needs_stc=? WHERE id=? AND status='analyzing'` | AI response ready | Сохранение causes, confidence |
| `analyzing` | → | `failed` | `UPDATE diagnoses SET status='failed', retry_count=retry_count+1 WHERE id=? AND status='analyzing'` | Error/timeout | Логирование, increment retry_count |
| `complete` | → | `confirmed` | `UPDATE diagnoses SET status='confirmed', is_confirmed=TRUE, updated_at=NOW() WHERE id=? AND status='complete'` | `POST /diagnose/{id}/confirm` | Фиксация результата |
| `complete` | → | `clarified` | `UPDATE diagnoses SET status='clarified' WHERE id=? AND status='complete'` | User follow-up | Сохранение диалога, back to Analyzing |
| `clarified` | → | `analyzing` | `UPDATE diagnoses SET status='analyzing' WHERE id=? AND status='clarified'` | Follow-up response ready | Перезапуск AI |
| `confirmed` | → | `techcard_ready` | No state change | `POST /techcards` | Генерация DOCX |
| `confirmed` | → | `parts_ready` | No state change | Parts saved | Сохранение подборки |
| `confirmed` | → | `archived` | `UPDATE diagnoses SET status='archived', updated_at=NOW() WHERE id=? AND status='confirmed'` | Cron: 30d inactive | Архивация |
| `failed` | → | `pending` | `UPDATE diagnoses SET status='pending' WHERE id=? AND status='failed' AND retry_count < 3` | Retry (retry_count < 3) | Перезапуск AI call |
| `failed` | → | `failed` | `UPDATE diagnoses SET status='failed' WHERE id=? AND status='failed' AND retry_count >= 3` | Retry count ≥ 3 | Финальная ошибка, notification |
| `archived` | → | `[*]` | Row retained, status='archived' | Data retention policy | 2 years retention |

### Data model support (v3)

- `diagnoses.status diagnosis_status` — **ENUM: pending/analyzing/complete/confirmed/clarified/failed/archived** ✅
- `diagnoses.is_confirmed BOOLEAN DEFAULT FALSE` — **user confirmation flag** ✅
- `diagnoses.updated_at TIMESTAMPTZ` — **auto-updated on status/is_confirmed changes** ✅
- `idx_diagnoses_status` — **partial index on non-archived diagnoses** ✅
- `idx_diagnoses_confirmed` — **index on user_id WHERE is_confirmed=TRUE** ✅
- `trg_diagnoses_updated_at` — **auto-update trigger** ✅
- `trg_check_diagnosis_probabilities` — **sum of probabilities ≤ 1.0** ✅

### Бизнес-правила

- **Confidence threshold:** < 0.7 → needs_stc = true, "Рекомендуется СТО"
- **Max follow-up rounds:** 3 (clarified → analyzing, tracked by retry_count)
- **AI timeout:** 30s (streaming), retry max 3 (retry_count ≤ 3)
- **Archival:** Через 30 дней без активности → archived (cron job)
- **Data retention:** Diagnoses хранятся 2 года, потом архивируются
- **State guard:** Каждый UPDATE проверяет разрешённый переход (application-level)

---

## 3. Payment Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Pending : POST /billing/payments {idempotency_key}
    
    Pending --> Processing : Payment initiated
    
    Processing --> Paid : Webhook {event: paid}
    Processing --> Failed : Webhook {event: failed}
    Processing --> Pending : Timeout (30s)
    
    Paid --> Refunded : Refund request
    
    Failed --> Pending : Retry (attempts < 2)
    Failed --> [*] : Max retries exceeded
    
    Refunded --> [*] : Refund processed
    
    note right of Pending
        Платёж создан,
        ожидание инициации
        idempotency_key для защиты
        от дублирования
    end note
    
    note right of Processing
        Интеграция с
        платёжной системой
        (SBP / card / wallet)
        Async webhook callback
    end note
    
    note right of Paid
        Платёж успешен
        Доступ к услуге
    end note
    
    note right of Failed
        Оплата отклонена
        Авто-retry max 2
    end note
    
    note right of Refunded
        Возврат средств
        Отмена доступа
    end note
```

### Переходы

| Состояние 1 | Переход | Состояние 2 | Триггер | Действие |
|-------------|---------|-------------|---------|----------|
| `[*]` | → | Pending | `POST /billing/payments` | Создание payment record, amount, method, idempotency_key |
| Pending | → | Processing | Payment initiated | Вызов payment gateway, start 30s timeout |
| Processing | → | Paid | Webhook {event: paid} | Обновление status, paid_at, transaction_id |
| Processing | → | Failed | Webhook {event: failed} | Логирование, attempt++ |
| Processing | → | Pending | Gateway timeout (30s) | Retry или final fail |
| Paid | → | Refunded | Refund request | Вызов refund API, status=refunded |
| Failed | → | Pending | Retry (attempts < 2) | Повторная инициация |
| Failed | → | `[*]` | Max retries | Финальный fail, notification |
| Refunded | → | `[*]` | Refund processed | Возврат средств, отмена доступа |

### Бизнес-правила

- **Payment methods:** SBP, card, wallet (эволюционирует)
- **Timeout:** 30s на ответ payment gateway
- **Max retries:** 2 автоповтора
- **Currency:** RUB (фиксировано)
- **Idempotency:** `idempotency_key` UNIQUE constraint — защита от дублирования
- **Refund:** Manual через admin API, audit_log создан
- **Audit:** Каждый переход логируется в audit_log

### Data model support

- `payments.idempotency_key TEXT UNIQUE` — **добавлено в Data Model v2**
- Webhook endpoint: `POST /api/v1/billing/webhooks/{provider}` — async callback

---

## 4. TechCard Lifecycle

> **v6 Update:** Added `downloaded` to status enum. State machine now fully supported by DB CHECK constraint.
> **v14 Update (CF-15/26):** Created `techcard_status` ENUM type. Added `pending` initial status.
> TechCard lifecycle is now separate from Diagnosis lifecycle.

```mermaid
stateDiagram-v2
    [*] --> Pending : Diagnosis confirmed (auto via trigger)
    Pending --> Generating : POST /techcards/generate (async)
    Pending --> Failed : Generation error

    Generating --> Ready : DOCX generated, expires_at = NOW() + 7d
    Generating --> Failed : Generation error

    Ready --> Downloaded : User downloads (status='downloaded', download_count++)
    Ready --> Expired : TTL 7 days (docx_url_expires_at < NOW())

    Downloaded --> Archived : After 30 days
    Expired --> Archived : Cleanup

    note right of Pending
        Auto-created by trigger
        trg_techcard_on_diagnosis_confirmed
        TechCard exists but not yet generating
    end note

    note right of Generating
        DOCX generation
        Report Designer integration
        Max time: 5s
    end note

    note right of Ready
        DOCX доступен
        Скачивание по ссылке
        TTL: 7 дней (docx_url_expires_at)
    end note

    note right of Downloaded
        DOCX скачан
        download_count > 0
        status='downloaded'
        Приложение может шерить
    end note

    note right of Expired
        Ссылка на DOCX
        инвалидирована
        docx_url_expires_at < NOW()
    end note

    note right of Archived
        30 дней без активности
        status='archived'
        Сохранён для истории
    end note
```

### Переходы

| Состояние 1 | Переход | Состояние 2 | DB UPDATE | Триггер | Действие |
|-------------|---------|-------------|-----------|---------|----------|
| `[*]` | → | `pending` | `INSERT techcards (status='pending', docx_url='')` | **Auto via trigger** `trg_techcard_on_diagnosis_confirmed` | Diagnosis confirmed → TechCard created |
| `pending` | → | `generating` | `UPDATE techcards SET status='generating' WHERE id=?` | `POST /techcards/generate` | Async DOCX generation |
| `pending` | → | `failed` | `UPDATE techcards SET status='failed' WHERE id=?` | Generation error | TechCard creation failed |
| `generating` | → | `ready` | `UPDATE techcards SET status='ready', docx_url=?, docx_url_expires_at=NOW()+7d WHERE id=?` | DOCX generated | Сохранение ссылки |
| `generating` | → | `failed` | `UPDATE techcards SET status='failed' WHERE id=?` | Generation error | Логирование |
| `ready` | → | `downloaded` | `UPDATE techcards SET status='downloaded', download_count=download_count+1, updated_at=NOW() WHERE id=?` | GET /techcards/{id}/download | Скачивание |
| `ready` | → | `expired` | `UPDATE techcards SET status='expired' WHERE docx_url_expires_at < NOW() AND status IN ('ready', 'downloaded')` | Cron job | Инвалидация ссылки |
| `downloaded` | → | `expired` | `UPDATE techcards SET status='expired' WHERE docx_url_expires_at < NOW()` | Cron job | Инвалидация ссылки |
| `downloaded` | → | `archived` | `UPDATE techcards SET status='archived', updated_at=NOW() WHERE id=?` | Cron: 30d inactive | Архивация |
| `expired` | → | `archived` | `UPDATE techcards SET status='archived', updated_at=NOW() WHERE id=?` | Cron cleanup | Удаление файлов |

### Бизнес-правила

- **Generation time:** ≤ 5 seconds (DOCX template)
- **DOCX TTL:** 7 дней после генерации (docx_url_expires_at)
- **Download tracking:** download_count++ при каждом скачивании
- **Downloaded state:** application-level concept, stored in DB as `status='downloaded'`
- **Archived state:** `status='archived'` — added in v7 to support `downloaded → archived` and `expired → archived` transitions
- **Cron job:** `UPDATE techcards SET status='expired' WHERE docx_url_expires_at < NOW() AND status IN ('ready', 'downloaded')`

### Data model support (v7)

- `techcards.status TEXT CHECK (status IN ('generating', 'ready', 'failed', 'expired', 'downloaded', 'archived'))` — **added 'archived' in v7** ✅
- `techcards.download_count INT DEFAULT 0` — **tracking downloads** ✅
- `techcards.updated_at TIMESTAMPTZ` с trigger — **обновляется при смене статуса** ✅
- `idx_techcards_status` — **partial index WHERE status = 'ready'** ✅

---

## 5. Auth Session Lifecycle

> **v5 Update:** Replaced `is_revoked` boolean with `status` ENUM (active/revoked/expired). Full lifecycle tracking via DB ENUM type.

```mermaid
stateDiagram-v2
    [*] --> Active : POST /auth/sms/verify or /oauth

    Active --> Revoked : User logout / manual revoke
    Active --> Expired : TTL expired (30d)

    Revoked --> Cleanup : Cleanup job runs
    Expired --> Cleanup : Cleanup job runs

    Cleanup --> [*] : Record purged

    note right of Active
        Refresh token активен
        статус='active'
        TTL: 30 дней
        Device info stored
    end note

    note right of Revoked
        User logout
        or admin revokes
        статус='revoked'
    end note

    note right of Expired
        TTL истёк
        Автоматическая очистка
        статус='expired'
    end note

    note right of Cleanup
        Cron job удаляет
        записи старше 30d
    end note
```

### Переходы

| Состояние 1 | Переход | Состояние 2 | DB UPDATE | Триггер | Действие |
|-------------|---------|-------------|-----------|---------|----------|
| `[*]` | → | `active` | `INSERT auth_sessions (status='active', refresh_token=hash(...))` | Successful auth | Создание сессии, hash refresh_token |
| `active` | → | `revoked` | `UPDATE auth_sessions SET status='revoked' WHERE id=?` | Logout / Admin | Mark session as revoked |
| `active` | → | `expired` | `UPDATE auth_sessions SET status='expired' WHERE expires_at < NOW()` | TTL (30 days) — cron job | Mark as expired |
| `revoked` | → | `cleanup` | No state change | Cleanup cron | Пометка на удаление |
| `expired` | → | `cleanup` | No state change | Cleanup cron | Пометка на удаление |

### Data model support (v5)

- `auth_sessions.status auth_session_status` — **ENUM: active/revoked/expired** ✅
- `idx_auth_sessions_status` — **B-tree index on status column** ✅
- `idx_auth_sessions_expires_at` — **partial index WHERE status = 'active'** ✅

### Бизнес-правила

- **Refresh TTL:** 30 дней
- **Access TTL:** 2 часа
- **Max sessions per user:** 5 ( oldest revoked on 6th )
- **Rotation:** При refresh → old token revoked, new issued
- **Device info:** Сохраняется (user_agent, ip_address, platform)

---

## 6. KbEntry Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Draft : Admin creates
    
    Draft --> Published : Admin publishes
    Draft --> Deleted : Admin soft-deletes
    
    Published --> Updated : Admin modifies
    Published --> Archived : Auto-archive (1 year old + no updates)
    
    Updated --> Published : Re-publish after edit
    
    Archived --> Published : Re-activate by admin
    Archived --> Deleted : Purge old data (180 days after archive)
    
    note right of Draft
        Черновик кейса
        Не доступен для RAG
    end note
    
    note right of Published
        Доступен для
        семантического поиска
        embedding индексирован
    end note
    
    note right of Archived
        Старше 1 года
        Без обновлений
        Отключён от RAG
    end note
    
    note right of Deleted
        Soft delete (status='deleted')
        Не удаляется физически
        Доступен для восстановления 30 дней
    end note
```

### Переходы

| Состояние 1 | Переход | Состояние 2 | Триггер | Действие |
|-------------|---------|-------------|---------|----------|
| `[*]` | → | Draft | Admin creates | Создание KB entry, vector=NULL |
| Draft | → | Published | Admin publishes | Генерация embedding, indexing |
| Draft | → | Deleted | Admin soft-deletes | status='deleted', embedding=NULL |
| Published | → | Updated | Admin modifies | Обновление, регенерация embedding |
| Published | → | Archived | 1 year + no update | Auto-archive, status='archived' |
| Updated | → | Published | Admin re-publish | Активация, обновление embedding |
| Archived | → | Published | Admin re-activate | Reactivation, status='published' |
| Archived | → | Deleted | Purge (180 days) | Hard delete |

### Бизнес-правила

- **RAG index:** Только для Published entries
- **Embedding:** 1536-мерный вектор от GigaChat
- **Archival:** 1 год без обновлений
- **Vector index:** IVFFlat, lists=100
- **Search threshold:** relevance_score ≥ 0.7
- **Soft delete:** status='deleted' вместо физического удаления (30d TTL)
- **Cron job:** `UPDATE kb_entries SET status='deleted' WHERE status='published' AND updated_at < NOW() - INTERVAL '1 year'`

### Data model support

- `kb_entries.status TEXT CHECK (status IN ('draft', 'published', 'archived', 'deleted'))` — **добавлено в Data Model v2**
- `kb_entries.updated_at TIMESTAMPTZ` с trigger — **добавлено в Data Model v2**

---

## 7. Cross-State Transitions

### Связи между state machines

```mermaid
graph LR
    A[User: Verified] -->|Создаёт| B[Diagnosis: Pending]
    B -->|Confidence ≥ 0.7| C[Diagnosis: Confirmed]
    C -->|Генерирует| D[TechCard: Generating]
    D -->|Ready| E[TechCard: Ready]
    E -->|Downloaded| F[TechCard: Downloaded]
    
    G[User: Active] -->|Без ЛК| H[Payment: Pending]
    H -->|Paid| I[Access: Granted]
    I -->|Диагностика| B
    
    J[Diagnosis: Complete] -->|RAG match| K[KB Entry: Published]
    K -->|Relevance ≥ 0.7| L[Diagnosis: Confirmed]
```

### Матрица зависимостей

| Сущность | Зависит от | Влияет на |
|----------|-----------|-----------|
| **User → Active** | Auth verified | Может создавать Diagnoses, Payments |
| **Diagnosis → Confirmed** | Confidence ≥ 0.7 | Может создавать TechCard |
| **TechCard → Ready** | Diagnosis Confirmed | Может быть Downloaded |
| **Payment → Paid** | User Active (or no LK) | Получает доступ к Diagnosis |
| **KB Entry → Published** | Embedding generated | Доступен для RAG search |
| **Diagnosis → Complete** | KB RAG match ≥ 0.7 | Влияет на Confidence |

### События-триггеры (Event Driven)

| Событие | Источник | Целевое действие |
|---------|----------|-----------------|
| `user.registered` | Auth service | Создание welcome session |
| `diagnosis.completed` | AI service | Notification для UI |
| `payment.paid` | Billing service | Grant access, update user |
| `techcard.ready` | Report service | Notification: "Tech card ready" |
| `kb.embedded` | Embedding service | Добавление в vector index |
| `auth.session.revoked` | Auth service | Cleanup, notification |

---

## Summary

| State Machine | States | Transitions | Key Constraint |
|---------------|--------|-------------|----------------|
| User | 5 | 9 | SMS verified before Active |
| **Diagnosis** | **7** | **13** | **status ENUM + is_confirmed enforced** |
| Payment | 5 | 8 | Max 2 retries |
| TechCard | 6 | 8 | TTL 7 days, ≤ 5s generation |
| **Auth Session** | **4** | **6** | **status ENUM (active/revoked/expired)** |
| KbEntry | 4 | 7 | Published → RAG indexed |

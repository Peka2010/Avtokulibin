---
spec: integration-specs
version: "1.1.0"
status: approved
owner: Architect Agent
approved_by: Product Owner
approved_date: "2026-11-13"
last_updated: "2026-11-13"
scope:
  - gigachat
  - sberpay
  - notification
  - kb_search
  - redis
related_tasks:
  - BE-020
  - BE-021
related_tests:
  - src/backend/tests/test_gigachat_gateway.py
  - src/backend/tests/test_rag_search.py
related_specs:
  - specs/api/01-API-Contract.yaml
  - specs/data-model/02-Data-Model.md
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "Initial migration from Фазы/1-Design/04-Integration-Specs.md to Open-Spec structure."
  - date: "2026-11-13"
    version: "1.1.0"
    description: "G-11: Notification system — added API endpoints, Redis pub/sub, background worker, types."
  - date: "2026-11-13"
    version: "1.2.0"
    description: "G-12: Offline sync API — local-changes, pending-changes, conflict resolution, scope definition."
---

# Integration Specs — AutoKulibin

> **Source:** Migrated from `Фазы/1-Design/04-Integration-Specs.md`
> **Status:** `approved` (frozen per RULE-4)

## GigaChat AI Integration

| Parameter | Value |
|-----------|-------|
| Endpoint | `https://gigachat.sbercloud.ru` |
| Auth | OAuth2 Client Credentials |
| Model | GigaChat (latest) |
| Timeout | 30s |
| Retry | 3 attempts with exponential backoff |
| Fallback | Mock provider (for testing) |

### API Contract

```
POST /gigachat/chat/completions
Headers: Authorization: Bearer {access_token}
Body: { model, messages, temperature, max_tokens }
Response: { choices[0].message.content }
```

### Prompt Templates

Located in: `src/backend/src/services/prompt_templates.py`
- `diagnosis_system_prompt`
- `techcard_generation_prompt`
- `parts_recommendation_prompt`

## SberPay Payment Integration

| Parameter | Value |
|-----------|-------|
| Endpoint | `https://payment.sberbank.ru/api/v1/` |
| Auth | Merchant API key + HMAC signature |
| Timeout | 15s |
| Retry | 2 attempts |

### Payment Flow

```
1. Frontend → POST /api/v1/billing/checkout → Backend
2. Backend → POST /payment/create → SberPay
3. SberPay → redirect_url → User completes payment
4. SberPay → webhook/callback → Backend
5. Backend → POST /billing/confirm → Update Payment entity
```

## Knowledge Base (RAG) Integration

| Parameter | Value |
|-----------|-------|
| Storage | Redis (cache) + PostgreSQL (persistent) |
| Search | Semantic (embedding-based) |
| Cache TTL | 3600s (1 hour) |
| Max Results | 5 per query |

### KB Endpoints

```
POST /api/v1/kb/search      — Semantic search
POST /api/v1/kb/admin/entry  — Admin create entry (write)
GET  /api/v1/kb/health       — Health check
```

## Notification Service

| Channel | Method | Priority |
|---------|--------|----------|
| SMS | Twilio/SberSMS | High |
| Push | SberPush | Medium |
| In-app | WebSocket/Redis pub/sub | Low |

### Notification Types

- `system` — General system notifications
- `diagnosis` — Diagnosis completed/updated
- `collection` — Collection shared/updated
- `part` — Part price drop/availability
- `promo` — Promotional messages

### API Endpoints (G-11)

```
POST   /api/v1/notifications/send           — Send notification (in-memory + Redis push)
GET    /api/v1/notifications                 — List notifications (paginated, filterable)
GET    /api/v1/notifications/unread-count    — Unread count
PUT    /api/v1/notifications/{id}/read       — Mark as read
PUT    /api/v1/notifications/read-all        — Mark all as read
DELETE /api/v1/notifications/{id}            — Delete notification
```

### Real-time Delivery (Redis pub/sub)

```
Channel: user:{user_id}:notifications
Message: { id, user_id, type, title, body, read, status, scheduled_at, sent_at, created_at }
```

### Background Worker

- Runs every 60 seconds
- Processes scheduled notifications (status='pending' AND scheduled_at <= NOW())
- Transitions: pending → sent | failed

### Backend Implementation

- Migration: `m021_notifications.py`
- Router: `src/backend/src/routers/notifications.py`
- Redis channel: `user:{user_id}:notifications`

## Offline Sync (G-12)

| Feature | Scope |
|---------|-------|
| **Data entities** | Cars, Diagnoses (draft), Collections |
| **Parts catalog** | Read-only cache (no local changes) |
| **Conflict resolution** | Server-wins default, client acknowledges |
| **Sync API** | `POST /sync/local-changes`, `GET /sync/pending-changes` |

### Sync API Endpoints

```
POST   /api/v1/sync/local-changes       — Submit batch of local changes
GET    /api/v1/sync/pending-changes     — Get server changes since last sync
GET    /api/v1/sync/status              — Sync status (last_sync_at, conflicts)
PUT    /api/v1/sync/conflicts/{id}      — Acknowledge conflict resolution
```

### Offline Data Flow

```
1. Client goes offline → saves changes to local storage
2. Client reconnects → POST /sync/local-changes with batch
3. Server validates → detects conflicts → returns resolved state
4. Client reconciles → updates local cache
```

### Backend Implementation

- Router: `src/backend/src/routers/sync.py`
- Sync scope: cars, diagnoses, collections (parts read-only)

## Migration Notes

- Original location: `Фазы/1-Design/04-Integration-Specs.md`
- Open-Spec version: 1.0.0 (initial migration)
- Credential details (Client ID, Secret) in GIGACODE.md per RULE-1
- All integrations have gateway implementations in `src/backend/src/gateways/`

## Validation

- All gateway files exist in `src/backend/src/gateways/`
- All gateway tests exist in `src/backend/tests/`
- All endpoints exposed in API contract

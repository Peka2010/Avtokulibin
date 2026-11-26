---
spec: integration-specs
version: "1.0.0"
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

## Notification Service (Outbound)

| Channel | Method | Priority |
|---------|--------|----------|
| SMS | Twilio/SberSMS | High |
| Push | SberPush | Medium |
| In-app | WebSocket | Low |

### Notification Types

- Diagnosis completed
- Payment confirmation
- New message from support
- Techcard archived

## Migration Notes

- Original location: `Фазы/1-Design/04-Integration-Specs.md`
- Open-Spec version: 1.0.0 (initial migration)
- Credential details (Client ID, Secret) in GIGACODE.md per RULE-1
- All integrations have gateway implementations in `src/backend/src/gateways/`

## Validation

- All gateway files exist in `src/backend/src/gateways/`
- All gateway tests exist in `src/backend/tests/`
- All endpoints exposed in API contract

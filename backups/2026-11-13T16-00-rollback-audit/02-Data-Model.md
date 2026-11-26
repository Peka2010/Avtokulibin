---
spec: data-model
version: "1.0.0"
status: approved
owner: Architect Agent
approved_by: Product Owner
approved_date: "2026-11-13"
last_updated: "2026-11-13"
scope:
  - user
  - car
  - diagnosis
  - part
  - collection
  - techcard
  - payment
  - notification
related_tasks:
  - BE-010
  - BE-011
  - BE-012
related_tests:
  - src/backend/tests/test_models.py
related_specs:
  - specs/api/01-API-Contract.yaml
  - specs/data-model/03-State-Machines.md
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "Initial migration from Фазы/1-Design/02-Data-Model.md to Open-Spec structure."
---

# Data Model — AutoKulibin

> **Source:** Migrated from `Фазы/1-Design/02-Data-Model.md`
> **Status:** `approved` (frozen per RULE-4)

## Entities

### User

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| id | UUID | Yes | Primary key |
| phone | String | Yes | Phone number (Russian format) |
| email | String | No | Email address |
| created_at | DateTime | Yes | Creation timestamp |
| updated_at | DateTime | Yes | Last update timestamp |
| is_active | Boolean | Yes | Account status |

### Car

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| id | UUID | Yes | Primary key |
| user_id | UUID | Yes | FK to User |
| make | String | Yes | Car manufacturer |
| model | String | Yes | Car model |
| year | Integer | Yes | Manufacturing year |
| vin | String | No | VIN code (17 chars) |
| plate | String | No | License plate |
| mileage | Integer | No | Odometer reading |
| engine | String | No | Engine type/description |
| color | String | No | Exterior color |
| is_primary | Boolean | Yes | Primary car flag |
| created_at | DateTime | Yes | Creation timestamp |

### Diagnosis

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| id | UUID | Yes | Primary key |
| user_id | UUID | Yes | FK to User |
| car_id | UUID | No | FK to Car (nullable for initial diagnosis) |
| status | Enum | Yes | draft | in_progress | completed | archived |
| confidence | Float | No | AI confidence score (0.0–1.0) |
| symptoms | JSON | No | Detected symptoms array |
| locations | JSON | No | Detected locations array |
| rounds | Integer | Yes | Number of clarification rounds |
| created_at | DateTime | Yes | Creation timestamp |
| updated_at | DateTime | Yes | Last update timestamp |

### Part

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| id | UUID | Yes | Primary key |
| name | String | Yes | Part name |
| category | String | Yes | Part category |
| price | Decimal | Yes | Unit price |
| availability | String | Yes | in_stock | limited | backorder |
| compatible_with | JSON | No | Compatible car models |
| manufacturer | String | No | Part manufacturer |
| sku | String | No | Stock keeping unit |

### Techcard

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| id | UUID | Yes | Primary key |
| diagnosis_id | UUID | Yes | FK to Diagnosis |
| user_id | UUID | Yes | FK to User |
| version | Integer | Yes | Version number (v1, v2, v3...) |
| status | Enum | Yes | generated | final | archived |
| content | JSON | Yes | Full diagnosis content |
| created_at | DateTime | Yes | Creation timestamp |

### Collection / Subборка

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| id | UUID | Yes | Primary key |
| user_id | UUID | Yes | FK to User |
| name | String | Yes | Collection name |
| auto_name | Boolean | Yes | Auto-generated name flag |
| parts | JSON | Yes | Array of part IDs |
| created_at | DateTime | Yes | Creation timestamp |

### Payment

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| id | UUID | Yes | Primary key |
| user_id | UUID | Yes | FK to User |
| amount | Decimal | Yes | Payment amount |
| status | Enum | Yes | pending | paid | refunded | failed |
| method | Enum | Yes | sberpay | card | other |
| created_at | DateTime | Yes | Creation timestamp |

## Relationships

```
User 1───N Car
User 1───N Diagnosis
User 1───N Techcard
User 1───N Collection
User 1───N Payment
Diagnosis 1───N Techcard
Car N───1 User
Diagnosis N───1 Car (nullable)
```

## Migration Notes

- Original location: `Фазы/1-Design/02-Data-Model.md`
- Open-Spec version: 1.0.0 (initial migration)
- Entity fields aligned with API contract `specs/api/01-API-Contract.yaml`
- `is_primary` on Car has unique index constraint per m018 migration

## Validation

- Cross-reference with `specs/api/01-API-Contract.yaml` schemas
- Cross-reference with `specs/data-model/03-State-Machines.md` state transitions
- Alembic migrations: `src/backend/alembic/versions/m000..m021`

---
spec: state-machines
version: "1.0.0"
status: approved
owner: Architect Agent
approved_by: Product Owner
approved_date: "2026-11-13"
last_updated: "2026-11-13"
scope:
  - diagnosis
  - techcard
  - payment
  - collection
related_tasks:
  - BE-015
related_tests:
  - src/backend/tests/test_state_transitions.py
related_specs:
  - specs/api/01-API-Contract.yaml
  - specs/data-model/02-Data-Model.md
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "Initial migration from Фазы/1-Design/03-State-Machines.md to Open-Spec structure."
---

# State Machines — AutoKulibin

> **Source:** Migrated from `Фазы/1-Design/03-State-Machines.md`
> **Status:** `approved` (frozen per RULE-4)

## Diagnosis State Machine

```
[draft]
   │
   ▼
[in_progress] ←────────────────┐
   │                            │
   ▼                            │
[completed] ──[archived]       │
   │                            │
   └────[in_progress] ←─────────┘
         (re-generation rounds)
```

| Transition | Trigger | Guard | Action |
|------------|---------|-------|--------|
| draft → in_progress | user starts diagnosis | car_id present | AI begins conversation |
| in_progress → completed | AI generates techcard | confidence >= threshold | Create Techcard entity |
| completed → in_progress | user requests regeneration | has previous techcard | Reset to clarification round |
| completed → archived | user archives | — | Move to history |
| in_progress → draft | user abandons | session timeout | Save partial state |

## Techcard State Machine

```
[generated]
   │
   ▼
[final] ──[archived]
```

| Transition | Trigger | Guard | Action |
|------------|---------|-------|--------|
| generated → final | user confirms | — | Lock content, mark as final |
| final → archived | user/archival policy | — | Move to history |

## Payment State Machine

```
[pending]
   │
   ├──▶ [paid] ──▶ [completed]
   │
   ├──▶ [failed]
   │
   └──▶ [refunded]
```

| Transition | Trigger | Guard | Action |
|------------|---------|-------|--------|
| pending → paid | payment gateway callback | status=success | Create Payment entity |
| pending → failed | payment gateway callback | status=failed | Notify user |
| paid → refunded | user refund request | PO approval | Process refund |
| paid → completed | order fulfillment | — | Mark as completed |

## Collection State Machine

```
[draft]
   │
   ▼
[saved] ──[shared]
   │
   └──[deleted]
```

| Transition | Trigger | Guard | Action |
|------------|---------|-------|--------|
| draft → saved | user clicks save | name valid (3-100 chars) | Persist collection |
| saved → shared | user shares | — | Generate share link |
| saved → deleted | user deletes | — | Soft delete |

## Migration Notes

- Original location: `Фазы/1-Design/03-State-Machines.md`
- Open-Spec version: 1.0.0 (initial migration)
- All state machines aligned with API contract endpoints
- Guards reference business rules from Screen-Forms-Specification.md

## Validation

- Verify all states exist in database schemas (`specs/data-model/02-Data-Model.md`)
- Verify all transitions exposed via API endpoints (`specs/api/01-API-Contract.yaml`)
- Verify state transitions tested in backend test suite

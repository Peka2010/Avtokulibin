---
spec: diagnosis
version: "1.1.0"
status: approved
owner: "Designer Agent"
approved_by: Product Owner
approved_date: "2026-11-13"
last_updated: "2026-12-13"
platforms:
  web:
    status: implemented
    status_date: "2026-11-10"
    file: "src/web/index.html"
    test_file: "src/web/tests/tests/diagnosis.spec.ts"
  ios:
    status: pending
    file: "src/mobile/ios/AutoKulibin/Views/DiagnosisView.swift"
  android:
    status: pending
    file: "src/mobile/android/app/src/main/java/com/autokulibin/ui/screen/DiagnosisScreen.kt"
scope:
  - "3.1"
  - "3.2"
  - "3.3"
  - "3.4"
  - "8.1"
  - "8.3"
related_tasks: []
related_tests: []
related_specs:
  - specs/api/01-API-Contract.yaml
  - specs/data-model/02-Data-Model.md
  - specs/data-model/03-State-Machines.md
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "Initial migration to platform-subdirectory structure"
  - date: "2026-12-13"
    version: "1.1.0"
    description: "ADR-014: natives implementation sections replaced with RN platform overlay"
---

# Diagnosis Screens Specification — АвтоКулибин

**Phase:** 3 — Diagnosis (S-20 through S-29)
**Screens:** 4 main screens (3.1, 3.2, 3.3, 3.4) + History (8.1, 8.3)
**Total scenarios covered:** S-20 through S-29

---

## Screen 3.1 — Select Car for Diagnosis (S-20)

**Context:** User taps "Start Diagnosis" from Dashboard. Must select a car before starting.

### Wireframe

```
┌─────────────────────────────────────────┐
│  ← Back                                  │
│                                          │
│  Выберите автомобиль                     │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🚗  Toyota Camry                  │  │
│  │      2020 · 2.5L                   │  │
│  │      Основная                      │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🚗  Honda CR-V                    │  │
│  │      2018 · 1.5T                   │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Нет подходящего авто?                   │
│  Добавить новый →                        │
│                                          │
│  [⚙️]                                    │
└─────────────────────────────────────────┘
```

### Fields

| Field | Type | Description |
|-------|------|-------------|
| `selected_car_id` | UUID | Selected car ID |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Не точный диагноз?" |

### States

| State | Description |
|-------|-------------|
| **Default** | List of user's cars |
| **Empty** | "No cars found. Add one →" |
| **Selecting** | Car card highlighted |

### Transitions

| Action | Transition |
|--------|------------|
| Tap car card | **Screen 3.2 (Symptom Input)** |
| Tap "Add new" | **Screen 2.2 (Add Car)** |
| Tap "← Back" | Dashboard (0.1) |

### API

| Action | Endpoint | Method |
|--------|----------|--------|
| Start diagnosis | `POST /api/v1/diagnose` | `{car_id, query_text}` |

---

## Screen 3.2 — Symptom Input (S-21, S-22, S-23)

**Context:** After selecting a car, user describes symptoms to start diagnosis.

### Wireframe

```
┌─────────────────────────────────────────┐
│  ← Back             0/2000               │
│                                          │
│  Toyota Camry 2020 · 2.5L               │
│  Опишите проблему                       │
│                                          │
│  Чем подробнее — тем точнее диагностика  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │                                    │  │
│  │    Что происходит с автомобилем?    │  │
│  │                                    │  │
│  │    [                        ]     │  │
│  │    [                        ]     │  │
│  │    [                        ]     │  │
│  │    [                        ]     │  │
│  │                                    │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Симптомы:                               │
│  [Стучит при торможение            ]     │
│  [+ Добавить симптом]                  │
│                                          │
│  Локация:                                │
│  [Тормозная система]                   │
│  [+ Добавить локацию]                  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │      Диагностика (enabled)          │  │
│  └────────────────────────────────────┘  │
│                                          │
│  [⚙️]                                    │
└─────────────────────────────────────────┘
```

### Fields

| # | Field | Type | Required | Max | Description |
|---|-------|------|:--------:|-----|-------------|
| 1 | `query_text` | TextArea | ✅ | 2000 | Problem description in own words |
| 2 | `symptom_tags` | Array<string> | ❌ | ∞ | Dynamic tags (Enter/comma) |
| 3 | `location_tags` | Array<string> | ❌ | ∞ | Dynamic tags (Enter/comma) |
| 4 | `car_context` | Context Object | ✅ | — | `{make, model, year, car_id}` auto-filled |

### Validation

| Rule | Condition | Message |
|------|-----------|---------|
| Min text | `query_text.length >= 10` | "Опишите проблему подробнее (мин. 10 символов)" |
| Max text | `query_text.length <= 2000` | "Описание слишком длинное (макс. 2000 символов)" |
| Tag max length | `tag.length <= 50` | "Тег слишком длинный (макс. 50 символов)" |

### Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `autocomplete_min_chars` | 2 | Min chars for suggestions |
| `separator` | Enter or comma | Tag creation |
| `fuzzy_match` | true | Partial match autocomplete |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Не точный диагноз?" |

### States

| State | Description |
|-------|-------------|
| **Default** | Empty form |
| **Typing** | Character counter updates |
| **Adding tag** | Tag chip appears |
| **Submitting** | Spinner on button, disabled |
| **Success** | Redirect to **Screen 3.3 (Diagnosis Process)** |

### Transitions

| Action | Transition |
|--------|------------|
| Submit (valid) | POST `/diagnose` → **Screen 3.3 (Diagnosis Process)** |
| Tap "← Back" | **Screen 3.1 (Select Car)** |

### API

| Action | Endpoint | Method | Body | Response |
|--------|----------|--------|------|----------|
| Create diagnosis | `POST /api/v1/diagnose` | POST | `{car_id, query_text, symptom_tags[], location_tags[], brand}` | `{diagnosis_id, status: "pending"}` |

---

## Screen 3.3 — Diagnosis Process (Unified) (S-24, S-25, S-26)

**Context:** Screen always shows AI status. Content and footer change per phase. The entire process lives on one screen (State Machine).

### Wireframe (Phase "Clarifying" — Chat with AI)

```
┌─────────────────────────────────────────┐
│  ← Toyota Camry 2020        [Problem]  │  ← Header (Car + Problem Button)
│                                          │
│  ──────────────────────────────────     │
│  🔄 Status: ⬇️ Clarifying details...    │  ← Progress Bar (Always Visible)
│  ──────────────────────────────────     │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🤖 GigaChat:                      │  │
│  │  I analyzed the input.             │  │
│  │  To be more accurate:              │  │
│  │  "Does the knock appear on idle    │  │
│  │   or only when braking?"           │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🚗 You:                           │  │
│  │  Knock appears when driving         │  │
│  │  over bumps.                        │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ──────────────────────────────────     │
│  [ Type answer... ]  [ Send ]            │  ← Footer (Input field)
│                                          │
│  [⚙️]                                    │
└─────────────────────────────────────────┘
```

### Fields

| Field | Type | Description |
|-------|------|-------------|
| `diagnosis_id` | UUID | Linked to diagnosis process |
| `chat_history` | Array<Msg> | Message history (`{sender: 'ai'|'user', text, timestamp}`) |
| `status` | Enum | `analyzing` (AI thinking) → `clarifying` (waiting for answer) → `generating` (building report) |
| `round` | Number | Dialogue round counter (1-3). Max 3 clarifications |

### Header Logic

| Element | Description |
|---------|-------------|
| `Car Context` | Selected car name (left). |
| `[Problem]` | Button (right). Opens full-screen sheet with problem description from Screen 3.2. Closes by tapping dimmed area (Overlay). |
| `Progress Bar` | Always visible under header. Changes: "Analyzing..." → "Clarifying..." → "Generating diagnosis..." → "✅ Ready". |

### State Machine

| State (Phase) | Progress Bar (Header) | Main Content (Center) | Footer (Input) |
|:---:|:---:|---|:---:|
| **1. Analyzing** | "Analyzing symptoms..." | Text: "Searching for information..." (streaming/typing) | Hidden |
| **2. Clarifying** | "Clarifying details..." | **Chat** (AI asks question, user answers freely) | **Active** |
| **3. Synthesizing** | "Generating diagnosis..." | Progress bars/Spinners (Picking analogs, Checking compatibility) | Hidden |
| **4. Ready** | ✅ Diagnosis ready | Button: **"Show Result"** (transition to Screen 3.4) | Hidden |

### Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `max_clarifying_rounds` | 3 | Max AI questions (UX protection against dragging) |
| `ai_typing_indicator` | true | "..." or "Ready to answer..." animation while AI types |
| `scroll_behavior` | Auto | Chat scrolls down on new messages |
| `problem_overlay` | Full Screen | Sheet with problem description, blocks focus on chat |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "AI не понимает?" |

### States

| State | Description |
|-------|-------------|
| **Analyzing** | AI processes symptoms, streaming text in center |
| **Clarifying** | Chat mode active, AI question displayed, input enabled |
| **Sending answer** | Spinner on send button |
| **Synthesizing** | Progress indicators for parts matching and compatibility checks |
| **Ready** | "Show Result" button appears |
| **Error** | Banner "Error. Retry?" |

### Transitions

| Action | Transition |
|--------|------------|
| Tap **[Problem]** | Open sheet with text (Overlay) |
| Close sheet (Tap background) | Hide sheet |
| Tap "Show Result" (Phase 4) | **Screen 3.4 (Diagnosis Result, S-27)** |
| Tap "← Back" | **Screen 3.1 (Select Car)** |
| Tap [⚙️] | **Support Menu** (D-SUP-03) |

### API

| Action | Endpoint | Method | Body | Response |
|--------|----------|--------|------|----------|
| Send answer | `POST /api/v1/diagnose/{id}/clarify` | POST | `{answer_text: "..."}` | `{status, response_chunks[]}` |

---

## Screen 3.4 — Diagnosis Result (S-27, S-28, S-29)

**Context:** Displayed after diagnosis process completes with results.

### Wireframe

```
┌─────────────────────────────────────────┐
│  ← Garage                      🔍New    │
│                                          │
│  Diagnosis Result                        │
│  Toyota Camry 2020 · 2 sec ago           │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  Overall AI confidence             │  │
│  │  █████████████████░░ 72%           │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Possible causes:                        │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  1. Brake pad wear                 │  │
│  │     Confidence: ████░░ 72%         │  │
│  │     Knock on braking,              │  │
│  │     squeak when driving             │  │
│  │                                    │  │
│  │  [👍 Fits] [👎 Doesn't fit]        │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  2. Ball joint wear                │  │
│  │     Confidence: ██░░░ 45%          │  │
│  │     Knock on bumps,                │  │
│  │     steering play                   │  │
│  │                                    │  │
│  │  [👍 Fits] [👎 Doesn't fit]        │  │
│  └────────────────────────────────────┘  │
│                                          │
│  [Clarify Diagnosis] [Confirm Diagnosis]│
│                                          │
│  [⚙️]                                    │
└─────────────────────────────────────────┘
```

### Result Fields

| Field | Type | Description |
|-------|------|-------------|
| `confidence` | decimal (0-1) | Overall confidence |
| `confidence_level` | ENUM | high/medium/low |
| `needs_stc` | boolean | Requires service station |
| `causes` | Array<{name, confidence, description, parts_available}> | Causes |

### Color Coding

| Confidence | Color | Badge | Tech Card | STC Warning |
|------------|-------|-------|-----------|-------------|
| ≥ 0.8 | `#22C55E` green | "High" | ✅ | — |
| 0.6–0.8 | `#EAB308` yellow | "Medium" | ✅ | ⚠️ |
| < 0.6 | `#EF4444` red | "Low" | ❌ | ⚠️ |

### Action Buttons

| Button | Action | Condition |
|--------|--------|-----------|
| "Clarify Diagnosis" | Return to diagnosis-input with liked causes in query | Always |
| "Confirm Diagnosis" | If 0 likes → parts; if 1 like → parts; if >1 → choose primary | Always |
| "👍 Fits" | Adds cause to `window._diagnosisFeedback[causeIndex] = 'like'` | Always |
| "👎 Doesn't fit" | Adds cause to `window._diagnosisFeedback[causeIndex] = 'dislike'` | Always |
| "New Diagnosis" | Return to diagnosis-start (new diagnosis) | Always |
| "To Garage" | Return to dashboard | Always |

**Removed buttons (cancelled):** "Share", "Save", "Download PDF", "Enough", "Not enough" — no business use case.

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Не точный диагноз?" |

### States

| State | Description |
|-------|-------------|
| **Default** | Results displayed with confidence bars |
| **Feedback given** | Cause cards marked with 👍/👎 |
| **Confirming** | Confirmation in progress |
| **Success** | Redirect to parts selection |

### Transitions

| Action | Transition |
|--------|------------|
| "Clarify Diagnosis" | **Screen 3.2 (Symptom Input)** with liked causes |
| "Confirm Diagnosis" | **Screen 4.1 (Parts List)** |
| "New Diagnosis" | **Screen 3.1 (Select Car)** |
| "← Garage" | Dashboard (0.1) |

### API

| Action | Endpoint | Method |
|--------|----------|--------|
| Get diagnosis | `GET /api/v1/diagnose/{id}` | GET |
| Confirm diagnosis | `POST /api/v1/diagnose/{id}/confirm` | POST |
| Clarify | `POST /api/v1/diagnose/{id}/clarify` | POST |

---

## Screen 8.1 — Diagnosis History (S-70, S-71)

**Context:** User accesses diagnosis history via bottom navigation or dashboard.

### Wireframe

```
┌─────────────────────────────────────────┐
│  ← Back            [Filter] [Sort]     │
│                                          │
│  Diagnosis History                       │
│                                          │
│  [Toyota ▼]      [All statuses ▼]       │
│                                          │
│  2 sec ago                               │
│  ┌────────────────────────────────────┐  │
│  │  🔴 Brake pad wear                 │  │
│  │      Toyota Camry 2020             │  │
│  │      Confidence: 72%               │  │
│  │      [View]                        │  │
│  └────────────────────────────────────┘  │
│                                          │
│  3 days ago                              │
│  ┌────────────────────────────────────┐  │
│  │  🟢 Engine oil change              │  │
│  │      Honda CR-V 2018               │  │
│  │      Confidence: 91%               │  │
│  │      [View]                        │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ─────── Load More ───────               │
│                                          │
│  [⚙️]                                    │
└─────────────────────────────────────────┘
```

### Filters

| Filter | Type | Values |
|--------|------|--------|
| Car | Select | All / car list |
| Status | Select | All / confirmed / pending / failed |
| Period | DateRange | Last 7d / 30d / 90d / custom |

### Sorting

| Parameter | Value |
|-----------|-------|
| `sort_by` | `created_at` DESC (default) |
| `limit` | 20 |
| `offset` | 0 (pagination) |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Не точный диагноз?" |

### States

| State | Description |
|-------|-------------|
| **Loading** | Skeleton cards |
| **Empty** | "No diagnoses found." |
| **Populated** | Grouped by date |
| **Filtered** | Active filters shown as chips |
| **Refresh** | Pull-to-refresh |

### Transitions

| Action | Transition |
|--------|------------|
| Tap diagnosis card | **Screen 3.4 (Diagnosis Result)** |
| Tap "Filter" | **Screen 8.3 (Filter Panel, S-73)** |

### API

| Action | Endpoint | Method | Response |
|--------|----------|--------|----------|
| History | `GET /api/v1/diagnose/history?car_id=XX&limit=20&offset=0` | GET | `{diagnoses: [...], total}` |
| Details | `GET /api/v1/diagnose/{id}` | GET | `{diagnosis}` |

---

## Screen 8.3 — History Filtering (S-73)

**Context:** Expanded filter panel for diagnosis history.

### Wireframe (Expanded Filter Panel)

```
┌─────────────────────────────────────────┐
│  ← Cancel     🔍 Filters        [Apply] │
│                                          │
│  Filters                                 │
│                                          │
│  ─── Car ──────────────────────────      │
│  (●) All                           │ │
│  (○) Toyota Camry 2020             │ │
│  (○) Honda CR-V 2018               │ │
│                                          │
│  ─── Status ──────────────────────      │
│  (●) All statuses                      │ │
│  (○) confirmed                         │ │
│  (○) pending                           │ │
│  (○) failed                            │ │
│                                          │
│  ─── Period ──────────────────────      │
│  (○) Last 7 days                       │ │
│  (●) Last 30 days                      │ │
│  (○) Last 90 days                      │ │
│  (○) Custom: [01.10] — [30.10]       │ │
│                                          │
│  ─── Sort ────────────────────────      │
│  (●) Date ↓ (newest first)             │ │
│  (○) Date ↑ (oldest first)             │ │
│  (○) Confidence ↓                      │ │
│  (○) Name A-Z                          │ │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  [Reset All]                       │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  [Apply Filters]                   │  │
│  └────────────────────────────────────┘  │
└─────────────────────────────────────────┘
```

### Controls

| Group | Control | Options | Default |
|-------|---------|---------|---------|
| Car | Radio buttons | All, each car | All |
| Status | Radio buttons | All, confirmed, pending, failed | All |
| Period | Radio buttons | 7d, 30d, 90d, Custom | 30d |
| Custom dates | Date range | [from] — [to] (native calendar) | — |
| Sort | Radio buttons | Date ↓, Date ↑, Confidence ↓, Name A-Z | Date ↓ |

### States

| State | Description |
|-------|-------------|
| **Default** | All filters set to "All" |
| **Applying** | Apply button → spinner |
| **Filtered** | Active filters → chip badges on Screen 8.1 |
| **Reset** | Reset All → back to defaults |
| **Custom dates** | Calendar opened for date range selection |

### API

| Action | Endpoint | Method | Query Params | Response |
|--------|----------|--------|--------------|----------|
| Filtered list | `GET /api/v1/diagnoses?car_id=X&status=Y&from=Z&to=W&sort=A` | GET | `car_id`, `status`, `from`, `to`, `sort` | `{diagnoses: [...]}` |

---

## Diagnosis Screens — API Summary

| Category | Endpoint | Method | Used in |
|----------|----------|--------|---------|
| Diagnosis | `/api/v1/diagnose` | POST | 3.2 |
| Diagnosis | `/api/v1/diagnose/stream/{id}` | GET | 3.3 |
| Diagnosis | `/api/v1/diagnose/{id}` | GET | 3.4 |
| Diagnosis | `/api/v1/diagnose/{id}/confirm` | POST | 3.4 |
| Diagnosis | `/api/v1/diagnose/{id}/clarify` | POST | 3.3, 3.4 |
| Diagnosis | `/api/v1/diagnose/history` | GET | 8.1 |

---

## RN-реализация (единая кодовая база)

> Стек: React Native + TypeScript, Expo SDK (Managed), expo-router (ADR-014).
> Платформенные различия — в `ios/spec.md` / `android/spec.md` (оверрайды), не отдельные реализации.

### Компоненты
| Компонент | Экран | Примечание |
|-----------|-------|------------|
| `CarPicker` | 3.1 | выбор авто для диагностики (empty-state → garage) |
| `SymptomChips` | 3.2 | динамические чипы симптомов (G-24 / B-BUG-47) + free-text |
| `StreamChat` | 3.3 | поток SSE: уточняющие вопросы → ответ; chunk types по ADR-013 |
| `CauseList` | 3.4 | вероятности причин с color coding |
| `HistoryFilters` | 8.1 / 8.3 | панель фильтров + сортировка |

### Состояния
| Состояние | Реализация |
|-----------|-----------|
| loading / empty / content / error | единый хук состояния экрана в `src/mobile-rn` |

### API mapping
| Действие | Метод клиента | Endpoint |
|----------|---------------|----------|
| Запустить диагностику | `api.diagnosis.create(payload)` | `POST /api/v1/diagnose` |
| Поток результатов | `api.diagnosis.stream(id)` (SSE-клиент G-27) | `GET /api/v1/diagnose/stream/{id}` |
| Уточняющие ответы | `api.diagnosis.clarify(id, answers)` | `POST /api/v1/diagnose/{id}/clarify` |
| Подтвердить вывод | `api.diagnosis.confirm(id)` | `POST /api/v1/diagnose/{id}/confirm` |
| История | `api.diagnosis.history(query)` | `GET /api/v1/diagnose/history` |

## Support Button — Every Screen

Per [Support-Feature-Design.md](../../Support-Feature-Design.md), ALL screens MUST include the `[⚙️]` support button in the header.

| Element | Description |
|---------|-------------|
| Position | Top-right of header row |
| Icon | Gearshape (⚙️), 24x24px, color `#6B7280` |
| Touch target | 44x44px (iOS 44x44pt, Android 48x48dp) |
| Action | Opens **Support Menu** (D-SUP-03) |
| Contextual tooltip | Shown on long-press (1.5s), displayed for 3 seconds |
| Badge | Red dot if there are unread support messages |

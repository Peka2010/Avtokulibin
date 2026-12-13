---
spec: collections
version: "1.1.0"
status: approved
owner: "Designer Agent"
approved_by: Product Owner
approved_date: "2026-11-13"
last_updated: "2026-12-13"
platforms:
  web:
    status: pending
    file: "src/web/index.html"
    test_file: "src/web/tests/tests/collections.spec.ts"
  ios:
    status: pending
    file: "src/mobile/ios/AutoKulibin/Views/Collections/"
  android:
    status: pending
    file: "src/mobile/android/app/src/main/java/com/autokulibin/ui/screen/Collections/"
scope:
  - "5.1"
  - "5.2"
  - "5.3"
  - "5.4"
  - "5.5"
related_tasks: []
related_tests: []
related_specs:
  - specs/api/01-API-Contract.yaml
  - specs/data-model/02-Data-Model.md
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "Initial migration to platform-subdirectory structure"
  - date: "2026-12-13"
    version: "1.1.0"
    description: "ADR-014: natives implementation sections replaced with RN platform overlay"
---

# Collections Screens Specification — АвтоКулибин

**Phase:** 5 — Collections
**Screens:** 5 screens (5.1, 5.2, 5.3, 5.4, 5.5)
**Scenarios:** S-40 through S-44

---

## Global Design Tokens (Common to All Screens)

| Token | Web (CSS) | iOS (SwiftUI) | Android (Compose) |
|-------|-----------|---------------|-------------------|
| **Primary** | `#1E40AF` | `Color.primary` | `MaterialTheme.colorScheme.primary` |
| **Success** | `#22C55E` | `Color(#22C55E)` | `MaterialTheme.colorScheme.success` |
| **Warning** | `#EAB308` | `Color(#EAB308)` | `MaterialTheme.colorScheme.warning` |
| **Error** | `#EF4444` | `Color(#EF4444)` | `MaterialTheme.colorScheme.error` |
| **Text primary** | `#111827` | `Color.primary` | `MaterialTheme.colorScheme.onSurface` |
| **Text secondary** | `#6B7280` | `Color.secondary` | `MaterialTheme.colorScheme.onSurfaceVariant` |
| **Radius S2** | `8px` | `8` | `8dp` |
| **Radius S4** | `16px` | `16` | `16dp` |
| **Spacing M4** | `16px` | `16` | `16dp` |
| **Spacing M8** | `32px` | `32` | `32dp` |

---

## Screens Covered

| Screen | Title | Scenarios |
|--------|-------|-----------|
| **5.1** | Collections List (S-40) | S-40 |
| **5.2** | Create Collection (S-42, S-43) | S-42, S-43 |
| **5.3** | Edit Collection (S-36) | S-36 |
| **5.4** | Collection Details (S-41, D-MISS-03) | S-41 |
| **5.5** | Delete Collection (S-44, D-MISS-04) | S-44 |

---

## Screen 5.1 — Collections List (S-40)

**Context:** Main collections listing page. Shows all user collections with quick actions.

### Wireframe

```
┌─────────────────────────────────────────┐
│  ← Back            + New               │
│                                          │
│  Мои подборки                            │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🔧 Тормоза — Toyota Camry 2020    │  │
│  │      4 запчастей  · 2 дня назад    │  │
│  │      [Открыть]                     │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🔧 Подвеска — Honda CR-V 2018     │  │
│  │      7 запчастей  · 1 неделю назад │  │
│  │      [Открыть]                     │  │
│  └────────────────────────────────────┘  │
│                                          │
│  + Создать новую подборку                │
└─────────────────────────────────────────┘
```

### Fields

| Field | Type | Required | Description |
|-------|------|:--------:|-------------|
| `id` | UUID | ✅ | Collection UUID |
| `name` | string | ✅ | Collection name |
| `car_id` | UUID | — | Associated car |
| `items_count` | number | — | Number of parts |
| `total_price` | number | — | Total cost |
| `created_at` | datetime | — | Creation date |
| `is_from_diagnosis` | boolean | — | AI-generated from diagnosis |

### Validation

| Rule | Condition | Error Message |
|------|-----------|---------------|
| Max items | `items.length <= 100` | "Максимум 100 запчастей" |

### Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `search_debounce` | 300ms | Search delay |
| `case_insensitive` | true | `tormoza` = `Тормоза` |
| `fuzzy_match` | true | `torm` → `Тормоза` |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Проблемы с подборками?" |

### States

| State | Description |
|-------|-------------|
| **Loading** | Skeleton cards (3 placeholders) |
| **Empty** | "У вас пока нет подборок" + "Создать новую" |
| **Populated** | List of collection cards |
| **Refreshing** | Pull-to-refresh indicator |
| **Deleted** | Card fade-out animation |
| **Offline** | Cached data + badge "No network" |

### Transitions

| Action | Transition |
|--------|------------|
| Tap "Открыть" | **Screen 5.4 (S-41 — Collection Details)** |
| Tap "+ Создать" | **Screen 5.2 (Create Collection)** |
| Tap "New" in header | **Screen 5.2 (Create Collection)** |
| Swipe left (mobile) → [Удалить] | **Screen 5.5 (Delete Confirmation)** |
| Tap [⚙️] | **Support Menu** (D-SUP-03) |
| Tap "← Back" | **Screen 0.1 (Dashboard)** |

### API

| Action | Endpoint | Method | Response |
|--------|----------|--------|----------|
| List | `GET /api/v1/collections` | GET | `{collections: [...], total}` |
| Delete | `DELETE /api/v1/collections/{id}` | DELETE | `{success: true}` |
| Restore | `POST /api/v1/collections/{id}/restore` | POST | `{success: true}` |

---

## Screen 5.2 — Create Collection (S-42, S-43)

**Context:** Form for creating a new collection with name, car selection, and parts.

### Wireframe

```
┌─────────────────────────────────────────┐
│  ← Back                                  │
│                                          │
│  Новая подборка                          │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  Название:                         │  │
│  │  [Тормоза — Camry 2020         ]  │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Автомобиль: Toyota Camry 2020          │
│                                          │
│  Запчасти из диагностики:                │
│  ┌────────────────────────────────────┐  │
│  │  ☑ Тормозные колодки Brembo       │  │
│  │  ☐ Тормозной диск TRW             │  │
│  │  ☐ Тормозная жидкость ATE         │  │
│  └────────────────────────────────────┘  │
│                                          │
│  [+ Добавить запчасти вручную]           │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  [Сохранить подборку]              │  │
│  └────────────────────────────────────┘  │
└─────────────────────────────────────────┘
```

### Fields

| Field | Type | Required | Validation |
|-------|------|:--------:|------------|
| `name` | TextField | ✅ | 1–100 chars |
| `car_id` | SelectField | ✅ | Car must be selected |
| `items[]` | Array<Checkbox> | ✅ | At least 1 part |

### Validation

| Rule | Condition | Error Message |
|------|-----------|---------------|
| Name required | `name.length > 0` | "Введите название подборки" |
| Name max | `name.length <= 100` | "Название слишком длинное" |
| Car required | `car_id !== null` | "Выберите автомобиль" |
| Items min | `items.length >= 1` | "Добавьте хотя бы одну запчасть" |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Как создать подборку?" |

### States

| State | Description |
|-------|-------------|
| **Default** | Empty form, auto-suggested name |
| **Editing** | Name field focused |
| **Saving** | Spinner on button, disabled input |
| **Success** | Toast "Collection saved!" → redirect to 5.1 |
| **Error** | Banner + "Retry" button |
| **Duplicate** | Inline validation, red text |

### Transitions

| Action | Transition |
|--------|------------|
| [Save] success | **Screen 5.1 (Collections List)** |
| [Save] error | Stay on screen, show banner |
| [Add parts manually] | **Screen 4.1 (Parts List)** |
| Tap [⚙️] | **Support Menu** (D-SUP-03) |
| Tap "← Back" | **Screen 5.1 (Collections List)** |

### API

| Action | Endpoint | Method | Body | Response |
|--------|----------|--------|------|----------|
| Create | `POST /api/v1/collections` | POST | `{name, car_id, items}` | `{id, success}` |
| Check duplicate | `GET /api/v1/collections?name=X` | GET | — | `{exists: boolean}` |

---

## Screen 5.3 — Edit Collection (S-36)

**Context:** Inline editing of collection name, quantity, and item removal.

### Wireframe

```
┌─────────────────────────────────────────┐
│  ← Back            [Edit]  [⚙️]        │
│                                          │
│  [09.11] Тормоза — Camry 2020          │
│                                          │
│  Создана: 2 окт 2026 · 4 запчастей      │
│  Автомобиль: Toyota Camry 2020          │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🚗 Тормозные колодки Brembo         │  │
│  │     Арт: GBG2487T · 4 500 ₽ · x2    │  │
│  │     Совместимость: ████████ 95%     │  │
│  │     [Убрать]                        │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🚗 Тормозной диск TRW              │  │
│  │     Арт: GDB1550 · 3 800 ₽ · x1     │  │
│  │     Совместимость: ███████ 90%      │  │
│  │     [Убрать]                        │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ──────────────────────────────────     │
│  Итого: 12 800 ₽                         │
│  ──────────────────────────────────     │
│                                          │
│  [🔄 Добавить запчасти]                  │
│                                          │
│  [🗑  Удалить подборку]                  │
│                                          │
└─────────────────────────────────────────┘
```

### Fields

| Field | Type | Required | Max | Description |
|-------|------|:--------:|-----|-------------|
| `items[].qty` | number | ✅ | 99 | Quantity (min: 1) |
| `name` | TextField | ✅ | 100 | Collection name |
| `car_id` | UUID | ✅ | — | Associated car |

### Validation

| Rule | Condition | Error Message |
|------|-----------|---------------|
| Qty min | `qty >= 1` | "Минимум 1 шт" |
| Qty max | `qty <= 99` | "Максимум 99 шт" |
| Name required | `name.length >= 3` | "Минимум 3 символа" |
| Name max | `name.length <= 100` | "Название слишком длинное (макс. 100)" |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Как изменить подборку?" |

### States

| State | Description |
|-------|-------------|
| **Default** | Collection loaded, full view |
| **Editing** | [Edit] → rename input + [Сохранить] |
| **Removing** | Swipe left / [Remove] → fade-out |
| **Empty** | "Collection is empty. [Add parts]" |
| **Loading** | Skeleton cards |

### Transitions

| Action | Transition |
|--------|------------|
| "Добавить запчасти" | **Screen 4.1 (Parts List)** with pre-filled car_id |
| "Удалить подборку" | **Screen 5.5 (Delete Confirmation)** |
| Tap part in list | **Screen 4.2 (Part Details)** |
| [Edit] | Inline rename (TextField → [Сохранить]) |
| Tap [⚙️] | **Support Menu** (D-SUP-03) |

### API

| Action | Endpoint | Method | Body | Response |
|--------|----------|--------|------|----------|
| GET collection | `GET /api/v1/collections/{id}` | GET | — | `{collection}` |
| DELETE item | `DELETE /api/v1/collections/{id}/items/{item_id}` | DELETE | — | `{success: true}` |
| ADD item | `POST /api/v1/collections/{id}/items` | POST | `{part_id, qty: 1}` | `{item}` |
| RENAME | `PATCH /api/v1/collections/{id}` | PATCH | `{name}` | `{success: true}` |
| DELETE collection | `DELETE /api/v1/collections/{id}` | DELETE | — | `{success: true}` |

---

## Screen 5.4 — Collection Details (S-41, D-MISS-03)

**Context:** Detailed view of a single collection with inline edit capability. Same wireframe as Screen 5.3 — this is the detailed read-view.

### Wireframe

(See Screen 5.3 — identical wireframe, read-only mode by default with [Edit] toggle.)

### Fields

| Field | Type | Required | Max | Description |
|-------|------|:--------:|-----|-------------|
| `id` | UUID | ✅ | — | Collection UUID (from URL) |
| `name` | string | — | 100 | Name with date prefix [ДД.ММ] |
| `car_id` | UUID | — | — | Associated car |
| `car_name` | string | — | — | Displayed car name |
| `items[]` | Array | — | — | Collection composition |
| `total_price` | number | — | — | Total cost |
| `created_at` | datetime | — | — | Creation date |
| `is_from_diagnosis` | boolean | — | — | AI-generated |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Проблемы с этой подборкой?" |

### States

| State | Description |
|-------|-------------|
| **Default** | Collection loaded, full wireframe |
| **Loading** | Skeleton cards |
| **Removing item** | Swipe left / [Remove] → fade-out animation |
| **Editing** | [Edit] → rename input + [Сохранить] |
| **Empty** | "Collection is empty. [Add parts]" |

### Transitions

| Action | Transition |
|--------|------------|
| "Добавить запчасти" | **Screen 4.1 (Parts List)** with prefilled car_id |
| "Удалить подборку" | **Screen 5.5 (Delete / S-44)** |
| Tap part | **Screen 4.2 (Part Details)** |
| [Edit] | Inline rename (TextField → [Сохранить]) |
| Tap [⚙️] | **Support Menu** (D-SUP-03) |

### API

| Action | Endpoint | Method | Body | Response |
|--------|----------|--------|------|----------|
| GET collection | `GET /api/v1/collections/{id}` | GET | — | `{collection}` |
| DELETE item | `DELETE /api/v1/collections/{id}/items/{item_id}` | DELETE | — | `{success: true}` |
| ADD item | `POST /api/v1/collections/{id}/items` | POST | `{part_id, qty: 1}` | `{item}` |
| RENAME | `PATCH /api/v1/collections/{id}` | PATCH | `{name}` | `{success: true}` |
| DELETE collection | `DELETE /api/v1/collections/{id}` | DELETE | — | `{success: true}` |

---

## Screen 5.5 — Delete Collection (S-44, D-MISS-04)

**Context:** Deletion flow. No confirmation modal.

### Mobile: Swipe-to-Delete (on card in Screen 5.1)

```
┌─────────────────────────────────────┐
│  Тормоза — Camry 2020               │
│  4 запчастей · 2 дня назад          │
│  [        ] ← Drag left             │  ← Swipe
│  [  Удалить ] →                     │  ← Red button
└─────────────────────────────────────┘
```

### Web: "Delete" Button (on Screen 5.4 or 5.1)

```
┌─────────────────────────────────────┐
│  ... collection card ...            │
│                                     │
│  [Details]    [Delete]              │  ← Red text
└─────────────────────────────────────┘
```

### Toast "Undo" (after delete)

```
┌─────────────────────────────────────────────┐
│  Collection "Тормоза — Camry 2020" deleted  │
│                    [Undo]  00:04            │
└─────────────────────────────────────────────┘
```

- **Tap "Undo"** → collection restored from soft-delete
- **Tap outside toast** / **Timer 00:00** → permanent delete
- Toast auto-dismisses after 5 seconds

### Validation

| Rule | Condition | Error Message |
|------|-----------|---------------|
| Soft delete | `DELETE` with `{undo: true}` | Collection moved to soft-delete |
| Restore window | `undo_expires_in: 5` seconds | Must restore within 5 seconds |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Как удалить подборку?" |

### States

| State | Mobile | Web |
|-------|--------|-----|
| **Default** | Card in list | Card in grid |
| **Dragging (swipe)** | Red [Delete] button visible | N/A |
| **After delete** | Toast "Undo" | Toast "Undo" |
| **Undo pressed** | Restore API → card returned | Restore API → card returned |
| **Undo expired** | Permanent delete | Permanent delete |
| **Error** | Banner "Error" | Banner "Error" |

### Transitions

| Action | Transition |
|--------|------------|
| Swipe → [Delete] (mobile) | Delete API → Toast "Undo" |
| [Delete] button (web) | Delete API → Toast "Undo" |
| [Undo] | POST /restore → card returned |
| Undo expired | Permanent delete → card removed |
| Tap [⚙️] | **Support Menu** (D-SUP-03) |

### API

| Action | Endpoint | Method | Body | Response |
|--------|----------|--------|------|----------|
| Delete | `DELETE /api/v1/collections/{id}` | DELETE | `{undo: true}` | `{success: true, undo_expires_in: 5}` |
| Restore | `POST /api/v1/collections/{id}/restore` | POST | — | `{success: true}` |
| Permanent delete | `DELETE /api/v1/collections/{id}` | DELETE | `{permanent: true}` | `{success: true}` |

---

## Collections Screens — API Summary

| Category | Endpoint | Method | Used in |
|----------|----------|--------|---------|
| Collection | `/api/v1/collections` | GET | 5.1, 5.4 |
| Collection | `/api/v1/collections` | POST | 5.2 |
| Collection | `/api/v1/collections/{id}` | DELETE | 5.5 |
| Collection | `/api/v1/collections/{id}/restore` | POST | 5.5 |
| Collection | `/api/v1/collections/{id}/items` | POST | 5.3, 5.4 |
| Collection | `/api/v1/collections/{id}/items/{item_id}` | DELETE | 5.3, 5.4 |
| Collection | `/api/v1/collections/{id}` | PATCH | 5.3, 5.4 |

---

## RN-реализация (единая кодовая база)

> Стек: React Native + TypeScript, Expo SDK (Managed), expo-router (ADR-014).
> Платформенные различия — в `ios/spec.md` / `android/spec.md` (оверрайды), не отдельные реализации.

### Компоненты
| Компонент | Экран | Примечание |
|-----------|-------|------------|
| `CollectionCard` | 5.1 | карточка набора (счётчик позиций, дата) |
| `SwipeableRow` | 5.1 | жест удаления + Undo toast |
| `CollectionForm` | 5.2 / 5.3 | имя (required), описание |
| `CollectionItemsList` | 5.4 | позиции и действия над ними |
| `RestoreToast` | 5.5 | восстановление удалённого набора |

### Состояния
| Состояние | Реализация |
|-----------|-----------|
| loading / empty / content / error | единый хук состояния экрана в `src/mobile-rn` |

### API mapping
| Действие | Метод клиента | Endpoint |
|----------|---------------|----------|
| Список наборов | `api.collections.list()` | `GET /api/v1/collections` |
| Создать набор | `api.collections.create(payload)` | `POST /api/v1/collections` |
| Изменить набор | `api.collections.update(id, patch)` | `PATCH /api/v1/collections/{id}` |
| Удалить набор | `api.collections.remove(id)` | `DELETE /api/v1/collections/{id}` |
| Восстановить | `api.collections.restore(id)` | `POST /api/v1/collections/{id}/restore` |
| Позиции набора | `api.collections.items(id)` / `addItem` / `removeItem` | `GET` / `POST /api/v1/collections/{id}/items`, `DELETE .../items/{item_id}` |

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

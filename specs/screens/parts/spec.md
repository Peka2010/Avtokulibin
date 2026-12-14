---
spec: parts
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
    test_file: "src/web/tests/tests/parts.spec.ts"
  ios:
    status: pending
    file: "src/mobile/ios/AutoKulibin/Views/PartsView.swift"
  android:
    status: pending
    file: "src/mobile/android/app/src/main/java/com/autokulibin/ui/screen/PartsScreen.kt"
scope:
  - "4.1"
  - "4.2"
  - "4.3"
  - "4.4"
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

# Parts Screens Specification — АвтоКулибин

**Phase:** 4 — Parts Selection (S-31 through S-37)
**Screens:** 4 screens (4.1, 4.2, 4.3/S-35, 4.4/S-37)

---

## Screen 4.1 — Parts List (S-31, S-34)

**Context:** Displayed after confirming diagnosis. Shows parts recommended by the AI diagnosis.

### Wireframe

```
┌─────────────────────────────────────────┐
│  ← Back            [Share] [Save]       │
│                                          │
│  Parts Selection                         │
│  Toyota Camry 2020                       │
│                                          │
│  🔍 [Filters: Brand ▼  Price ▼  Rating ▼]│
│                                          │
│  3 results                               │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🔧 Brembo Brake Pads              │  │
│  │      Art: GBG2487T                 │  │
│  │      Compatibility: ████████ 95%   │  │
│  │      from 4,500 ₽                   │  │
│  │      [Compare] [Details]           │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🔧 TRW Brake Pads                 │  │
│  │      Art: GDB1550                  │  │
│  │      Compatibility: ███████ 90%    │  │
│  │      from 3,800 ₽                   │  │
│  │      [Compare] [Details]           │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Show 1 more result                      │
│                                          │
│  [⚙️]                                    │
└─────────────────────────────────────────┘
```

### Part Card Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Part UUID |
| `name` | string | Name |
| `article` | string | OEM article |
| `manufacturer` | string | Manufacturer |
| `country` | string | Country |
| `price_from` | number | Min price |
| `compatibility` | decimal (0-1) | Compatibility with car |
| `in_stock` | boolean | In stock |
| `is_selected` | boolean | Selected in collection |

### Filter Validation

| Filter | Type | Range |
|--------|------|-------|
| Brand | Select | Multi-select |
| Price | Range | from → to (₽) |
| Rating | Slider | 0–5 ⭐ |
| Compatibility | Slider | 0%–100% |
| In Stock | Toggle | only in_stock |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Не нашли запчасть?" |

### States

| State | Description |
|-------|-------------|
| **Loading** | Skeleton cards |
| **Empty** | "No parts found." |
| **Populated** | Part cards with compatibility bars |
| **Filtered** | Active filters shown |
| **Refreshing** | Pull-to-refresh |

### Transitions

| Action | Transition |
|--------|------------|
| Tap "Details" | **Screen 4.2 (Part Details)** |
| Tap "Compare" | Comparison sheet |
| Tap [Share] | Share sheet (native iOS/Android) |
| Tap [⚙️] | **Support Menu** (D-SUP-03) |

### API

| Action | Endpoint | Method | Response |
|--------|----------|--------|----------|
| Parts list | `GET /api/v1/parts/search?diagnosis_id=XX` | GET | `{parts: [...], total, page}` |
| Select part | `POST /api/v1/collections/items` | POST | `{item}` |

---

## Screen 4.2 — Part Details + Analogs (S-32, S-33)

**Context:** User taps "Details" on a part card.

### Wireframe

```
┌─────────────────────────────────────────┐
│  ← Back                                  │
│                                          │
│  Brembo Brake Pads                       │
│  Art: GBG2487T                          │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │    [Part Image]                    │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Manufacturer: Brembo (Italy)            │
│  Compatibility: ████████ 95%             │
│  Price: from 4,500 ₽                     │
│  In Stock: ✅ Yes                        │
│  Rating: ⭐⭐⭐⭐☆ 4.5                   │
│                                          │
│  ──────────────────────────────────     │
│                                          │
│  ANALOGS (5 items)                       │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  TRW GDB1550    from 3,800 ₽  90%  │  │
│  │  [Select]                            │  │
│  └────────────────────────────────────┘  │
│  ┌────────────────────────────────────┐  │
│  │  ATE 13.0441-1001.3 from 4,200 ₽  │  │
│  │  [Select]                            │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  [Add to Collection]               │  │
│  └────────────────────────────────────┘  │
│                                          │
│  [⚙️]                                    │
└─────────────────────────────────────────┘
```

### Part Detail Fields

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Name |
| `article` | string | Article |
| `manufacturer` | string | Manufacturer |
| `country` | string | Country of origin |
| `price` | number | Price |
| `compatibility` | decimal | Compatibility 0–100% |
| `in_stock` | boolean | Availability |
| `rating` | decimal | Rating 0–5 |
| `description` | text | Description |
| `images[]` | url[] | Image URLs |

### Analog Fields

| Field | Type | Description |
|-------|------|-------------|
| `article` | string | Article |
| `price` | number | Price |
| `compatibility` | decimal | Compatibility |
| `is_selected` | boolean | Selected |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Не нашли запчасть?" |

### States

| State | Description |
|-------|-------------|
| **Default** | Part details displayed |
| **Loading** | Skeleton content |
| **Selecting analog** | Analog card highlighted |
| **Adding to collection** | Spinner on button |
| **Success** | Toast "Added to collection" |

### Transitions

| Action | Transition |
|--------|------------|
| Tap "Select" on analog | Mark analog as selected, update UI |
| Tap "Add to Collection" | POST `/collections/items` → stay on screen |
| Tap [Share] | Share sheet |
| Tap [⚙️] | **Support Menu** (D-SUP-03) |

### API

| Action | Endpoint | Method | Response |
|--------|----------|--------|----------|
| Get part | `GET /api/v1/parts/{id}` | GET | `{part}` |
| Get analogs | `GET /api/v1/parts/{id}/analogs` | GET | `{analogs: [...]}` |

---

## Screen 4.3 — Collection View (Cart) (S-35)

**Context:** Summary page of selected parts. No temporary cart needed.

### Wireframe

```
┌─────────────────────────────────────────┐
│  ← Back            [Share]  [⚙️]       │  ← Header: back + share + support
│                                          │
│  Parts Collection                        │
│  Toyota Camry 2020 · 4 parts             │
│                                          │
│  ──────────────────────────────────     │
│  12,800 ₽                               │
│  ──────────────────────────────────     │
│                                          │
│  ┌─────────────────────────────────────┐ │
│  │  🚗 Brembo Brake Pads               │ │
│  │     Art: GBG2487T · 4,500 ₽        │ │
│  │     Compatibility: ████████ 95%     │ │
│  │     [⚙️]  [-]  2  [+]              │ │  ← Support + Qty
│  └─────────────────────────────────────┘ │
│                                          │
│  ┌─────────────────────────────────────┐ │
│  │  🚗 TRW Brake Disc                  │ │
│  │     Art: GDB1550 · 3,800 ₽         │ │
│  │     Compatibility: ███████ 90%      │ │
│  │     [⚙️]  [-]  1  [+]              │ │
│  └─────────────────────────────────────┘ │
│                                          │
│  ┌─────────────────────────────────────┐ │
│  │  🚗 ATE Brake Fluid                  │ │
│  │     Art: 13.0441 · 800 ₽           │ │
│  │     Compatibility: ████████ 95%     │ │
│  │     [⚙️]  [-]  1  [+]              │ │
│  └─────────────────────────────────────┘ │
│                                          │
│  ┌─────────────────────────────────────┐ │
│  │  🚗 Mann Oil Filter                  │ │
│  │     Art: W712/95 · 500 ₽           │ │
│  │     Compatibility: ███████ 85%      │ │
│  │     [⚙️]  [-]  1  [+]              │ │
│  └─────────────────────────────────────┘ │
│                                          │
│  ──────────────────────────────────     │
│  Total: 12,800 ₽                         │
│  ──────────────────────────────────     │
│                                          │
│  ┌─────────────────────────────────────┐ │
│  │  💾 Save as Collection               │ │
│  └─────────────────────────────────────┘ │
│                                          │
│  ┌─────────────────────────────────────┐ │
│  │  🔄 Continue Parts Selection         │ │
│  └─────────────────────────────────────┘ │
└─────────────────────────────────────────┘
```

### Fields

| Field | Type | Required | Max | Description |
|-------|------|:--------:|-----|-------------|
| `items[]` | Array | — | ∞ | Selected parts |
| `items[].part_id` | UUID | ✅ | — | Part UUID |
| `items[].name` | string | — | 100 | Name |
| `items[].article` | string | — | 50 | OEM article |
| `items[].price` | number | ✅ | — | Price per unit |
| `items[].qty` | number | ✅ | 99 | Quantity (min: 1) |
| `items[].compatibility` | decimal | — | 1.0 | Compatibility 0-100% |
| `total_items` | number | — | — | Sum of all part quantities |
| `total_price` | number | — | — | Total cost |
| `car_id` | UUID | ✅ | — | Car link |

### Validation

| Rule | Condition | Message |
|------|-----------|---------|
| Qty min | `qty >= 1` | "Минимум 1 шт" |
| Qty max | `qty <= 99` | "Максимум 99 шт" |
| Price update | On qty change → `total = price * qty` | Auto recalculation |
| Total refresh | On add/remove part | Auto recalculation |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Проблема с подборкой?" |

### States

| State | Description | UI |
|-------|-------------|-----|
| **Empty** | Nothing selected | "You haven't selected parts yet. [Start selection]" + button → Screen 4.1 |
| **Populated** | Parts selected | List with [+]/[-] and total |
| **Updating qty** | Changing quantity | Spinner on [-]/[+] button, 300ms lock |
| **Saving** | Saving collection | Overlay with "Saving..." + spinner |
| **Success** | Saved | Toast "Collection saved!" → auto-redirect to Screen 4.4 |

### Transitions

| Action | Transition |
|--------|------------|
| Tap "Save as Collection" | **Screen 4.4 (S-37)** |
| Tap "Continue Parts Selection" | **Screen 4.1 (Parts List)** |
| Tap part in list | **Screen 4.2 (Part Details)** |
| [-] on qty | Update qty inline → recalc price |
| [+] on qty | Update qty inline → recalc price |
| Tap [Share] | Share sheet (native iOS/Android) |
| Tap [⚙️] on card | **Support Menu** (D-SUP-03) |
| Tap [⚙️] in header | **Support Menu** (D-SUP-03) |

### API

| Action | Endpoint | Method | Body | Response |
|--------|----------|--------|------|----------|
| GET cart items | `GET /api/v1/carts/me/items` | GET | — | `{items: [...], total_price}` |
| UPDATE qty | `PATCH /api/v1/carts/items/{id}` | PATCH | `{qty: 2}` | `{success: true, new_total}` |
| ADD item | `POST /api/v1/carts/items` | POST | `{part_id, qty: 1}` | `{success: true, item}` |
| REMOVE item | `DELETE /api/v1/carts/items/{id}` | DELETE | — | `{success: true}` |

---

## Screen 4.4 — Save Collection (S-37)

**Context:** User taps "Save as Collection" on the Cart screen. Auto-name: `[DD.MM] Name — Car`. Uniqueness by `name + user_id`. Duplicates forbidden.

### Wireframe (Modal / Sheet)

```
┌─────────────────────────────────────────┐
│                    Save Collection       │
│                                          │
│  Save 4 parts as collection?             │
│                                          │
│  ┌─────────────────────────────────────┐ │
│  │  Collection name:                   │ │
│  │  [09.11] Brakes — Camry 2020    ]  │ │  ← Auto-proposed |
│  │                                     │ │
│  │  Car: Toyota Camry 2020             │ │
│  │      [Change ▼]                    │ │
│  └─────────────────────────────────────┘ │
│                                          │
│  Collection contents:                    │
│  ┌─────────────────────────────────────┐ │
│  │  ☑ Brembo Brake Pads (x2)          │ │
│  │     4,500 ₽ · 9,000 ₽               │ │
│  │  ☑ TRW Brake Disc (x1)             │ │
│  │     3,800 ₽ · 3,800 ₽               │ │
│  │  ☑ ATE Brake Fluid (x1)            │ │
│  │     800 ₽ · 800 ₽                   │ │
│  │  ☑ Mann Oil Filter (x1)            │ │
│  │     500 ₽ · 500 ₽                   │ │
│  └─────────────────────────────────────┘ │
│                                          │
│  Total: 14,100 ₽                         │
│                                          │
│  ┌─────────────────────────────────────┐ │
│  │  [Save Collection]                  │ │
│  └─────────────────────────────────────┘ │
│                                          │
│  ┌─────────────────────────────────────┐ │
│  │  [Cancel]                            │ │
│  └─────────────────────────────────────┘ │
└─────────────────────────────────────────┘
```

### Fields

| Field | Type | Required | Max | Description |
|-------|------|:--------:|-----|-------------|
| `name` | string | ✅ | 100 | Collection name (auto-proposed `[DD.MM] Name — Car`) |
| `car_id` | UUID | ✅ | — | Car (auto-proposed) |
| `items[]` | Array | ✅ | — | Contents (readonly) |
| `total_price` | number | — | — | Total (auto-calculated) |

### Validation

| Rule | Condition | Message |
|------|-----------|---------|
| Name required | `name.length >= 3` | "Минимум 3 символа" |
| Name max | `name.length <= 100` | "Name too long (max 100)" |
| Items required | `items.length >= 1` | "Nothing to save" |
| Car required | `car_id !== null` | "Select a car" |
| Duplicates | `!exists(name, user_id)` | "Collection with this name already exists" |

### States

| State | Description | UI |
|-------|-------------|-----|
| **Default** | Form with auto-proposed name | name/car fields editable, contents readonly |
| **Editing name** | User edits name | Input focused, keyboard visible |
| **Saving** | Sending to server | Spinner on "Save", disabled input |
| **Success** | Collection saved | Toast "Collection saved!" → auto-redirect to Screen 5.1 |
| **Error** | Server error | Banner + "Retry" button |
| **Duplicate** | Name taken | Inline validation, red text |

### Transitions

| Action | Transition |
|--------|------------|
| Tap "Save Collection" | POST `/collections` → **Screen 5.1 (Collections Overview)** |
| Tap "Cancel" | Close modal → **Screen 4.3 (Cart)** |
| Tap "Change" (car) | **Screen 2.1 (Garage Overview)** |

### API

| Action | Endpoint | Method | Body | Response |
|--------|----------|--------|------|----------|
| Create collection | `POST /api/v1/collections` | POST | `{name, car_id, items: [...]}` | `{id, success}` |
| Check duplicate | `GET /api/v1/collections?name=X` | GET | — | `{exists: true/false}` |

---

## Parts Screens — API Summary

| Category | Endpoint | Method | Used in |
|----------|----------|--------|---------|
| Parts | `/api/v1/parts/search` | GET | 4.1 |
| Parts | `/api/v1/parts/{id}` | GET | 4.2 |
| Parts | `/api/v1/parts/{id}/analogs` | GET | 4.2 |
| Collections | `/api/v1/collections` | GET | 5.1 |
| Collections | `/api/v1/collections` | POST | 5.2 |
| Collections | `/api/v1/collections/{id}` | DELETE | 5.3 |
| Collections | `/api/v1/collections/{id}/items` | POST | 5.3 |

---

## RN-реализация (единая кодовая база)

> Стек: React Native + TypeScript, Expo SDK (Managed), expo-router (ADR-014).
> Платформенные различия — в `ios/spec.md` / `android/spec.md` (оверрайды), не отдельные реализации.

### Компоненты
| Компонент | Экран | Примечание |
|-----------|-------|------------|
| `PartSearchBar` | 4.1 | поиск + фильтры, debounce 300 мс |
| `PartCard` | 4.1 | название, OEM, цена, наличие |
| `AnalogAccordion` | 4.2 | группа аналогов + копирование OEM |
| `QtyStepper` | 4.3 | количество в корзине |
| `CollectionSaveSheet` | 4.4 | модалка сохранения набора |

### Состояния
| Состояние | Реализация |
|-----------|-----------|
| loading / empty / content / error | единый хук состояния экрана в `src/mobile-rn` |

### API mapping
| Действие | Метод клиента | Endpoint |
|----------|---------------|----------|
| Поиск запчастей | `api.parts.search(query)` | `GET /api/v1/parts/search` |
| Детали запчасти | `api.parts.getById(id)` | `GET /api/v1/parts/{id}` |
| Аналоги | `api.parts.analogs(id)` | `GET /api/v1/parts/{id}/analogs` |
| Позиции корзины | `api.cart.items()` | `GET /api/v1/carts/me/items` |
| Добавить в корзину | `api.cart.addItem(payload)` | `POST /api/v1/carts/items` |
| Изменить / удалить позицию | `api.cart.updateItem(id, patch)` / `api.cart.removeItem(id)` | `PATCH` / `DELETE /api/v1/carts/items/{id}` |
| Сохранить набор | `api.collections.create(payload)` | `POST /api/v1/collections` |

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

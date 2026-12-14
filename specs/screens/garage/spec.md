---
spec: garage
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
    test_file: "src/web/tests/tests/navigation.spec.ts"
  ios:
    status: pending
    file: "src/mobile/ios/AutoKulibin/Views/GarageView.swift"
  android:
    status: pending
    file: "src/mobile/android/app/src/main/java/com/autokulibin/ui/screen/GarageScreen.kt"
scope:
  - "2.1"
  - "2.2"
  - "2.3"
  - "2.4"
  - "2.5"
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

# Garage Screens Specification — АвтоКулибин

**Phase:** 2 — Garage Management
**Screens:** 5 screens (2.1, 2.2, 2.3, 2.4, 2.5)
**Scenarios:** S-10 through S-14

---

## Screen 2.1 — Garage Overview (S-10)

**Context:** Displayed after login. Shows user's car list with search and management capabilities.

### Wireframe

```
┌─────────────────────────────────────────┐
│  Мои автомобили              + Add      │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🔍 Поиск автомобиля...              │  │  <-- Smart input
│  └────────────────────────────────────┘  │
│                                          │
│  ─────── Результаты ───────              │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🚗  Toyota Camry                  │  │
│  │      2020 · 2.5L                   │  │
│  │      Гос: 001ААР799                │  │
│  │      Основная · 3 диагностики       │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🚗  Honda CR-V                    │  │
│  │      2018 · 1.5T                   │  │
│  │      Гос: 777ВВВ123                │  │
│  │      1 диагностика                 │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  + Добавить автомобиль              │  │
│  └────────────────────────────────────┘  │
│                                          │
│  [⚙️]                                    │
└─────────────────────────────────────────┘
```

### Smart Search Logic

| Input | Recognition | Search By | API Query |
|-------|-------------|-----------|-----------|
| `Toyota` | Brand | `make = 'Toyota'` | `q=Toyota&type=brand` |
| `Camry` | Model | `model LIKE '%Camry%'` | `q=Camry&type=model` |
| `001ААР799` | License plate | `license_plate` | `q=001ААР799&type=plate` |
| `2020` | Year | `year = 2020` | `q=2020&type=year` |
| Mixed | Mixed | Multiple | `type=mixed` |

### Fields

| # | Field | Type | Required | Description |
|---|-------|------|:--------:|-------------|
| 1 | `cars` | List | — | User's car list |
| 2 | `search_query` | TextField | ❌ | Unified input: model / brand / license plate / year |
| 3 | `detected_type` | Enum (internal) | — | Auto-detected: `model`, `plate`, `brand`, `year` |

**Car Card Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Primary key |
| `make` | string | Make |
| `model` | string | Model |
| `year` | number | Year |
| `engine` | string? | Engine volume (optional) |
| `is_primary` | boolean | Flag for primary car |
| `diagnosis_count` | number | Diagnosis count |
| `created_at` | datetime | Creation date |

### Swipe-to-Delete Mechanic

| State | Action |
|-------|--------|
| **Default** | "Delete" button hidden on the right |
| **Drag** | User drags "Delete" button to the left |
| **Release (Left)** | Confirmation modal opens (Screen 2.4) |
| **Release (Center/Right)** | Button bounces back, action cancelled |

### Validation

| Rule | Condition | Error Message |
|------|-----------|---------------|
| Max cars | `cars.length < 10` (B2C) / 1000+ (B2B) | "Максимум 10 автомобилей" |
| Ownership | `car.user_id === current_user_id` | Server-side check |

### Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `max_cars_per_user` | 10 (B2C) / 1000+ (B2B) | Car limit |
| `search_debounce` | 300ms | Search debounce |
| `plate_format_clean` | Remove spaces | `001 ААР 799` → `001ААР799` |
| `case_insensitive` | true | `camry` = `Camry` |
| `fuzzy_match` | true | `Cam` → `Camry` |
| `min_length` | 2 characters | Start search from 2 chars |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Не добавляется авто?" |

### States

| State | Description |
|-------|-------------|
| **Loading** | Skeleton cards (3 placeholders) |
| **Empty** | "У вас пока нет автомобилей" + "Add" button |
| **Populated** | List of cards |
| **Filtered (Model)** | Hint "Найдено по модели 'Camry'" |
| **Filtered (Plate)** | Hint "Найдено по госномеру '001ААР799'" |
| **Refreshing** | Pull-to-refresh indicator |
| **Deleted** | Card deletion animation |
| **Offline** | Cached data + badge "Нет сети" |

### Transitions

| Action | Transition |
|--------|------------|
| Tap "Add" | **Screen 2.2 (Add Car)** |
| Tap car card | **Screen 2.3 (Car Details)** |
| Swipe-to-delete + confirm | POST `DELETE /cars/{id}` → update list |
| Tap "← Back" | Dashboard (0.1) |

### API

| Action | Endpoint | Method | Query Params | Response |
|--------|----------|--------|--------------|----------|
| Car list | `GET /api/v1/cars` | GET | `?q=Camry&type=model` | `{cars: [...], total, account_type}` |
| Delete car | `DELETE /api/v1/cars/{id}` | DELETE | `{new_primary_id?: UUID}` | `{success: true}` |
| Set primary | `PATCH /api/v1/cars/{id}/set-primary` | PATCH | — | `{success: true}` |

---

## Screen 2.2 — Add Car (S-11)

**Context:** User taps "+" to add a new car to the garage.

### Wireframe

```
┌─────────────────────────────────────────┐
│  ← Back                    ✓ Done      │
│                                          │
│  Добавьте автомобиль                     │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🔍  Поиск: Toyota Camry 2020      │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Результат поиска:                       │
│  ┌────────────────────────────────────┐  │
│  │  Toyota         │  Camry           │  │
│  │  2020           │  2.5L / 3.5L     │  │
│  │  ━━━━━━━━━━━━━  ━━━━━━━━━━━━━━━━━  │  │
│  │  45 432 записи  │  128 модификаций │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ──────── ИЛИ ────────                   │
│                                          │
│  Ввести вручную                          │
│  ┌────────────────────────────────────┐  │
│  │  Марка: Toyota              v      │  │
│  │  Модель: Camry              v      │  │
│  │  Год:     2020                v    │  │
│  │  VIN:    4T1B__________     (оп.)  │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │        Продолжить (disabled)        │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Пропустить                              │
│                                          │
│  [⚙️]                                    │
└─────────────────────────────────────────┘
```

### Fields

| # | Field | Type | Required | Description |
|---|-------|------|:--------:|-------------|
| 1 | `search_query` | TextField | — | Catalog search |
| 2 | `selected_car` | SelectedItem | — | Selected from catalog |
| 3 | `make` | SelectField | ✅ | Make |
| 4 | `model` | SelectField | ✅ | Model |
| 5 | `year` | SelectField | ✅ | Year |
| 6 | `vin` | TextField | ❌ | VIN (17 chars) |

### Validation

| Rule | Condition | Error Message |
|------|-----------|---------------|
| Make | `make !== null` | "Выберите марку" |
| Model | `model !== null` | "Выберите модель" |
| Year | `1900 ≤ year ≤ currentYear+1` | "Укажите год выпуска" |
| VIN (if entered) | `vin.length === 17 && /^[A-HJ-NPR-Z0-9]{17}$/.test(vin)` | "VIN должен содержать 17 символов" |
| VIN (case) | `vin === vin.toUpperCase()` | "VIN в верхнем регистре" |

### Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `year_range` | 1900 — currentYear+1 | Year range |
| `vin_length` | 17 | Fixed length |
| `vin_charset` | `[A-HJ-NPR-Z0-9]` | Excludes I, O, Q |
| `max_cars_per_user` | 10 | Car limit |
| `search_debounce` | 300ms | Search debounce |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Не добавляется авто?" |

### States

| State | Description |
|-------|-------------|
| **Default** | Empty search, empty form |
| **Searching** | Spinner in search field |
| **Results** | Result list under search |
| **Selected** | Result card populated, VIN optional |
| **Form Filled** | All required fields filled |
| **Saving** | Button disabled + spinner |
| **Success** | Redirect to Garage |

### Transitions

| Action | Transition |
|--------|------------|
| Submit (form valid) | POST `/cars` → **Screen 2.1 (Garage Overview)** |
| Tap "Пропустить" | Skip → **Screen 2.1** |
| Tap "← Back" | **Screen 2.1** |

### API

| Action | Endpoint | Method | Response |
|--------|----------|--------|----------|
| Catalog search | `GET /api/v1/cars/catalog/search?q=...` | GET | `{cars: [{make, model, year, variants}]}` |
| Create car | `POST /api/v1/cars` | POST | `{car_id, make, model, year, vin_encrypted}` |

---

## Screen 2.3 — View and Edit Car (S-12, S-14)

**Context:** Displayed when user taps a car card in the garage.

### Wireframe

```
┌─────────────────────────────────────────┐
│  ← Back              [Edit] [•••]      │
│                                          │
│  Toyota Camry 2020                      │
│  ──────────────────────────────────     │
│                                          │
│  🚗 Toyota Camry 2.5L                   │
│  Год: 2020                               │
│  Гос. номер: 001ААР799                  │
│  VIN: 4T1B•••••••••••••                 │
│                                          │
│  Статус: [Основной авто] ✓               │
│                                          │
│  ──────────────────────────────────     │
│                                          │
│  📊 Статистика                           │
│  • Диагнозов: 3                          │
│  • Подборок: 1                           │
│  • Техкарт: 2                            │
│  • Заказов: 4                            │
│                                          │
│  ──────────────────────────────────     │
│                                          │
│  [🔧 Начать диагностику]                 │
│  [📋 История техкарт]                    │
│  [📦 Заказы]                             │
│                                          │
│  ──────────────────────────────────     │
│                                          │
│  [Сделать основным]                      │
│                                          │
│  [Удалить] (red text, centered)          │
│                                          │
│  [⚙️]                                    │
└─────────────────────────────────────────┘
```

### Fields

| Field | Type | Required | Description |
|-------|------|:--------:|-------------|
| `make` | Text | — | Make (non-editable) |
| `model` | Text | — | Model (non-editable) |
| `year` | Number | — | Year (non-editable) |
| `license_plate` | Text | ❌ | License plate (editable) |
| `vin` | Text | ❌ | VIN (editable, masked *) |
| `is_primary` | Toggle | — | Primary car flag |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Не добавляется авто?" |

### States

| State | Description |
|-------|-------------|
| **Default** | Car details displayed |
| **Editing** | Edit mode active, fields editable |
| **Saving** | Save in progress, disabled buttons |
| **Success** | Toast "Saved" |
| **Error** | Banner with error message |

### Transitions

| Action | Transition |
|--------|------------|
| Tap "🔧 Начать диагностику" | **Screen 3.1 (Select Car for Diagnosis)** |
| Tap "📋 История техкарт" | **Screen 8.2 (Tech Card History)** |
| Tap "📦 Заказы" | **Screen 5.1 (Collections List)** |
| Tap "Сделать основным" | `PATCH /cars/{id}/set-primary` → update |
| Tap "Удалить" | **Screen 2.4 (Delete Confirmation)** |
| Tap [Edit] | Inline edit mode |
| Tap [•••] | More options menu |
| Tap [⚙️] | **Support Menu** (D-SUP-03) |

### API

| Action | Endpoint | Method | Body | Response |
|--------|----------|--------|------|----------|
| Get car | `GET /api/v1/cars/{id}` | GET | — | `{car: {...}}` |
| Update car | `PATCH /api/v1/cars/{id}` | PATCH | `{license_plate?, vin?}` | `{success: true}` |
| Set primary | `PATCH /api/v1/cars/{id}/set-primary` | PATCH | — | `{success: true}` |
| Delete car | `DELETE /api/v1/cars/{id}` | DELETE | `{new_primary_id?: UUID}` | `{success: true}` |

---

## Screen 2.4 — Delete Confirmation (S-13)

**Context:** User swiped delete button left on a garage car card and tapped it.

### Wireframe (Modal)

```
┌─────────────────────────────────────────┐
│  (Overlay dimmed)                        │
│  ┌─────────────────────────────────────┐│
│  │                    Удаление          ││
│  │                                     ││
│  │  Убрать Toyota Camry 2020 из гаража?││
│  │                                     ││
│  │  Вы потеряете доступ                ││
│  │  к этому автомобилю.                ││
│  │                                     ││
│  │  [Отмена]              [Удалить]     ││
│  │                             (red)    ││
│  └─────────────────────────────────────┘│
└─────────────────────────────────────────┘
```

### Primary Car Logic

| Scenario | Logic |
|----------|-------|
| **Not Primary** | Show modal above → `DELETE /cars/{id}` |
| **Is Primary** | 1. Auto-suggest first remaining car as new Primary<br>2. Modal: *"Toyota Corolla 2018 will be set as primary"*<br>3. Buttons: **"Confirm"** / **"Choose another"**<br>4. "Choose another" → radio buttons with car list |

### Deletion Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `retain_data` | true | Data (diagnoses, tech cards) preserved in server archive for ML |
| `sever_relationship` | true | Only car-user relationship is deleted |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Не добавляется авто?" |

### Transitions

| Action | Transition |
|--------|------------|
| Tap "Удалить" | `DELETE /cars/{id}` → **Screen 2.1 (Garage Overview)** |
| Tap "Отмена" | Close modal → stay on Screen 2.3 |

---

## Screen 2.5 — Set Primary (S-14)

| Field | Type | Description |
|-------|------|-------------|
| `is_primary` | Toggle | Toggle on car card |

### API

| Action | Endpoint | Method |
|--------|----------|--------|
| Set primary | `PATCH /api/v1/cars/{id}/set-primary` | PATCH |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Не добавляется авто?" |

---

## Garage Screens — API Summary

| Category | Endpoint | Method | Used in |
|----------|----------|--------|---------|
| Cars | `/api/v1/cars` | GET | 2.1 |
| Cars | `/api/v1/cars` | POST | 2.2 |
| Cars | `/api/v1/cars/{id}` | PATCH | 2.3 |
| Cars | `/api/v1/cars/{id}` | DELETE | 2.4 |
| Cars | `/api/v1/cars/{id}/set-primary` | PATCH | 2.5 |
| Catalog | `/api/v1/cars/catalog/search` | GET | 2.2 |

---

## RN-реализация (единая кодовая база)

> Стек: React Native + TypeScript, Expo SDK (Managed), expo-router (ADR-014).
> Платформенные различия — в `ios/spec.md` / `android/spec.md` (оверрайды), не отдельные реализации.

### Компоненты
| Компонент | Экран | Примечание |
|-----------|-------|------------|
| `CarCard` | 2.1 | карточка авто (модель, год, пробег, badge primary) |
| `SwipeableRow` | 2.1 | жест удаления + Undo toast (механика — в base spec) |
| `CatalogSearch` | 2.1 / 2.2 | smart search с debounce, автодополнение марки/модели |
| `CarForm` + `VinScanner` | 2.2 / 2.3 | поля авто + скан VIN (`expo-camera`) |
| `DeleteConfirmSheet` | 2.4 | modal подтверждения с consequence-текстом |
| `PrimaryBadge` | 2.5 | метка основного авто, `set-primary` |

### Состояния
| Состояние | Реализация |
|-----------|-----------|
| loading / empty / content / error | единый хук состояния экрана в `src/mobile-rn` |

### API mapping
| Действие | Метод клиента | Endpoint |
|----------|---------------|----------|
| Список авто | `api.garage.listCars()` | `GET /api/v1/cars` |
| Поиск по каталогу | `api.garage.searchCatalog(q)` | `GET /api/v1/cars/catalog/search` |
| Добавить авто | `api.garage.createCar(payload)` | `POST /api/v1/cars` |
| Изменить авто | `api.garage.updateCar(id, payload)` | `PATCH /api/v1/cars/{id}` |
| Удалить авто | `api.garage.deleteCar(id)` | `DELETE /api/v1/cars/{id}` |
| Сделать основным | `api.garage.setPrimary(id)` | `PATCH /api/v1/cars/{id}/set-primary` |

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

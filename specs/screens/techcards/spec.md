---
spec: techcards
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
    test_file: "src/web/tests/tests/techcards.spec.ts"
  ios:
    status: pending
    file: "src/mobile/ios/AutoKulibin/Views/TechCards/"
  android:
    status: pending
    file: "src/mobile/android/app/src/main/java/com/autokulibin/ui/screen/TechCards/"
scope:
  - "6.1"
  - "6.2"
  - "6.3"
  - "6.4"
  - "6.5"
  - "8.2"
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

# TechCards Screens Specification — АвтоКулибин

**Phase:** 6 — TechCards + 8 — History (techcard section)
**Screens:** 6 screens (6.1, 6.2, 6.3, 6.4, 6.5, 8.2)
**Scenarios:** S-50 through S-54, S-72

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
| **6.1** | Generate TechCard (S-50) | S-50 |
| **6.2** | View TechCard (S-51) | S-51 |
| **6.3** | Review TechCard (S-52) | S-52 |
| **6.4** | Export DOCX (S-53) | S-53 |
| **6.5** | Re-generate TechCard (S-54, D-MISS-05) | S-54 |
| **8.2** | TechCard History (S-72) | S-72 |

---

## Screen 6.1 — Generate TechCard (S-50)

**Context:** After confirming diagnosis, user selects a collection and generates a techcard.

### Wireframe

```
┌─────────────────────────────────────────┐
│  ← Back                                  │
│                                          │
│  Формирование техкарты                   │
│                                          │
│  Диагностика: Износ тормозных колодок    │
│  Toyota Camry 2020                       │
│                                          │
│  Выберите подборку:                      │
│  ┌────────────────────────────────────┐  │
│  │  🔧 Тормоза — Camry 2020          │  │
│  │      4 запчастей · 12 800 ₽       │  │
│  │      [Выбрать]                    │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  Диагностика: Износ колодок        │  │
│  │  (Авто-сгенерированная)           │  │
│  │      4 позиции · 12 800 ₽         │  │
│  │      [Выбрать]                    │  │
│  └────────────────────────────────────┘  │
└─────────────────────────────────────────┘
```

### Fields

| Field | Type | Source |
|-------|------|--------|
| `diagnosis_id` | UUID | From diagnosis result |
| `parts[]` | Array<{id, name, qty}> | From selected collection |
| `car_id` | UUID | From context |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Как формируется техкарта?" |

### States

| State | Description |
|-------|-------------|
| **Loading** | Skeleton collection cards |
| **Empty** | "Нет подборок. [Создать]" |
| **Populated** | List of selectable collections |
| **Generating** | Spinner on [Generate] |

### Transitions

| Action | Transition |
|--------|------------|
| [Выбрать] | POST /techcards/generate → **Screen 6.2 (View TechCard)** |
| Tap [⚙️] | **Support Menu** (D-SUP-03) |
| Tap "← Back" | **Screen 3.4 (Diagnosis Result)** |

### API

| Action | Endpoint | Method | Body | Response |
|--------|----------|--------|------|----------|
| Generate | `POST /api/v1/techcards/generate` | POST | `{diagnosis_id, car_id, parts[]}` | `{techcard_id, status}` |

---

## Screen 6.2 — View TechCard (S-51)

**Context:** Main techcard view. Shows works, parts, total cost, and actions.

### Wireframe

```
┌─────────────────────────────────────────┐
│  ← Back            [Share] [Export]     │
│                                          │
│  Техкарта                                │
│  Toyota Camry 2020                       │
│  Диагностика: Износ тормозных колодок    │
│  Сгенерирована: 2 окт 2026               │
│                                          │
│  📋 Выполняемые работы:                  │
│  ┌────────────────────────────────────┐  │
│  │  1. Снять колесо                    │  │
│  │  2. Снять суппорт                   │  │
│  │  3. Заменить колодки               │  │
│  │  4. Проверить диск                 │  │
│  │  5. Сборка и проверка              │  │
│  └────────────────────────────────────┘  │
│                                          │
│  📦 Необходимые запчасти:                │
│  ┌────────────────────────────────────┐  │
│  │  - Тормозные колодки Brembo GBG2487│  │
│  │    Арт: GBG2487T · 4 500 ₽ · x2   │  │
│  │  - Тормозная жидкость ATE 0.5л     │  │
│  │    Арт: 13.0441 · 800 ₽            │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ──────────────────────────────────     │
│  Итого запчастей: 5 300 ₽                │
│  ──────────────────────────────────     │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │      ⬇ Скачать DOCX                │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  [Пересмотреть] [Удалить]           │  │
│  └────────────────────────────────────┘  │
└─────────────────────────────────────────┘
```

### TechCard Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | TechCard UUID |
| `diagnosis_id` | UUID | Linked diagnosis |
| `car_id` | UUID | Linked car |
| `works[]` | Array<{step, description, time_min}> | List of works |
| `parts[]` | Array<{part_id, name, article, qty, price}> | Parts |
| `total_parts_cost` | number | Parts cost |
| `estimated_time_min` | number | Estimated time |
| `generated_at` | datetime | Creation date |
| `exported_at` | datetime? | DOCX export date |

### Validation

| Rule | Condition | Error Message |
|------|-----------|---------------|
| Parts required | `parts.length >= 1` | "Добавьте запчасти для генерации" |
| Works required | `works.length >= 1` | "Модель не смогла сгенерировать работы" |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Проблемы с техкартой?" |

### States

| State | Description |
|-------|-------------|
| **Loading** | Skeleton sections |
| **Populated** | Full techcard |
| **Exporting** | Spinner on [Download DOCX] |
| **Error** | "Generation failed" banner |

### Transitions

| Action | Transition |
|--------|------------|
| [Скачать DOCX] | GET /download → file download |
| [Пересмотреть] | **Screen 6.3 (Review TechCard)** |
| [Удалить] | Delete confirmation → **Screen 6.2 refreshed** |
| Tap [Share] | Native share sheet |
| Tap [Export] | Export options |
| Tap [⚙️] | **Support Menu** (D-SUP-03) |
| Tap "← Back" | **Screen 3.4 (Diagnosis Result)** |

### API

| Action | Endpoint | Method | Response |
|--------|----------|--------|----------|
| Get techcard | `GET /api/v1/techcards/{id}` | GET | `{techcard}` |
| Download | `GET /api/v1/techcards/{id}/download` | GET | File (.docx) |
| Delete | `DELETE /api/v1/techcards/{id}` | DELETE | `{success: true}` |

---

## Screen 6.3 — Review TechCard (S-52)

**Context:** Dialog for reviewing and updating techcard.

### Wireframe (Modal)

```
┌─────────────────────────────────────────┐
│                    Пересмотр             │
│                                          │
│  Что уточнить?                          │
│                                          │
│  [Добавить запчасти]                     │
│  [Изменить работы]                       │
│  [Добавить замечания]                    │
│  [Отмена]                                │
└─────────────────────────────────────────┘
```

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Как пересмотреть техкарту?" |

### States

| State | Description |
|-------|-------------|
| **Default** | Modal with 3 review options |
| **Adding parts** | Parts search → add to techcard |
| **Editing works** | Editable list of works |
| **Adding notes** | Text input for notes |

### Transitions

| Action | Transition |
|--------|------------|
| "Добавить запчасти" | **Screen 4.1 (Parts List)** with prefilled techcard |
| "Изменить работы" | Edit works inline in modal |
| "Добавить замечания" | Text input in modal |
| "Отмена" | Close modal → **Screen 6.2** |
| Tap [⚙️] | **Support Menu** (D-SUP-03) |

---

## Screen 6.4 — Export DOCX (S-53)

**Context:** DOCX download handling.

### Parameters

| Parameter | Value |
|-----------|-------|
| `filename` | `autokulibin_{car}_{date}.docx` |
| `expiry` | generation_time + 7 days |
| `format` | .docx (Word) |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Как скачать техкарту?" |

### Transitions

| Action | Transition |
|--------|------------|
| [Download] | GET /download → file download |
| Expired | POST /regenerate → refresh |
| Tap [⚙️] | **Support Menu** (D-SUP-03) |

### API

| Action | Endpoint | Method | Response |
|--------|----------|--------|----------|
| Generate DOCX | `GET /api/v1/techcards/{id}/download` | GET | File |
| Regenerate expired | `POST /api/v1/techcards/{id}/regenerate` | POST | `{techcard_id}` |

---

## Screen 6.5 — Re-generate TechCard (S-54, D-MISS-05)

**Context:** Auto-versioned re-generation. Shows full diagnosis preview in confirmation modal.

### Wireframe (on Screen 6.2)

```
┌─────────────────────────────────────────┐
│  ← Back            [Share] [Export]     │
│                                          │
│  Техкарта #TK-043                        │
│  Диагностика: Износ тормозных колодок v2 │
│  Создана: 09.11.2026                     │
│                                          │
│  [Основной контент техкарты...]          │
│                                          │
│  ──────────────────────────────────     │
│  Действия:                              │
│  ┌─────────────────────────────────────┐ │
│  │  📥 Скачать DOCX                     │ │
│  └─────────────────────────────────────┘ │
│  ┌─────────────────────────────────────┐ │
│  │  🔄 Сгенерировать заново (v2)        │ │
│  └─────────────────────────────────────┘ │
│  ┌─────────────────────────────────────┐ │
│  │  🗑  Удалить техкарту                │ │
│  └─────────────────────────────────────┘ │
│                                          │
│  ─── История версий ─────────────────   │
│  • #TK-043  «Износ колодок v2»    сегодня│
│  • #TK-042  «Износ колодок»       вчера  │
│  • #TK-041  «Стук в подвеске»     3 дня  │
└─────────────────────────────────────────┘
```

### Modal (Confirmation)

```
┌─────────────────────────────────────────┐
│                    Повторная генерация    │
│                                          │
│  Сгенерировать новую техкарту?          │
│                                          │
│  На основе диагностики:                  │
│  📌 Износ тормозных колодок (v2)         │
│  ├─ Симптом: Стук в задней части        │
│  ├─ Локация: Задняя подвеска             │
│  ├─ Раундов уточнений: 2                 │
│  ├─ Уверенность: 91%                     │
│  └─ AI-комментарий: "...рекомендую..."  │
│                                          │
│  Запчасти: 4 позиции · 12 800 ₽          │
│                                          │
│  Старая техкарта (#TK-042)               │
│  «Износ тормозных колодок»               │
│  будет сохранена в истории               │
│                                          │
│  [Сгенерировать]  [Отмена]              │
└─────────────────────────────────────────┘
```

### Progress Spinner

```
┌─────────────────────────────────────────┐
│  ← Back                                  │
│                                          │
│  Генерация техкарты                      │
│  Toyota Camry 2020                       │
│                                          │
│  ┌─────────────────────────────────────┐ │
│  │        ⏳                            │ │
│  │                                    │ │
│  │     Формируем техкарту...           │ │
│  │     Подождите...                    │ │
│  │                                    │ │
│  │     ████████████░░░░ 70%            │ │
│  │                                    │ │
│  │     Этап 3/4: Подбор запчастей      │ │
│  │                                    │ │
│  └─────────────────────────────────────┘ │
│                                          │
└─────────────────────────────────────────┘
```

### Fields

| Field | Type | Required | Description |
|-------|------|:--------:|-------------|
| `diagnosis_id` | UUID | ✅ | Diagnosis source |
| `car_id` | UUID | ✅ | Car |
| `parts[]` | Array | ✅ | Parts from collection |
| `old_techcard_id` | UUID | — | Old techcard ID (saved in history) |
| `version` | number | ✅ | Version number (auto) |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Как перегенерировать техкарту?" |

### States

| State | Description | UI |
|-------|-------------|-----|
| **Default** | "Regenerate" button active | Standard 6.2 view |
| **Confirming** | Confirmation modal shown | Modal with full diagnosis preview |
| **Generating** | Generation in progress | Full-screen spinner + progress bar (30/60/85/100%) |
| **Success** | New techcard ready | Toast "Готово!" → redirect to 6.2 (new version) |
| **Error** | Generation failed | Banner "Ошибка. Повторить?" |

### Transitions

| Action | Transition |
|--------|------------|
| "Сгенерировать заново" | Confirmation modal |
| "Сгенерировать" (modal) | POST /regenerate → **Spinner** |
| Spinner → Success | Redirect to 6.2 (updated) |
| Spinner → Error | Banner + "Retry" button |
| "Отмена" (modal) | Close modal → **Screen 6.2** |
| Tap [⚙️] | **Support Menu** (D-SUP-03) |

### API

| Action | Endpoint | Method | Body | Response |
|--------|----------|--------|------|----------|
| Regenerate | `POST /api/v1/techcards/regenerate` | POST | `{diagnosis_id, car_id, parts[]}` | `{techcard_id, version, status: "generating"}` |
| Check status | `GET /api/v1/techcards/{id}/status` | GET | — | `{status: "generating"|"ready"|"failed", progress}` |
| Get techcard | `GET /api/v1/techcards/{id}` | GET | — | `{techcard}` |

---

## Screen 8.2 — TechCard History (S-72)

**Context:** List of all techcards.

### Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | TechCard UUID |
| `car_name` | string | Car name |
| `diagnosis_summary` | string | Brief description |
| `generated_at` | datetime | Creation date |
| `is_expired` | boolean | Has it expired? |
| `is_downloaded` | boolean | Was it downloaded? |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Проблемы с историей техкарт?" |

### States

| State | Description |
|-------|-------------|
| **Loading** | Skeleton cards |
| **Empty** | "No techcards yet. [Create]" |
| **Populated** | List of techcard cards |

### Transitions

| Action | Transition |
|--------|------------|
| Tap card | **Screen 6.2 (View TechCard)** |
| Tap [Download] | GET /download |
| Tap [⚙️] | **Support Menu** (D-SUP-03) |
| Tap "← Back" | **Screen 0.1 (Dashboard)** |

### API

| Action | Endpoint | Method | Response |
|--------|----------|--------|----------|
| List | `GET /api/v1/techcards` | GET | `{techcards: [...]}` |
| Download | `GET /api/v1/techcards/{id}/download` | GET | File |

---

## TechCards Screens — API Summary

| Category | Endpoint | Method | Used in |
|----------|----------|--------|---------|
| Generate | `/api/v1/techcards/generate` | POST | 6.1 |
| View | `/api/v1/techcards/{id}` | GET | 6.2, 6.5 |
| Download | `/api/v1/techcards/{id}/download` | GET | 6.2, 6.4, 8.2 |
| Delete | `/api/v1/techcards/{id}` | DELETE | 6.2 |
| Regenerate | `/api/v1/techcards/regenerate` | POST | 6.5 |
| Status | `/api/v1/techcards/{id}/status` | GET | 6.5 |
| History | `/api/v1/techcards` | GET | 8.2 |

---

## RN-реализация (единая кодовая база)

> Стек: React Native + TypeScript, Expo SDK (Managed), expo-router (ADR-014).
> Платформенные различия — в `ios/spec.md` / `android/spec.md` (оверрайды), не отдельные реализации.

### Компоненты
| Компонент | Экран | Примечание |
|-----------|-------|------------|
| `GenerateTrigger` | 6.1 | запуск генерации из результата диагностики |
| `TechCardViewer` | 6.2 | разделы техкарты, копирование текста |
| `ReviewModal` | 6.3 | согласование/правка (S-52) |
| `ExportButton` | 6.4 | скачивание и шеринг DOCX (S-53) |
| `RegenerateSheet` | 6.5 | подтверждение пересоздания + прогресс |
| `TechCardHistoryList` | 8.2 | `@shopify/flash-list`, фильтры |

### Состояния
| Состояние | Реализация |
|-----------|-----------|
| loading / empty / content / error | единый хук состояния экрана в `src/mobile-rn` |

### API mapping
| Действие | Метод клиента | Endpoint |
|----------|---------------|----------|
| Сгенерировать | `api.techcards.generate(payload)` | `POST /api/v1/techcards/generate` |
| Просмотр | `api.techcards.get(id)` | `GET /api/v1/techcards/{id}` |
| Статус | `api.techcards.status(id)` | `GET /api/v1/techcards/{id}/status` |
| Скачать DOCX | `api.techcards.download(id)` | `GET /api/v1/techcards/{id}/download` |
| Пересоздать | `api.techcards.regenerate(id)` | `POST /api/v1/techcards/{id}/regenerate` |
| История | `api.techcards.list(query)` | `GET /api/v1/techcards` |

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

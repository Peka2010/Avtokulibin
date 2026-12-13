---
spec: billing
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
    test_file: "src/web/tests/tests/billing.spec.ts"
  ios:
    status: pending
    file: "src/mobile/ios/AutoKulibin/Views/Billing/"
  android:
    status: pending
    file: "src/mobile/android/app/src/main/java/com/autokulibin/ui/screen/Billing/"
scope:
  - "7.1"
  - "7.2"
  - "7.3"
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

# Billing Screens Specification — АвтоКулибин

**Phase:** 7 — Payment
**Screens:** 3 screens (7.1, 7.2, 7.3)
**Scenarios:** S-60 through S-64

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
| **7.1** | Payment Method Selection (S-61) | S-61 |
| **7.2** | Payment Result (S-62, S-63) | S-62, S-63 |
| **7.3** | Payment History (S-64, D-MISS-06) | S-64 |

---

## Screen 7.1 — Payment Method Selection (S-61)

**Context:** Shown before payment initiation. User selects payment method and confirms. SBP (СБП) is pre-selected by default.

### Wireframe

```
┌─────────────────────────────────────────┐
│  ← Back            [⚙️]                 │
│                                          │
│  Оплата                                 │
│  Диагностика: Износ тормозных колодок   │
│                                          │
│  ──────────────────────────────────     │
│  Запчасти:     5 300 ₽                  │
│  Работы:       2 000 ₽                  │
│  ──────────────────────────────────     │
│  Итого:       7 300 ₽                   │
│  ──────────────────────────────────     │
│                                          │
│  Способ оплаты:                          │
│  ┌────────────────────────────────────┐  │
│  │  (○) 💳 Банковская карта           │  │
│  │      ****4567 (Основная)           │  │
│  └────────────────────────────────────┘  │
│  ┌────────────────────────────────────┐  │
│  │  (●) 📱 СБП                         │  │  ← DEFAULT
│  │      Быстрый перевод               │  │
│  └────────────────────────────────────┘  │
│  ┌────────────────────────────────────┐  │
│  │  (○) 🍎 Apple Pay                   │  │
│  │      Biometric confirmation         │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │      Оплатить 7 300 ₽              │  │
│  └────────────────────────────────────┘  │
│                                          │
│  🔒 Данные защищены шифрованием          │
└─────────────────────────────────────────┘
```

### Fields

| Field | Type | Required | Description |
|-------|------|:--------:|-------------|
| `total_amount` | number | ✅ | Total amount in ₽ |
| `payment_method` | ENUM | ✅ | `card` / `sbp` / `apple_pay` |
| `card_id` | UUID? | — | Card ID (if card selected) |
| `is_default` | boolean | — | Flag for default card |
| `idempotency_key` | string | ✅ | Unique key for retry |

### Validation

| Rule | Condition | Error Message |
|------|-----------|---------------|
| Amount > 0 | `total_amount > 0` | "Невозможно оплатить 0 ₽" |
| Payment method | `payment_method !== null` | "Выберите способ оплаты" |

### Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `default_method` | `sbp` | SBP pre-selected by default |
| `encrypt_data` | true | Data encrypted in transit |
| `keyboard_type` | `.numberPad` (iOS) / `KeyboardType.Phone` (Android) | For card number input |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Проблемы с оплатой?" |

### States

| State | Description |
|-------|-------------|
| **Default** | SBP pre-selected (radio ●), other methods (○) |
| **Selecting** | Switching radio buttons (○ → ●) |
| **Paying** | Spinner on [Pay] button, disabled state |
| **Success** | Redirect to Screen 7.2 (Payment Result — Success) |
| **Error** | Banner "Payment error" → stay on screen |

### Transitions

| Action | Transition |
|--------|------------|
| Click [Pay] | POST /billing/pay → **Screen 7.2 (Result — Success)** |
| Payment failed | Stay on screen, show error banner |
| Tap [⚙️] | **Support Menu** (D-SUP-03) |
| Tap "← Back" | **Screen 4.4 (S-35 — Cart)** |

### API

| Action | Endpoint | Method | Body | Response |
|--------|----------|--------|------|----------|
| List methods | `GET /api/v1/billing/methods` | GET | — | `{methods: [{id, type, last4, is_default}]}` |
| Pay | `POST /api/v1/billing/pay` | POST | `{amount, payment_method, idempotency_key}` | `{payment_id, status, url}` |

---

## Screen 7.2 — Payment Result (S-62, S-63)

**Context:** Shown after payment attempt. Two states: Success and Error/Declined.

### Wireframe (Success)

```
┌─────────────────────────────────────────┐
│  ← Back                                  │
│                                          │
│  ✅ Оплата прошла                        │
│                                          │
│  Сумма: 7 300 ₽                          │
│  Способ: 💳 Карта ****4567               │
│  Дата: 2 окт 2026, 14:32               │
│  Чек отправлен на email                  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │   [Перейти к техкарте]             │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │   [🏪 Вернуться в каталог]          │  │
│  └────────────────────────────────────┘  │
│                                          │
│  На главную                              │
└─────────────────────────────────────────┘
```

### Wireframe (Error / Declined)

```
┌─────────────────────────────────────────┐
│  ← Back                                  │
│                                          │
│  ❌ Оплата не прошла                     │
│                                          │
│  Сумма: 7 300 ₽                          │
│  Причина: Карта отклонена                │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │   [🔄 Попробовать снова]            │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │   [🏪 Вернуться в каталог]          │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Отмена                                  │
└─────────────────────────────────────────┘
```

### Fields (Shared)

| Field | Type | Description |
|-------|------|-------------|
| `amount` | number | Payment amount |
| `method` | ENUM | Payment method used |
| `status` | ENUM | `success` / `failed` |
| `card_last4` | string? | Last 4 digits of card |
| `date` | datetime | Payment date/time |
| `error_reason` | string? | Decline reason (if failed) |

### Button Hierarchy

| Button | Success State | Error State |
|--------|---------------|-------------|
| Primary (big, blue) | "Перейти к техкарте" → Screen 6.2 | "Попробовать снова" → Screen 7.1 |
| Secondary (outlined) | "🏪 Вернуться в каталог" → Screen 4.1 | "🏪 Вернуться в каталог" → Screen 4.1 |
| Tertiary (text link) | "На главную" → Screen 0.1 | "Отмена" → Screen 0.1 |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Не прошла оплата?" |

### States

| State | Description |
|-------|-------------|
| **Success** | Green checkmark, techcard primary button |
| **Failed** | Red X, retry primary button |
| **Processing** | Spinner after payment initiated |

### Transitions

| Action | Transition |
|--------|------------|
| "Перейти к техкарте" | **Screen 6.2 (View TechCard)** |
| "Попробовать снова" | **Screen 7.1 (Payment Method)** with pre-filled data |
| "Вернуться в каталог" | **Screen 4.1 (Parts List)** |
| "На главную" / "Отмена" | **Screen 0.1 (Dashboard)** |
| Tap [⚙️] | **Support Menu** (D-SUP-03) |

### API

| Action | Endpoint | Method | Body | Response |
|--------|----------|--------|------|----------|
| Retry payment | `POST /api/v1/billing/retry/{payment_id}` | POST | — | `{payment_id, status: "pending"}` |
| Download receipt | `GET /api/v1/billing/receipt/{payment_id}` | GET | — | PDF download |

---

## Screen 7.3 — Payment History (S-64, D-MISS-06)

**Context:** List of all payments grouped by date (Today / Yesterday / Dates). Receipt downloadable only for `success` status.

### Wireframe

```
┌─────────────────────────────────────────┐
│  ← Back            [Filter]  [⚙️]      │
│                                          │
│  История платежей                        │
│                                          │
│  ─── Сегодня ────────────────────────    │
│  ┌─────────────────────────────────────┐ │
│  │  ✅ Оплата прошла                    │ │
│  │  Тормозные колодки Camry            │ │
│  │  12 800 ₽  ·  Карта ****4567        │ │
│  │  14:32                              │ │
│  │  [Скачать чек]                      │ │
│  └─────────────────────────────────────┘ │
│                                          │
│  ─── 3 октября ──────────────────────    │
│  ┌─────────────────────────────────────┐ │
│  │  ❌ Оплата отклонена                 │ │
│  │  Подборка "Подвеска"                │ │
│  │  25 400 ₽  ·  Карта ****8901        │ │
│  │  10:15  · Карта отклонена           │ │
│  │  [Попробовать снова]                │ │
│  └─────────────────────────────────────┘ │
│                                          │
│  ─── 1 октября ──────────────────────    │
│  ┌─────────────────────────────────────┐ │
│  │  ✅ Оплата прошла                    │ │
│  │  Замена масла                       │ │
│  │  3 500 ₽  ·  СБП                    │ │
│  │  11:00                              │ │
│  │  [Скачать чек]                      │ │
│  └─────────────────────────────────────┘ │
│                                          │
│  ─── 28 сентября ────────────────────    │
│  ┌─────────────────────────────────────┐ │
│  │  ⏳ Ожидание                         │ │
│  │  Подборка "Фильтры"                 │ │
│  │  2 200 ₽  ·  Apple Pay              │ │
│  │  16:45                              │ │
│  └─────────────────────────────────────┘ │
│                                          │
└─────────────────────────────────────────┘
```

### Payment Card Fields

| Field | Type | Required | Description |
|-------|------|:--------:|-------------|
| `id` | UUID | ✅ | Payment UUID |
| `amount` | number | ✅ | Amount in ₽ |
| `status` | ENUM | ✅ | `success` / `failed` / `pending` |
| `method` | ENUM | ✅ | `card` / `sbp` / `apple_pay` / `wallet` |
| `created_at` | datetime | ✅ | Date and time |
| `description` | string | ✅ | What was paid for |
| `card_last4` | string? | — | Last 4 digits of card |
| `receipt_url` | URL? | — | Receipt link |
| `error_reason` | string? | — | Error reason (if failed) |

### Card States by Status

| Status | Icon | Description | Actions |
|--------|------|-------------|---------|
| `success` | ✅ | Paid | [Download receipt] |
| `failed` | ❌ | Declined | [Retry] → Screen 7.1 |
| `pending` | ⏳ | Processing | Update via polling/SSE |

### Screen States

| State | Description |
|-------|-------------|
| **Loading** | Skeleton cards (4 placeholders) |
| **Empty** | "No payments yet. [Start payment]" |
| **Populated** | Grouped by dates (today, yesterday, dates) |
| **Refresh** | Pull-to-refresh |
| **Error** | "Load error. [Retry]" |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Проблемы с историей платежей?" |

### Transitions

| Action | Transition |
|--------|------------|
| [Download receipt] | Download PDF receipt |
| [Retry] | **Screen 7.1 (Payment Method)** with pre-filled data |
| Tap [⚙️] | **Support Menu** (D-SUP-03) |
| Tap "← Back" | **Screen 0.1 (Dashboard)** |

### API

| Action | Endpoint | Method | Response |
|--------|----------|--------|----------|
| List payments | `GET /api/v1/billing/history` | GET | `{payments: [...], total}` |
| Retry | `POST /api/v1/billing/retry/{payment_id}` | POST | `{payment_id, status: "pending"}` |
| Receipt | `GET /api/v1/billing/receipt/{payment_id}` | GET | PDF download |

---

## Billing Screens — API Summary

| Category | Endpoint | Method | Used in |
|----------|----------|--------|---------|
| Payment | `/api/v1/billing/methods` | GET | 7.1 |
| Payment | `/api/v1/billing/pay` | POST | 7.1 |
| Payment | `/api/v1/billing/retry/{payment_id}` | POST | 7.2, 7.3 |
| Payment | `/api/v1/billing/receipt/{payment_id}` | GET | 7.3 |
| History | `/api/v1/billing/history` | GET | 7.3 |

---

## RN-реализация (единая кодовая база)

> Стек: React Native + TypeScript, Expo SDK (Managed), expo-router (ADR-014).
> Платформенные различия — в `ios/spec.md` / `android/spec.md` (оверрайды), не отдельные реализации.

### Компоненты
| Компонент | Экран | Примечание |
|-----------|-------|------------|
| Компонент | Экран | Примечание |
|-----------|-------|------------|
| `PaymentMethodList` | 7.1 | способы оплаты, выбор + лимиты |
| `PaymentResultCard` | 7.2 | успех/ошибка/declined, кнопка повтора |
| `HistoryList` | 7.3 | `@shopify/flash-list`, фильтр по периоду |

### Состояния
| Состояние | Реализация |
|-----------|-----------|
| loading / empty / content / error | единый хук состояния экрана в `src/mobile-rn` |

### API mapping
| Действие | Метод клиента | Endpoint |
|----------|---------------|----------|
| Операция | Метод | Endpoint |
|----------|-------|----------|
| Способы оплаты | GET | `/api/v1/billing/methods` |
| Оплата | POST | `/api/v1/billing/pay` |
| История | GET | `/api/v1/billing/history` |
| Чек | GET | `/api/v1/billing/receipt/{payment_id}` |
| Повтор | POST | `/api/v1/billing/retry/{payment_id}` |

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

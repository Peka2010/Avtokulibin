---
spec: auth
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
    test_file: "src/web/tests/tests/auth.spec.ts"
  ios:
    status: pending
    file: "src/mobile/ios/AutoKulibin/Views/LoginView.swift"
  android:
    status: pending
    file: "src/mobile/android/app/src/main/java/com/autokulibin/ui/screen/LoginScreen.kt"
scope:
  - "1.1"
  - "1.2"
  - "1.3"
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

# Auth Screens Specification — АвтоКулибин

**Phase:** 1 — Registration and Login
**Screens:** 3 screens (1.1, 1.2, 1.3)
**Scenarios:** S-01 through S-05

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

## Screen 1.1 — Phone Number Entry (S-01)

**Context:** Entry point for login/registration. Displayed to users who are not yet authenticated.

### Wireframe

```
┌─────────────────────────────────────────┐
│  ← Back                                  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │       AutoKulibin Logo             │  │
│  │       🚗                           │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Введите номер телефона                  │
│  Для входа или регистрации               │
│                                          │
│  +7 [____________________]               │
│  │  │                            │       │
│  └──┘ └──────────────┬─────────────┘      │
│   RU flag       Phone number              │
│                 (10 digits)               │
│                                          │
│  Введите номер в формате E.164            │
│  Например: +7 999 123-45-67              │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │        Отправить код (disabled)     │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Нажимая "Отправить", вы соглашаетесь    │
│  с условиями использования              │
│                                          │
│  [⚙️]                                    │
└─────────────────────────────────────────┘
```

### Fields

| # | Field | Type | Required | Placeholder | Default |
|---|-------|------|:--------:|-------------|---------|
| 1 | `country_prefix` | Static text | — | "+7" (RU flag) | "+7" |
| 2 | `phone_number` | TextField | ✅ | "Введите номер" | "" |

### Validation

| Rule | Condition | Error Message | Trigger |
|------|-----------|---------------|---------|
| Min length | `phone_number.length >= 10` | "Введите полный номер" | On blur / on submit |
| Max length | `phone_number.length <= 10` | "Номер слишком длинный" | On input |
| Pattern | `^[0-9]{10}$` | "Только цифры" | On input |
| E.164 format | `+7XXXXXXXXXX` | "Неверный формат номера" | On submit |
| Rate limit | 3 requests / 5 min / phone | "Отправить повторно через X:XX" | On submit |

### Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `country_code` | "+7" | Fixed for RU |
| `max_digits` | 10 | Without country prefix |
| `rate_limit_count` | 3 | Max requests |
| `rate_limit_window` | 300 sec (5 min) | Rate limiting window |
| `keyboard_type` | `.numberPad` (iOS) / `KeyboardType.Phone` (Android) | Numeric keyboard |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Не приходит SMS?" |

### States

| State | Button Visibility | Description |
|-------|-------------------|-------------|
| **Default** | Button disabled | Empty field |
| **Valid** | Button enabled | 10 digits entered |
| **Invalid** | Button disabled, red border | Validation error |
| **Sending** | Spinner on button, disabled | API request in progress |
| **Rate Limited** | Button disabled, timer | Rate limit exceeded |
| **Success** | Redirect to SMS screen | 200 OK |

### Transitions

| Action | Transition |
|--------|------------|
| Submit (valid phone) | **Screen 1.2 (SMS code entry)** |
| Tap "← Back" | Close / previous screen |
| Tap [⚙️] | **Support Menu** (D-SUP-03) |

### API

| Action | Endpoint | Method | Body | Response |
|--------|----------|--------|------|----------|
| Send SMS | `/api/v1/auth/sms/request` | POST | `{phone: "+7XXXXXXXXXX"}` | `{message, code_expires_in_seconds}` |
| Check rate limit | Local | — | — | `{rate_limited, retry_after_seconds}` |

---

## Screen 1.2 — SMS Code Entry (S-02, S-03)

**Context:** After phone number is submitted and SMS is sent. User must enter the 6-digit code.

### Wireframe

```
┌─────────────────────────────────────────┐
│  ← Back                                  │
│                                          │
│  Введите код из SMS                      │
│                                          │
│  Код отправлен на                        │
│  +7 (*** *)-**-45-67                    │
│                                          │
│  [__][__][__][__][__][__]                │
│   1  2  3  4  5  6                      │
│                                          │
│  ◀ Code pasted from clipboard            │
│                                          │
│  Отправить код повторно                  │
│  через 00:25                              │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │        Подтвердить (disabled)       │  │
│  └────────────────────────────────────┘  │
│                                          │
│  5 попыток осталось: ██░░░░░            │
│                                          │
│  Не пришёл код? Позвоните нам            │
│                                          │
│  [⚙️]                                    │
└─────────────────────────────────────────┘
```

### Fields

| # | Field | Type | Required | Description |
|---|-------|------|:--------:|-------------|
| 1 | `digit_1`…`digit_6` | 6x TextField | ✅ | One digit per field, auto-advance |
| 2 | `masked_phone` | Static text | — | Masked phone number for confirmation |

### Validation

| Rule | Condition | Error Message | Trigger |
|------|-----------|---------------|---------|
| Code length | `code.length == 6` | "Код должен содержать 6 цифр" | On submit |
| Code format | `^[0-9]{6}$` | "Только цифры" | On input |
| Max attempts | `failed_attempts < 5` | "Слишком много попыток. Повтор через 15 мин" | After 5th failure |
| Code expiry | `timestamp < created + 300s` | "Код истёк. Запросите новый" | On submit |
| Resend cooldown | 30 sec | "Отправить повторно через X:XX" | On submit |

### Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `code_length` | 6 | Number of digits |
| `code_expiry` | 300 sec (5 min) | Code validity period |
| `max_attempts` | 5 | Max errors |
| `block_duration` | 900 sec (15 min) | Block after 5 errors |
| `resend_cooldown` | 30 sec | Resend cooldown |
| `auto_advance` | true | Auto-advance to next field |
| `auto_submit` | true | Auto-submit when all 6 digits pasted |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Не приходит SMS?" |

### States

| State | Description |
|-------|-------------|
| **Default** | 6 empty fields, button disabled |
| **Partial** | Some digits entered, auto-advance |
| **Pasted** | All 6 filled, auto-submit |
| **Submitting** | Spinner on button |
| **Invalid Code** | Red shake, attempt counter |
| **Attempts Decreasing** | Counter decreases |
| **Blocked** | All fields disabled, 15 min timer |
| **Success** | JWT saved in Keychain, redirect to Garage |

### Transitions

| Action | Transition |
|--------|------------|
| Valid code submitted | **Screen 1.3 (Auto-login flow) → Garage Dashboard** |
| Tap "Отправить код повторно" | POST /auth/sms/request → stay on same screen |
| Code expired | Stay on screen, show resend button enabled |
| Tap "Не пришёл код? Позвоните нам" | Open **Support Menu** (D-SUP-03) with pre-filled context |
| Tap [⚙️] | **Support Menu** (D-SUP-03) |

### API

| Action | Endpoint | Method | Body | Response |
|--------|----------|--------|------|----------|
| Verify code | `/api/v1/auth/sms/verify` | POST | `{phone, code}` | `{access_token, refresh_token, token_type}` |
| Resend code | `/api/v1/auth/sms/request` | POST | `{phone}` | `{message, code_expires_in_seconds}` |

---

## Screen 1.3 — Auto-Login (S-04, S-05)

**Context:** No separate UI screen. This is the automatic authentication logic executed after Screen 1.2 or on app launch.

### Logic Table

| Scenario | Logic |
|----------|-------|
| **S-04: JWT valid** | Check `access_token` expiry → if valid, refresh pair → redirect to Garage |
| **S-04: JWT expired** | Attempt `POST /auth/refresh` → success → redirect to Garage |
| **S-05: Refresh failed** | Clear tokens → redirect to login screen |
| **S-05: No tokens** | Direct to login screen |

### States

| State | Description |
|-------|-------------|
| **JWT valid** | Refresh pair → redirect to Garage → Dashboard |
| **JWT expired, refresh success** | New pair obtained → redirect to Garage → Dashboard |
| **Refresh failed** | Clear tokens → redirect to Screen 1.1 |
| **No tokens** | Direct to Screen 1.1 |

### API

| Action | Endpoint | Method | Body | Response |
|--------|----------|--------|------|----------|
| Refresh token | `/api/v1/auth/refresh` | POST | `{refresh_token}` | `{access_token, refresh_token, token_type}` |
| Clear tokens | Local | — | — | Tokens cleared from Keychain/Keystore |

### Transitions

| Scenario | Transition |
|----------|------------|
| JWT valid or refresh success | **Screen 2.1 (Garage Overview)** |
| Refresh failed or no tokens | **Screen 1.1 (Phone Entry)** |

---

## Auth Screens — API Summary

| Category | Endpoint | Method | Used in |
|----------|----------|--------|---------|
| Auth | `/api/v1/auth/sms/request` | POST | 1.1 |
| Auth | `/api/v1/auth/sms/verify` | POST | 1.2 |
| Auth | `/api/v1/auth/refresh` | POST | 1.3 |

---

## RN-реализация (единая кодовая база)

> Стек: React Native + TypeScript, Expo SDK (Managed), expo-router (ADR-014).
> Платформенные различия — в `ios/spec.md` / `android/spec.md` (оверрайды), не отдельные реализации.

### Компоненты
| Компонент | Экран | Примечание |
|-----------|-------|------------|
| `PhoneInput` | 1.1 | маска + `keyboardType="phone-pad"`, код страны отдельным полем |
| `ConsentCheckbox` | 1.1 | согласие на обработку ПДн (152-ФЗ), блокирует Primary до отметки |
| `OtpBoxes` | 1.2 | 6 ячеек, `autoComplete="sms-otp"`, paste-обработка, авторит при заполнении |
| `ResendTimer` | 1.2 | обратный отсчёт с `AppState`-устойчивостью, lock по rate-limit (429) |
| `SessionRestorer` | 1.3 | чтение токена из `expo-secure-store`, редирект на Dashboard (0.1) |

### Состояния
| Состояние | Реализация |
|-----------|-----------|
| loading / empty / content / error | единый хук состояния экрана в `src/mobile-rn` |

### API mapping
| Действие | Метод клиента | Endpoint |
|----------|---------------|----------|
| Отправить код | `api.auth.requestSms(phone)` | `POST /api/v1/auth/sms/request` |
| Подтвердить код | `api.auth.verifySms(phone, code)` | `POST /api/v1/auth/sms/verify` |
| Обновить сессию | `api.auth.refresh(refreshToken)` | `POST /api/v1/auth/refresh` |

> Токены — только в `expo-secure-store`; 429 от `/auth/sms/request` показывает cooldown на `ResendTimer`.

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

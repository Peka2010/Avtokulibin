---
spec: profile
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
    test_file: "src/web/tests/tests/profile.spec.ts"
  ios:
    status: pending
    file: "src/mobile/ios/AutoKulibin/Views/Profile/"
  android:
    status: pending
    file: "src/mobile/android/app/src/main/java/com/autokulibin/ui/screen/Profile/"
scope:
  - "9.1"
  - "9.2"
  - "9.3"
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

# Profile Screens Specification — АвтоКулибин

**Phase:** 9 — Profile
**Screens:** 3 screens (9.1, 9.2, 9.3)
**Scenarios:** S-80 through S-82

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
| **9.1** | View Profile (S-80) | S-80 |
| **9.2** | Edit Profile (S-81) | S-81 |
| **9.3** | Logout (S-82) | S-82 |

---

## Screen 9.1 — View Profile (S-80)

**Context:** Main profile page. Shows user info, security settings, app settings, and legal links.

### Wireframe

```
┌─────────────────────────────────────────┐
│  ← Back             [Edit]              │
│                                          │
│  Профиль                                 │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │      [Avatar Placeholder]          │  │
│  │      +7 (*** *)-**-45-67          │  │
│  │      Ivan Petrov                   │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ──────────────────────────────────     │
│                                          │
│  👤 Личные данные                        │
│      Имя: Ivan Petrov              →    │
│      Email: ivan@example.com       →    │
│      Телефон: +7 (999) ...-45-67   →    │
│                                          │
│  🔐 Безопасность                         │
│      Биометрия: [Toggle ON]             │
│      Сменить пароль               →    │
│      Активные сессии               →    │
│                                          │
│  ⚙️ Приложения                           │
│      Уведомления: [Toggle ON]           │
│                                          │
│  ──────────────────────────────────     │
│                                          │
│  📖 Условия использования             →  │
│  🔒 Политика конфиденциальности       →  │
│                                          │
│  Версия приложения: 1.0.0 (42)          │
│                                          │
│  ──────────────────────────────────     │
│                                          │
│  [🚪 Выйти из аккаунта]                 │
│                                          │
└─────────────────────────────────────────┘
```

### Fields

| Field | Type | Required | Max | Description |
|-------|------|:--------:|-----|-------------|
| `phone` | string | ✅ | — | Phone number (masked) |
| `name` | string | — | 100 | User name |
| `email` | string | — | 255 | Email address |
| `avatar_url` | url | — | — | Avatar image URL |
| `biometric_enabled` | boolean | — | — | Biometric authentication flag |
| `notifications_enabled` | boolean | — | — | Push notifications flag |
| `app_version` | string | — | — | App version + build |
| `session_count` | number | — | — | Number of active sessions |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Проблемы с профилем?" |

### States

| State | Description |
|-------|-------------|
| **Loading** | Skeleton profile card and sections |
| **Empty** | "Profile data unavailable" |
| **Populated** | Full profile view |
| **Editing** | Navigates to Screen 9.2 (Edit) |

### Transitions

| Action | Transition |
|--------|------------|
| [Edit] | **Screen 9.2 (Edit Profile)** |
| [Выйти из аккаунта] | **Screen 9.3 (Logout Confirmation)** |
| Tap "Личные данные" row | **Screen 9.2 (Edit Profile)** |
| Tap "Сменить пароль" | Open password change flow (future) |
| Tap "Активные сессии" | Show active sessions list (future) |
| Tap "Условия использования" | Open ToU in WebView |
| Tap "Политика конфиденциальности" | Open privacy policy in WebView |
| Tap [⚙️] | **Support Menu** (D-SUP-03) |
| Tap "← Back" | **Screen 0.1 (Dashboard)** |

### API

| Action | Endpoint | Method | Response |
|--------|----------|--------|----------|
| Get profile | `GET /api/v1/auth/me` | GET | `{profile}` |
| Logout | `POST /api/v1/auth/logout` | POST | `{success: true}` |

---

## Screen 9.2 — Edit Profile (S-81)

**Context:** S-81 says "Change name, contacts", but **phone number is NOT editable** — intentional UX/security decision. Phone is tied to SMS authentication (S-01, S-02).

### Wireframe

```
┌─────────────────────────────────────────┐
│  ← Back             [Save]              │
│                                          │
│  Редактирование профиля                  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  Avatar Placeholder                │  │
│  │  [Изменить фото]                   │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ──────────────────────────────────     │
│                                          │
│  Имя                                     │
│  ┌────────────────────────────────────┐  │
│  │  Ivan Petrov                       │  │
│  └────────────────────────────────────┘  │
│  (1–100 символов)                        │
│                                          │
│  Email                                   │
│  ┌────────────────────────────────────┐  │
│  │  ivan@example.com                  │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Телефон (нельзя изменить)               │
│  +7 (*** *)-**-45-67                    │
│  Телефон привязан к SMS-аутентификации   │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  [Сохранить изменения]              │  │
│  └────────────────────────────────────┘  │
│                                          │
└─────────────────────────────────────────┘
```

### Fields

| Field | Type | Required | Validation |
|-------|------|:--------:|------------|
| `name` | TextField | — | 1–100 characters |
| `email` | TextField | — | Email format |
| `phone` | Readonly text | ✅ | `+7XXXXXXXXXX` (linked to SMS auth, not editable) |

### Validation

| Rule | Condition | Error Message |
|------|-----------|---------------|
| Name min | `name.length >= 1` | "Имя не может быть пустым" |
| Name max | `name.length <= 100` | "Имя слишком длинное (макс. 100)" |
| Email format | `email.match(/^[^\s@]+@[^\s@]+\.[^\s@]+$/)` | "Неверный формат email" |
| Phone readonly | N/A | "Телефон нельзя изменить. Обратитесь в поддержку." |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Как изменить телефон?" |

### States

| State | Description |
|-------|-------------|
| **Default** | All fields loaded, phone is readonly |
| **Editing name** | Name field focused |
| **Saving** | Spinner on [Save], disabled fields |
| **Success** | Toast "Profile updated!" → back to 9.1 |
| **Error** | Banner + "Retry" |

### Transitions

| Action | Transition |
|--------|------------|
| [Save] success | **Screen 9.1 (View Profile)** |
| [Save] error | Stay on screen, show banner |
| Tap "Изменить фото" | Open camera/gallery picker (future) |
| Tap "← Back" | Discard changes → **Screen 9.1** |
| Tap [⚙️] | **Support Menu** (D-SUP-03) |

### API

| Action | Endpoint | Method | Body | Response |
|--------|----------|--------|------|----------|
| Get profile | `GET /api/v1/auth/me` | GET | — | `{profile}` |
| Update profile | `PATCH /api/v1/auth/me` | PATCH | `{name?, email?}` | `{success: true}` |

---

## Screen 9.3 — Logout (S-82)

**Context:** Confirmation dialog for account logout.

### Wireframe (Modal / Alert)

```
┌─────────────────────────────────────────┐
│                    Выход                 │
│                                          │
│  Выйти из аккаунта?                      │
│                                          │
│  Все сессии будут удалены.              │
│                                          │
│  [Отмена]              [Выйти]           │
└─────────────────────────────────────────┘
```

### Logout Logic

| Step | Action |
|------|--------|
| 1 | Revoke all sessions on server |
| 2 | Clear JWT tokens from Keychain/Keystore |
| 3 | Clear local cache |
| 4 | Redirect to login screen (Screen 1.1) |

### Contextual Tooltip (Support Button ⚙️)

| Trigger | Contextual Hint |
|---------|-----------------|
| Long press 1.5s on [⚙️] | "Забыли пароль?" |

### States

| State | Description |
|-------|-------------|
| **Default** | Confirmation dialog shown |
| **Confirming** | Spinner on [Logout] button |
| **Success** | Clear tokens → redirect to login |
| **Error** | Banner "Logout error" → stay on profile |

### Transitions

| Action | Transition |
|--------|------------|
| [Выйти] | POST /logout → clear tokens → **Screen 1.1 (Login)** |
| [Отмена] | Close dialog → **Screen 9.1 (View Profile)** |

### API

| Action | Endpoint | Method | Body | Response |
|--------|----------|--------|------|----------|
| Logout | `POST /api/v1/auth/logout` | POST | — | `{success: true}` |

---

## Profile Screens — API Summary

| Category | Endpoint | Method | Used in |
|----------|----------|--------|---------|
| Profile | `/api/v1/auth/me` | GET | 9.1, 9.2 |
| Profile | `/api/v1/auth/me` | PATCH | 9.2 |
| Auth | `/api/v1/auth/logout` | POST | 9.3 |

---

## RN-реализация (единая кодовая база)

> Стек: React Native + TypeScript, Expo SDK (Managed), expo-router (ADR-014).
> Платформенные различия — в `ios/spec.md` / `android/spec.md` (оверрайды), не отдельные реализации.

### Компоненты
| Компонент | Экран | Примечание |
|-----------|-------|------------|
| Компонент | Экран | Примечание |
|-----------|-------|------------|
| `AvatarPicker` | 9.1 | `expo-image-picker` + `expo-image-manipulator` |
| `ProfileForm` | 9.2 | поля + валидация |
| `BiometricToggle` | 9.4 | `expo-local-authentication` |

### Состояния
| Состояние | Реализация |
|-----------|-----------|
| loading / empty / content / error | единый хук состояния экрана в `src/mobile-rn` |

### API mapping
| Действие | Метод клиента | Endpoint |
|----------|---------------|----------|
| Операция | Метод | Endpoint |
|----------|-------|----------|
| Профиль | GET | `/api/v1/auth/me` |
| Изменить профиль | PATCH | `/api/v1/auth/me` |
| Выход | POST | `/api/v1/auth/logout` |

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

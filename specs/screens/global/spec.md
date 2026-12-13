---
spec: global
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
    file: "src/mobile/ios/AutoKulibin/Views/DashboardView.swift"
  android:
    status: pending
    file: "src/mobile/android/app/src/main/java/com/autokulibin/ui/screen/DashboardScreen.kt"
scope:
  - "0.1"
  - "bottom-nav"
  - "global-patterns"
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

# Global Screens Specification — АвтоКулибин

**Covers:** Dashboard (0.1), Bottom Navigation, Global Patterns, Support Button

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

## Screen 0.1 — Dashboard / Home (S-00)

**Context:** After login (Screen 1.2 Success), always shown with active "Diagnosis" tab in Bottom Navigation.

### Wireframe

```
┌─────────────────────────────────────────┐
│  АвтоКулибин                             │
│  Toyota Camry 2020 · Primary             │
│                                          │
│  Welcome!                                │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🚗  Your Car                      │  │
│  │  Toyota Camry 2020 · 2.5L         │  │
│  │  Plate: 001AAR799 · Primary        │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ──────────────────────────────────      │
│                                          │
│  Quick Actions:                          │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🔧 Start Diagnosis                │  │  │  <-- Triggers Screen 3.1 |
│  └────────────────────────────────────┘  │
│  ┌────────────────────────────────────┐  │
│  │  📦 Collections                    │  │  <-- Navigate to Screen 5.1 |
│  └────────────────────────────────────┘  │
│  ┌────────────────────────────────────┐  │
│  │  📋 TechCards                      │  │  <-- Navigate to Screen 8.2 |
│  └────────────────────────────────────┘  │
│                                          │
│  ──────────────────────────────────      │
│                                          │
│  Recent Diagnoses:                       │
│  ┌────────────────────────────────────┐  │
│  │  🔴 Brake Pad Wear                 │  │
│  │      2 sec ago · 72%               │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🟢 Engine Oil Change              │  │
│  │      3 days ago · 91%              │  │
│  └────────────────────────────────────┘  │
│                                          │
└─────────────────────────────────────────┘
│                                          │
│  🔍 Diag.  📦 Collections  🚗 Garage     │
│  📋 TechCards  👤 Profile                │
│  (Active tab)                            │
└─────────────────────────────────────────┘
```

### Fields

| Field | Type | Description |
|-------|------|-------------|
| `primary_car` | Car? | Primary car (if any) |
| `quick_actions` | Array | Quick action buttons (diagnosis, collections, techcards) |
| `last_diagnoses` | Array<Diagnosis> | Last 2-3 diagnoses for display on home |

### Transitions from Dashboard

| Action | Transition |
|--------|------------|
| Tap "🔧 Start Diagnosis" | **Screen 3.1 (Select Car for Diagnosis)** |
| Tap "📦 Collections" in nav | **Screen 5.1 (Collections Overview)** |
| Tap "🚗 Garage" in nav | **Screen 2.1 (Garage Overview)** |
| Tap "📋 TechCards" in nav | **Screen 8.2 (TechCard History)** |
| Tap "👤 Profile" in nav | **Screen 9.1 (Profile)** |
| Tap on "Your Car" card | **Screen 2.3 (Car Details)** |
| Tap diagnosis in "Recent Diagnoses" | **Screen 3.4 (Diagnosis Result)** |

### API

| Action | Endpoint | Method | Response |
|--------|----------|--------|----------|
| Get dashboard | `GET /api/v1/dashboard` | GET | `{primary_car?, last_diagnoses: [...]}` |

### States

| State | Description |
|-------|-------------|
| **Loading** | Skeleton content |
| **Empty** | "No primary car. [Add car]" |
| **Populated** | Full dashboard with car, actions, and recent diagnoses |
| **Offline** | Cached data + badge "No network" |

---

## Bottom Navigation (Global Navigation, Always Visible)

| Tab | Icon | Screen | When Visible |
|-----|------|--------|--------------|
| **Diagnosis** | 🔍 | Dashboard (0.1) | After login (default) |
| **Collections** | 📦 | Collections List (5.1) | Always |
| **Garage** | 🚗 | My Cars (2.1) | Always |
| **TechCards** | 📋 | TechCard History (8.2) | Always |
| **Profile** | 👤 | Profile (9.1) | Always |

*Switching: Tap icon or horizontal swipe left/right.*

---

## Support Button — Global Pattern

Per [Support-Feature-Design.md](../../Support-Feature-Design.md), ALL 22 screens MUST include the `[⚙️]` support button in the header.

### Header Layout (All Screens)

```
┌─────────────────────────────────────────┐
│  ← Back          [Screen Title]  [⚙️]  │  ← Header row |
│                                          │
│  (Main screen content...)                │
│                                          │
└─────────────────────────────────────────┘
```

### Component Spec

| Parameter | iOS (SwiftUI) | Android (Compose) | Web (CSS) |
|-----------|---------------|-------------------|-----------|
| **Icon** | `Image(systemName: "gearshape")` | `R.drawable.ic_settings` | SVG gear path |
| **Size** | 24x24pt (icon) | 24x24dp | 24x24px |
| **Touch target** | 44x44pt | 48x48dp | 44x44px |
| **Default color** | `Color(.systemGray)` (#8E8E93) | `Color(0xFF6B7280)` | `#6B7280` |
| **Pressed color** | `Color(.systemGray2)` (#636366) | `Color(0xFF374151)` | `#374151` |
| **Hover (Web)** | — | — | `#F3F4F6` bg |
| **Badge** | `Badge()` (red dot) | `BadgeBox()` (red dot) | CSS `::after` red circle |

### States

```
DEFAULT
[⚙️] (gray #6B7280)
───────────────────────────────────────
PRESSED
[⚙️] (dark #374151)
───────────────────────────────────────
BADGE (unread messages exist)
[⚙️🔴] (gray + red dot 8px)
───────────────────────────────────────
TOOLTIP (long press 1.5s)
[⚙️]
  ┌─────────────────────────────────┐   │
  │ Contextual hint text            │   │
  │ Tap to choose contact method    │   │
  └─────────────────────────────────┘   │
  (tooltip: bg #1F2937, text #FFFFFF)   │
```

### 9 Contextual Hints by Screen Type

| # | Screen Type | Contextual Hint |
|---|-------------|-----------------|
| 1 | **Auth — Phone Entry** | "Не приходит SMS?" |
| 2 | **Garage — Overview** | "Не добавляется авто?" |
| 3 | **Diagnosis — Symptom Input** | "Не точный диагноз?" |
| 4 | **Diagnosis — Process** | "AI не понимает?" |
| 5 | **Parts — Parts List** | "Не нашли запчасть?" |
| 6 | **Billing — Checkout** | "Оплата не прошла?" |
| 7 | **Profile** | "Нужна помощь?" |
| 8 | **Collections — Collections** | "Проблема с подборкой?" |
| 9 | **TechCard — TechCard** | "Техкарта не скачивается?" |

### Support Menu (D-SUP-03)

When the [⚙️] button is tapped, the Support Menu opens with:

```
┌─────────────────────────────────────────┐
│  ← Back                                  │
│                                          │
│  How can we help?                        │
│                                          │
│  ──────────────────────────────────     │
│  📍 You are on: Diagnosis                │
│  📋 Diagnosis ID: abc-123-def-456        │
│  🚗 Toyota Camry 2020                    │
│  ──────────────────────────────────     │
│                                          │
│  Choose contact method:                  │
│                                          │
│  ┌─────────────────────────────────────┐ │
│  │  💬  Chat with AI Bot                │ │
│  │      Quick response for current task │ │
│  └─────────────────────────────────────┘ │
│                                          │
│  ┌─────────────────────────────────────┐ │
│  │  📞  Call Support                    │ │
│  │      +7 (495) 123-45-67             │ │
│  └─────────────────────────────────────┘ │
│                                          │
│  ┌─────────────────────────────────────┐ │
│  │  ✉️  Write email                    │ │
│  │      support@autokulibin.ru         │ │
│  └─────────────────────────────────────┘ │
│                                          │
│  ┌─────────────────────────────────────┐ │
│  │  ❓  FAQ / Frequently Asked Questions │ │
│  │      Answers to common questions     │ │
│  └─────────────────────────────────────┘ │
│                                          │
│  ──────────────────────────────────     │
│  Quick scenarios:                        │
│  ┌─────────────────────────────────────┐ │
│  │  [Not accurate diagnosis]            │ │
│  │  [Payment failed]                    │ │
│  │  [TechCard won't download]           │ │
│  │  [Other question]                    │ │
│  └─────────────────────────────────────┘ │
│                                          │
└─────────────────────────────────────────┘
```

### Context Display (Auto-Transmitted)

| Field | Source | Example |
|-------|--------|---------|
| `current_screen` | From navigation | "Diagnosis → Symptom Input" |
| `diagnosis_id` | From context | "abc-123-def-456" |
| `car_info` | From current screen | "Toyota Camry 2020" |
| `screen_timestamp` | Open time | "2026-11-09 12:45" |

### Quick Actions (Pre-filled Context)

| Button | Pre-filled Context |
|--------|-------------------|
| "Not accurate diagnosis?" | "I described symptoms but AI didn't give accurate diagnosis. What to do?" + diagnosis_id |
| "Payment failed?" | "Payment failed, card declined. Help me pay." + payment_id |
| "TechCard won't download?" | "TechCard generated but error on download." + techcard_id |
| "Other question" | Free text input → open chat |

---

## RN-реализация (единая кодовая база)

> Стек: React Native + TypeScript, Expo SDK (Managed), expo-router (ADR-014).
> Платформенные различия — в `ios/spec.md` / `android/spec.md` (оверрайды), не отдельные реализации.

### Компоненты
| Компонент | Экран | Примечание |
|-----------|-------|------------|
| Компонент | Экран | Примечание |
|-----------|-------|------------|
| `AppTabs` | глобально | `expo-router` Tabs, поддержка бейджа |
| `DashboardView` | 0.1 | карточки и быстрый доступ |

### Состояния
| Состояние | Реализация |
|-----------|-----------|
| loading / empty / content / error | единый хук состояния экрана в `src/mobile-rn` |

### API mapping
| Действие | Метод клиента | Endpoint |
|----------|---------------|----------|
| Операция | Метод | Endpoint |
|----------|-------|----------|
| Dashboard | GET | `/api/v1/dashboard` |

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

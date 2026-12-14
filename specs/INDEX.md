# AutoKulibin — Specs Index (ярус `autokulibin-sdd/spec` 1.2.0)

> **Framework:** `autokulibin-sdd` — ярус Specification, версия **1.2.0** (манифест: `.gigacode/framework.md`, конфиг: `open-spec.json`)
> **Носитель:** `main` с этапа E4 (ADR-017, 2026-12-14); трек-ветка `specs` — снапшот (теги `specs-pre-rn`, `pre-sdd-v2`)
> **Change requests:** `specs/changes/CR-{n}.md` (шаблон `specs/changes/CR-TEMPLATE.md`)
> **Валидация:** `pwsh -File scripts/validate-spec-metadata.ps1 -SpecsRoot specs` (Python-оригинал `specs/scripts/validate-spec-metadata.py` — на машине отсутствует)
> **Last Updated:** 2026-12-14
> **Total Specs:** 9 экранов × 4 файла = 36 спеков (9 shared + 9 web + 9 ios + 9 android) + 4 шаблона
> **Platforms:** Web (✅ Implemented) · Mobile RN — единая база `src/mobile-rn`, ios/android = оверрайды (ADR-014, ⏳ Sprint 24)
> **Coverage:** 37 scenarios, 9 phases, 22 screens, 39 API endpoints

---

## Directory Structure (Platform-Subdirectory Model)

```
specs/
├── api/                          # API contracts (OpenAPI)
│   └── 01-API-Contract.yaml     # REST API — 39 endpoints, 9 tags
├── data-model/                   # Data models, state machines, integrations
│   ├── 02-Data-Model.md         # Entity definitions (8 entities)
│   ├── 03-State-Machines.md     # Lifecycle state machines (4 machines)
│   └── 04-Integration-Specs.md  # External integrations (GigaChat, SberPay, KB)
├── screens/                      # UI screen specifications (per feature + per platform)
│   ├── SHARED-TEMPLATE.md       # Template for shared specs
│   ├── PLATFORM-TEMPLATE-WEB.md # Template for web platform specs
│   ├── PLATFORM-TEMPLATE-IOS.md # Template for iOS platform specs
│   ├── PLATFORM-TEMPLATE-ANDROID.md # Template for Android platform specs
│   │
│   ├── global/                  # Dashboard + patterns (S-00..S-03)
│   │   ├── spec.md              # Shared: wireframes, fields, states, transitions, API
│   │   ├── web/spec.md          # Web: HTML, CSS classes, JS API, ARIA, navigation
│   │   ├── ios/spec.md          # iOS RN overlay: различия платформы
│   │   └── android/spec.md      # Android RN overlay: различия платформы
│   │
│   ├── auth/                    # Login, SMS Verify, Password Set (S-04..S-08)
│   │   ├── spec.md
│   │   ├── web/spec.md
│   │   ├── ios/spec.md
│   │   └── android/spec.md
│   │
│   ├── garage/                  # Car list, add/edit, primary, delete (S-09..S-15)
│   │   ├── spec.md
│   │   ├── web/spec.md
│   │   ├── ios/spec.md
│   │   └── android/spec.md
│   │
│   ├── diagnosis/               # Start → Input → Streaming → Result → History (S-16..S-26)
│   │   ├── spec.md
│   │   ├── web/spec.md
│   │   ├── ios/spec.md
│   │   └── android/spec.md
│   │
│   ├── parts/                   # Search, detail, cart, save collection (S-27..S-37)
│   │   ├── spec.md
│   │   ├── web/spec.md
│   │   ├── ios/spec.md
│   │   └── android/spec.md
│   │
│   ├── collections/             # List, detail, rename, delete (S-38..S-44)
│   │   ├── spec.md
│   │   ├── web/spec.md
│   │   ├── ios/spec.md
│   │   └── android/spec.md
│   │
│   ├── techcards/               # Generate, history, detail, revise, export (S-45..S-54)
│   │   ├── spec.md
│   │   ├── web/spec.md
│   │   ├── ios/spec.md
│   │   └── android/spec.md
│   │
│   ├── billing/                 # Checkout, payment result, history (S-55..S-64)
│   │   ├── spec.md
│   │   ├── web/spec.md
│   │   ├── ios/spec.md
│   │   └── android/spec.md
│   │
│   └── profile/                 # View, edit, logout (S-65..S-73)
│       ├── spec.md
│       ├── web/spec.md
│       ├── ios/spec.md
│       └── android/spec.md
├── design-system/                # Design tokens and components (TBD)
├── agent-protocols/              # Agent-to-agent handoff protocols (TBD)
├── scripts/                      # Validation scripts
│   └── validate-spec-metadata.py
└── INDEX.md                      # This file
```

---

## Platform Coverage Overview

### Web Platform (SPA — Vanilla JS + HTML + CSS)

| Feature | Shared Spec | Web Spec | Screens | Implementation Status | Test Coverage |
|---------|:-----------:|:--------:|:-------:|:---------------------:|:-------------:|
| Global (Dashboard + patterns) | ✅ | ✅ | 0.1 + Nav | ✅ **100% Implemented** | ✅ 39 tests |
| Auth (Login, SMS, Password) | ✅ | ✅ | 1.1, 1.2, 1.3 | ✅ **100% Implemented** | ✅ auth.spec.ts |
| Garage (Car CRUD) | ✅ | ✅ | 2.1, 2.2, 2.3, 2.4, 2.5 | ✅ **100% Implemented** | ✅ garage.spec.ts |
| Diagnosis (Full flow) | ✅ | ✅ | 3.1, 3.2, 3.3, 3.4, 8.1, 8.3 | ✅ **100% Implemented** | ✅ diagnosis.spec.ts |
| Parts (Search → Cart) | ✅ | ✅ | 4.1, 4.2, 4.3, 4.4 | ✅ **100% Implemented** | ✅ parts.spec.ts |
| Collections | ✅ | ✅ | 5.1, 5.2, 5.3, 5.4, 5.5 | ✅ **100% Implemented** | ✅ collections.spec.ts |
| Techcards | ✅ | ✅ | 6.1, 6.2, 6.3, 6.4, 6.5, 8.2 | ✅ **100% Implemented** | ✅ techcards.spec.ts |
| Billing | ✅ | ✅ | 7.1, 7.2, 7.3 | ✅ **100% Implemented** | ✅ billing.spec.ts |
| Profile | ✅ | ✅ | 9.1, 9.2, 9.3 | ✅ **100% Implemented** | ✅ profile.spec.ts |

**Web Implementation Date:** 2026-11-10 (all screens completed)
**Web File:** `src/web/index.html` (inline screens with CSS/JS modules)
**Web CSS:** `src/web/css/base.css`, `css/components.css`, `css/design-tokens.css`, `css/layout.css`
**Web JS:** `src/web/js/api.js`, `js/auth.js`, `js/api-{feature}.js` (8 API clients)
**Web Tests:** 8 Playwright spec files, 8 page objects, 39 tests total

### iOS — RN overlay (ADR-014)

| Feature | Shared Spec | iOS Spec | Screens | Implementation Status |
|---------|:-----------:|:--------:|:-------:|:---------------------:|
| Global | ✅ | ✅ | 0.1 + Nav | ⏳ **Pending** |
| Auth | ✅ | ✅ | 1.1, 1.2, 1.3 | ⏳ Pending |
| Garage | ✅ | ✅ | 2.1, 2.2, 2.3, 2.4, 2.5 | ⏳ Pending |
| Diagnosis | ✅ | ✅ | 3.1, 3.2, 3.3, 3.4, 8.1, 8.3 | ⏳ Pending |
| Parts | ✅ | ✅ | 4.1, 4.2, 4.3, 4.4 | ⏳ Pending |
| Collections | ✅ | ✅ | 5.1, 5.2, 5.3, 5.4, 5.5 | ⏳ Pending |
| Techcards | ✅ | ✅ | 6.1, 6.2, 6.3, 6.4, 6.5, 8.2 | ⏳ Pending |
| Billing | ✅ | ✅ | 7.1, 7.2, 7.3 | ⏳ Pending |
| Profile | ✅ | ✅ | 9.1, 9.2, 9.3 | ⏳ Pending |

**iOS Target:** iOS 15.1+ (Expo SDK), единая RN-кодовая база, expo-router, `@expo/vector-icons` (Ionicons)
**iOS код:** `src/mobile-rn` (общая база) + различия в `ios/spec.md` (safe area, жесты, deep link, APNs)
**iOS Tests:** Jest + @testing-library/react-native (≥80%), Maestro `maestro/{feature}-ios.yaml`

### Android — RN overlay (ADR-014)

| Feature | Shared Spec | Android Spec | Screens | Implementation Status |
|---------|:-----------:|:------------:|:-------:|:---------------------:|
| Global | ✅ | ✅ | 0.1 + Nav | ⏳ **Pending** |
| Auth | ✅ | ✅ | 1.1, 1.2, 1.3 | ⏳ Pending |
| Garage | ✅ | ✅ | 2.1, 2.2, 2.3, 2.4, 2.5 | ⏳ Pending |
| Diagnosis | ✅ | ✅ | 3.1, 3.2, 3.3, 3.4, 8.1, 8.3 | ⏳ Pending |
| Parts | ✅ | ✅ | 4.1, 4.2, 4.3, 4.4 | ⏳ Pending |
| Collections | ✅ | ✅ | 5.1, 5.2, 5.3, 5.4, 5.5 | ⏳ Pending |
| Techcards | ✅ | ✅ | 6.1, 6.2, 6.3, 6.4, 6.5, 8.2 | ⏳ Pending |
| Billing | ✅ | ✅ | 7.1, 7.2, 7.3 | ⏳ Pending |
| Profile | ✅ | ✅ | 9.1, 9.2, 9.3 | ⏳ Pending |

**Android Target:** Android 8.0+ (API 26), единая RN-кодовая база, expo-router, `@expo/vector-icons` (MaterialIcons)
**Android код:** `src/mobile-rn` (общая база) + различия в `android/spec.md` (edge-to-edge, predictive back, FCM)
**Android Tests:** Jest + @testing-library/react-native (≥80%), Maestro `maestro/{feature}-android.yaml`

---

## Spec Status Overview

### API Specs (1)

| # | Spec | Version | Status | Scope | Endpoints |
|---|------|:-------:|:------:|-------|:---------:|
| 1 | `api/01-API-Contract.yaml` | 1.2.1 | ✅ **approved** | auth, cars, diagnose, parts, collections, techcards, billing, kb_admin, system | 39 |

### Data Model Specs (3)

| # | Spec | Version | Status | Entities | State Machines |
|---|------|:-------:|:------:|:--------:|:--------------:|
| 2 | `data-model/02-Data-Model.md` | 1.0.0 | ✅ **approved** | 8 | — |
| 3 | `data-model/03-State-Machines.md` | 1.0.0 | ✅ **approved** | — | 4 |
| 4 | `data-model/04-Integration-Specs.md` | 1.0.0 | ✅ **approved** | 4 integrations | — |

### Screen Specs (36 файлов: 9 shared + 27 платформенных)

| # | Feature | Shared | Web | iOS | Android | Screens | Scenarios |
|---|---------|:------:|:---:|:---:|:-------:|:-------:|:---------:|
| 5 | Global | ✅ | ✅ | ✅ | ✅ | 0.1 + Nav | S-01..S-03 |
| 6 | Auth | ✅ | ✅ | ✅ | ✅ | 1.1, 1.2, 1.3 | S-04..S-08 |
| 7 | Garage | ✅ | ✅ | ✅ | ✅ | 2.1, 2.2, 2.3, 2.4, 2.5 | S-09..S-15 |
| 8 | Diagnosis | ✅ | ✅ | ✅ | ✅ | 3.1, 3.2, 3.3, 3.4, 8.1, 8.3 | S-16..S-26 |
| 9 | Parts | ✅ | ✅ | ✅ | ✅ | 4.1, 4.2, 4.3, 4.4 | S-27..S-37 |
| 10 | Collections | ✅ | ✅ | ✅ | ✅ | 5.1, 5.2, 5.3, 5.4, 5.5 | S-38..S-44 |
| 11 | Techcards | ✅ | ✅ | ✅ | ✅ | 6.1, 6.2, 6.3, 6.4, 6.5, 8.2 | S-45..S-54 |
| 12 | Billing | ✅ | ✅ | ✅ | ✅ | 7.1, 7.2, 7.3 | S-55..S-64 |
| 13 | Profile | ✅ | ✅ | ✅ | ✅ | 9.1, 9.2, 9.3 | S-65..S-73 |

---

## Implementation Status Summary

### By Platform

| Platform | Specs Consumed | Shared Specs | Platform Specs | Implementation Progress |
|----------|---------------|:------------:|:--------------:|:-----------------------:|
| **Backend (FastAPI)** | API + Data Model | — | — | ✅ **100%** (all 39 endpoints) |
| **Web SPA** | API + Screen Specs | 9 ✅ | 9 ✅ | ✅ **100%** (all 22 screens, API-wired) |
| **iOS (RN overlay)** | Screen Specs + API Contract | 9 ✅ | 9 ✅ | ⏳ **Pending** (реализация — `src/mobile-rn`, Sprint 24) |
| **Android (RN overlay)** | Screen Specs + API Contract | 9 ✅ | 9 ✅ | ⏳ **Pending** (та же RN-база, различия в оверрайдах) |

---

## Web Test Coverage

| Spec Area | Test File | Page Object | Tests | Status |
|-----------|-----------|:-----------:|:-----:|:------:|
| Auth | `auth.spec.ts` | `login.page.ts` | 5 | ✅ |
| Diagnosis | `diagnosis.spec.ts` | `diagnosis.page.ts` | 8 | ✅ |
| Parts | `parts.spec.ts` | `parts.page.ts` | 6 | ✅ |
| Navigation | `navigation.spec.ts` | `dashboard.page.ts` | 4 | ✅ |
| Profile | `profile.spec.ts` | `profile.page.ts` | 3 | ✅ |
| Errors | `errors.spec.ts` | `BasePage.ts` | 5 | ✅ |
| Sprint 14 | `sprint-14.spec.ts` | — | 4 | ✅ |
| Sprint 15 | `sprint-15.spec.ts` | — | 4 | ✅ |
| **Total** | | **8 POs** | **39** | |

---

## Spec Validation

### Run All Validations

```bash
# OpenAPI contract validation
openapi-spec-validator --strict specs/api/01-API-Contract.yaml

# Spec metadata validation (all specs)
python specs/scripts/validate-spec-metadata.py specs/

# Structure check (RULE-6): 9 экранов × 4 файла = 36 spec.md
find specs/screens -name spec.md | wc -l   # = 36

# Markdown lint for screen specs
markdownlint specs/screens/ --config .markdownlint-cli2.yaml
```

### Platform Completeness Rule

Every feature in `specs/screens/` MUST have exactly 4 spec files:
1. `spec.md` — shared spec (wireframes, fields, validation, states, transitions, API, support button)
2. `web/spec.md` — Web platform extension (HTML, CSS, JS, ARIA, router)
3. `ios/spec.md` — платформенный оверрайд RN-клиента для iOS (только различия, ADR-014)
4. `android/spec.md` — платформенный оверрайд RN-клиента для Android (только различия, ADR-014)

Missing any platform → validation FAILS → agent must create the missing spec.

---

## Change Management

Spec changes must follow the **Spec Lifecycle** defined in `open-spec.json`:

1. Create change request in `changes/CR-{n}.md`
2. Update shared spec first (wireframes, fields, states, API)
3. Update the RN base (shared `spec.md`) + platform overlays + web spec
4. PO reviews and updates status to `approved`
5. Log in `change_log` array of each spec

### Pending Changes

_None currently._

### Active Change Requests

_None currently._

---

## Migration Notes

- **2026-11-13 (v1.0.0):** Initial migration from monolithic `Фазы/1-Design/Screen-Forms-Specification.md` (2510 lines) to Open-Spec framework
- **2026-11-13 (v2.0.0):** Platform subdirectory structure — shared spec + web/ios/android specs per feature
- Original files preserved in `Фазы/1-Design/` for backward compatibility (deprecated in favor of `specs/`)

---

## Agent Workflow Reference (Platform-Specific)

| Agent | Reads These Specs | Creates/Updates |
|-------|-------------------|-----------------|
| **Architect** | `api/*`, `data-model/*` | `api/*`, `data-model/*` |
| **Designer** | `api/*` (API mapping) | `screens/{feature}/spec.md` (shared), `screens/{feature}/{platform}/spec.md` (platform) |
| **Backend** | `api/*`, `data-model/*` | `api/*` (related_tasks) |
| **Frontend (Web)** | `screens/{feature}/*`, `api/*` | `screens/{feature}/web/spec.md` (related_tasks) |
| **Frontend (iOS)** | `screens/{feature}/*`, `api/*` | `screens/{feature}/ios/spec.md` (related_tasks) |
| **Frontend (Android)** | `screens/{feature}/*`, `api/*` | `screens/{feature}/android/spec.md` (related_tasks) |
| **QA** | All specs | All specs (related_tests, status) |

### Platform Agent Responsibilities

| Agent | Shared Spec | Platform Spec |
|-------|-------------|---------------|
| **Designer** | Creates wireframes, fields, validation, states, transitions, API mapping, support button | Adds RN overlay details (различия iOS/Android) / HTML+CSS+JS |
| **Web Frontend** | — | Reads `web/spec.md`, implements HTML/CSS/JS, updates `related_tasks` |
| **RN-Frontend (AGENT-RN-018)** | — | Читает `spec.md` + оверрайды `ios/spec.md` / `android/spec.md`, реализует один экран в `src/mobile-rn`, обновляет `related_tasks` |
| **QA** | Validates shared spec completeness | Validates platform implementation matches platform spec |

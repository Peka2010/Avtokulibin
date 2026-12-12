# Architecture Change Log — АвтоКулибин

**Дата:** 2026-12-12
**Версия:** 16.0 (v15.2 → v16.0)
**Автор:** Architect Agent (Session 84–85 → RN Migration, ADR-014)

---

## Содержание

1. [Резюме изменений](#1-резюме-изменений)
2. [Изменённые документы](#2-изменённые-документы)
3. [Детализация изменений по каждому документу](#3-детализация-изменений-по-каждому-документу)
4. [Миграционный план](#4-миграционный-план)
5. [Таблица трассировки изменений](#5-таблица-трассировки-изменений)

---

## 1. Резюме изменений

### Источник изменений

Решение Human PO 2026-12-12 (L3-6): мобильный трек переводится с нативных стеков (iOS Swift/SwiftUI, Android Kotlin/Compose) на **React Native 0.7x + TypeScript, Expo Managed + EAS**. Windows-машина без macOS; двойной фронт нативных реализаций; конгруэнтный налог §1.4.1. Основание: `ADR-014`, `docs/why/react-native-mobile-stack.md`; валидация v16.0 — APPROVED (`APPROVAL-RECORD-v16.0-MOBILE-RN.md`).

### Ключевые архитектурные сдвиги

| # (ACR-16.x) | Область | Было | Стало | Severity |
|---|---------|------|-------|----------|
| 16.1 | **Client Platforms** | iOS (SwiftUI) + Android (Compose) + Web SPA | **Mobile RN (Expo) iOS+Android** + Web SPA; `src/mobile` → ARCHIVED (тег `mobile-native-final`) | P0 |
| 16.2 | **Mobile codebase** | Две независимые кодовые базы, конгруэнтность вручную (§1.4.1) | Единая `src/mobile-rn`; различия — Platform.select + оверрайды ios/android спеков | P0 |
| 16.3 | **Build pipeline (mobile)** | Xcode/Gradle локально; macOS для iOS | **EAS Build/Submit** (cloud); Android — локально/эмулятор Windows | P0 |
| 16.4 | **API клиент** | openapi-generator swift5/java | **openapi-typescript** типы + ручной api-client (fetch); REST+SSE ADR-013 **без изменений** | P1 |
| 16.5 | **Хранение токенов (mobile)** | Keychain / EncryptedSharedPreferences | expo-secure-store | P1 |
| 16.6 | **Тестирование mobile** | XCTest/JUnit, Xcode Coverage/JaCoCo | Jest + @testing-library/react-native (≥80%), E2E Maestro; порог не менялся (L3-7) | P1 |
| 16.7 | **Deep link** | Native handlers | expo-linking; URI-схемы те же; AASA/assetlinks — на стороне домена (без изменений) | P2 |
| 16.8 | **Push** | APNs/FCM нативные интеграции | EAS Push (те же сертификаты/ключи) | P2 |
| 16.9 | **Backend/API-контракт** | — | **Без изменений** (границы контракта сохранены) | — |

---

## 2. Изменённые документы

| Документ | Изменение |
|----------|-----------|
| `Fazy/1-Design/05-System-Architecture.md` | v2.2→**3.0 (v16.0)**: C4 users, component table (+Mobile App RN), §1.3.8 parity → Mobile(RN)+Web |
| `.gigacode/rules/00-project.md` | Границы: Mobile → RN+Expo `src/mobile-rn`; RULE-6 — ios/android = оверрайды (Session 84, зона 2) |
| `.gigacode/rules/10-roles.md` | v2.1: RN-Frontend (AGENT-RN-018); 006/007 Retired (Session 84) |
| `.gigacode/rules/50-testing.md` | Инструменты мобильного покрытия/E2E (Session 84, L3-7) |
| `DEVELOPMENT-PROTOCOL.md` | v1.0→1.1: §1.2/1.4/2.4/3.1/6/7 под RN+Expo (Session 85, зона 3) |
| `README.md`, `GLOSSARY.md` | Architecture-строка; §3 Legacy(native)+RN-термины (Session 85, зона 3) |
| `Izmeneniya-v3-k-BT/ST-…md` | Аддендумы V3 требований (Session 85, зона 4) |
| `Fazy/0-Analiz/01-Requirements-Traceability-Matrix.md` | v2.0→2.1: семантика Spec File BRD-10/EP-09 (Session 85, зона 4) |
| `19-Deep-Link-Navigation-Patterns.md`, `13-Component-Library-Spec.md`, `15-Screen-Specifications.md`, `16-Empty-Error-Loading-States.md`, `14-User-Flows.md`, `12-Design-Tokens.md`, `09-Designer-Handoff.md`, `04-Integration-Specs.md` | Точечные правки/ссылки ADR-014 (Session 85, зона 5) |
| `Fazy/0-Analiz/07-Quality-Gate-Definition.md`, `Fazy/1-Design/06-Quality-Gate-Validation.md`, `17-Quality-Gate-Validation-Designer.md` | QG: инструменты/чек-листы mobile → RN (Session 85, зона 5) |

Исторические документы (`07-…-v14.2/v15.0.md`, `18-*`, `Fazy/2-Implementation/**`, `Sprints.md`) — не изменены.

---

## 3. Детализация изменений по каждому документу

### 05-System-Architecture.md (v2.2 → 3.0 / v16.0)

- **Шапка** — версия 3.0 (v16.0), строка «Изменения v16.0».
- **§1.1 C4 Context** — `iOS User`/`Android User` → `Mobile User RN — iOS/Android`.
- **§1.2 Component Description** — добавлена строка **Mobile App (v16.0)** (RN+TS, Expo Managed, EAS).
- **§1.3.1** — design tokens: ссылка на мобильную систему токенов (12-Design-Tokens.md).
- **§1.3.8 Parity** — три колонки (iOS|Android|Web) → **Mobile (RN + Expo) | Web**; Navigation → expo-router; SSE → fetch-парсер ADR-013; Storage → expo-secure-store; Offline → AsyncStorage/MMKV (G-12 PENDING).

### Остальные документы

Семантика одна и та же: нативные implementation-детали заменяются RN-эквивалентами или получают ссылку ADR-014; платформенные отличия переносятся в оверрайд-семантику `ios/`/`android/` (RULE-6, ред. ADR-014). Правки, где нативная специфика отсутствовала, — только ссылка (RULE-7).

---

## 4. Миграционный план

| Шаг | Содержание | Спринт / Gap |
|-----|-----------|--------------|
| M1 | Scaffold `src/mobile-rn`: Expo init, expo-router, auth+nav skeleton | Sprint 24, G-26 (после G-31) |
| M2 | api-client + SSE-клиент (openapi-typescript, ADR-013) | Sprint 24, G-27 |
| M3 | Перенос экранов auth/garage/diagnosis по shared-спекам + оверрайдам | Sprint 24, G-28 |
| M4 | EAS Build/Submit конвейер + store-listing | Sprint 24, G-29/G-31 |
| M5 | Нативный трек `src/mobile` — reference-only (архив); новые фичи не пишутся | готово (тег `mobile-native-final`) |
| M6 | Спеки `specs`-ветки → оверрайд-семантика | зона 6 плана, команда PO 0.3 (L3-8) |

Web SPA и Backend контракты в миграции не участвуют (кроме обычной волны обновления клиентов при изменении API).

---

## 5. Таблица трассировки изменений

| ACR-16.x | Артефакт | Роль | Статус |
|----------|----------|------|--------|
| 16.1–16.3 | `05-System-Architecture.md`, границы `00-project.md` | Architect | ✅ задокументировано |
| 16.2 | `DEVELOPMENT-PROTOCOL.md` §1.4 | Architect | ✅ v1.1 |
| 16.4 | `DEVELOPMENT-PROTOCOL.md` §3.1; G-27 | Architect + RN-Frontend | ⏳ Sprint 24 |
| 16.5–16.6 | `50-testing.md`, `AGENT-RN-018.md` | Tester | ✅ задокументировано |
| 16.7 | `19-Deep-Link-Navigation-Patterns.md` | Architect | ✅ правка зоны 5 |
| 16.8 | `APP-STORE-*-PREP.md`, G-29 | Release-Manager | ⏳ зоны 7, Sprint 24 |
| 16.9 | `ADR-013` (без изменений) | Architect | ✅ инвариант |

---

**Владелец:** Architect Agent
**Связанные файлы:** `ADR-INDEX.md` (ADR-014), `docs/why/react-native-mobile-stack.md`, `APPROVAL-RECORD-v16.0-MOBILE-RN.md`, `20-scope.md` (G-26…G-34)

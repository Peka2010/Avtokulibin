---
spec: diagnosis-android
version: "1.1.0"
status: approved
owner: "RN-Frontend Agent (AGENT-RN-018)"
approved_by: Product Owner
approved_date: "2026-11-13"
last_updated: "2026-12-13"
platform: android
rn_overlay: true
client_repo: "src/mobile-rn"
stack: "React Native 0.7x + TypeScript, Expo SDK (Managed), expo-router, EAS"
min_os_version: "Android 8.0 (API 26)"
base_spec: "../spec.md"
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "Android platform spec created (pending implementation)"
  - date: "2026-12-13"
    version: "1.1.0"
    description: "ADR-014: natives implementation sections replaced with RN platform overlay"
---

# Diagnosis Screens — Android RN Overlay

> **Extends:** `spec.md` (shared base spec)
> **Платформа:** Android — RN-оверрайд (ADR-014): только различия, не отдельная реализация.

---

## Screen Overlays (Android)

> Только различия платформы RN-клиента. Общее — в `../spec.md` (ADR-014).

## Feature Notes (diagnosis — Android)

| Экран | Особенность платформы |
|-------|----------------------|
| 3.1 Select Car | empty-state ведёт на garage; Back не выходит из приложения (expo-router stack) |
| 3.2 Symptom Input | чипы динамические (G-24); `windowSoftInputMode=adjustResize`, список не перекрывается клавиатурой |
| 3.3 Diagnosis Process | SSE-клиент из G-27 (`fetch` + streaming, heartbeat 15 с, backoff 1–30 с); Doze/фон обрывает поток — при возврате обязательный реконнект и добор состояния через `GET /api/v1/diagnoses/{id}` |
| 3.4 Diagnosis Result | `Share.openAsync` для текста результата; переход в техкарту 6.1 |
| 8.1 / 8.3 History | `@shopify/flash-list` + pull-to-refresh; Back из фильтра = сброс панели, не выход |
| Неприменимо | push на экранах диагностики |


### Select Car for Diagnosis (3.1)

| Аспект | RN base (../spec.md) | Android overlay |
|--------|--------------------|-----------------|
| Safe area / status bar | SafeAreaView, expo-status-bar | edge-to-edge; прозрачный статус-бар |
| Жесты назад | expo-router stack | predictive back (Android 14+); аппаратная кнопка |
| Клавиатура | KeyboardAvoidingView | behavior height + windowSoftInputMode adjustResize |
| Deep link | expo-linking, URI-схема прежняя | Intent Filters + assetlinks.json |
| Push | expo-notifications | FCM через EAS |
| Биометрия / токены | expo-local-authentication, expo-secure-store | BiometricPrompt |
| Файлы (DOCX, фото) | expo-file-system, expo-sharing | Storage Access Framework |
| Иконки | @expo/vector-icons | MaterialIcons |
| Accessibility | accessibilityLabel / accessibilityRole | TalkBack (liveRegion) |

<!-- TODO(rn): убрать неприменимые строки и уточнить значения по экрану -->



### Symptom Input (3.2)

| Аспект | RN base (../spec.md) | Android overlay |
|--------|--------------------|-----------------|
| Safe area / status bar | SafeAreaView, expo-status-bar | edge-to-edge; прозрачный статус-бар |
| Жесты назад | expo-router stack | predictive back (Android 14+); аппаратная кнопка |
| Клавиатура | KeyboardAvoidingView | behavior height + windowSoftInputMode adjustResize |
| Deep link | expo-linking, URI-схема прежняя | Intent Filters + assetlinks.json |
| Push | expo-notifications | FCM через EAS |
| Биометрия / токены | expo-local-authentication, expo-secure-store | BiometricPrompt |
| Файлы (DOCX, фото) | expo-file-system, expo-sharing | Storage Access Framework |
| Иконки | @expo/vector-icons | MaterialIcons |
| Accessibility | accessibilityLabel / accessibilityRole | TalkBack (liveRegion) |

<!-- TODO(rn): убрать неприменимые строки и уточнить значения по экрану -->



### Diagnosis Process (3.3)

| Аспект | RN base (../spec.md) | Android overlay |
|--------|--------------------|-----------------|
| Safe area / status bar | SafeAreaView, expo-status-bar | edge-to-edge; прозрачный статус-бар |
| Жесты назад | expo-router stack | predictive back (Android 14+); аппаратная кнопка |
| Клавиатура | KeyboardAvoidingView | behavior height + windowSoftInputMode adjustResize |
| Deep link | expo-linking, URI-схема прежняя | Intent Filters + assetlinks.json |
| Push | expo-notifications | FCM через EAS |
| Биометрия / токены | expo-local-authentication, expo-secure-store | BiometricPrompt |
| Файлы (DOCX, фото) | expo-file-system, expo-sharing | Storage Access Framework |
| Иконки | @expo/vector-icons | MaterialIcons |
| Accessibility | accessibilityLabel / accessibilityRole | TalkBack (liveRegion) |

<!-- TODO(rn): убрать неприменимые строки и уточнить значения по экрану -->



## Implementation Checklist (RN-оверрайд)

- [ ] Экран реализован один раз в единой RN-базе src/mobile-rn (см. ../spec.md, раздел RN-реализация)
- [ ] Платформенные различия закрыты Platform.select и секциями этого оверрайда
- [ ] Токены/секреты только через expo-secure-store; deep link — та же URI-схема, что в web
- [ ] edge-to-edge + статус-бар; predictive back и аппаратная кнопка обработаны
- [ ] KeyboardAvoidingView behavior height + windowSoftInputMode adjustResize
- [ ] Intent Filters + assetlinks.json; Push: FCM через EAS
- [ ] BiometricPrompt; иконки MaterialIcons; TalkBack liveRegion
- [ ] EAS build profile (android) собирается; Maestro flow maestro/{feature}-android.yaml зелёный

## Test Coverage

| Слой | Инструмент | Файл | Status |
|------|-----------|------|:------:|
| Логика и компоненты экрана | Jest + @testing-library/react-native | src/mobile-rn/**/__tests__/{feature}-*.test.tsx | ⏳ |
| Платформенный сценарий | Maestro | maestro/{feature}-android.yaml | ⏳ |

> Порог покрытия ≥80% не менялся (50-testing.md); инструменты — RN (ADR-014, L3-7).

## Out of Scope (removed sections)

> Нативные implementation-секции удалены (ADR-014): единая реализация — `../spec.md` + код `src/mobile-rn`. Откат: тег `specs-pre-rn`.
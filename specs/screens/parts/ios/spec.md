---
spec: parts-ios
version: "1.1.0"
status: approved
owner: "RN-Frontend Agent (AGENT-RN-018)"
approved_by: Product Owner
approved_date: "2026-11-13"
last_updated: "2026-12-13"
platform: ios
rn_overlay: true
client_repo: "src/mobile-rn"
stack: "React Native 0.7x + TypeScript, Expo SDK (Managed), expo-router, EAS"
min_os_version: "iOS 15.1"
base_spec: "../spec.md"
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "iOS platform spec created (pending implementation)"
  - date: "2026-12-13"
    version: "1.1.0"
    description: "ADR-014: natives implementation sections replaced with RN platform overlay"
---

# Parts Screens — iOS RN Overlay

> **Extends:** `spec.md` (shared base spec)
> **Платформа:** iOS — RN-оверрайд (ADR-014): только различия, не отдельная реализация.

---

## Screen Overlays (iOS)

> Только различия платформы RN-клиента. Общее — в `../spec.md` (ADR-014).

## Feature Notes (parts — iOS)

| Экран | Особенность платформы |
|-------|----------------------|
| 4.1 Parts List | sticky-фильтры + debounce поиска 300 мс; `RefreshControl`; `keyboardType="web-search"` |
| 4.2 Part Details + Analogs | группировка аналогов (`AccordionList`), копирование OEM — `expo-clipboard` |
| 4.3 Collection View (Cart) | stepper количества; badge корзины в bottom navigation |
| 4.4 Save Collection | модалка имени (`behavior padding`), `POST /api/v1/collections` |
| Deep link | карточка детали: `autokulibin://parts/{id}` (Universal Links + AASA) |


### Parts List (4.1)

| Аспект | RN base (../spec.md) | iOS overlay |
|--------|--------------------|-------------|
| Safe area / status bar | SafeAreaView, expo-status-bar | style light; отступ под вырез/остров |
| Жесты назад | expo-router stack | swipe-back активен; на модалках gestureEnabled false |
| Клавиатура | KeyboardAvoidingView | behavior padding |
| Deep link | expo-linking, URI-схема прежняя | Universal Links + AASA на домене |
| Push | expo-notifications | APNs через EAS |
| Биометрия / токены | expo-local-authentication, expo-secure-store | Face ID / Touch ID |
| Файлы (DOCX, фото) | expo-file-system, expo-sharing | Share Sheet |
| Иконки | @expo/vector-icons | Ionicons |
| Accessibility | accessibilityLabel / accessibilityRole | VoiceOver (hint, rotor) |

<!-- TODO(rn): убрать неприменимые строки и уточнить значения по экрану -->



### Part Details + Analogs (4.2)

| Аспект | RN base (../spec.md) | iOS overlay |
|--------|--------------------|-------------|
| Safe area / status bar | SafeAreaView, expo-status-bar | style light; отступ под вырез/остров |
| Жесты назад | expo-router stack | swipe-back активен; на модалках gestureEnabled false |
| Клавиатура | KeyboardAvoidingView | behavior padding |
| Deep link | expo-linking, URI-схема прежняя | Universal Links + AASA на домене |
| Push | expo-notifications | APNs через EAS |
| Биометрия / токены | expo-local-authentication, expo-secure-store | Face ID / Touch ID |
| Файлы (DOCX, фото) | expo-file-system, expo-sharing | Share Sheet |
| Иконки | @expo/vector-icons | Ionicons |
| Accessibility | accessibilityLabel / accessibilityRole | VoiceOver (hint, rotor) |

<!-- TODO(rn): убрать неприменимые строки и уточнить значения по экрану -->



### Collection View / Cart (4.3)

| Аспект | RN base (../spec.md) | iOS overlay |
|--------|--------------------|-------------|
| Safe area / status bar | SafeAreaView, expo-status-bar | style light; отступ под вырез/остров |
| Жесты назад | expo-router stack | swipe-back активен; на модалках gestureEnabled false |
| Клавиатура | KeyboardAvoidingView | behavior padding |
| Deep link | expo-linking, URI-схема прежняя | Universal Links + AASA на домене |
| Push | expo-notifications | APNs через EAS |
| Биометрия / токены | expo-local-authentication, expo-secure-store | Face ID / Touch ID |
| Файлы (DOCX, фото) | expo-file-system, expo-sharing | Share Sheet |
| Иконки | @expo/vector-icons | Ionicons |
| Accessibility | accessibilityLabel / accessibilityRole | VoiceOver (hint, rotor) |

<!-- TODO(rn): убрать неприменимые строки и уточнить значения по экрану -->



### Save Collection (4.4)

| Аспект | RN base (../spec.md) | iOS overlay |
|--------|--------------------|-------------|
| Safe area / status bar | SafeAreaView, expo-status-bar | style light; отступ под вырез/остров |
| Жесты назад | expo-router stack | swipe-back активен; на модалках gestureEnabled false |
| Клавиатура | KeyboardAvoidingView | behavior padding |
| Deep link | expo-linking, URI-схема прежняя | Universal Links + AASA на домене |
| Push | expo-notifications | APNs через EAS |
| Биометрия / токены | expo-local-authentication, expo-secure-store | Face ID / Touch ID |
| Файлы (DOCX, фото) | expo-file-system, expo-sharing | Share Sheet |
| Иконки | @expo/vector-icons | Ionicons |
| Accessibility | accessibilityLabel / accessibilityRole | VoiceOver (hint, rotor) |

<!-- TODO(rn): убрать неприменимые строки и уточнить значения по экрану -->



## Implementation Checklist (RN-оверрайд)

- [ ] Экран реализован один раз в единой RN-базе src/mobile-rn (см. ../spec.md, раздел RN-реализация)
- [ ] Платформенные различия закрыты Platform.select и секциями этого оверрайда
- [ ] Токены/секреты только через expo-secure-store; deep link — та же URI-схема, что в web
- [ ] Safe area + expo-status-bar (style light); swipe-back не ломается на модалках
- [ ] KeyboardAvoidingView behavior padding
- [ ] Universal Links + AASA на домене; Push: APNs через EAS
- [ ] Face ID / Touch ID; иконки Ionicons; VoiceOver labels + hints
- [ ] EAS build profile (ios) собирается; Maestro flow maestro/{feature}-ios.yaml зелёный

## Test Coverage

| Слой | Инструмент | Файл | Status |
|------|-----------|------|:------:|
| Логика и компоненты экрана | Jest + @testing-library/react-native | src/mobile-rn/**/__tests__/{feature}-*.test.tsx | ⏳ |
| Платформенный сценарий | Maestro | maestro/{feature}-ios.yaml | ⏳ |

> Порог покрытия ≥80% не менялся (50-testing.md); инструменты — RN (ADR-014, L3-7).

## Out of Scope (removed sections)

> Нативные implementation-секции удалены (ADR-014): единая реализация — `../spec.md` + код `src/mobile-rn`. Откат: тег `specs-pre-rn`.
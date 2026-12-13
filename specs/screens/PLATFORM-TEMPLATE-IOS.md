# Template: iOS RN Overlay (платформенный оверрайд RN-клиента)

> **Extends:** `spec.md` (base spec — единая RN-реализация экрана)
> **Платформа:** iOS как оверрайд RN-клиента (React Native + Expo, ADR-014)
> **Governing Rule:** RULE-6 в `.gigacode/rules/00-project.md`; обоснование: `docs/why/spec-platform-files-rn.md`
> **Не помещать сюда:** wireframes, поля, валидацию, состояния, API — они живут в `spec.md`. Реализация экрана одна: `src/mobile-rn`.

---

## Feature: {feature-name} — iOS Overlay

| Field | Value |
|-------|-------|
| **Base Spec** | `spec.md` |
| **Platform** | iOS (RN overlay) |
| **Код** | `src/mobile-rn` (единая база, без отдельной iOS-реализации) |
| **Стек** | React Native + TypeScript, Expo SDK (Managed), expo-router, EAS |
| **Мин. версия ОС** | iOS 15.1 (по Expo SDK) |
| **Навигация** | expo-router (общая); различия — жесты и схемы перехода |
| **Иконки** | `@expo/vector-icons` (Ionicons) |

---

## Overlay Scope (iOS)

Заполняется только там, где iOS отличается от общей RN-реализации.

| Аспект | RN base (../spec.md) | iOS overlay |
|--------|----------------------|-------------|
| Safe area / status bar | `SafeAreaView`, `expo-status-bar` | {значение} |
| Жесты назад | expo-router stack | {swipe-back / gestureEnabled} |
| Клавиатура | `KeyboardAvoidingView` | behavior padding |
| Deep link | `expo-linking`, URI-схема общая | Universal Links + AASA на домене |
| Push | `expo-notifications` | APNs через EAS |
| Биометрия / токены | `expo-local-authentication`, `expo-secure-store` | Face ID / Touch ID |
| Файлы (DOCX, фото) | `expo-file-system`, `expo-sharing` | Share Sheet |
| Иконки | `@expo/vector-icons` | Ionicons |
| Accessibility | `accessibilityLabel` / `accessibilityRole` | VoiceOver (hint, rotor) |

---

## Screen Overlays

### {Screen Title} ({Screen ID})

| Аспект | RN base (../spec.md) | iOS overlay |
|--------|----------------------|-------------|
| {аспект} | {общее поведение} | {отличие iOS} |

<!-- TODO(rn): оставить только реальные различия; неприменимые аспекты удалить -->

---

## Implementation Checklist (iOS overlay)

- [ ] Экран реализован один раз в `src/mobile-rn` (см. `spec.md`, раздел RN-реализация)
- [ ] Различия закрыты `Platform.select` / оверрайд-секциями, не дублированием экрана
- [ ] Safe area и статус-бар обработаны; swipe-back не ломается на модалках
- [ ] Клавиатура: `KeyboardAvoidingView` behavior padding
- [ ] Deep link: Universal Links + AASA, URI-схема совпадает с web
- [ ] Push (если есть): APNs через EAS; токены — `expo-secure-store`
- [ ] Иконки: Ionicons; Accessibility: VoiceOver labels + hints
- [ ] EAS build profile (ios) собирается
- [ ] Support button [⚙️] на экране (общий компонент, см. base spec)

---

## Test Coverage

| Слой | Инструмент | Файл | Status |
|------|-----------|------|:------:|
| Логика и компоненты экрана | Jest + @testing-library/react-native | `src/mobile-rn/**/__tests__/{feature}-*.test.tsx` | ⏳ |
| Платформенный сценарий | Maestro | `maestro/{feature}-ios.yaml` | ⏳ |

> Порог покрытия не менялся: ≥80% (`.gigacode/rules/50-testing.md`, ADR-014 / L3-7).

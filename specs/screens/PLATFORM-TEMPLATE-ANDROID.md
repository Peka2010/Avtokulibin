# Template: Android RN Overlay (платформенный оверрайд RN-клиента)

> **Extends:** `spec.md` (base spec — единая RN-реализация экрана)
> **Платформа:** Android как оверрайд RN-клиента (React Native + Expo, ADR-014)
> **Governing Rule:** RULE-6 в `.gigacode/rules/00-project.md`; обоснование: `docs/why/spec-platform-files-rn.md`
> **Не помещать сюда:** wireframes, поля, валидацию, состояния, API — они живут в `spec.md`. Реализация экрана одна: `src/mobile-rn`.

---

## Feature: {feature-name} — Android Overlay

| Field | Value |
|-------|-------|
| **Platform** | Android (RN overlay) |
| **Base Spec** | `spec.md` |
| **Код** | `src/mobile-rn` (единая база, без отдельной Android-реализации) |
| **Стек** | React Native + TypeScript, Expo SDK (Managed), expo-router, EAS |
| **Мин. версия ОС** | Android 8.0 (API 26) |
| **Навигация** | expo-router (общая); различия — аппаратная кнопка и жесты |
| **Иконки** | `@expo/vector-icons` (MaterialIcons) |

---

## Overlay Scope (Android)

Заполняется только там, где Android отличается от общей RN-реализации.

| Аспект | RN base (../spec.md) | Android overlay |
|--------|----------------------|-----------------|
| Safe area / status bar | `SafeAreaView`, `expo-status-bar` | edge-to-edge, прозрачный статус-бар |
| Жесты назад | expo-router stack | predictive back (Android 14+), аппаратная кнопка |
| Клавиатура | `KeyboardAvoidingView` | behavior height + `windowSoftInputMode=adjustResize` |
| Deep link | `expo-linking`, URI-схема общая | Intent Filters + `assetlinks.json` |
| Push | `expo-notifications` | FCM через EAS |
| Биометрия / токены | `expo-local-authentication`, `expo-secure-store` | BiometricPrompt |
| Файлы (DOCX, фото) | `expo-file-system`, `expo-sharing` | Storage Access Framework |
| Иконки | `@expo/vector-icons` | MaterialIcons |
| Accessibility | `accessibilityLabel` / `accessibilityRole` | TalkBack (liveRegion) |

---

## Screen Overlays

### {Screen Title} ({Screen ID})

| Аспект | RN base (../spec.md) | Android overlay |
|--------|----------------------|-----------------|
| {аспект} | {общее поведение} | {отличие Android} |

<!-- TODO(rn): оставить только реальные различия; неприменимые аспекты удалить -->

---

## Implementation Checklist (Android overlay)

- [ ] Экран реализован один раз в `src/mobile-rn` (см. `spec.md`, раздел RN-реализация)
- [ ] Различия закрыты `Platform.select` / оверрайд-секциями, не дублированием экрана
- [ ] edge-to-edge и статус-бар обработаны; аппаратная кнопка и predictive back корректны
- [ ] Клавиатура: behavior height + adjustResize, контент не перекрывается
- [ ] Deep link: Intent Filters + `assetlinks.json`, URI-схема совпадает с web
- [ ] Push (если есть): FCM через EAS; токены — `expo-secure-store`
- [ ] Иконки: MaterialIcons; Accessibility: TalkBack, liveRegion для статусов
- [ ] EAS build profile (android) собирается (keystore в EAS credentials)
- [ ] Support button [⚙️] на экране (общий компонент, см. base spec)

---

## Test Coverage

| Слой | Инструмент | Файл | Status |
|------|-----------|------|:------:|
| Логика и компоненты экрана | Jest + @testing-library/react-native | `src/mobile-rn/**/__tests__/{feature}-*.test.tsx` | ⏳ |
| Платформенный сценарий | Maestro | `maestro/{feature}-android.yaml` | ⏳ |

> Порог покрытия не менялся: ≥80% (`.gigacode/rules/50-testing.md`, ADR-014 / L3-7).

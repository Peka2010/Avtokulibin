# Изменения V3 к Системным требованиям «AI-агент АвтоКулибин» (DTSNSSUM)

**Дата:** 2026-12-12 · **Сессия:** 85 · **Основание:** ADR-014 (Accepted), L3-6/L3-7 (`.gigacode/rules/80-escalation.md`)
**Носят характер аддендума:** внешние PDF ST не редактируются (решение PO, план Session 84, п. 3).

## Преамбула

Аддендум изменяет **NFR клиентского слоя** мобильного трека в связи с переходом на React Native + Expo (Managed) + EAS. Архитектура: v15.2 → **v16.0**. Правила и границы — ссылка, не пересказ (RULE-7): `.gigacode/rules/00-project.md` (Границы), `.gigacode/rules/50-testing.md`, `DEVELOPMENT-PROTOCOL.md` §6–§7.

## Таблица изменений (NFR клиентского слоя)

| NFR | Было (V2) | Стало (V3) |
|-----|-----------|------------|
| Мин. версии ОС iOS/Android | Фиксировались нативными deployment target / minSdk | Определяются через **React Native 0.7x + Expo SDK** (матрица версий — в спеках экранов, оверрайды ios/android) |
| Сборка iOS | Локальный Xcode (требовался macOS) | **EAS Build (cloud macOS)** — Mac в команде не требуется; профили dev/preview/production (G-31, G-29) |
| Сборка Android | Локальный Gradle | Локально на Windows (эмулятор) или EAS; публикация — `eas submit` |
| Пакетный менеджер | CocoaPods / Gradle | **yarn или npm** (Node LTS ≥ 20); нативные зависимости — только реестр Expo (иначе dev-client + эскалация L2) |
| Попокрытие кода тестами | Xcode Coverage / JaCoCo | **Jest + @testing-library/react-native** (coverage-istanbul); **порог ≥80% не менялся** (L3-7, `50-testing.md`) |
| E2E | нативные UI-тесты | **Maestro** (опция Detox) на стыке RN↔backend; требует stage-среды (G-32) |
| Хранение токенов | Keychain / EncryptedSharedPreferences | expo-secure-store (запрет AsyncStorage для секретов) |
| Push / Deep link / Биометрия | Native APNs/FCM, Universal Links/Intent Filters, LocalAuthentication/BiometricPrompt | Те же внешние контракты через EAS Push, expo-linking, expo-local-authentication; URI-схемы не меняются |
| Протокол клиента ↔ бэкенда | REST + SSE (ADR-013) | **Без изменений**: SSE поверх fetch, chunk types/heartbeat/backoff те же; API-контракт бэкенда не меняется |

## Область применения

`src/mobile-rn` (Sprint 24, G-26…G-29); CI/CD: линт/тест RN в GitVerse CI, сборки — EAS (ADR-015, Proposed — гейт 0.8). Инфраструктурные NFR (среды cloud.ru) — за пределами этого аддендума, см. `ADR-INDEX.md` ADR-015 и зону 5I плана.

## Решение PO

Принято 2026-12-12 (L3-6, L3-7). Указатели: `docs/why/react-native-mobile-stack.md`, `docs/agent-profiles/AGENT-RN-018.md`.

---

**Владелец:** Architect (00) + SRE-Engineer (45)
**Связанные файлы:** `Izmeneniya-v3-k-BT-AI-agent-AvtoKulibin-DTSNSSUM.md`, RTM, `50-testing.md`, `ADR-INDEX.md`

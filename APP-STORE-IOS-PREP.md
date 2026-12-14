# App Store Preparation — iOS

**Дата:** 2026-10-23  
**Редакция ADR-014 (2026-12-14):** публикация iOS — через EAS (cloud macOS, Mac не требуется). Нативная iOS-реализация — **архив**: трек-ветка `src/mobile` (тег `mobile-native-final`), reference-only, не поддерживается.  
**Статус:** ⏳ RN-контур не начат (G-26…G-29, Sprint 24) → далее ⏳ внешние настройки (Apple Developer Account, EAS credentials)  

---

## 1. Статус кода

### 1.1 RN-контур — активный трек (`src/mobile-rn`)

| Компонент | Статус | Примечание |
|-----------|--------|------------|
| Expo-скелет (expo-router, auth + nav) | 🔴 NOT STARTED | G-26, Sprint 24 |
| api-client + SSE (ADR-013) | 🔴 NOT STARTED | G-27, Sprint 24 |
| Экраны auth / garage / diagnosis | 🔴 NOT STARTED | G-28, Sprint 24; остальные экраны — следующими волнами |
| Тесты: Jest + @testing-library/react-native | 🔴 NOT STARTED | coverage ≥ 80% (`50-testing.md`, ADR-014) |
| EAS build profiles (development/preview/production) | 🔴 NOT STARTED | G-29 |
| Push (APNs) | 🔴 NOT STARTED | EAS Push; оверрайд `specs/screens/*/ios/spec.md` |
| Offline caching | 🔴 PENDING | G-12 (backend-поддержка не реализована) |
| App icon | 🔴 MISSING | Требуется создание |
| Screenshots | 🔴 MISSING | Требуется создание (6.5", 6.7", iPad) |
| Preview image | 🔴 MISSING | Требуется для App Store |
| Privacy policy URL | ⚠️ DRAFT | См. PRIVACY-POLICY.md (root) |

### 1.2 Нативный контур — АРХИВ (reference-only)

Состояние до ADR-014: 20 экранов, MVVM, офлайн-кэш, SSE с exponential backoff, UI-тесты, shared-слой (токены, модели, сеть, локальное хранилище) — **✅ COMPLETE в архивной ветке** `src/mobile` (тег `mobile-native-final`). Поддержка и доработки не ведутся; реестр ниже используется как трассировка объёма при переносе экранов (G-28).
| App icon | 🔴 MISSING | Требуется создание |
| Screenshots | 🔴 MISSING | Требуется создание (6.5", 6.7", iPad) |
| Preview image | 🔴 MISSING | Требуется для App Store |
| Privacy policy URL | ⚠️ DRAFT | См. PRIVACY-POLICY.md (root) |

### 1.2.1 Экраны нативной реализации (архив; переносятся на RN — G-28)

| # | Экран | Файл (в `src/mobile/ios/`) | Статус |
|---|-------|------|--------|
| 1 | LoginView | `Auth/LoginView.swift` | ✅ |
| 2 | SMSCodeInputView | `Auth/SMSCodeInputView.swift` | ✅ |
| 3 | GarageListView | `Garage/GarageListView.swift` | ✅ |
| 4 | AddCarView | `Garage/AddCarView.swift` | ✅ |
| 5 | DiagnosisStartView | `Diagnosis/DiagnosisStartView.swift` | ✅ |
| 6 | DiagnosisInputView | `Diagnosis/DiagnosisInputView.swift` | ✅ |
| 7 | DiagnosisStreamingView | `Diagnosis/DiagnosisStreamingView.swift` | ✅ |
| 8 | DiagnosisResultView | `Diagnosis/DiagnosisResultView.swift` | ✅ |
| 9 | DiagnosisHistoryView | `Diagnosis/DiagnosisHistoryView.swift` | ✅ |
| 10 | PartsSearchView | `Parts/PartsSearchView.swift` | ✅ |
| 11 | PartsDetailView | `Parts/PartsDetailView.swift` | ✅ |
| 12 | CollectionsView | `Parts/CollectionsView.swift` | ✅ |
| 13 | TechCardListView | `TechCards/TechCardListView.swift` | ✅ |
| 14 | TechCardDetailView | `TechCards/TechCardDetailView.swift` | ✅ |
| 15 | PaymentFlowView | `Billing/PaymentFlowView.swift` | ✅ |
| 16 | PaymentResultView | `Billing/PaymentResultView.swift` | ✅ |
| 17 | ProfileView | `Profile/ProfileView.swift` | ✅ |
| 18 | MainTabView | `Main/MainTabView.swift` | ✅ |
| 19 | AutoKulibinApp | `App/AutoKulibinApp.swift` | ✅ |
| 20 | Deep link handler | `App/DeepLinkHandler.swift` | ✅ |

---

## 2. Внешние зависимости

| Зависимость | Статус | Требуется |
|-------------|--------|-----------|
| Apple Developer Account | 🔴 НЕ СОЗДАН | enrollment.apple.com — $99/год |
| Team ID | 🔴 НЕ ПОЛУЧЕН | После enrollment |
| Bundle ID | 🔴 НЕ СОЗДАН | com.[team-id].autokulibin |
| App ID | 🔴 НЕ СОЗДАН | С entitlements (push, background modes) |
| Provisioning Profile | 🔴 НЕ СОЗДАН | EAS credentials (Managed workflow, ADR-014) |
| Keychain sharing | ⚠️ N/A | Если нужен — включить в entitlements |

### Timeline для настройки Apple Developer Account

| Шаг | Длительность |
|-----|-------------|
| Регистрация + оплата | 30 минут |
| Верификация компании | 3-5 business days |
| Создание Bundle ID | 5 минут |
| **Итого** | **~1 week** |

---

## 3. Checklist для публикации

### 3.1 Pre-submission

- [ ] Apple Developer Account enrolled ($99/year)
- [ ] Bundle ID configured: `com.<team-id>.autokulibin`
- [ ] App Groups enabled (если нужны widgets/extensions)
- [ ] Background modes: audio (SSE streaming), fetch (offline sync)
- [ ] Info.plist filled:
  - [ ] `NSPhotoLibraryUsageDescription` (если нужно)
  - [ ] `NSCameraUsageDescription` (если нужно сканирование VIN)
  - [ ] `NSFaceIDUsageDescription` (опционально)
  - [ ] `Privacy - Traffic Description` (для App Store review)
- [ ] App Icon (1024x1024)
- [ ] Splash screen: `expo-splash-screen` (конфиг в `app.json` / EAS)
- [ ] Expo-проект: `app.json`/`app.config.ts`, `eas.json` (profiles: development/preview/production) — ADR-014
- [ ] Version bump: 1.0.0 (1)

### 3.2 Store Listing

- [ ] App Name: "АвтоКулибин — AI автосервис"
- [ ] Bundle ID: com.<team-id>.autokulibin
- [ ] Language: Russian
- [ ] Category: Авто-транспорт / Здоровье и фитнес
- [ ] Описание (длинное): ~4000 символов
- [ ] Описание (короткое): ~80 символов
- [ ] Ключевые слова: автосервис, диагностика, автоконсультант, автомобиль, ремонт, AI
- [ ] Поддержка контактов: privacy@autokulibin.internal
- [ ] Website: https://autokulibin.internal
- [ ] Превью-видео (опционально): 15-30 сек
- [ ] Скриншоты:
  - [ ] iPhone 6.9": 5 screenshots
  - [ ] iPhone 6.7": 5 screenshots
  - [ ] iPad: если поддерживаем
- [ ] Screenshots должны быть созданы из запущенного приложения

### 3.3 Compliance

- [ ] Privacy Policy URL (см. [PRIVACY-POLICY.md](PRIVACY-POLICY.md))
- [ ] Data safety section (App Store Connect):
  - [ ] ПДн собираются: телефон, VIN
  - [ ] ПДн не привязаны к личности (зашифрованы)
  - [ ] Шифрование при передаче: TLS
  - [ ] Шифрование при хранении: AES-256
  - [ ] Право на удаление: да
- [ ] Compliance:
  - [ ] Export obstruction: NO
  - [ ] Criminal activity: NO
  - [ ] Fraud: NO
  - [ ] Threat to security: NO
  - [ ] Self-incrimination: NO
  - [ ] Violent wrongdoing: NO
  - [ ] Child endangerment: NO
  - [ ] Hate or discrimination: NO
  - [ ] Suicide: NO
  - [ ] Financial harm: NO

### 3.4 Submission

- [ ] Сборка: `eas build -p ios --profile production` (cloud macOS — Mac не требуется)
- [ ] Отправка: `eas submit -p ios` (App Store Connect API key в EAS credentials)
- [ ] Заполнить App Store Connect:
  - [ ] App Information
  - [ ] App Privacy
  - [ ] App Review Information
  - [ ] Screenshots
  - [ ] Description
  - [ ] Contact info
- [ ] Submit for Review
- [ ] App Review notes (для ревьюера):
  ```
  Login: используйте тестовый аккаунт или зарегистрируйте новый с тестовым номером.
  
  Test credentials:
  Phone: +7 (TEST) 000-00-00
  Password: Test1234!
  
  All features are functional. Payment flow uses sandbox mode.
  ```

---

## 4. Скриншоты — требования

| Размер | Разрешение | Кол-во |
|--------|-----------|--------|
| iPhone 6.9" | 1290 x 2796 | 5 |
| iPhone 6.7" | 1284 x 2778 | 5 |
| iPhone 6.1" | 1170 x 2532 | 5 (альтернатива) |

**Рекомендуемый набор:**
1. Garage List — список автомобилей
2. Diagnosis — AI диагностика (streaming)
3. Parts Search — поиск запчастей
4. Tech Cards — технические карты
5. Profile — профиль пользователя

---

## 5. Минимальные требования

| Параметр | Значение |
|----------|----------|
| Мин. версия ОС | iOS 15.1 (Expo SDK — ADR-014; значение в `specs/screens/*/ios/spec.md`) |
| Architectures | arm64 |
| Supported devices | iPhone (все современные) |
| Languages | Russian (EN — опционально) |

---

## 6. TestFlight (beta testing)

- [ ] Создать TestFlight группу (internal / external)
- [ ] Internal: все члены Team → immediate access
- [ ] External: до 10 000 пользователей → требует App Review
- [ ] Build → submit: `eas build` + `eas submit` → TestFlight internal (конвейер — G-29)
- [ ] Internal testing: ~5 testers для pre-release validation

---

> **Готовность:** ⏳ RN-клиент не начат (G-26…G-29, Sprint 24) — публикация невозможна до готовности кода  
> **Блокер:** 🔴 Apple Developer Account (1 week setup)  
> **Оценка после блокера:** 2-3 days для настройки EAS credentials + скриншотов + submission (ADR-014)

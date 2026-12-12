# Google Play Store Preparation — Android

**Дата:** 2026-10-23  
**Статус:** ✅ Код готов → ⏳ Ожидание внешних настроек  

---

## 1. Статус кода

| Компонент | Статус | Детали |
|-----------|--------|--------|
| Jetpack Compose UI | ✅ COMPLETE | Все экраны реализованы |
| Architecture | ✅ COMPLETE | MVVM + Hilt DI + Navigation |
| Offline caching | ✅ COMPLETE | Room DB + OfflineSync + WorkManager |
| SSE streaming | ✅ COMPLETE | Reconnection с exponential backoff |
| UI тесты | ✅ COMPLETE | 5 instrumented test files |
| Deep links | ✅ COMPLETE | NavHost + Intent handling |
| App icon | 🔴 MISSING | Требуется создание (1024x1024) |
| Screenshots | 🔴 MISSING | Требуется создание (множество размеров) |
| Privacy policy URL | ⚠️ DRAFT | См. PRIVACY-POLICY.md (root) |
| Signing key (Keystore) | 🔴 MISSING | Требуется создание |

---

## 2. Внешние зависимости

| Зависимость | Статус | Требуется |
|-------------|--------|-----------|
| Google Play Developer Account | 🔴 НЕ СОЗДАН | play.google.com/console — $25 (once) |
| Keystore (app signing) | 🔴 НЕ СОЗДАН | выпуск/хранение — EAS credentials (`eas credentials -p android`), G-31 |
| App signing by Google Play | 🔴 НЕ НАСТРОЕН | После первой публикации |
| Play Store listing | 🔴 НЕ СОЗДАН | В Google Play Console |

### Timeline для настройки Google Play Developer Account

| Шаг | Длительность |
|-----|-------------|
| Регистрация + оплата | 30 минут |
| Верификация (телефон, адрес, кредитная карта) | 1-2 days |
| Создание приложения в Console | 5 минут |
| Загрузка AAB | 10 минут |
| **Итого** | **~3 days** |

---

## 3. Checklist для публикации

### 3.1 Pre-submission

- [ ] Google Play Developer Account ($25, one-time)
- [ ] Keystore создан и безопасное хранилище:
  ```bash
  keytool -genkeypair -v \
    -keystore autokulibin-release.keystore \
    -keyalg RSA -keysize 2048 -validity 10000 \
    -alias autokulibin
  ```
- [ ] Подпись: keystore в **EAS credentials** (`eas credentials -p android`); gradle-конфиг Managed — не редактируется:
  Managed workflow (Expo): подписью и EAS-сборкой AAB управляет EAS; локальный keystore — fallback для self-managed.
- [ ] `android.bundle.enableUncompressedNativeLibs = false`
- [ ] ProGuard/R8 rules (опционально):
  ```proguard
  -keepclassmembers class ru.autokulibin.* { *; }
  -keepattributes Signature, Exceptions
  ```
- [ ] Versioning:
  - [ ] `versionCode = 1` (integer)
  - [ ] `versionName = "1.0.0"` (string)
- [ ] `minSdk` = 24 (Android 7.0)
- [ ] `targetSdk` = 34 (Android 14)

### 3.2 Store Listing

- [ ] App Name: "АвтоКулибин — AI автосервис"
- [ ] Short title: "AI автосервис и диагностика"
- [ ] Category: АВТО-ТРАНСПОРТ
- [ ] Description (длинная): ~4000 символов
- [ ] Short description: ~80 символов
- [ ] Graphic: Feature graphic (1024 x 500)
- [ ] Icon: 512 x 512
- [ ] Screenshots:
  - [ ] Phone: 16 шт (различные размеры)
  - [ ] Tablet: если поддерживаем
  - [ ] Large phone: 2 шт
  - [ ] Small phone: 2 шт
- [ ] Screenshots должны быть созданы из запущенного приложения
- [ ] Video URL (опционально)
- [ ] Contact email: privacy@autokulibin.internal
- [ ] Website: https://autokulibin.internal
- [ ] Privacy policy URL: https://autokulibin.internal/privacy

### 3.3 Data safety (Google Play Console)

| Тип данных | Отправляется | Связано с пользователем | Можно удалить |
|-----------|-------------|------------------------|---------------|
| Телефон | ✅ Да | ✅ Да | ✅ Да |
| VIN | ✅ Да | ✅ Да | ✅ Да |
| Логи использования | ✅ Да | ❌ Нет | ✅ Да |

### 3.4 Content rating

- [ ] Заполнить questionnaire:
  - Maturity: Everyone
  - In-app purchases: NO
  - Ads: NO
  - Data collection: Yes (phone, VIN)
  - Violence: NO
  - Sexual content: NO
  - Drugs: NO
  - Hate speech: NO

### 3.5 Release

- [ ] Создать Release → Internal testing (для pre-release)
- [ ] Создать Release → Production track
- [ ] Upload AAB (Android App Bundle):
  ```bash
eas build -p android --profile production   # готовый AAB из EAS
  # AAB в: app/build/outputs/bundle/release/app-release.aab
  ```
- [ ] `eas submit -p android` → Play Console (service account key в EAS credentials)
- [ ] Заполнить Data Safety section
- [ ] Заполнить Content rating
- [ ] Заполнить Store listing
- [ ] Создать release → Review
- [ ] Release timeline:
  - Internal testing: immediate (после одобрения testers)
  - Production: 1-3 days для first review

---

## 4. Скриншоты — требования

| Тип | Размер | Кол-во |
|-----|--------|--------|
| Phone 6.7" | 1440 x 3156 | 2 шт |
| Phone 6.5" | 1440 x 3120 | 2 шт |
| Phone 6.0" | 1080 x 2280 | 2 шт |
| Phone 5.7" | 1080 x 2220 | 2 шт |
| Phone 5.5" | 1080 x 2160 | 2 шт |
| Phone 5.0" | 720 x 1440 | 2 шт |
| Tablet 10" | 1600 x 1200 | 2 шт |
| Tablet 7" | 1280 x 800 | 2 шт |
| Feature graphic | 1024 x 500 | 1 шт |

**Рекомендуемый набор (минимум 5 phone screenshots):**
1. Garage List — список автомобилей
2. Diagnosis — AI диагностика (streaming)
3. Parts Search — поиск запчастей
4. Tech Cards — технические карты
5. Profile — профиль пользователя

---

## 5. Минимальные требования

| Параметр | Значение |
|----------|----------|
| minSdk | 24 (Android 7.0) |
| targetSdk | 34 (Android 14) |
| compileSdk | 34 |
| NDK | Не требуется |
| ABI | arm64-v8a, armeabi-v7a, x86_64 (standard AAB split) |
| Languages | Russian (EN — опционально) |

---

## 6. Internal Testing (pre-release)

- [ ] Создать Internal testing track в Google Play Console
- [ ] Добавить testers (email) — unlimited
- [ ] `eas submit` → closed track (Internal testing)
- [ ] Accept invitation → install from Play Store
- [ ] Collect feedback (crash reports, usage metrics)
- [ ] После validation → promote to Production

---

## 7. Production Rollout Strategy

| Стадия | % пользователей | Duration | Condition |
|--------|----------------|----------|-----------|
| Canary | 5% | 3 days | Zero crashes, low error rate |
| Pilot | 25% | 3 days | Stable, no P0 bugs |
| Full | 100% | — | All checks passed |

---

> **Готовность:** ✅ Код готов к публикации  
> **Блокер:** 🔴 Google Play Developer Account ($25, ~3 days)  
> **Оценка после блокера:** 2-3 days для создания keystore + скриншотов + submission

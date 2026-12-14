# Google Play Store Preparation — Android

**Дата:** 2026-10-23  
**Редакция ADR-014 (2026-12-14):** сборка и подпись Android — EAS (локальная сборка на Windows — опция). Нативная Android-реализация — **архив**: трек-ветка `src/mobile` (тег `mobile-native-final`), reference-only, не поддерживается.  
**Статус:** ⏳ RN-контур не начат (G-26…G-29, Sprint 24) → далее ⏳ внешние настройки (Google Play Console, EAS credentials)  

---

## 1. Статус кода

### 1.1 RN-контур — активный трек (`src/mobile-rn`)

| Компонент | Статус | Примечание |
|-----------|--------|------------|
| Expo-скелет (expo-router, auth + nav) | 🔴 NOT STARTED | G-26, Sprint 24 |
| api-client + SSE (ADR-013) | 🔴 NOT STARTED | G-27, Sprint 24 |
| Экраны auth / garage / diagnosis | 🔴 NOT STARTED | G-28, Sprint 24; остальные экраны — следующими волнами |
| Тесты: Jest + @testing-library/react-native | 🔴 NOT STARTED | coverage ≥ 80% (`50-testing.md`, ADR-014) |
| Deep links | 🔴 NOT STARTED | Intent filters + `assetlinks.json` на стороне домена; оверрайд `specs/screens/*/android/spec.md` |
| Push (FCM) | 🔴 NOT STARTED | EAS Push |
| EAS build profiles / AAB | 🔴 NOT STARTED | G-29 |
| Offline caching | 🔴 PENDING | G-12 (backend-поддержка не реализована) |
| App icon | 🔴 MISSING | Требуется создание (1024x1024) |
| Screenshots | 🔴 MISSING | Требуется создание (множество размеров) |
| Privacy policy URL | ⚠️ DRAFT | См. PRIVACY-POLICY.md (root) |
| Keystore / signing | 🔴 MISSING | выпускается и хранится в EAS credentials (G-31) |

### 1.2 Нативный контур — АРХИВ (reference-only)

Состояние до ADR-014 (Compose UI, MVVM + DI + навигация, офлайн-кэш и фоновые задачи, SSE с exponential backoff, instrumented UI-тесты, deep links) — **✅ COMPLETE в архивной ветке** `src/mobile` (тег `mobile-native-final`). Поддержка и доработки не ведутся; объём переносится на RN по спекам (G-28).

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
| minSdk | 24 (Android 7.0) — значение Expo SDK (`app.json`, ADR-014) |
| targetSdk | 34 (Android 14) — значение Expo SDK (`app.json`, ADR-014) |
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

> **Готовность:** ⏳ RN-клиент не начат (G-26…G-29, Sprint 24) — публикация невозможна до готовности кода  
> **Блокер:** 🔴 Google Play Developer Account ($25, ~3 days)  
> **Оценка после блокера:** 2-3 days для создания keystore + скриншотов + submission

# Design Sprint Review — АвтоКулибин MVP

**Дата:** 2026-10-02
**Версия:** 1.0
**Спринт:** 2.5 (Design Approval + Data Attributes)
**Платформы:** iOS (SwiftUI) + Android (Jetpack Compose)
**Статус:** 📋 Для утверждения Human PO

---

## 📋 Как использовать этот документ

Этот документ служит **единым источником правды** для утверждения всех UI-экранов MVP.
Каждый экран содержит:
- **Wireframe** — ASCII-представление layout
- **Elements** — список всех UI-элементов с описанием
- **States** — все состояния (default, loading, empty, error)
- **Validation** — правила валидации
- **API Mapping** — связанные API endpoints
- **Data Binding** — какие атрибуты биндятся к экрану
- **iOS SwiftUI** — ключевые SwiftUI-компоненты
- **Android Compose** — ключевые Jetpack Compose-компоненты
- **Design Tokens** — используемые токены

**Утверждение:** Human PO должен пройти каждый экран и подтвердить:
- [ ] Layout принят
- [ ] UX flow принят
- [ ] Валидация корректна
- [ ] Состояния покрыты

---

## 🎨 Design Tokens Reference

Все экраны используют токены из `12-Design-Tokens.md`. Краткая справка:

| Token | iOS (SwiftUI) | Android (Compose) | Значение |
|-------|---------------|-------------------|----------|
| **AKColors.primary** | `Color.primary` | `MaterialTheme.colorScheme.primary` | #1E40AF |
| **AKColors.success** | `Color(#22C55E)` | `MaterialTheme.colorScheme.success` | #22C55E |
| **AKColors.warning** | `Color(#EAB308)` | `MaterialTheme.colorScheme.warning` | #EAB308 |
| **AKColors.error** | `Color(#EF4444)` | `MaterialTheme.colorScheme.error` | #EF4444 |
| **AKColors.text.primary** | `Color.primary` | `MaterialTheme.colorScheme.onSurface` | — |
| **AKColors.text.secondary** | `Color.secondary` | `MaterialTheme.colorScheme.onSurfaceVariant` | — |
| **AKTypography.h1** | `.largeTitle` | `MaterialTheme.typography.headlineLarge` | 34pt/Sp |
| **AKTypography.body1** | `.body` | `MaterialTheme.typography.bodyLarge` | 17pt/Sp |
| **AKSpacing.m4** | `16` | `DimensionResource.dimen.spacing_m4` | 16dp |
| **AKSpacing.m8** | `32` | `DimensionResource.dimen.spacing_m8` | 32dp |
| **AKRadius.s2** | `8` | `DimensionResource.dimen.radius_s2` | 8dp |
| **AKRadius.s4** | `16` | `DimensionResource.dimen.radius_s4` | 16dp |

---

## Flow 1: Auth — Регистрация и вход

### Экран 1: Ввод номера телефона (MS-01)

#### Wireframe
```
┌─────────────────────────────────────────┐
│  ← Back                                  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │                                    │  │
│  │       AutoKulibin Logo             │  │
│  │       🚗                           │  │
│  │                                    │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Введите номер телефона                  │
│                                          │
│  Для входа или регистрации               │
│                                          │
│  +7 [____________________]               │
│  │  │                            │       │
│  └──┘ └──────────────┬─────────────┘      │
│   RU flag       Phone number              │
│                 (10 digits)               │
│                                          │
│  Введите номер в формате E.164            │
│  Например: +7 999 123-45-67              │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │        Отправить код               │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Нажимая "Отправить", вы соглашаетесь    │
│  с условиями использования и            │
│  политикой конфиденциальности            │
└─────────────────────────────────────────┘
```

#### Elements
| # | Element | Type | Description | Token |
|---|---------|------|-------------|-------|
| 1 | Back button | Navigation | Leading navigation | — |
| 2 | Logo | Image | AutoKulibin brand logo | — |
| 3 | Title | Text | "Введите номер телефона" | AKTypography.h1 |
| 4 | Subtitle | Text | "Для входа или регистрации" | AKTypography.body1 + secondary |
| 5 | Country code prefix | Static Text | "+7" with RU flag icon | — |
| 6 | Phone input | TextField | 10 digits, E.164 validation | AKTypography.body1 |
| 7 | Submit button | Button | "Отправить код", primary | AKColors.primary, AKRadius.s2 |
| 8 | Format hint | Text | E.164 format example | AKTypography.caption + secondary |
| 9 | Terms text | Text | "Нажимая..." | AKTypography.caption + secondary |

#### States
| State | Description | Trigger |
|-------|-------------|---------|
| **Default** | Empty phone input, button disabled | Initial |
| **Valid** | 10 digits entered, button enabled | Input validation passes |
| **Invalid** | Red border, error message below input | E.164 validation fails |
| **Sending** | Button shows spinner, disabled | API call in progress |
| **Rate Limited** | Button disabled, countdown shown | 3 req/5min exceeded |
| **Success** | Navigate to SMS Code Screen | API returns sent=true |

#### Validation
| Rule | Value | Error Message |
|------|-------|---------------|
| Min digits | 10 | "Введите полный номер" |
| Max digits | 10 | "Номер слишком длинный" |
| Pattern | `[0-9]{10}` | "Только цифры" |
| E.164 format | +7XXXXXXXXXX | "Неверный формат" |
| Rate limit | 3 requests / 5 min | "Отправить повторно через X:XX" |

#### API Mapping
| Action | Endpoint | Method | Response |
|--------|----------|--------|----------|
| Send SMS code | `/api/v1/auth/sms/request` | POST | `{message, code_expires_in_seconds}` |
| Rate limit check | Local (Redis-backed) | — | `{rate_limited, retry_after}` |

#### Data Binding
| Screen Field | Entity | Attribute | Storage |
|-------------|--------|-----------|---------|
| Phone number | Users | phone (encrypted) | Client → Server (encrypted) |
| Country code | — | Fixed (+7) | — |

#### iOS SwiftUI
```swift
struct LoginScreen: View {
    @State private var phoneNumber = ""
    @State private var showError = false
    @State private var errorMessage = ""
    
    var body: some View {
        VStack(spacing: AKSpacing.m16) {
            LogoView()
            TextField("Введите номер телефона", text: $phoneNumber)
                .keyboardType(.numberPad)
                .validation()
            Button("Отправить код") { requestSMS() }
                .disabled(phoneNumber.count != 10)
        }
    }
}
```

#### Android Compose
```kotlin
@Composable
fun LoginScreen(
    viewModel: LoginViewModel = hiltViewModel()
) {
    val state by viewModel.uiState.collectAsState()
    
    Column(modifier = Modifier.fillMaxSize().padding(AKSpacing.m16)) {
        Logo()
        OutlinedTextField(
            value = state.phoneNumber,
            onValueChange = viewModel::onPhoneChange,
            label = { Text("Введите номер телефона") },
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Phone)
        )
        Button(
            onClick = viewModel::requestSMS,
            enabled = state.phoneNumber.length == 10,
            modifier = Modifier.fillMaxWidth()
        ) { Text("Отправить код") }
    }
}
```

#### ✅ Human PO Approval
- [ ] Layout принят
- [ ] UX flow принят
- [ ] Валидация корректна (E.164, 10 digits, RU format)
- [ ] Rate-limit countdown UX принят
- [ ] Состояния покрыты

---

### Экран 2: Ввод SMS-кода (MS-02)

#### Wireframe
```
┌─────────────────────────────────────────┐
│  ← Back                                  │
│                                          │
│  Введите код из SMS                      │
│                                          │
│  Код отправлен на                      │
│  +7 (*** *)-**-45-67                    │
│                                          │
│  [__][__][__][__][__][__]                │
│   1  2  3  4  5  6                      │
│                                          │
│  ◀ Code pasted from clipboard            │
│                                          │
│  Отправить код повторно                 │
│  через 00:25                              │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │        Подтвердить                 │  │
│  └────────────────────────────────────┘  │
│                                          │
│  5 попыток осталось: ██░░░░░            │
│                                          │
│  Не пришел код?                          │
│  Позвоните нам                           │
└─────────────────────────────────────────┘
```

#### Elements
| # | Element | Type | Description | Token |
|---|---------|------|-------------|-------|
| 1 | Back button | Navigation | Leading navigation | — |
| 2 | Title | Text | "Введите код из SMS" | AKTypography.h1 |
| 3 | Masked phone | Text | Masked phone number | AKTypography.body1 |
| 4-9 | Code digit inputs | 6x TextField | 6-digit code input | AKTypography.h1 each |
| 10 | Paste indicator | Toast/Alert | "Code pasted from clipboard" | — |
| 11 | Resend button | Text Button | "Отправить код повторно" | AKColors.primary |
| 12 | Countdown | Text | "через 00:XX" | AKTypography.body2 + secondary |
| 13 | Confirm button | Button | "Подтвердить", primary | AKColors.primary |
| 14 | Attempts counter | Text | "5 попыток осталось" | AKTypography.caption |
| 15 | Help links | Text | "Не пришел код?" | AKTypography.body2 |

#### States
| State | Description | Trigger |
|-------|-------------|---------|
| **Default** | 6 empty inputs, disabled confirm | Initial |
| **Partial Input** | Some digits entered | Each digit typed |
| **Auto-Advance** | Focus jumps to next field | Digit entered |
| **Pasted** | All 6 filled, auto-submit | Clipboard paste detected |
| **Submitting** | Spinner on confirm button | API call in progress |
| **Invalid Code** | Red shake animation, error message | API returns error |
| **Attempts Decreasing** | Counter decrements | Each failed attempt |
| **Blocked** | All fields disabled, countdown 15min | 5 failed attempts |
| **Success** | Navigate to Add Car screen | API returns tokens |

#### Validation
| Rule | Value | Error Message |
|------|-------|---------------|
| Code length | 6 digits | "Код должен содержать 6 цифр" |
| Code format | `[0-9]{6}` | "Только цифры" |
| Max attempts | 5 | "Слишком много попыток. Повторная отправка через 15 мин" |
| Code expiry | 300s (5 min) | "Код истёк. Запросите новый" |
| Resend cooldown | 30s | "Отправить повторно через X:XX" |

#### API Mapping
| Action | Endpoint | Method | Response |
|--------|----------|--------|----------|
| Verify SMS code | `/api/v1/auth/sms/verify` | POST | `{access_token, refresh_token, token_type}` |
| Resend code | `/api/v1/auth/sms/request` | POST | `{message, code_expires_in_seconds}` |

#### Data Binding
| Screen Field | Entity | Attribute | Storage |
|-------------|--------|-----------|---------|
| Masked phone | Users | phone (masked for display) | Client cache |
| Code input | — | Temporary (memory only) | — |
| JWT tokens | AuthSessions | access_token_hash, refresh_token_hash | Secure enclave (iOS) / Keystore (Android) |
| Attempts | AuthSessions | failed_attempts counter | Client → Server |

#### iOS SwiftUI
```swift
struct SMSScreen: View {
    @State private var code = Array(repeating: "", count: 6)
    @State private var countdown = 30
    
    var body: some View {
        VStack {
            ForEach(0..<6) { i in
                TextField("", text: $code[i])
                    .frame(width: 44, height: 56)
                    .textFieldStyle(.roundedBorder)
                    .onChange(of: code[i]) { _ in advanceToNext(i) }
            }
            if countdown > 0 {
                Text("через 00:\(String(format: "%02d", countdown))")
            }
            Button("Подтвердить") { verifyCode() }
                .disabled(code.contains(""))
        }
    }
}
```

#### Android Compose
```kotlin
@Composable
fun SMSScreen(viewModel: SMSViewModel = hiltViewModel()) {
    val code by viewModel.code.collectAsState()
    
    Row(horizontalArrangement = Arrangement.spacedBy(AKSpacing.m8)) {
        ForEach(0 until 6) { i ->
            OutlinedTextField(
                value = code[i],
                onValueChange = { viewModel.onDigitEntered(i, it) },
                modifier = Modifier.size(48.dp)
            )
        }
    }
    Button(onClick = viewModel::verifyCode, modifier = Modifier.fillMaxWidth()) {
        Text("Подтвердить")
    }
}
```

#### ✅ Human PO Approval
- [ ] Layout принят
- [ ] UX flow принят (auto-advance, paste detection)
- [ ] Валидация корректна (6 digits, 300s expiry)
- [ ] Block-after-5-attempts UX принят
- [ ] Состояния покрыты

---

### Экран 3: Добавление автомобиля — каталог (MS-04a)

#### Wireframe
```
┌─────────────────────────────────────────┐
│  ← Back                    ✓ Done      │
│                                          │
│  Добавьте автомобиль                     │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │ 🔍  Поиск: Toyota Camry 2020       │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Модель: Toyota Camry                    │
│  Год: 2020                               │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  Toyota         │  Camry           │  │
│  │  2020           │  2.5L / 3.5L     │  │
│  │  ━━━━━━━━━━━━━  ━━━━━━━━━━━━━━━━━  │  │
│  │  45 432 записи  │  128 модификаций │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ────────── ИЛИ ──────────               │
│                                          │
│  Ввести вручную                          │
│  ┌────────────────────────────────────┐  │
│  │  Марка: Toyota              v      │  │
│  │  Модель: Camry              v      │  │
│  │  Год:     2020                v    │  │
│  │  VIN:    4T1B__________     (оп.)  │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │        Продолжить                  │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Пропустить                              │
└─────────────────────────────────────────┘
```

#### Elements
| # | Element | Type | Description | Token |
|---|---------|------|-------------|-------|
| 1 | Back button | Navigation | Leading navigation | — |
| 2 | Done button | Button | Trailing save button | AKColors.success |
| 3 | Title | Text | "Добавьте автомобиль" | AKTypography.h1 |
| 4 | Search bar | TextField + Icon | Search car by name | AKTypography.body1 |
| 5 | Results card | Card | Selected car info | AKRadius.s4 |
| 6 | Divider | View | "ИЛИ" | — |
| 7 | Manual form | 4x FormField | Make, Model, Year, VIN | AKTypography.body1 |
| 8 | Continue button | Button | "Продолжить" | AKColors.primary |
| 9 | Skip link | Text | "Пропустить" | AKColors.primary |

#### States
| State | Description | Trigger |
|-------|-------------|---------|
| **Default** | Empty search, empty form | Initial |
| **Searching** | Search spinner | User types in search |
| **Results** | List of matching cars | Search returns results |
| **Selected** | Results card filled, VIN optional | User taps car in results |
| **Form Filled** | All required fields complete | User fills manual form |
| **Saving** | Button disabled, spinner | API call in progress |
| **Success** | Navigate to My Cars screen | Car saved |
| **Error** | Error banner shown | API returns error |

#### Validation
| Rule | Value | Error Message |
|------|-------|---------------|
| Make | Required, not empty | "Выберите марку" |
| Model | Required, not empty | "Выберите модель" |
| Year | 1900–2026 | "Укажите год выпуска" |
| VIN | Optional, 17 chars, alphanumeric | "VIN должен содержать 17 символов" |

#### API Mapping
| Action | Endpoint | Method | Response |
|--------|----------|--------|----------|
| Search catalog | `GET /api/v1/cars/catalog/search` | GET | `{cars: [{make, model, year, variants}]}` |
| Create car | `POST /api/v1/cars` | POST | `{car_id, make, model, year, vin_encrypted}` |

#### Data Binding
| Screen Field | Entity | Attribute | Storage |
|-------------|--------|-----------|---------|
| Make | Cars | make (indexed) | Client → Server (indexed) |
| Model | Cars | model (indexed) | Client → Server (indexed) |
| Year | Cars | year | Client → Server |
| VIN | Cars | vin (pgcrypto encrypted) | Client → Server (encrypted at rest) |
| VIN index | Cars | vin_index (disk encrypted) | Server only |

#### iOS SwiftUI
```swift
struct AddCarScreen: View {
    @State private var searchQuery = ""
    @State private var selectedCar: CarVariant?
    @State private var vin = ""
    
    var body: some View {
        Form {
            Section("Поиск из каталога") {
                TextField("Toyota Camry 2020", text: $searchQuery)
                if let car = selectedCar {
                    CarCard(car: car)
                }
            }
            Section("Или введите вручную") {
                TextField("VIN", text: $vin)
                    .keyboardType(.asciiCapable)
                    .textInputAutocapitalization(.uppercase)
            }
        }
    }
}
```

#### Android Compose
```kotlin
@Composable
fun AddCarScreen(viewModel: AddCarViewModel = hiltViewModel()) {
    Column(modifier = Modifier.padding(AKSpacing.m16)) {
        TextField(
            value = viewModel.searchQuery,
            onValueChange = { viewModel.onSearchChange(it) },
            leadingIcon = { Icon(Icons.Default.Search) }
        )
        OutlinedTextField(
            value = viewModel.vin,
            onValueChange = { viewModel.onVinChange(it) },
            label = { Text("VIN (опционально)") },
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Text)
        )
    }
}
```

#### ✅ Human PO Approval
- [ ] Layout принят (catalog search + manual form)
- [ ] UX flow принят (search → select → VIN)
- [ ] Валидация корректна (year range, VIN 17 chars)
- [ ] VIN encryption UX понятен (user doesn't see encryption)
- [ ] Состояния покрыты

---

## Flow 2: My Cars

### Экран 4: Мои автомобили (MS-03)

#### Wireframe
```
┌─────────────────────────────────────────┐
│  Мои автомобили              + Add      │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🚗  Toyota Camry                  │  │
│  │      2020  · 2.5L                  │  │
│  │      Основная  · 3 диагностики     │  │
│  │      [Swipe to delete]             │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🚗  Honda CR-V                    │  │
│  │      2018  · 1.5T                  │  │
│  │      1 диагностика                 │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ──────────────────────────────────     │
│                                          │
│  + Добавить автомобиль                   │
│                                          │
└─────────────────────────────────────────┘
```

#### Elements
| # | Element | Type | Description | Token |
|---|---------|------|-------------|-------|
| 1 | Title | Text | "Мои автомобили" | AKTypography.h1 |
| 2 | Add button | Button | FAB or trailing "Add" | AKColors.primary |
| 3-4 | Car card | Card | Each car: make, model, year, stats | AKRadius.s4, AKShadow.s1 |
| 5 | Primary badge | Badge | "Основная" | AKColors.primary |
| 6 | Delete action | Swipe action | "Delete" with confirmation | AKColors.error |
| 7 | Pull indicator | RefreshControl | Pull to refresh | — |

#### States
| State | Description | Trigger |
|-------|-------------|---------|
| **Loading** | Skeleton cards | Initial load |
| **Empty** | "У вас пока нет автомобилей" + "Add car" button | API returns empty |
| **Populated** | List of car cards | API returns cars |
| **Refreshing** | Refresh indicator | Pull-to-refresh |
| **Deleted** | Card removed with animation | Swipe delete + confirm |
| **Offline** | Stale data shown, "Нет сети" badge | Network unavailable |

#### Validation
| Rule | Value | Error Message |
|------|-------|---------------|
| Ownership | user_id == current user | — (enforced on server) |
| Max cars | 10 per user | "Максимум 5 автомобилей" |

#### API Mapping
| Action | Endpoint | Method | Response |
|--------|----------|--------|----------|
| List cars | `GET /api/v1/cars` | GET | `{cars: [{id, make, model, year, is_primary}]}` |
| Delete car | `DELETE /api/v1/cars/{id}` | DELETE | `{success: true}` |

#### Data Binding
| Screen Field | Entity | Attribute | Storage |
|-------------|--------|-----------|---------|
| Car make | Cars | make | Cached |
| Car model | Cars | model | Cached |
| Car year | Cars | year | Cached |
| Is primary | Cars | is_primary | Cached |
| Diagnosis count | Diagnoses | count by user_id+car_id | Computed on client |

#### iOS SwiftUI
```swift
struct MyCarsScreen: View {
    @State private var cars: [Car] = []
    
    var body: some View {
        List {
            ForEach(cars) { car in
                CarCardView(car: car)
                    .swipeActions {
                        Button(role: .destructive) { deleteCar(car) }
                            .labelStyle(.titleAndIcon)
                    }
            }
        }
        .refreshable { loadCars() }
        .navigationTitle("Мои автомобили")
    }
}
```

#### Android Compose
```kotlin
@Composable
fun MyCarsScreen(viewModel: CarsViewModel = hiltViewModel()) {
    val cars by viewModel.cars.collectAsState()
    
    LazyColumn {
        items(cars) { car ->
            CarCardItem(car = car) { viewModel.deleteCar(car) }
        }
    }
}
```

#### ✅ Human PO Approval
- [ ] Layout принят
- [ ] UX flow принят (tap → detail, swipe → delete)
- [ ] Offline state UX принят
- [ ] Состояния покрыты

---

## Flow 3: Diagnosis

### Экран 5: Диагностика — выбор автомобиля (MS-05)

#### Wireframe
```
┌─────────────────────────────────────────┐
│  ← Back                                  │
│                                          │
│  Выберите автомобиль                     │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🚗  Toyota Camry                  │  │
│  │      2020  · 2.5L                  │  │
│  │      Основная                      │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🚗  Honda CR-V                    │  │
│  │      2018  · 1.5T                  │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Нет подходящего авто?                   │
│  Добавить новый →                        │
└─────────────────────────────────────────┘
```

#### States: Default, Loading (skeleton), No cars → redirect to Add Car

#### ✅ Human PO Approval
- [ ] Layout принят
- [ ] UX flow: select car or add new → Diagnosis Input

---

### Экран 6: Диагностика — ввод симптомов (MS-06)

#### Wireframe
```
┌─────────────────────────────────────────┐
│  ← Back             0/2000               │
│                                          │
│  Опишите проблему                       │
│                                          │
│  Чем подробнее — тем точнее диагностика │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │                                    │  │
│  │    Что происходит с автомобилем?    │  │
│  │                                    │  │
│  │    [                        ]     │  │
│  │    [                        ]     │  │
│  │    [                        ]     │  │
│  │    [                        ]     │  │
│  │                                    │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Быстрые подсказки:                      │
│  [Стук] [Вибрация] [Запах] [Дым] [ ]   │
│  [Тормоза] [Подвеска] [Двигатель]       │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │      Диагностировать               │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Можно добавить голосовой ввод           │
│  (скоро)                                │
└─────────────────────────────────────────┘
```

#### Elements
| # | Element | Type | Description | Token |
|---|---------|------|-------------|-------|
| 1 | Char counter | Text | "0/2000" trailing | AKTypography.caption |
| 2 | Title | Text | "Опишите проблему" | AKTypography.h2 |
| 3 | Prompt | Text | "Что происходит с автомобилем?" | AKTypography.body1 |
| 4 | Text area | MultiLine TextField | Main input, min 10 chars | AKTypography.body1 |
| 5-9 | Symptom chips | FilterChip | Quick symptom tags | AKColors.primary |
| 10 | Submit button | Button | "Диагностировать" | AKColors.primary |

#### States
| State | Description | Trigger |
|-------|-------------|---------|
| **Empty** | Placeholder text, button disabled | Initial |
| **Partial** | Character counter updates | Each character typed |
| **Valid** | ≥ 10 chars, button enabled | User types enough |
| **Sending** | Button shows spinner, disabled | POST /diagnose in progress |
| **Error** | "Не удалось отправить. Попробуйте снова" | API error |

#### Validation
| Rule | Value | Error Message |
|------|-------|---------------|
| Min length | 10 chars | "Опишите проблему подробнее (мин. 10 символов)" |
| Max length | 2000 chars | "Описание слишком длинное (макс. 2000 символов)" |
| Rate limit | 3 requests / 5 min | "Слишком часто, подождите" |

#### API Mapping
| Action | Endpoint | Method | Response |
|--------|----------|--------|----------|
| Start diagnosis | `POST /api/v1/diagnose` | POST | `{diagnosis_id, status: "pending"}` |
| SSE streaming | `GET /api/v1/diagnose/stream/{id}` | GET | SSE chunks |

#### Data Binding
| Screen Field | Entity | Attribute | Storage |
|-------------|--------|-----------|---------|
| Symptom text | Diagnoses | query_text (10-2000 chars) | Client → Server |
| Selected car | Diagnoses | car_id (FK) | Client (from screen context) |

#### ✅ Human PO Approval
- [ ] Layout принят (textarea + chips)
- [ ] UX flow: type → diagnose → streaming
- [ ] Validation (10-2000 chars) корректна
- [ ] Состояния покрыты

---

### Экран 7: Диагностика — стриминг AI ответа (MS-07)

#### Wireframe
```
┌─────────────────────────────────────────┐
│  ← Back                                  │
│                                          │
│  🔄 Анализирую ваш автомобиль...          │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🔍 Анализирую симптомы...          │  │
│  │  📚 Ищу информацию по вашей модели │  │
│  │  ⚙️  Формирую заключение...         │  │
│  │  ░░░░░░░░░░░░░░░░░░░               │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ⏱ Примерно: 2-5 сек                    │
│                                          │
│  ────── Стриминг ──────                  │
│                                          │
│  "По описанным симптомам могу предполо-  │
│  жить несколько возможных причин..."     │
│                                          │
│  [Stream continues...]                   │
│  •••                                     │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │      Результат                     │  │
│  └────────────────────────────────────┘  │
└─────────────────────────────────────────┘
```

#### Elements
| # | Element | Type | Description | Token |
|---|---------|------|-------------|-------|
| 1 | Status indicator | Text + Spinner | "Анализирую..." | AKTypography.body1 |
| 2 | Analysis steps | List | Phase indicator (analyzing, searching, forming) | — |
| 3 | Progress bar | LinearProgress | Visual progress | AKColors.primary |
| 4 | ETA | Text | "Примерно: 2-5 сек" | AKTypography.caption |
| 5 | Stream view | ScrollView | Streaming chunks (markdown) | AKTypography.body1 |
| 6 | Done button | Button | "Результат" → Diagnosis Result | AKColors.primary |

#### States
| State | Description | Trigger |
|-------|-------------|---------|
| **Initial** | Spinner + status text | SSE connection opened |
| **Streaming** | Chunks appear in scroll view | Each SSE chunk received |
| **Heartbeat** | "Ожидаю..." if no data for 15s | SSE heartbeat timeout |
| **Retry** | "Соединение восстановлено" | SSE reconnect after timeout |
| **Complete** | Final result displayed, "Результат" button | SSE stream closed |
| **Error** | "Не удалось получить результат" | SSE connection failed |

#### SSE Protocol
| Parameter | Value | Description |
|-----------|-------|-------------|
| Heartbeat interval | 15s | Server sends empty event every 15s |
| Max timeout | 120s | Connection closes if no data for 120s |
| Retry backoff | Exponential 1-30s | Client retries with 1s, 2s, 4s, ..., 30s |
| Chunk format | `{id, type, text, is_final}` | JSON SSE event |

#### Data Binding
| Screen Field | Entity | Attribute | Storage |
|-------------|--------|-----------|---------|
| Stream text | Diagnoses | result_summary (partial → full) | Client memory → Server (on complete) |
| Status | Diagnoses | status ENUM transitions | Client → Server |

#### iOS SwiftUI
```swift
struct StreamingScreen: View {
    @State private var chunks: [String] = []
    @State private var streamClient: SSEClient?
    
    var body: some View {
        VStack {
            ProgressView("Анализирую...")
            ScrollView {
                Text(chunks.joined(separator: "\n"))
                    .font(.body)
            }
            if streamClient?.isComplete == true {
                Button("Результат") { navigateToResult() }
            }
        }
        .onAppear { startStreaming() }
    }
}
```

#### Android Compose
```kotlin
@Composable
fun StreamingScreen(viewModel: DiagnosisViewModel = hiltViewModel()) {
    val chunks by viewModel.streamChunks.collectAsState()
    
    Column {
        CircularProgressIndicator()
        LazyColumn {
            items(chunks) { chunk -> Text(chunk) }
        }
    }
}
```

#### ✅ Human PO Approval
- [ ] Layout принят (streaming text view)
- [ ] UX: streaming in real-time (chunk-by-chunk) принят
- [ ] Heartbeat + retry UX принят
- [ ] Состояния покрыты

---

### Экран 8: Результат диагностики (MS-08)

#### Wireframe
```
┌─────────────────────────────────────────┐
│  ← Back                  [Share] [Save] │
│                                          │
│  Результат диагностики                   │
│  Toyota Camry 2020 · 2 сек назад         │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🔴 Низкая уверенность             │  │
│  │  Требуется подтверждение на СТО    │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ──────────────────────────────────     │
│                                          │
│  📋 Возможные причины:                   │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  1. Износ тормозных колодок         │  │
│  │     Уверенность: ████░░ 72%        │  │
│  │     Стук при торможении,            │  │
│  │     скрип при движении              │  │
│  │     [Подобрать запчасти]             │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  2. Износ шаровых опор              │  │
│  │     Уверенность: ██░░░░ 45%        │  │
│  │     Стук на неровностях,            │  │
│  │     люфт руля                        │  │
│  │     [Подобрать запчасти]             │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ──────────────────────────────────     │
│                                          │
│  [Уточнить у AI]    [Новая диагностика] │
└─────────────────────────────────────────┘
```

#### Elements
| # | Element | Type | Description | Token |
|---|---------|------|-------------|-------|
| 1 | Title + Meta | Text | "Результат диагностики" + car + time ago | AKTypography.h1 + caption |
| 2 | Confidence banner | Alert | Color-coded: green ≥0.8, yellow 0.6-0.8, red <0.6 | AKColors.{success/warning/error} |
| 3 | STC warning | Banner | "Требуется подтверждение на СТО" | AKColors.warning |
| 4-5 | Cause cards | Card | Each: name, confidence %, description, parts button | AKRadius.s4 |
| 6 | Confidence bar | ProgressBar | Visual confidence indicator | AKColors.primary |
| 7 | Actions row | Buttons | "Уточнить у AI", "Новая диагностика" | AKColors.primary + secondary |
| 8 | Share button | Button | Trailing share icon | — |
| 9 | Save button | Button | Trailing save icon | — |

#### States
| State | Description | Trigger |
|-------|-------------|---------|
| **Loading** | Skeleton cause cards | Diagnosis not yet complete |
| **High Confidence** | Green banner, tech card button visible | confidence ≥ 0.8 |
| **Medium Confidence** | Yellow banner, STC warning shown | 0.6 ≤ confidence < 0.8 |
| **Low Confidence** | Red banner, STC warning + "Подобрать запчасти" disabled | confidence < 0.6 |
| **Streaming** | Causes appear one-by-one | SSE chunks |
| **Confirmed** | "Подтверждено" badge on card | User confirms diagnosis |
| **Archived** | Card grayed out | Diagnosis archived |

#### Color Coding (mandatory)
| Confidence | Color | Badge | Tech Card | STC Warning |
|------------|-------|-------|-----------|-------------|
| ≥ 0.8 | #22C55E (green) | "Высокая" | ✅ Available | — |
| 0.6–0.8 | #EAB308 (yellow) | "Средняя" | ✅ Available | ⚠️ Show |
| < 0.6 | #EF4444 (red) | "Низкая" | ❌ Hidden | ⚠️ Show |

#### API Mapping
| Action | Endpoint | Method | Response |
|--------|----------|--------|----------|
| Get result | `GET /api/v1/diagnose/{id}` | GET | `{status, confidence, causes: [...]}` |
| Confirm | `POST /api/v1/diagnose/{id}/confirm` | POST | `{status: "confirmed"}` |
| Share | Native share sheet | — | — |

#### Data Binding
| Screen Field | Entity | Attribute | Storage |
|-------------|--------|-----------|---------|
| Title + meta | Diagnoses | diagnosis_id, car (via FK) | Server |
| Confidence | Diagnoses | confidence (DECIMAL 0-1) | Server |
| Confidence level | Diagnoses | confidence_level (ENUM) | Computed client + server |
| STC warning | Diagnoses | needs_stc (BOOLEAN) | Auto-computed on server |
| Causes | Diagnoses | causes (JSON ARRAY) | Server |
| Status | Diagnoses | status (ENUM) | Server |

#### iOS SwiftUI
```swift
struct DiagnosisResultScreen: View {
    let diagnosis: Diagnosis
    
    var confidenceColor: Color {
        switch diagnosis.confidenceLevel {
        case .high: return .green
        case .medium: return .yellow
        case .low: return .red
        }
    }
    
    var body: some View {
        ScrollView {
            ConfidenceBanner(level: diagnosis.confidenceLevel)
            ForEach(diagnosis.causes) { cause in
                CauseCard(cause: cause, color: confidenceColor)
            }
            HStack {
                Button("Уточнить") { askClarification() }
                Button("Новая") { newDiagnosis() }
            }
        }
    }
}
```

#### Android Compose
```kotlin
@Composable
fun DiagnosisResultScreen(viewModel: DiagnosisViewModel = hiltViewModel()) {
    val diagnosis by viewModel.diagnosis.collectAsState()
    
    Column {
        ConfidenceBanner(level = diagnosis.confidenceLevel)
        LazyColumn {
            items(diagnosis.causes) { cause ->
                CauseCard(cause = cause, color = cause.color)
            }
        }
    }
}
```

#### ✅ Human PO Approval
- [ ] Layout принят (banner + cause cards)
- [ ] Color coding принят (≥0.8 green, 0.6-0.8 yellow, <0.6 red)
- [ ] STC warning UX принят (confidence < 0.7 → STC message)
- [ ] Confidence bar визуализация принята
- [ ] Состояния покрыты

---

### Экран 9: История диагнозов (MS-17)

#### Wireframe
```
┌─────────────────────────────────────────┐
│  ← Back            [Filter] [Sort]     │
│                                          │
│  История диагностики                     │
│                                          │
│  [Toyota ▼]      [Все статусы ▼]        │
│                                          │
│  ──────────────────────────────────     │
│                                          │
│  2 сек назад                             │
│  ┌────────────────────────────────────┐  │
│  │  🔴 Износ тормозных колодок         │  │
│  │      Toyota Camry 2020             │  │
│  │      Уверенность: 72%               │  │
│  │      [Просмотреть]                   │  │
│  └────────────────────────────────────┘  │
│                                          │
│  3 дня назад                             │
│  ┌────────────────────────────────────┐  │
│  │  🟢 Замена масла двигателя          │  │
│  │      Honda CR-V 2018               │  │
│  │      Уверенность: 91%               │  │
│  │      [Просмотреть]                   │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ─────── Load More ───────               │
└─────────────────────────────────────────┘
```

#### States: Loading (skeleton), Empty, Populated, Pagination (load more), Error (retry)

#### API: `GET /api/v1/diagnose/history?car_id=XX&limit=20&offset=0`

#### ✅ Human PO Approval
- [ ] Layout принят (list + car filter)
- [ ] Pagination (load more) принята
- [ ] Filter by car accepted

---

## Flow 4: Parts

### Экран 10: Подбор запчастей (MS-09)

#### Wireframe
```
┌─────────────────────────────────────────┐
│  ← Back            [Share] [Save]       │
│                                          │
│  Подбор запчастей                        │
│  Toyota Camry 2020                       │
│                                          │
│  🔍 [Фильтры: Бренд  Цена  Рейтинг  ⋮] │
│                                          │
│  ──────────────────────────────────     │
│                                          │
│  3 результата                            │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🔧 Тормозные колодки Brembo        │  │
│  │      Art: GBG2487T                 │  │
│  │      Совместимость: ████████ 95%   │  │
│  │      от 4 500 ₽                     │  │
│  │      [В сравнение] [Детали]         │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🔧 Тормозные колодки TRW          │  │
│  │      Art: GDB1550                  │  │
│  │      Совместимость: ███████ 90%    │  │
│  │      от 3 800 ₽                     │  │
│  │      [В сравнение] [Детали]         │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Показать ещё 1 результат                 │
└─────────────────────────────────────────┘
```

#### States: Loading (skeleton), No results, Populated, Pagination, Filtering active

#### ✅ Human PO Approval
- [ ] Layout принят (search + results + compatibility %)
- [ ] Filter UX принят
- [ ] Compatibility score visual accepted

---

### Экран 11: Детали запчасти + аналоги (MS-10)

#### Wireframe
```
┌─────────────────────────────────────────┐
│  ← Back                                  │
│                                          │
│  Тормозные колодки Brembo                │
│  Art: GBG2487T                          │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │         [Part Image Placeholder]    │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Производитель: Brembo (Италия)         │
│  Совместимость: ████████ 95%            │
│  Цена: от 4 500 ₽                        │
│  В наличии: ✅ Да                        │
│                                          │
│  ──────────────────────────────────     │
│                                          │
│  АНАЛОГИ (5 шт)                          │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  TRW GDB1550    от 3 800 ₽  90%   │  │
│  │  [Выбрать]                               │  │
│  └────────────────────────────────────┘  │
│  ┌────────────────────────────────────┐  │
│  │  ATE 13.0441-1001.3   от 4 200 ₽  │  │
│  │  [Выбрать]                               │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ──────────────────────────────────     │
│                                          │
│  [Добавить в подборку] [Поделиться]     │
└─────────────────────────────────────────┘
```

#### States: Loading, Part not found, Populated, Selected (for comparison)

#### ✅ Human PO Approval
- [ ] Layout принят (detail + analogs section)
- [ ] Analog comparison UX accepted
- [ ] "Add to collection" flow accepted

---

### Экран 12: Сохранённые подборки (MS-11)

#### Wireframe
```
┌─────────────────────────────────────────┐
│  ← Back            + New               │
│                                          │
│  Мои подборки                            │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🔧 Тормоза — Toyota Camry 2020    │  │
│  │      4 запчастей  · 2 дня назад    │  │
│  │      [Открыть] [Редактировать]     │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🔧 Подвеска — Honda CR-V 2018     │  │
│  │      7 запчастей  · 1 неделю назад │  │
│  │      [Открыть] [Редактировать]     │  │
│  └────────────────────────────────────┘  │
│                                          │
│  + Создать новую подборку                │
└─────────────────────────────────────────┘
```

#### States: Empty (no collections), Loading, Populated

#### ✅ Human PO Approval
- [ ] Layout принят
- [ ] CRUD flow accepted (create, edit, delete)

---

## Flow 5: Tech Cards

### Экран 13: История техкарт (MS-12)

#### Wireframe
```
┌─────────────────────────────────────────┐
│  ← Back                                  │
│                                          │
│  Техкарты                                │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  📄 Техкарта — Toyota Camry 2020   │  │
│  │      Диагностика: Износ колодок     │  │
│  │      2 окт 2026 · Скачана ✓       │  │
│  │      [Скачать] [Поделиться]         │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  📄 Техкарта — Honda CR-V 2018     │  │
│  │      Диагностика: Замена масла      │  │
│  │      30 сен 2026 · Истекла ⏰      │  │
│  │      [Сгенерировать заново]         │  │
│  └────────────────────────────────────┘  │
└─────────────────────────────────────────┘
```

#### States: Empty, Loading, Populated (active + expired sections)

#### ✅ Human PO Approval
- [ ] Layout принят
- [ ] Expired state UX accepted ("Сгенерировать заново")
- [ ] Download badge UX accepted

---

### Экран 14: Просмотр техкарты (MS-13)

#### Wireframe
```
┌─────────────────────────────────────────┐
│  ← Back            [Share]             │
│                                          │
│  Техкарта                                │
│  Toyota Camry 2020                       │
│  Диагностика: Износ тормозных колодок    │
│  Сгенерирована: 2 окт 2026               │
│  Истекает: 9 окт 2026                    │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  📋 Выполняемые работы:            │  │
│  │  1. Снять колесо                    │  │
│  │  2. Снять суппорт                   │  │
│  │  3. Заменить колодки               │  │
│  │  4. Проверить диск                 │  │
│  │  5. Сборка и проверка              │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  📦 Необходимые запчасти:           │  │
│  │  - Тормозные колодки Brembo GBG2487│  │
│  │  - Тормозная жидкость 0.5л         │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │      ⬇ Скачать DOCX                │  │
│  └────────────────────────────────────┘  │
└─────────────────────────────────────────┘
```

#### States: Loading (spinner), Generating, Ready, Downloaded, Expired

#### ✅ Human PO Approval
- [ ] Layout принят (work list + parts list)
- [ ] DOCX download UX accepted
- [ ] Expiry countdown accepted

---

## Flow 6: Payments

### Экран 15: Оплата (MS-14)

#### Wireframe
```
┌─────────────────────────────────────────┐
│  ← Back                                  │
│                                          │
│  Оплата услуги                           │
│                                          │
│  Диагностика: Износ тормозных колодок    │
│  Техническая карта                       │
│                                          │
│  ──────────────────────────────────     │
│  Итого: 1 500 ₽                          │
│  ──────────────────────────────────     │
│                                          │
│  Способ оплаты:                          │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  💳 Банковская карта               │  │
│  └────────────────────────────────────┘  │
│  ┌────────────────────────────────────┐  │
│  │  📱 СБП                            │  │
│  └────────────────────────────────────┘  │
│  ┌────────────────────────────────────┐  │
│  │  🍎 Apple Pay                      │  │
│  └────────────────────────────────────┘  │
│  ┌────────────────────────────────────┐  │
│  │  🤖 Google Pay                     │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │      Оплатить 1 500 ₽              │  │
│  └────────────────────────────────────┘  │
│                                          │
│  🔒 Данные защищены шифрованием          │
└─────────────────────────────────────────┘
```

#### States: Loading, Payment method selected, Processing (spinner), Success, Failed

#### ✅ Human PO Approval
- [ ] Layout принят (payment method list)
- [ ] Payment flow accepted (select → process → result)
- [ ] Apple Pay / Google Pay integration points accepted

---

### Экран 16: Результат оплаты (MS-15)

#### Wireframe
```
┌─────────────────────────────────────────┐
│  ← Back                                  │
│                                          │
│  ✅ Оплата прошла                        │
│                                          │
│  Сумма: 1 500 ₽                          │
│  Способ: 💳 Карта ****4567               │
│  Дата: 2 окт 2026, 14:32               │
│  Чек отправлен на email                  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │   [Перейти к техкарте]             │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │   [На главную]                     │  │
│  └────────────────────────────────────┘  │
└─────────────────────────────────────────┘
```

#### States: Success ✅, Failed ❌, Processing ⏳

#### ✅ Human PO Approval
- [ ] Layout принят (success/fail states)
- [ ] Payment flow accepted

---

## Flow 7: Profile

### Экран 17: Профиль и настройки (MS-16)

#### Wireframe
```
┌─────────────────────────────────────────┐
│  ← Back             [Edit]              │
│                                          │
│  Профиль                                 │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │      [Avatar Placeholder]          │  │
│  │      +7 (*** *)-**-45-67          │  │
│  │      Ivan Petrov                   │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ──────────────────────────────────     │
│                                          │
│  👤 Личные данные                        │
│      Имя: Ivan Petrov              →    │
│      Email: ivan@example.com       →    │
│                                          │
│  🔐 Безопасность                         │
│      Биометрия: [Toggle ON]             │
│      Сменить пароль               →    │
│      Активные сессии               →    │
│                                          │
│  ⚙️ Приложения                           │
│      Уведомления: [Toggle ON]           │
│                                          │
│  ──────────────────────────────────     │
│                                          │
│  📖 Условия использования             →  │
│  🔒 Политика конфиденциальности       →  │
│                                          │
│  Версия приложения: 1.0.0 (42)          │
│                                          │
│  ──────────────────────────────────     │
│                                          │
│  [🚪 Выйти из аккаунта]                 │
│                                          │
└─────────────────────────────────────────┘
```

#### States: Default, Editing profile, Logging out (confirmation dialog)

#### ✅ Human PO Approval
- [ ] Layout принят (sections: profile, security, settings, info)
- [ ] Biometric toggle UX accepted
- [ ] Logout flow (revoke all sessions) accepted

---

## Global: Bottom Navigation

```
┌─────────────────────────────────────────┐
│                                         │
│                                         │
│      [Content Area]                     │
│                                         │
│                                         │
│  ──────────────────────────────────     │
│                                         │
│  🔍         📦         🚗          📋  │
│  Diag.    Parts      Cars      TechCards│
│  [Active]                     [Badge:3] │
│                                         │
│  ──────────────────────────────────     │
│                                         │
│  👤                                      │
│  Profile                                 │
│                                         │
└─────────────────────────────────────────┘
```

| Tab | Icon | Label | Badge | Route |
|-----|------|-------|-------|-------|
| 1 | 🔍 | Диагностика | — | Diagnosis Flow |
| 2 | 📦 | Подборки | N (items count) | Collections |
| 3 | 🚗 | Автомобили | — | My Cars |
| 4 | 📋 | Техкарты | N (pending) | TechCard List |
| 5 | 👤 | Профиль | — | Profile |

#### ✅ Human PO Approval
- [ ] 5-tab navigation accepted
- [ ] Badge locations accepted
- [ ] Active state styling accepted

---

## 19 Empty / Error / Loading States

### Empty States (6 шт)

| # | State | Trigger | Content | CTA |
|---|-------|---------|---------|-----|
| E01 | **No cars** | My Cars is empty | 🚗 "У вас пока нет автомобилей" | "Добавить автомобиль" |
| E02 | **No diagnoses** | Diagnosis history empty | 📋 "История пуста" | "Начать диагностику" |
| E03 | **No parts results** | Parts search returns nothing | 🔍 "Ничего не найдено" | "Изменить фильтры" |
| E04 | **No collections** | Collections empty | 📦 "Подборок пока нет" | "Создать подборку" |
| E05 | **No techcards** | Techcard history empty | 📄 "Техкарт пока нет" | "Пройти диагностику" |
| E06 | **No payment history** | Payments empty | 💳 "История платежей пуста" | — |

### Error States (6 шт)

| # | State | Trigger | Content | CTA |
|---|-------|---------|---------|-----|
| ER01 | **Network error** | No internet, API failure | 📡 "Нет подключения к интернету" | "Повторить" |
| ER02 | **Rate limit (SMS)** | 3 requests / 5 min exceeded | ⏰ "Отправить повторно через X:XX" | Countdown |
| ER03 | **Rate limit (AI)** | Too many diagnosis requests | ⏰ "Подождите перед новой диагностикой" | Countdown |
| ER04 | **Payment failed** | Payment gateway error | ❌ "Не удалось обработать оплату" | "Повторить" |
| ER05 | **Techcard generation failed** | Report Designer error | ❌ "Не удалось создать техкарту" | "Повторить" |
| ER06 | **Auth expired** | Token refresh failed | 🔒 "Сессия истекла. Войдите снова" | "Войти" |

### Loading States (7 шт)

| # | State | Trigger | Content | Duration |
|---|-------|---------|---------|----------|
| L01 | **Skeleton: My Cars** | Initial load | 3 skeleton cards | Until data arrives |
| L02 | **Skeleton: Diagnoses** | Initial load | 3 skeleton cards | Until data arrives |
| L03 | **Skeleton: Parts** | Search results loading | 2 skeleton cards | Until results arrive |
| L04 | **Spinner: Diagnosis** | POST /diagnose | "Анализирую..." + progress | 2-5 sec |
| L05 | **Spinner: Streaming** | SSE connection | Progress bar + status | Until complete |
| L06 | **Spinner: Techcard** | POST /techcards/generate | "Формируем техкарту..." | 3-10 sec |
| L07 | **Skeleton: Profile** | Initial load | Skeleton sections | Until data arrives |

---

## ✅ Full Human PO Approval Checklist

### Design Approval

| Section | Screens | Status | Signature |
|---------|---------|--------|-----------|
| Auth Flow | MS-01, MS-02, MS-04 | ✅ **APPROVED 2026-10-19** | Human PO |
| My Cars | MS-03 | ✅ **APPROVED 2026-10-19** | Human PO |
| Diagnosis Flow | MS-05, MS-06, MS-07, MS-08, MS-17 | ✅ **APPROVED 2026-10-19** | Human PO |
| Parts Flow | MS-09, MS-10, MS-11 | ✅ **APPROVED 2026-10-19** | Human PO |
| TechCard + Billing | MS-12, MS-13, MS-14, MS-15 | ✅ **APPROVED 2026-10-19** | Human PO |
| Profile + Global | MS-16, Nav | ✅ **APPROVED 2026-10-19** | Human PO |
| States | 6 empty + 6 error + 7 loading | ✅ **APPROVED 2026-10-19** | Human PO |

### Data Attributes Approval (see Data Attributes Spec)

| Entity | Status | Signature |
|--------|--------|-----------|
| Users | ✅ **APPROVED 2026-10-19** | Human PO |
| AuthSessions | ✅ **APPROVED 2026-10-19** | Human PO |
| Cars | ✅ **APPROVED 2026-10-19** | Human PO |
| Diagnoses | ✅ **APPROVED 2026-10-19** | Human PO |
| TechCards | ✅ **APPROVED 2026-10-19** | Human PO |
| Parts | ✅ **APPROVED 2026-10-19** | Human PO |
| Collections | ✅ **APPROVED 2026-10-19** | Human PO |
| Payments | ✅ **APPROVED 2026-10-19** | Human PO |
| KnowledgeBase | ✅ **APPROVED 2026-10-19** | Human PO |
| Client Cache | ✅ **APPROVED 2026-10-19** | Human PO |

### Business Logic Sign-Off

| Flow | Status | Signature |
|------|--------|-----------|
| Auth (lock/suspension) | ✅ **APPROVED 2026-10-19** | Human PO |
| Diagnosis (state machine, confidence) | ✅ **APPROVED 2026-10-19** | Human PO |
| Parts (compatibility, analogs) | ✅ **APPROVED 2026-10-19** | Human PO |
| Payment (idempotency, HMAC) | ✅ **APPROVED 2026-10-19** | Human PO |
| TechCard (auto-creation, archival) | ✅ **APPROVED 2026-10-19** | Human PO |

---

**Document version:** 1.1
**Last updated:** 2026-10-19
**Owner:** Designer Agent
**Approver:** Human PO
**Approval date:** 2026-10-19
**Next review:** Sprint 3 (Mobile Screens) begins

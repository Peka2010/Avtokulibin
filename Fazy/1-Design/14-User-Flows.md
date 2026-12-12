# User Flow Diagrams — АвтоКулибин (Phase 1.3)

**Дата:** 2026-09-29
**Версия:** 1.0.0
**Платформы:** iOS + Android — единый RN-клиент (Expo, ADR-014); сценарии и UI-логика не изменены (RULE-4)
**Статус:** ✅ Completed

---

## Flow 1: Регистрация → Добавление авто → Диагностика (Core MVP)

### PlantUML Source

```plantuml
@startuml АвтоКулибин_Registration_To_Diagnosis
skinparam backgroundColor #FFFFFF
skinparam shadowing false
skinparam linetype ortho

title Flow 1: Регистрация → Добавление авто → Диагностика

' Start
start

:Пользователь открывает приложение;

if (Есть active session?) then (yes)
  :Проверить JWT expiry;
  if (JWT valid?) then (yes)
    :Обновить token pair;
    goto MyCarsScreen
  else (no)
    :Try token refresh;
    if (Refresh valid?) then (yes)
      :Issue new JWT;
      goto MyCarsScreen
    else (no)
      goto AuthFlow
    endif
  endif
else (no)
  goto AuthFlow
endif

AuthFlow :<|> :Экран "Введите номер телефона";

note right
  E.164 validation
  RU format hint (+7 / 8)
end note

:Ввести номер телефона;
:Нажать "Отправить код";

if (Valid phone?) then (no)
  :Show validation error;
  goto ВвестиНомерТелефона
else (yes)
  :Check rate limit (3/5min);
  if (Rate limited?) then (yes)
    :Show countdown;
    goto Wait
  else (no)
    :Send SMS via gateway;
    if (SMS sent?) then (no)
      :Show error banner;
      goto ВвестиНомерТелефона
    else (yes)
      goto SMSCodeScreen
    endif
  endif
endif

SMSCodeScreen :<|> :Экран "Введите SMS-код";

note right
  6-digit auto-detect
  30s resend countdown
  5 attempts max
end note

:Ввести 6-значный код;

if (Valid code?) then (no)
  :Increment failed attempts;
  if (Attempts >= 5?) then (yes)
    :Block for 15 min;
    :Show block countdown;
    goto BlockWait
  else (no)
    :Show "Неверный код";
    goto ВвестиКод
  endif
else (yes)
  :Verify SMS code via API;
  if (Verify success?) then (no)
    :Show error;
    goto ВвестиКод
  else (yes)
    :Store JWT tokens;
    :Create active session;
    goto AddCarFlow
  endif
endif

AddCarFlow :<|> :Экран "Добавьте автомобиль";

if (Add car?) then (catalog)
  :Search: make → model → year;
  :Select from catalog;
elseif (manual)
  :Enter: make, model, year;
  :Optional VIN;
else (skip for now)
  goto MainApp
endif

if (Car added?) then (yes)
  :Save car to DB;
  goto MyCarsScreen
else (no)
  :Show error;
  goto AddCarFlow
endif

MyCarsScreen :<|> :Экран "Мои автомобили";

note right
  List view
  FAB: Add car
  Tap: Car detail
  Swipe: Delete
end note

if (Has cars?) then (yes)
  :Select car;
  goto DiagnoseFlow
else (no)
  :Show empty state;
  goto AddCarFlow
endif

DiagnoseFlow :<|> :Экран "Опишите проблему";

note right
  Text input
  Voice input (future)
  Character limit: 2000
end note

:Описать проблему текстом;
:Нажать "Диагностировать";

:AI Processing state;

note right
  Spinner: "Анализирую..."
  Min duration: 1s
  Max duration: 5s
  Skeleton UI during loading
end note

:POST /diagnose;
:AI analyzes (mock → prod);

if (Need clarification?) then (yes)
  if (Rounds < 3?) then (yes)
    goto ClarifyingQuestions
  else (no)
    :Best-effort diagnosis;
    goto DiagnosisResult
  endif
else (no)
  goto DiagnosisResult
endif

ClarifyingQuestions :<|> :Экран "Уточняющие вопросы";

note right
  Q&A chat interface
  Max 3 rounds
  AI asks 1-3 questions
  User selects answers
end note

:Ответить на вопросы AI;
:POST /diagnose/{id}/clarify;
:Rounds + 1;

:AI re-analyzes;
:Return to result;

DiagnosisResult :<|> :Экран "Результат диагностики";

note right
  List of causes sorted by confidence
  Color-coded badges
  Warning banner if < 0.7
  Action buttons
end note

if (Confidence >= 0.7?) then (yes)
  :Show download tech card button;
else (no)
  :Show warning: "Требуется СТО";
  :Hide download button;
endif

if (User action?) then (parts)
  goto PartsSearch
elseif (save)
  :Save to collection;
  goto DiagnosisResult
elseif (share)
  :Open share sheet;
  goto DiagnosisResult
elseif (new diagnose)
  :Go back to problem input;
  goto DiagnoseFlow
elseif (history)
  goto DiagnosisHistory
else (home)
  goto MainApp
endif

PartsSearch :<|> :Экран "Подбор запчастей";

note right
  Matching parts for diagnosis
  OEM + alternatives
  Filter by brand, price
  Save collection
end note

:Нажать "Сохранить подборку";
:POST /collections/save;

if (Saved?) then (yes)
  :Show success toast;
  goto MainApp
else (no)
  :Show error toast;
  goto PartsSearch
endif

MainApp :<|> :Главный экран (Bottom Nav);

note right
  Tab 1: Диагностика
  Tab 2: Подборки
  Tab 3: Автомобили
  Tab 4: Техкарты
  Tab 5: Профиль
end note

if (Navigation?) then (diagnosis)
  goto DiagnoseFlow
elseif (collections)
  goto SavedCollections
elseif (cars)
  goto MyCarsScreen
elseif (techcards)
  goto TechCardHistory
elseif (profile)
  goto ProfileScreen
endif

@enduml
```

### Flow Description

```
Start
  │
  ├─ Has active session?
  │   ├─ Yes → Check JWT expiry
  │   │   ├─ Valid → Refresh token → My Cars
  │   │   └─ Expired → Try refresh
  │   │       ├─ Success → My Cars
  │   │       └─ Failed → Auth Flow
  │   └─ No → Auth Flow
  │
  ├─ Auth Flow
  │   ├─ Enter phone number (E.164, RU format)
  │   ├─ Rate limit check (3/5min)
  │   ├─ Send SMS
  │   ├─ Enter 6-digit code (auto-detect)
  │   ├─ Verify code (5 attempts max → 15min block)
  │   └─ Store JWT tokens
  │
  ├─ Add Car
  │   ├─ From catalog (make→model→year)
  │   ├─ Manual entry (make, model, year, VIN optional)
  │   └─ Skip (save for later)
  │
  ├─ Diagnose
  │   ├─ Describe problem (text input)
  │   ├─ AI processing (spinner 1-5s)
  │   ├─ Clarifying questions (max 3 rounds)
  │   └─ Diagnosis result
  │       ├─ Confidence ≥ 0.7 → Tech card available
  │       └─ Confidence < 0.7 → Warning: "Требуется СТО"
  │
  ├─ Parts Search
  │   ├─ Matching parts for diagnosis
  │   └─ Save to collection
  │
  └─ Main App (Bottom Navigation)
      ├─ Диагностика (home)
      ├─ Подборки
      ├─ Автомобили
      ├─ Техкарты
      └─ Профиль
```

---

## Flow 2: Диагностика → Запчасти → Техкарта

### PlantUML Source

```plantuml
@startuml АвтоКулибин_Diagnosis_To_TechCard
skinparam backgroundColor #FFFFFF
skinparam shadowing false
skinparam linetype ortho

title Flow 2: Диагностика → Запчасти → Техкарта

start

:From Diagnosis Result Screen;

if (Confidence >= 0.7?) then (yes)
  :Show "Подобрать запчасти" button;
elseif (no)
  :Show warning banner;
  :Hide "Подобрать запчасти" button;
  :Option: "Пройти диагностику заново";
  
  if (User re-diagnoses?) then (yes)
    :New diagnosis request;
    :Wait for result;
    goto ConfidenceCheck
  else (no)
    :End flow;
    stop
  endif
endif

ConfidenceCheck :<|> ;

:Tap "Подобрать запчасти";

PartsSearchScreen :<|> :Экран "Подбор запчастей";

note right
  Shows matching parts based on diagnosis
  Each cause may have multiple parts
  OEM + alternative manufacturers
end note

:Display parts results;

if (Parts found?) then (no)
  :Show empty state: "Запчасти не найдены";
  :Option: "Изменить параметры поиска";
  goto PartsSearchScreen
else (yes)
  :Show parts list;
  
  :Each part shows:
  :  - Name
  :  - OEM article number
  :  - Price
  :  - Availability
  :  - Manufacturer
endif

:User browses parts;

if (Show alternatives?) then (yes)
  :Expand alternatives section;
  :Min 3 manufacturers per part;
endif

:User selects parts;

if (Save collection?) then (yes)
  :POST /collections/save;
  :Show success toast;
elseif (generate tech card?) then (yes)
  :Proceed to tech card generation;
elseif (continue browsing?) then (yes)
  :Keep browsing;
else (done)
  goto MainApp
endif

:Tap "Сгенерировать техкарту";

TechCardGenerating :<|> :Экран "Генерация техкарты";

note right
  Spinner: "Формируем технологическую карту..."
  Calls: POST /techcards/generate
  DOCX template rendering
end note

:POST /techcards/generate;

if (Generation success?) then (no)
  :Show error: "Не удалось создать техкарту";
  :Option: "Повторить";
  goto TechCardGenerating
else (yes)
  :Receive download URL;
  :URL expires: generation time + 7 days;
  goto TechCardSuccess
endif

TechCardSuccess :<|> :Экран "Техкарта готова";

note right
  Success state
  Download button
  Share button
  File name: auto_kulibin_[car]_[date].docx
end note

:User actions:
:  - Download DOCX
:  - Share via native share sheet
:  - Save to collections
:  - View in history

if (Download?) then (yes)
  :GET /techcards/{id}/download;
  :Open in Word/Google Docs;
elseif (Share?) then (yes)
  :Open native share sheet;
  :Telegram, Email, Files, etc;
elseif (History?) then (yes)
  goto TechCardHistory
else (home)
  goto MainApp
endif

TechCardHistory :<|> :Экран "История техкарт";

note right
  List of generated tech cards
  Shows: date, car name, diagnosis summary
  Tap to re-download
  Expired cards shown separately
end note

:Display tech cards list;

if (Card expired?) then (yes)
  :Show "Истекла" badge;
  :Hide download button;
  :Show "Сгенерировать заново";
elseif (not expired?) then (yes)
  :Show download button;
  :Show "Скачана" badge (if downloaded);
endif

:End of flow;

stop

@enduml
```

---

## Flow 3: Личный кабинет + навигация

### PlantUML Source

```plantuml
@startuml АвтоКулибин_Profile_And_Navigation
skinparam backgroundColor #FFFFFF
skinparam shadowing false
skinparam linetype ortho

title Flow 3: Личный кабинет и навигация

start

:Bottom Navigation Bar (always visible);

note right
  5 tabs:
  1. Диагностика (home)
  2. Подборки
  3. Автомобили
  4. Техкарты
  5. Профиль
end note

:User navigates to Profile;

ProfileScreen :<|> :Экран "Профиль / Настройки";

note right
  Avatar
  Phone number
  Settings sections
  Logout
end note

:Display profile info;
:Display settings sections;

if (Tap section?) then (biometric)
  :Toggle FaceID / TouchID;
  :POST /api/v1/user/biometric;
elseif (notifications)
  :Toggle notification preferences;
elseif (subscription)
  :Show "В будущем" (not in MVP);
elseif (language)
  :Show "В будущем" (not in MVP);
elseif (app version)
  :Show version number;
elseif (logout)
  :Tap Logout;
  :Show confirmation dialog;
elseif (cars)
  :Navigate to My Cars;
elseif (help)
  :Show "В будущем" (not in MVP);
endif

LogoutConfirm :<|> :Диалог "Выйти?";

:User confirms logout;

:Revoke all sessions;
:Clear JWT tokens;
:Clear local cache;
:Go to Auth Flow;

:End of flow;

stop

@enduml
```

---

## State Machine: Diagnosis → TechCard Lifecycle

### PlantUML Source

```plantuml
@startuml АвтоКулибин_Diagnosis_StateMachine
skinparam backgroundColor #FFFFFF
skinparam shadowing false
skinparam linetype ortho

title State Machine: Диагностика → Техкарта

state DiagnoseStatus {
    [*] --> pending

    pending --> analyzing : POST /diagnose
    analyzing --> analyzing : AI processing...
    analyzing --> complete : AI done
    analyzing --> failed : Error / timeout

    complete --> confirmed : User confirms
    complete --> clarified : Need more info

    clarified --> analyzing : User answers (round < 3)
    clarified --> complete : Round = 3 (best-effort)
    
    confirmed --> [*] : Active diagnosis
    failed --> pending : Retry
}

state TechCardStatus {
    [*] --> pending

    pending --> generating : POST /techcards/generate
    generating --> ready : DOCX generated
    generating --> failed : Generation error

    ready --> downloaded : User downloads
    downloaded --> ready : Re-download

    ready --> expired : 7 days passed
    expired --> generating : "Генерировать заново"
}

state PaymentStatus {
    [*] --> idle

    idle --> pending : POST /billing/pay
    pending --> completed : Payment success
    pending --> failed : Payment error
    pending --> refunded : Refund

    completed --> [*]
    failed --> idle : Retry
    refunded --> idle : Refund processed
}

@enduml
```

---

## Error Flow: SMS Rate Limiting

### PlantUML Source

```plantuml
@startuml АвтоКулибин_SMS_RateLimit_Flow
skinparam backgroundColor #FFFFFF
skinparam shadowing false
skinparam linetype ortho

title Flow: SMS Rate Limiting (SEC-01)

start

:User taps "Отправить код";

:Check rate limit:
:3 requests / phone / 5 minutes;

if (Rate limit exceeded?) then (yes)
  :Disable button;
  :Show countdown:
  :"Отправить повторно через X:XX";
  
  count:
  :Update every 1 second;
  
  if (Countdown ends?) then (yes)
    :Re-enable button;
    goto SendSMS
  else (no)
    :Wait;
    goto count
  endif
else (no)
  :Send SMS via gateway;
  
  if (SMS sent?) then (no)
    :Show error:
    "Не удалось отправить SMS";
    :Show retry option;
    
    if (User retries?) then (yes)
      :Check rate limit again;
      goto CheckRateLimit
    else (no)
      stop
    endif
  else (yes)
    :Start 30s resend cooldown;
    :Show SMS code input;
  endif
endif

stop

@enduml
```

---

## Summary of Flows

| Flow | Description | Screens Involved | State Machines |
|------|-------------|-----------------|----------------|
| **1** | Registration → Add Car → Diagnosis | 8 screens | Auth, Diagnosis |
| **2** | Diagnosis → Parts → Tech Card | 5 screens | Diagnosis, TechCard, Payment |
| **3** | Profile & Navigation | 1 screen (with sub-screens) | Session |
| **4** | State Machine | Lifecycle of entities | 3 machines |
| **5** | Error Flow | SMS Rate Limiting | Rate Limiter |

---

**Status:** ✅ 5 PlantUML diagrams created for MVP flows. All 15 screens covered across flows.

# User Stories Backlog — АвтоКулибин (DTSNSSUM)

**Дата:** 2026-09-28  
**Версия:** 1.0  
**Статус:** Draft — генерируется PM-агентом

---

## Методология

Формат: **Как** [роль], **я хочу** [действие], **чтобы** [выгода].  
Acceptance Criteria в формате **Given/When/Then** (Gherkin).  
Приоритизация: P0 (Must), P1 (Should), P2 (Could).

---

## EP-01: AI Diagnosis

### US-01-01: Текстовая диагностика
**Epic:** EP-01 | **BRD:** BRD-01 | **Sprint:** 3 | **Priority:** P0 | **Est:** 5 sp

> Как владелец авто, я хочу описать проблему текстом, чтобы получить диагностику.

**Acceptance Criteria:**
```gherkin
Feature: Text-based vehicle diagnosis
  Scenario: User describes a problem successfully
    Given the user is logged in with a personal account
    And the user has at least one car registered
    When the user enters a text description of a car problem
    Then the AI returns a structured diagnosis with possible causes
    And each cause includes a probability percentage
    And the response time is ≤ 3 seconds (p95)

  Scenario: User describes a vague problem
    Given the user is logged in with a personal account
    When the user enters a very vague problem description (e.g., "car makes noise")
    Then the AI asks 1-3 clarifying questions
    And waits for user response before providing diagnosis
```

### US-01-02: Вероятности причин
**Epic:** EP-01 | **BRD:** BRD-01 | **Sprint:** 3 | **Priority:** P0 | **Est:** 3 sp

> Как владелец авто, я хочу получить список возможных причин с вероятностями.

**Acceptance Criteria:**
```gherkin
Feature: Diagnosis with probabilities
  Scenario: Multiple causes with varying confidence
    Given the AI has analyzed the user's problem description
    When the diagnosis is returned
    Then at least 3 possible causes are listed (if enough data available)
    And each cause has a confidence score between 0.0 and 1.0
    And causes are sorted by confidence descending
    And the sum of all confidence scores does not exceed 1.0
```

### US-01-03: Уточняющие вопросы
**Epic:** EP-01 | **BRD:** BRD-01 | **Sprint:** 3 | **Priority:** P1 | **Est:** 5 sp

> Как владелец авто, я хочу получить уточняющие вопросы от AI.

**Acceptance Criteria:**
```gherkin
Feature: Clarifying questions
  Scenario: Insufficient information for diagnosis
    Given the user has described a car problem
    When the AI determines the description is insufficient
    Then the AI asks 1-3 clarifying questions
    And the questions are specific to the car make/model/symptoms
    And the maximum number of rounds is 3
    And after 3 rounds, a best-effort diagnosis is provided regardless

  Scenario: User provides sufficient detail
    Given the user has described a car problem with details
    When the AI determines the description is sufficient
    Then the AI provides diagnosis without asking clarifying questions
```

### US-01-04: Confidence score
**Epic:** EP-01 | **BRD:** BRD-01 | **Sprint:** 4 | **Priority:** P1 | **Est:** 3 sp

> Как владелец авто, я хочу видеть уровень уверенности диагностики.

**Acceptance Criteria:**
```gherkin
Feature: Confidence score display
  Scenario: Display confidence score
    Given a diagnosis has been generated
    When the diagnosis is displayed to the user
    Then a confidence score (0.0-1.0) is shown
    And the score is presented as both decimal and percentage
    And the UI uses color coding: ≥0.8 green, 0.6-0.8 yellow, <0.6 red
```

### US-01-05: Рекомендация СТО при low confidence
**Epic:** EP-01 | **BRD:** BRD-01 | **Sprint:** 4 | **Priority:** P1 | **Est:** 3 sp

> Как владелец авто, я хочу получить рекомендацию «обратиться в СТО» при confidence < 0.7.

**Acceptance Criteria:**
```gherkin
Feature: Low confidence diagnosis
  Scenario: Confidence below threshold
    Given a diagnosis with confidence < 0.7
    When the diagnosis is displayed
    Then a warning message is shown: "Диагностика требует подтверждения на СТО"
    And the message includes: "Для точной диагностики обратитесь в специализированный сервис"
    And the user cannot download a tech card for this diagnosis
```

### US-01-06: История диагоназов
**Epic:** EP-01 | **BRD:** BRD-04, BRD-10 | **Sprint:** 4 | **Priority:** P0 | **Est:** 5 sp

> Как владелец ЛК, я хочу историю всех диагоназов по каждому автомобилю.

**Acceptance Criteria:**
```gherkin
Feature: Diagnosis history
  Scenario: View diagnosis history
    Given the user is logged in with a personal account
    And the user has made at least 3 diagnoses
    When the user opens the "Diagnosis History" screen
    Then all past diagnoses are listed
    And each entry shows: date, car name, problem summary, confidence score
    And the user can tap an entry to view full details
    And entries are sorted by date descending
```

---

## EP-02: Parts Catalog

### US-02-01: Подбор запчастей по авто
**Epic:** EP-02 | **BRD:** BRD-02 | **Sprint:** 5 | **Priority:** P0 | **Est:** 8 sp

> Как владелец авто, я хочу подобрать запчасти по марке/модели/году.

**Acceptance Criteria:**
```gherkin
Feature: Parts selection by vehicle
  Scenario: Search parts for registered vehicle
    Given the user is logged in and has a registered car (e.g., Toyota Camry 2020)
    When the user searches for a part (e.g., "front brake pads")
    Then the system returns parts matching the car make/model/year
    And each part shows: name, original article number, price range, availability
    And results are sorted by relevance

  Scenario: Search without matching car
    Given the user is logged in but has no registered car matching the search
    When the user searches for parts
    Then the system prompts to select or add a vehicle first
```

### US-02-02: Оригинальные артикулы
**Epic:** EP-02 | **BRD:** BRD-02 | **Sprint:** 5 | **Priority:** P0 | **Est:** 3 sp

> Как владелец авто, я хочу получить оригинальные артикулы запчастей.

**Acceptance Criteria:**
```gherkin
Feature: Original article numbers
  Scenario: Display OEM article numbers
    Given parts search results are returned
    When a part has an OEM equivalent
    Then the OEM article number is displayed
    And the manufacturer name is shown
    And the part is marked as "Original"
```

### US-02-03: Аналоги запчастей
**Epic:** EP-02 | **BRD:** BRD-02 | **Sprint:** 5 | **Priority:** P1 | **Est:** 5 sp

> Как владелец авто, я хочу получить аналоги запчастей с ценами.

**Acceptance Criteria:**
```gherkin
Feature: Parts analogs
  Scenario: Show analog parts
    Given an original part is selected
    When the user requests analogs
    Then at least 3 analog parts from different manufacturers are shown
    And each analog shows: manufacturer, article number, price, compatibility rating
    And the compatibility rating is ≥ 90% for all shown analogs
```

### US-02-04: Сохранение подборки
**Epic:** EP-02 | **BRD:** BRD-02, BRD-10 | **Sprint:** 5 | **Priority:** P0 | **Est:** 3 sp

> Как владелец авто, я хочу сохранить подборку запчастей в ЛК.

**Acceptance Criteria:**
```gherkin
Feature: Save parts collection
  Scenario: Save current parts selection
    Given the user has parts in the current selection
    When the user taps "Save Collection"
    Then the collection is saved with a name and date
    And the collection appears in "My Collections"
    And the user can reload the collection later
```

---

## EP-03: Tech Cards

### US-03-01: Генерация техкарты в DOCX
**Epic:** EP-03 | **BRD:** BRD-03 | **Sprint:** 5 | **Priority:** P0 | **Est:** 8 sp

> Как владелец авто, я хочу получить технологическую карту ремонта в DOCX.

**Acceptance Criteria:**
```gherkin
Feature: Tech card generation
  Scenario: Generate tech card from diagnosis
    Given a diagnosis has been confirmed by the user
    And parts have been selected
    When the user requests a tech card
    Then a DOCX file is generated with:
      - Vehicle information (make, model, year, VIN)
      - Diagnosed problem description
      - Selected parts list with article numbers
      - Step-by-step repair procedure
      - Estimated time and materials
      - Safety warnings
    And the file is downloadable
    And generation time is ≤ 5 seconds
```

### US-03-02: Скачивание техкарты
**Epic:** EP-03 | **BRD:** BRD-03 | **Sprint:** 5 | **Priority:** P0 | **Est:** 3 sp

> Как владелец авто, я хочу скачать техкарту на устройство.

**Acceptance Criteria:**
```gherkin
Feature: Tech card download
  Scenario: Download DOCX file
    Given a tech card has been generated
    When the user taps "Download"
    Then the DOCX file is downloaded to the device
    And the file name includes: auto_kulibin_[car]_[date].docx
    And the file opens correctly in Microsoft Word / Google Docs
```

### US-03-03: Поделиться техкартой
**Epic:** EP-03 | **BRD:** BRD-03 | **Sprint:** 6 | **Priority:** P1 | **Est:** 5 sp

> Как владелец авто, я хочу поделиться техкартой.

**Acceptance Criteria:**
```gherkin
Feature: Share tech card
  Scenario: Share via email
    Given a tech card is open
    When the user selects "Share" → "Email"
    Then a pre-filled email with the DOCX attachment is opened
  Scenario: Share via messenger
    Given a tech card is open
    When the user selects "Share" → "Telegram"
    Then the tech card DOCX is sent via Telegram
```

### US-03-04: История техкарт
**Epic:** EP-03 | **BRD:** BRD-04 | **Sprint:** 6 | **Priority:** P1 | **Est:** 3 sp

> Как владелец авто, я хочу видеть историю всех техкарт.

**Acceptance Criteria:**
```gherkin
Feature: Tech card history
  Scenario: View tech card history
    Given the user has generated at least 2 tech cards
    When the user opens "Tech Card History"
    Then all previously generated tech cards are listed
    And each entry shows: date, car name, diagnosis summary
    And the user can re-download any past tech card
```

---

## EP-04: Personal Account

### US-04-01: Регистрация телефон+СМС
**Epic:** EP-04 | **BRD:** BRD-04, BRD-05 | **Sprint:** 2 | **Priority:** P0 | **Est:** 8 sp

> Как пользователь, я хочу зарегистрироваться через телефон+СМС.

**Acceptance Criteria:**
```gherkin
Feature: SMS registration
  Scenario: Register with phone number
    Given the user is on the registration screen
    When the user enters a valid Russian phone number (+7 XXX XXX-XX-XX)
    And taps "Get Code"
    Then an SMS with a 6-digit code is sent within 30 seconds
    And the user is redirected to the code entry screen
    And the code expires after 5 minutes

  Scenario: Invalid phone number
    Given the user enters an invalid phone number
    When the user taps "Get Code"
    Then an error message is shown: "Введите корректный номер телефона"
```

### US-04-02: Добавить автомобиль
**Epic:** EP-04 | **BRD:** BRD-04 | **Sprint:** 2 | **Priority:** P0 | **Est:** 5 sp

> Как пользователь, я хочу добавить автомобиль.

**Acceptance Criteria:**
```gherkin
Feature: Add vehicle
  Scenario: Add car from catalog
    Given the user is logged in
    When the user taps "Add Vehicle" → "From Catalog"
    Then a search by make/model/year appears
    When the user selects their vehicle
    Then the vehicle is added to "My Vehicles"
    And the user can optionally enter VIN

  Scenario: Manual car entry
    Given the user is on "Add Vehicle" screen
    When the user selects "Manual Entry"
    And enters make, model, year, VIN manually
    Then the vehicle is saved
```

### US-04-03: Список автомобилей
**Epic:** EP-04 | **BRD:** BRD-04 | **Sprint:** 2 | **Priority:** P0 | **Est:** 3 sp

> Как владелец ЛК, я хочу видеть список своих автомобилей.

**Acceptance Criteria:**
```gherkin
Feature: My Vehicles list
  Scenario: View registered vehicles
    Given the user has 2+ registered vehicles
    When the user opens "My Vehicles"
    Then all vehicles are displayed with: make, model, year, VIN (if entered)
    And each vehicle is clickable to view details
    And the user can delete a vehicle (with confirmation)
```

### US-04-04: История ремонтов
**Epic:** EP-04 | **BRD:** BRD-04 | **Sprint:** 3 | **Priority:** P0 | **Est:** 5 sp

> Как владелец ЛК, я хочу видеть историю ремонтов по каждому авто.

**Acceptance Criteria:**
```gherkin
Feature: Repair history
  Scenario: View repair history for a vehicle
    Given the user has completed diagnoses and tech cards for a vehicle
    When the user opens "Repair History" for that vehicle
    Then all diagnoses, tech cards, and parts selections are listed chronologically
    And each entry is linked to its detailed view
```

### US-04-05: Биометрия авторизация
**Epic:** EP-04 | **BRD:** BRD-05 | **Sprint:** 3 | **Priority:** P1 | **Est:** 5 sp

> Как владелец ЛК, я хочу авторизоваться через биометрию.

**Acceptance Criteria:**
```gherkin
Feature: Biometric login
  Scenario: FaceID/TouchID login (iOS)
    Given the user has enabled biometric login in settings
    When the user opens the app
    Then FaceID/TouchID prompt is shown
    And upon successful authentication, the user is logged in

  Scenario: Fingerprint login (Android)
    Given the user has enabled biometric login in settings
    When the user opens the app
    Then fingerprint prompt is shown
    And upon successful authentication, the user is logged in
```

### US-04-06: Сторонние аккаунты
**Epic:** EP-04 | **BRD:** BRD-05 | **Sprint:** 6 | **Priority:** P2 | **Est:** 8 sp

> Как владелец ЛК, я хочу авторизоваться через сторонние аккаунты.

**Acceptance Criteria:**
```gherkin
Feature: Third-party login
  Scenario: Login with Google
    Given the user is on the login screen
    When the user taps "Sign in with Google"
    And completes Google OAuth flow
    Then the user is logged in and linked to their account

  Scenario: Login with Apple ID
    Given the user is on the login screen (iOS)
    When the user taps "Sign in with Apple"
    And completes Apple ID flow
    Then the user is logged in
```

---

## EP-05: Auth System (Backend)

### US-05-01: Валидация номера телефона
**Epic:** EP-05 | **BRD:** BRD-05 | **Sprint:** 1 | **Priority:** P0 | **Est:** 3 sp

> Как система, я хочу валидировать номер телефона по формату E.164.

### US-05-02: Отправка СМС
**Epic:** EP-05 | **BRD:** BRD-05 | **Sprint:** 1 | **Priority:** P0 | **Est:** 5 sp

> Как система, я хочу отправлять СМС с кодом подтверждения.

### US-05-03: Пароли с политикой сложности
**Epic:** EP-05 | **BRD:** BRD-05 | **Sprint:** 1 | **Priority:** P0 | **Est:** 3 sp

> Как система, я хочу поддерживать пароли с политикой сложности.

### US-05-04: Блокировка аккаунта
**Epic:** EP-05 | **BRD:** BRD-05 | **Sprint:** 1 | **Priority:** P0 | **Est:** 3 sp

> Как система, я хочу блокировать аккаунт после 5 неудачных попыток.

### US-05-05: JWT токены
**Epic:** EP-05 | **BRD:** BRD-05 | **Sprint:** 1 | **Priority:** P0 | **Est:** 5 sp

> Как система, я хочу поддерживать JWT токены с refresh mechanism.

---

## EP-06: Knowledge Base

### US-06-01: Семантический поиск
**Epic:** EP-06 | **BRD:** BRD-06 | **Sprint:** 4 | **Priority:** P0 | **Est:** 8 sp

> Как AI-агент, я хочу искать кейсы в базе знаний по семантическому сходству.

### US-06-02: Добавление кейсов
**Epic:** EP-06 | **BRD:** BRD-06 | **Sprint:** 7 | **Priority:** P1 | **Est:** 5 sp

> Как админ, я хочу добавлять новые кейсы в базу знаний.

### US-06-03: Классификация кейсов
**Epic:** EP-06 | **BRD:** BRD-06 | **Sprint:** 7 | **Priority:** P1 | **Est:** 5 sp

> Как система, я хочу классифицировать кейсы по марке/модели/проблеме.

---

## EP-07: Monetization

### US-07-01: Оплата диагностики без ЛК
**Epic:** EP-07 | **BRD:** BRD-07, BRD-08 | **Sprint:** 8 | **Priority:** P1 | **Est:** 8 sp

> Как пользователь без ЛК, я хочу оплатить диагностику через SBP/карту.

### US-07-02: Выставление счёта
**Epic:** EP-07 | **BRD:** BRD-07 | **Sprint:** 8 | **Priority:** P1 | **Est:** 5 sp

> Как система, я хочу выставить счёт пользователю без ЛК перед диагностикой.

### US-07-03: Результат после оплаты
**Epic:** EP-07 | **BRD:** BRD-07 | **Sprint:** 8 | **Priority:** P1 | **Est:** 3 sp

> Как пользователь без ЛК, я хочу получить результат диагностики после оплаты.

### US-07-04: Хранение транзакций
**Epic:** EP-07 | **BRD:** BRD-08 | **Sprint:** 8 | **Priority:** P1 | **Est:** 3 sp

> Как система, я хочу хранить транзакции платежей.

---

## EP-08: Infrastructure

### US-08-01: Развёртывание в K8s
**Epic:** EP-08 | **BRD:** BRD-09 | **Sprint:** 1 | **Priority:** P0 | **Est:** 8 sp

> Как DevOps, я хочу развернуть приложение в K8s через Helm.

### US-08-02: CI/CD Pipeline
**Epic:** EP-08 | **BRD:** BRD-09 | **Sprint:** 1 | **Priority:** P0 | **Est:** 8 sp

> Как DevOps, я хочу настроить CI/CD pipeline.

### US-08-03: Мониторинг
**Epic:** EP-08 | **BRD:** BRD-09 | **Sprint:** 1 | **Priority:** P0 | **Est:** 5 sp

> Как DevOps, я хочу настроить мониторинг (Prometheus + Grafana).

### US-08-04: PostgreSQL в ЦОД
**Epic:** EP-08 | **BRD:** BRD-09 | **Sprint:** 2 | **Priority:** P0 | **Est:** 5 sp

> Как система, я хочу хранить данные в PostgreSQL в ЦОД.

### US-08-05: pgvector для поиска
**Epic:** EP-08 | **BRD:** BRD-06 | **Sprint:** 4 | **Priority:** P0 | **Est:** 5 sp

> Как AI-агент, я хочу использовать pgvector для семантического поиска.

---

## EP-09: Mobile Apps

### US-09-01: iOS AI-диагностика
**Epic:** EP-09 | **BRD:** BRD-10 | **Sprint:** 6 | **Priority:** P0 | **Est:** 8 sp

> Как пользователь iOS, я хочу использовать AI-диагностику в приложении.

### US-09-02: Android AI-диагностика
**Epic:** EP-09 | **BRD:** BRD-10 | **Sprint:** 6 | **Priority:** P0 | **Est:** 8 sp

> Как пользователь Android, я хочу использовать AI-диагностику в приложении.

### US-09-03: Оффлайн режим
**Epic:** EP-09 | **BRD:** BRD-10 | **Sprint:** 7 | **Priority:** P1 | **Est:** 8 sp

> Как пользователь, я хочу работать оффлайн с сохранением в Local DB.

### US-09-04: FaceID/TouchID (iOS)
**Epic:** EP-09 | **BRD:** BRD-05 | **Sprint:** 6 | **Priority:** P1 | **Est:** 5 sp

> Как пользователь iOS, я хочу авторизоваться через FaceID/TouchID.

### US-09-05: Responsive на планшете
**Epic:** EP-09 | **BRD:** BRD-10 | **Sprint:** 6 | **Priority:** P1 | **Est:** 5 sp

> Как пользователь, я хочу использовать приложение на планшете.

---

## EP-10: Shop Integration

### US-10-01: Переход в онлайн-магазин
**Epic:** EP-10 | **BRD:** BRD-11 | **Sprint:** 8 | **Priority:** P2 | **Est:** 5 sp

> Как владелец авто, я хочу перейти в онлайн-магазин из подборки запчастей.

---

## EP-11: Admin Panel

### US-11-01: Модерация контента
**Epic:** EP-11 | **BRD:** BRD-12 | **Sprint:** 7 | **Priority:** P2 | **Est:** 8 sp

> Как админ контента, я хочу модерировать базу знаний.

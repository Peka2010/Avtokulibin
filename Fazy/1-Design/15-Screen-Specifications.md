# Screen Specifications — АвтоКулибин (Phase 1.3)

**Дата:** 2026-09-29
**Версия:** 1.0.0
**Платформы:** React Native + Expo (единая кодовая база iOS+Android, ADR-014); ios/android — платформенные оверрайды спеков (RULE-6)
**Статус:** ✅ Completed

---

## Экран 1: Ввод номера телефона

| Property | Value |
|----------|-------|
| **ID** | Screen-01-PhoneInput |
| **Epic** | EP-04 (Auth + Users) |
| **API** | `POST /auth/request-sms` |
| **Flow** | Flow 1: Auth |

### Layout

```
┌─────────────────────────────────────────────┐
│  ←                                          │
│                                             │
│                    🚗                       │
│                                             │
│           АвтоКулибин                       │
│        AI-диагностика авто                  │
│                                             │
│   ─────────────────────────────────         │
│                                             │
│   Введите номер телефона                   │
│                                             │
│   +7  (___) ___-__-__                      │
│   ─────────────────────────────────         │
│                                             │
│   [      Отправить код      ]              │
│                                             │
│   Нажимая кнопку, вы принимаете            │
│   условия политики конфиденциальности       │
│                                             │
└─────────────────────────────────────────────┘
```

### Elements

| Element | Component | Details |
|---------|-----------|---------|
| Back button | NavigationBar | Hidden (first screen of flow) |
| Logo | Image/Icon | Car icon, 64pt, center, `#E8F0FE` bg |
| App name | Text | 32sp/pt, Medium, `#202124` |
| Subtitle | Text | 15sp/pt, Regular, `#5F6368` |
| Label | Text | 20sp/pt, Medium, `#202124` |
| Phone input | TextInput | Masked format: +7 (XXX) XXX-XX-XX |
| Submit button | PrimaryButton | "Отправить код", enabled when valid |
| Legal text | Text | 13sp/pt, Regular, `#5F6368` |

### Validation

| Rule | Behavior |
|------|----------|
| Format | E.164: `+7XXXXXXXXXX` |
| RU format | Auto-convert `8XXXXXXXXXX` → `+7XXXXXXXXXX` |
| Mask | Show as `+7 (___) ___-__-__` |
| Min length | 11 digits (with +7) |
| Submit | Enabled only when valid format |

### States

| State | Behavior |
|-------|----------|
| Default | Placeholder text, no input |
| Valid | Green border hint on input |
| Invalid | Red border + error message below |
| Sending | Button disabled, spinner inside |
| Rate limited | Button disabled + countdown |

### Error Messages

| Error | Message |
|-------|---------|
| Invalid format | "Введите номер в формате +7 (999) 123-45-67" |
| Rate limited | "Отправить повторно через 2:30" |
| SMS failed | "Не удалось отправить SMS. Попробуйте позже" |

---

## Экран 2: Ввод SMS-кода

| Property | Value |
|----------|-------|
| **ID** | Screen-02-SMSCode |
| **Epic** | EP-04 (Auth + Users) |
| **API** | `POST /auth/verify-sms` |
| **Flow** | Flow 1: Auth |

### Layout

```
┌─────────────────────────────────────────────┐
│  ←                                          │
│                                             │
│   Введите код из SMS                        │
│                                             │
│   ┌──┬──┬──┬──┬──┬──┐                     │
│   │● │● │● │● │● │● │ ← active: blue     │
│   └──┴──┴──┴──┴──┴──┘                     │
│                                             │
│   Отправить повторно через 0:30            │
│                                             │
│   ─────────────────────────────────         │
│                                             │
│   Ввод кода вручную                        │
│   (для слабовидящих / не поддерживается)   │
│                                             │
└─────────────────────────────────────────────┘
```

### Elements

| Element | Component | Details |
|---------|-----------|---------|
| Title | Text | 24sp/pt, Medium |
| SMS code input | 6-digit input boxes | Auto-advance, auto-fill |
| Resend countdown | Text | 14sp/pt, disabled color |
| Manual input link | GhostButton | 15sp/pt, secondary |
| Back button | NavigationBar | Left side |

### Validation

| Rule | Behavior |
|------|----------|
| Code length | Exactly 6 digits |
| Auto-advance | Move to next box on digit input |
| Auto-fill | SMSServiceExtension (iOS) / SMS Retriever API (Android) |
| Max attempts | 5 → 15min block |

### States

| State | Behavior |
|-------|----------|
| Input active | Blue border on focused box |
| Valid entry | All boxes green for 500ms, then submit |
| Invalid | Shake animation, red boxes |
| Blocked | Show countdown until unblock |
| Verifying | Button disabled, spinner |

---

## Экран 3: Добавление авто — каталог

| Property | Value |
|----------|-------|
| **ID** | Screen-03-CarCatalog |
| **Epic** | EP-04 (Auth + Users) |
| **API** | `GET /api/v1/cars/catalog` |
| **Flow** | Flow 1: Add Car |

### Layout

```
┌─────────────────────────────────────────────┐
│  ←     Выберите автомобиль                   │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │  🔍  Поиск: Toyota                  │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  Марка:                                     │
│  ┌─────────────────────────────────────┐    │
│  │  Toyota             1,247          │    │
│  ├─────────────────────────────────────┤    │
│  │  Honda               856          │    │
│  ├─────────────────────────────────────┤    │
│  │  Hyundai             723          │    │
│  ├─────────────────────────────────────┤    │
│  │  Kia                 645          │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  [      Далее: Модель     ]               │
│                                             │
└─────────────────────────────────────────────┘
```

### Elements

| Element | Component | Details |
|---------|-----------|---------|
| Title | Text | 24sp/pt, Medium |
| Search bar | TextInput | Placeholder: "Поиск по марке..." |
| Brand list | ScrollView/List | Brand name + count |
| Next button | PrimaryButton | Enabled when brand selected |

### Flow

1. User types in search → filters brands
2. User taps brand → shows models list
3. User taps model → shows years list
4. User taps year → confirms selection
5. Tap "Далее" → adds car → My Cars screen

---

## Экран 4: Добавление авто — ручной ввод

| Property | Value |
|----------|-------|
| **ID** | Screen-04-CarManual |
| **Epic** | EP-04 (Auth + Users) |
| **API** | `POST /api/v1/cars` |
| **Flow** | Flow 1: Add Car |

### Layout

```
┌─────────────────────────────────────────────┐
│  ←     Добавить автомобиль                   │
│                                             │
│  Марка *                                    │
│  ┌─────────────────────────────────────┐    │
│  │  Toyota                             │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  Модель *                                   │
│  ┌─────────────────────────────────────┐    │
│  │  Camry                              │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  Год выпуска *                              │
│  ┌─────────────────────────────────────┐    │
│  │  2019                               │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  VIN (необязательно)                        │
│  ┌─────────────────────────────────────┐    │
│  │  JT2...X47                          │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  [     + Добавить автомобиль    ]           │
│                                             │
└─────────────────────────────────────────────┘
```

### Elements

| Element | Component | Details |
|---------|-----------|---------|
| Title | Text | 24sp/pt, Medium |
| Input fields ×4 | TextInput | 3 required (*) + 1 optional |
| VIN field | TextInput | UPPERCASE, 17 chars max |
| Submit button | PrimaryButton | Enabled when all required filled |

### Validation

| Field | Rule |
|-------|------|
| Марка | Required, non-empty |
| Модель | Required, non-empty |
| Год | Required, integer 1900–current_year+1 |
| VIN | Optional, uppercase alphanumeric, exactly 17 chars |

---

## Экран 5: Мои автомобили

| Property | Value |
|----------|-------|
| **ID** | Screen-05-MyCars |
| **Epic** | EP-04 (Auth + Users) |
| **API** | `GET /api/v1/cars` |
| **Flow** | Flow 1: Main App |

### Layout

```
┌─────────────────────────────────────────────┐
│  ←     Мои автомобили          [ + ]        │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │  🚗  Toyota Camry                   │    │
│  │     2019 • JT2...X47              │    │
│  │                                     │    │
│  │     [История]  [Диагностика]       │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │  🚗  Honda CR-V                     │    │
│  │     2021 • JH...K89               │    │
│  │                                     │    │
│  │     [История]  [Диагностика]       │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │  🚗  Hyundai Solaris                │    │
│  │     2017 • ...                      │    │
│  │                                     │    │
│  │     [История]  [Диагностика]       │    │
│  └─────────────────────────────────────┘    │
│                                             │
└─────────────────────────────────────────────┘
```

### Elements

| Element | Component | Details |
|---------|-----------|---------|
| Title | Text | 24sp/pt, Medium |
| Add button | FAB (Floating Action Button) | + icon, bottom-right, elevation-4 |
| Car cards | Card (per spec §3.2) | Car name, year, VIN last 5 |
| History button | SecondaryButton | Secondary action |
| Diagnose button | PrimaryButton (ghost) | Primary action, inline |

### States

| State | Behavior |
|-------|----------|
| Loading | Skeleton cards (3 rows) |
| Empty | EmptyState (per spec §9.1) |
| Error | Error banner + retry button |
| Delete | Swipe to delete → confirmation dialog |

---

## Экран 6: Описание проблемы (диагностика)

| Property | Value |
|----------|-------|
| **ID** | Screen-06-Diagnose |
| **Epic** | EP-01 (Diagnosis) |
| **API** | `POST /api/v1/diagnose` |
| **Flow** | Flow 1: Diagnose |

### Layout

```
┌─────────────────────────────────────────────┐
│  ←     Диагностика                          │
│                                             │
│  Toyota Camry, 2019                         │
│  ─────────────────────────────────         │
│                                             │
│  Опишите проблему:                         │
│  ┌─────────────────────────────────────┐    │
│  │  Стучит в передних стойках           │    │
│  │  при проезде кочек,               ▼ │    │
│  │  особенно зимой                     │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  42/200                                     │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │      🚗 Диагностикаровать           │    │
│  └─────────────────────────────────────┘    │
│                                             │
└─────────────────────────────────────────────┘
```

### Elements

| Element | Component | Details |
|---------|-----------|---------|
| Car selector | Chip/Badge | Shows selected car, tappable → car list |
| Text area | TextArea | Min 120pt height, max 2000 chars |
| Character counter | Text | 13sp/pt, right-aligned |
| Submit button | PrimaryButton | "Диагностировать", icon: 🔍 |

### States

| State | Behavior |
|-------|----------|
| Empty button | Disabled (no text) |
| Valid text | Enabled |
| Processing | Spinner + "Анализирую..." text |
| Processing subtitle | "Это может занять до 5 секунд" |
| Rate limited | Toast + button disabled with countdown |
| Error | Banner: "Не удалось отправить запрос. Попробовать снова?" |

---

## Экран 7: Уточняющие вопросы

| Property | Value |
|----------|-------|
| **ID** | Screen-07-Clarifying |
| **Epic** | EP-01 (Diagnosis) |
| **API** | `POST /api/v1/diagnose/{id}/clarify` |
| **Flow** | Flow 1: Diagnose |

### Layout

```
┌─────────────────────────────────────────────┐
│  ←     Диагностика                          │
│                                             │
│  ───── Чат ─────                           │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │  🔧 AI-ассистент                    │    │
│  │                                     │    │
│  │  Подскажите, стук слышен:           │    │
│  │  при торможении?                    │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  [ Только на кочках    ]                   │
│  [ При торможении      ]                   │
│  [ На прямой тоже      ]                   │
│  [ Другое...          ]                    │
│                                             │
│  Раунд 2/3                                 │
│  [ ◀ Назад ]      [ Далее ▶ ]              │
│                                             │
└─────────────────────────────────────────────┘
```

### Elements

| Element | Component | Details |
|---------|-----------|---------|
| AI bubble | AIBubble (per spec §8.1) | AI question text |
| Options | OptionPills (per spec §8.3) | 2-4 tappable pills |
| Round counter | Text | 13sp/pt, secondary |
| Navigation | GhostButtons | Back / Next |

### Rules

- Max 3 clarification rounds
- Each round: AI asks 1-3 questions
- User picks from pills OR enters custom text ("Другое...")
- After round 3: best-effort diagnosis shown

---

## Экран 8: Результат диагностики

| Property | Value |
|----------|-------|
| **ID** | Screen-08-DiagnosisResult |
| **Epic** | EP-01 (Diagnosis) |
| **API** | `GET /api/v1/diagnose/{id}` |
| **Flow** | Flow 1: Diagnose |

### Layout

```
┌─────────────────────────────────────────────┐
│  ←     Результат диагностики          [· · ·]│
│                                             │
│  Toyota Camry, 2019                         │
│  Диагноз: Стук в передних стойках           │
│                                             │
│  ─────────────────────────────────────      │
│                                             │
│  Основные причины:                          │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │  Стойки стабилизатора               │    │
│  │  OEM: 48710-09Q10                  │    │
│  │                                     │    │
│  │  ● Вероятность: 87%                 │    │
│  │  ────────────────────               │    │
│  │  [  Высокая  ]                      │    │
│  │  Признаки: стук на кочках           │    │
│  │  Цена: 2 450 - 4 800 ₽              │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │  Амортизаторы задние                │    │
│  │  OEM: 48510-0K090                  │    │
│  │                                     │    │
│  │  ● Вероятность: 64%                 │    │
│  │  ────────────────────               │    │
│  │  [  Средняя  ]                      │    │
│  │  Признаки: качка, мягкость          │    │
│  │  Цена: 3 200 - 7 500 ₽              │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │  Подшипник передн. лев.             │    │
│  │  OEM: 42211-0K010                  │    │
│  │                                     │    │
│  │  ● Вероятность: 31%                 │    │
│  │  ────────────────────               │    │
│  │  [  Низкая  ]                       │    │
│  │  Признаки: гул на скорости          │    │
│  │  Цена: 4 100 - 9 200 ₽              │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  ─────────────────────────────────────      │
│                                             │
│  ⚠️ Диагностика требует подтверждения       │
│     на СТО                                  │
│                                             │
│  [  Сохранить  ] [  Запчасти  ] [  ↗  ]    │
│                                             │
└─────────────────────────────────────────────┘
```

### Elements

| Element | Component | Details |
|---------|-----------|---------|
| Car info | Text | Below title |
| Diagnosis summary | Text | 17sp/pt, Medium |
| Cause cards | Card ×N | Per cause, sorted by confidence DESC |
| Confidence badge | Badge (per spec §2.1) | Green/Yellow/Red |
| Probability | Text | "Вероятность: X%" |
| Price range | Text | "Цена: X - Y ₽" |
| Warning banner | Banner (per spec §5.1) | If confidence < 0.7 |
| Action buttons | 3 buttons | Сохранить (primary), Запчасти (secondary), Поделиться (ghost icon) |

### Confidence Color Mapping

| Score | Badge Color | Badge Text | Button State |
|-------|------------|-----------|-------------|
| ≥ 0.8 | Green `#22C55E` | "Высокая" | Tech card button enabled |
| 0.6–0.8 | Yellow `#EAB308` | "Средняя" | Warning shown |
| < 0.6 | Red `#EF4444` | "Низкая" | Warning shown |

---

## Экран 9: История диагнозов

| Property | Value |
|----------|-------|
| **ID** | Screen-09-DiagnosisHistory |
| **Epic** | EP-01 (Diagnosis) |
| **API** | `GET /api/v1/diagnose/{id}/history` |
| **Flow** | Flow 1: Main App |

### Layout

```
┌─────────────────────────────────────────────┐
│  ←     История диагнозов                    │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │  🚗  Toyota Camry, 2019             │    │
│  │  Стук в стойках                     │    │
│  │  28 сен 2026        [Готово]        │    │
│  │  Макс. уверенность: 87%            │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │  🚗  Toyota Camry, 2019             │    │
│  │  Гул при разгоне                    │    │
│  │  15 сен 2026        [Готово]        │    │
│  │  Макс. уверенность: 72%            │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │  🚗  Honda CR-V, 2021               │    │
│  │  Скрип при торможении               │    │
│  │  2 сен 2026         [Подтв.]        │    │
│  │  Макс. уверенность: 91%            │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  ─────────────────────────────────────      │
│           <  1  2  3  >                      │
│                                             │
└─────────────────────────────────────────────┘
```

### Elements

| Element | Component | Details |
|---------|-----------|---------|
| Title | Text | 24sp/pt, Medium |
| History cards | Card ×N | Car name, problem, date, status, max confidence |
| Pagination | PaginationControl | Page buttons OR infinite scroll |
| Status badge | Badge | "Готово", "Подтв.", "Нужна СТО" |

---

## Экран 10: Подбор запчастей

| Property | Value |
|----------|-------|
| **ID** | Screen-10-PartsSearch |
| **Epic** | EP-02 (Parts) |
| **API** | `POST /api/v1/parts/search` |
| **Flow** | Flow 2: Parts |

### Layout

```
┌─────────────────────────────────────────────┐
│  ←     Подбор запчастей          [Фильтр]  │
│                                             │
│  Стойки стабилизатора, 17mm                 │
│  3 производителя • 15 позиций               │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │  📦  Стойка стабилизатора 17mm      │    │
│  │      Toyota (OEM): 48710-09Q10     │    │
│  │                                     │    │
│  │  ─────────────────────────────      │    │
│  │  [  Toyota  ]  2 450 ₽  ✓ В наличии │    │
│  │  [  LPR     ]  1 890 ₽  ⏳ 3 дня   │    │
│  │  [  LESORT  ]  1 650 ₽  ⏳ 5 дней  │    │
│  │                                     │    │
│  │  [ Показать аналоги ▼ ]             │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │  📦  Амортизатор задний             │    │
│  │      Toyota (OEM): 48510-0K090     │    │
│  │                                     │    │
│  │  [  Toyota  ]  5 200 ₽  ✓ В наличии │    │
│  │  [  KAYABA  ]  4 800 ₽  ✓ В наличии │    │
│  │  [  BILSTEIN]  6 900 ₽  ⏳ 2 дня   │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │   [ + ] Стойка LPR - 1 890 ₽       │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │  Итого: 1 890 ₽                     │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  [  Сохранить подборку  ]                  │
│                                             │
└─────────────────────────────────────────────┘
```

### Elements

| Element | Component | Details |
|---------|-----------|---------|
| Filter button | SecondaryButton | Filter by brand, price, availability |
| Parts cards | Card (per spec §3.3) | Name, OEM, manufacturers, prices |
| Manufacturer pills | Badge | Brand name + price + availability |
| Expand alternatives | Collapsible | Min 3 per part |
| Selection row | Row | Green checkmark for selected |
| Summary bar | Banner | Total price |
| Save button | PrimaryButton | "Сохранить подборку" |

---

## Экран 11: Сохранённые подборки

| Property | Value |
|----------|-------|
| **ID** | Screen-11-SavedCollections |
| **Epic** | EP-02 (Parts) |
| **API** | `GET /api/v1/collections` |
| **Flow** | Flow 2: Parts |

### Layout

```
┌─────────────────────────────────────────────┐
│  ←     Мои подборки                         │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │  📦  Подборка #24                   │    │
│  │  Toyota Camry, 2019                 │    │
│  │  3 запчасти • 5 240 ₽              │    │
│  │  28 сен 2026                       │    │
│  │                                     │    │
│  │  [Стойка стаб.] [Амортизатор]       │    │
│  │  [Подшипник]                         │    │
│  │                                     │    │
│  │  [Просмотр]  [Техкарта]             │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │  📦  Подборка #21                   │    │
│  │  Honda CR-V, 2021                   │    │
│  │  2 запчасти • 9 600 ₽              │    │
│  │  15 сен 2026                       │    │
│  │                                     │    │
│  │  [Амортизатор] [Стабилизатор]       │    │
│  │                                     │    │
│  │  [Просмотр]  [Техкарта]             │    │
│  └─────────────────────────────────────┘    │
│                                             │
└─────────────────────────────────────────────┘
```

### Empty State (per spec §9.2)

```
┌─────────────────────────────────────────────┐
│                                             │
│              📦                             │
│                                             │
│       Подборки пусты                        │
│                                             │
│       Результаты диагностики и            │
│       поиска запчастей можно              │
│       сохранить здесь                      │
│                                             │
└─────────────────────────────────────────────┘
```

---

## Экран 12: Генерация техкарты

| Property | Value |
|----------|-------|
| **ID** | Screen-12-TechCardGenerate |
| **Epic** | EP-03 (TechCard) |
| **API** | `POST /api/v1/techcards/generate` |
| **Flow** | Flow 2: Tech Card |

### Layout — Loading State

```
┌─────────────────────────────────────────────┐
│  ←     Генерация техкарты                   │
│                                             │
│                                             │
│                  ◠                          │
│                ◠   ◠                        │
│              ◠       ◠                      │
│                ◠   ◠                        │
│                  ◠                          │
│                                             │
│        Формируем технологическую            │
│              карту...                       │
│                                             │
│        Это может занять 10-30 секунд        │
│                                             │
└─────────────────────────────────────────────┘
```

### Layout — Success State

```
┌─────────────────────────────────────────────┐
│  ←     Техкарта готова                       │
│                                             │
│                                             │
│                  ✓                          │
│                                             │
│        Технологическая карта                │
│              готова!                        │
│                                             │
│  Файл: auto_kulibin_Toyota_Camry_2019.docx │
│  Срок действия: до 5 окт 2026              │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │      📥 Скачать DOCX                 │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  [      ↗ Поделиться       ]               │
│                                             │
└─────────────────────────────────────────────┘
```

### States

| State | Behavior |
|-------|----------|
| Generating | Spinner centered, text "Формируем технологическую карту..." |
| Success | Checkmark icon, download button, share button, expiry date |
| Error | Error banner, retry button |
| Expired | "Техкарта истекла", "Сгенерировать заново" button |

---

## Экран 13: История техкарт

| Property | Value |
|----------|-------|
| **ID** | Screen-13-TechCardHistory |
| **Epic** | EP-03 (TechCard) |
| **API** | `GET /api/v1/techcards` |
| **Flow** | Flow 2: Tech Card |

### Layout

```
┌─────────────────────────────────────────────┐
│  ←     Техкарты                             │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │  📋  Toyota Camry, 2019             │    │
│  │  Стук в стойках                     │    │
│  │  28 сен 2026                        │    │
│  │                                     │    │
│  │  [Готово]  [✓ Скачана]              │    │
│  │  auto_kulibin_...docx               │    │
│  │                                     │    │
│  │  [Скачать]  [Поделиться]            │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │  📋  Honda CR-V, 2021               │    │
│  │  Скрип при торможении               │    │
│  │  15 сен 2026                        │    │
│  │                                     │    │
│  │  [Истекла]                          │    │
│  │                                     │    │
│  │  [Сгенерировать заново]             │    │
│  └─────────────────────────────────────┘    │
│                                             │
└─────────────────────────────────────────────┘
```

### Expired State

| Property | Value |
|----------|-------|
| Badge | Red `#EF4444` "Истекла" |
| Download button | Hidden |
| Regenerate button | Visible, ghost style |
| Reason | `docx_url_expires_at = generation_time + 7 days` |

---

## Экран 14: Оплата (billing)

| Property | Value |
|----------|-------|
| **ID** | Screen-14-Billing |
| **Epic** | EP-07 (Billing) |
| **API** | `POST /api/v1/billing/pay` |
| **Flow** | Flow 2: Payment |

### Layout

```
┌─────────────────────────────────────────────┐
│  ←     Оплата                               │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │  Диагностика автомобиля               │    │
│  │  Toyota Camry, 2019                 │    │
│  │                                     │    │
│  │  ─────────────────────────────      │    │
│  │                Итого: 490 ₽          │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  Способ оплаты:                             │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │  🏦  Банковская карта          [●]   │    │
│  └─────────────────────────────────────┘    │
│  ┌─────────────────────────────────────┐    │
│  │  📱  СБП                       [○]   │    │
│  └─────────────────────────────────────┘    │
│  ┌─────────────────────────────────────┐    │
│  │  💰  Электронный кошелёк       [○]   │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │       Оплатить 490 ₽                 │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  🔒 Безопасная оплата via PCI DSS           │
│                                             │
└─────────────────────────────────────────────┘
```

### Elements

| Element | Component | Details |
|---------|-----------|---------|
| Order summary | Card | Diagnosis description, car, total |
| Payment methods | Radio cards | Card (default), SBP, Wallet |
| Pay button | PrimaryButton | Shows total amount |
| Security note | Text | 13sp/pt, secondary, lock icon |

### Validation

| Rule | Behavior |
|------|----------|
| Amount | Server-side validated against `service_prices` (SEC-05) |
| Payment method | Required selection before payment |
| Server validation | Backend must validate amount matches catalog price |

---

## Экран 15: Профиль / Настройки

| Property | Value |
|----------|-------|
| **ID** | Screen-15-Profile |
| **Epic** | EP-04 (Auth + Users) |
| **API** | `GET /api/v1/user`, `PUT /api/v1/user` |
| **Flow** | Flow 3: Profile |

### Layout

```
┌─────────────────────────────────────────────┐
│  ←     Профиль                       [· · ·]│
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │         🚗                          │    │
│  │     +7 (999) 123-45-67             │    │
│  │         ID: 48923                   │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  ─────────────────────────────────────      │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │  🔐  Биометрия             [●───○]   │    │
│  ├─────────────────────────────────────┤    │
│  │  🔔  Уведомления           [●───○]   │    │
│  ├─────────────────────────────────────┤    │
│  │  🚗  Мои автомобили                  │    │
│  │     → 3 автомобиля                   │    │
│  ├─────────────────────────────────────┤    │
│  │  📋  Техкарты                        │    │
│  │     → 5 техкарт                      │    │
│  ├─────────────────────────────────────┤    │
│  │  ℹ️  О приложении               v1.0 │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │         Выйти                        │    │
│  └─────────────────────────────────────┘    │
│                                             │
└─────────────────────────────────────────────┘
```

### Elements

| Element | Component | Details |
|---------|-----------|---------|
| Avatar area | Image/Icon | Car icon, 64pt |
| Phone | Text | User's phone, secondary text |
| User ID | Text | 13sp/pt, hint color |
| Settings rows | Row (per spec §12.1) | Icon + title + right element |
| Toggle | Switch (per spec §12.3) | Biometric, notifications |
| Chevron row | Row | Arrow right, navigates to sub-screen |
| Logout button | DangerButton (per spec §1.4) | Red, centered |

### Navigation

| Row | Action |
|-----|--------|
| Биометрия | Toggle FaceID/TouchID |
| Уведомления | Toggle push notifications |
| Мои автомобили | Navigate to My Cars (Screen-05) |
| Техкарты | Navigate to Tech Card History (Screen-13) |
| О приложении | Show version, legal info |
| Выйти | Confirmation dialog → logout |

---

## Screen → API Mapping

| Screen | Primary API Call | Secondary APIs |
|---------|-----------------|----------------|
| 1. Phone Input | `POST /auth/request-sms` | Rate limit check |
| 2. SMS Code | `POST /auth/verify-sms` | Session create |
| 3. Car Catalog | `GET /api/v1/cars/catalog` | Filter by search |
| 4. Car Manual | `POST /api/v1/cars` | — |
| 5. My Cars | `GET /api/v1/cars` | `DELETE /api/v1/cars/{id}` |
| 6. Diagnose | `POST /api/v1/diagnose` | — |
| 7. Clarifying | `POST /api/v1/diagnose/{id}/clarify` | — |
| 8. Diagnosis Result | `GET /api/v1/diagnose/{id}` | Confidence-based UI logic |
| 9. Diagnosis History | `GET /api/v1/diagnose/history` | Pagination |
| 10. Parts Search | `POST /api/v1/parts/search` | Filter, save collection |
| 11. Saved Collections | `GET /api/v1/collections` | — |
| 12. TechCard Generate | `POST /api/v1/techcards/generate` | Download URL |
| 13. TechCard History | `GET /api/v1/techcards` | Expired status logic |
| 14. Billing | `POST /api/v1/billing/pay` | Amount validation |
| 15. Profile | `GET /api/v1/user` | Settings updates |

---

**Status:** ✅ All 15 MVP screens fully specified with layout, elements, states, and API mapping.

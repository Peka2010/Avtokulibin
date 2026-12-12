# Empty, Error & Loading States — АвтоКулибин (Phase 1.3)

**Дата:** 2026-09-29
**Версия:** 1.0.0
**Платформы:** React Native + Expo (единая кодовая база iOS+Android, ADR-014); RN-реализация состояний — shared-спеки экранов + оверрайды
**Статус:** ✅ Completed

---

## 1. Empty States

### ES-01: No Cars (Screen-05)

```
┌─────────────────────────────────────────────┐
│                                             │
│              🚗                             │
│         (64pt, #E8F0FE bg)                 │
│                                             │
│     У вас пока нет автомобилей              │
│         (20sp/pt, Medium)                   │
│                                             │
│     Добавьте первый автомобиль,            │
│     чтобы начать диагностику               │
│         (15sp/pt, secondary)                │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │     + Добавить автомобиль            │    │
│  └─────────────────────────────────────┘    │
│                                             │
└─────────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Icon | Car icon, 64pt, `#E8F0FE` circle bg |
| Title | 20sp/pt, Medium, `#202124` |
| Description | 15sp/pt, Regular, `#5F6368` |
| CTA | Primary button, "Добавить автомобиль" |
| Vertical position | Center of screen (40% from top) |
| Horizontal padding | 32pt |

---

### ES-02: No Diagnoses (Screen-09)

```
┌─────────────────────────────────────────────┐
│                                             │
│              🔍                             │
│         (64pt, #E8F0FE bg)                 │
│                                             │
│     История诊断озов пуста                   │
│         (20sp/pt, Medium)                   │
│                                             │
│     Пройдите диагностику,                  │
│     чтобы увидеть результаты здесь          │
│         (15sp/pt, secondary)                │
│                                             │
└─────────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Icon | Magnifying glass, 64pt |
| No CTA | User will navigate to diagnosis from main flow |

---

### ES-03: No Collections (Screen-11)

```
┌─────────────────────────────────────────────┐
│                                             │
│              📦                             │
│         (64pt, #E8F0FE bg)                 │
│                                             │
│     Подборки пусты                          │
│         (20sp/pt, Medium)                   │
│                                             │
│     Результаты диагностики и              │
│     поиска запчастей можно                │
│     сохранить здесь                        │
│         (15sp/pt, secondary)                │
│                                             │
└─────────────────────────────────────────────┘
```

---

### ES-04: No Tech Cards (Screen-13)

```
┌─────────────────────────────────────────────┐
│                                             │
│              📋                             │
│         (64pt, #E8F0FE bg)                 │
│                                             │
│     Техкарт пока нет                        │
│         (20sp/pt, Medium)                   │
│                                             │
│     Пройдите диагностику и              │
│     сохраните подборку,                  │
│     чтобы сгенерировать техкарту          │
│         (15sp/pt, secondary)                │
│                                             │
└─────────────────────────────────────────────┘
```

---

### ES-05: No Parts Found (Screen-10)

```
┌─────────────────────────────────────────────┐
│                                             │
│              📦                             │
│         (64pt, #E8F0FE bg)                 │
│                                             │
│      Запчасти не найдены                    │
│         (20sp/pt, Medium)                   │
│                                             │
│      Попробуйте изменить параметры        │
│      поиска или выбрать другую деталь      │
│         (15sp/pt, secondary)                │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │     Изменить параметры поиска        │    │
│  └─────────────────────────────────────┘    │
│                                             │
└─────────────────────────────────────────────┘
```

---

### ES-06: No Matching Cars (Screen-03 Catalog Search)

```
┌─────────────────────────────────────────────┐
│  ←     Выберите автомобиль                   │
│                                             │
│  Ничего не найдено                          │
│     по запросу "ToyotaXYZ"                  │
│                                             │
│     Попробуйте другую марку или            │
│     модель                                  │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │     Сбросить поиск                  │    │
│  └─────────────────────────────────────┘    │
│                                             │
└─────────────────────────────────────────────┘
```

---

## 2. Error States

### ERR-01: Network Error (Any screen)

```
┌─────────────────────────────────────────────┐
│                                             │
│              📡                             │
│         (64pt, #FEE2E2 bg)                 │
│                                             │
│      Нет подключения к интернету           │
│         (20sp/pt, Medium)                   │
│                                             │
│      Проверьте соединение и               │
│      попробуйте снова                      │
│         (15sp/pt, secondary)                │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │      Попробовать снова               │    │
│  └─────────────────────────────────────┘    │
│                                             │
└─────────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Icon | Antenna/network, 64pt, `#FEE2E2` bg |
| Title | 20sp/pt, Medium |
| Description | 15sp/pt, Regular |
| CTA | Primary button, "Попробовать снова" |
| Auto retry | Optional: retry after 30s if background task |

---

### ERR-02: API Error — Generic (Any screen)

```
┌─────────────────────────────────────────────┐
│                                             │
│              ✕                             │
│         (48pt, #FEE2E2 bg)                 │
│                                             │
│      Не удалось загрузить                   │
│         (20sp/pt, Medium)                   │
│                                             │
│      Возникла ошибка при                 │
│      выполнении запроса                   │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │      Попробовать снова               │    │
│  └─────────────────────────────────────┘    │
│                                             │
└─────────────────────────────────────────────┘
```

---

### ERR-03: API Error — Banner (Inline, partial failure)

```
┌─────────────────────────────────────────────┐
│  ✕  Не удалось загрузить данные             │
│     Попробуйте позже или                   │
│     обновите страницу                       │
│                              [✕ dismiss]    │
└─────────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Background | `#FEE2E2` |
| Border left | 4px, `#EF4444` |
| Text | `#991B1B` |
| Icon | X circle, 20pt |
| Dismiss | X button top-right |
| Height | 72pt min |

---

### ERR-04: Auth Error (Screen-02 SMS)

```
┌─────────────────────────────────────────────┐
│  ←     Введите код из SMS                   │
│                                             │
│  ┌──┬──┬──┬──┬──┬──┐                      │
│  │✕ │✕ │✕ │✕ │✕ │✕ │ ← all red             │
│  └──┴──┴──┴──┴──┴──┘                      │
│                                             │
│  Неверный код. Осталось попыток: 2          │
│                                             │
│  [ Отправить код повторно ]                 │
│                                             │
└─────────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Box state | Red border |
| Retry count text | 14sp/pt, `#D32F2F` |
| Resend button | Enabled (no cooldown after failed attempt) |
| Block after 5 | 15min cooldown, show block screen |

---

### ERR-05: Blocked (SMS) (Screen-02)

```
┌─────────────────────────────────────────────┐
│  ←     Введите код из SMS                   │
│                                             │
│              ⚠️                             │
│                                             │
│      Слишком много попыток                 │
│         (20sp/pt, Medium)                   │
│                                             │
│      Подождите 14:32                       │
│      Затем попробуйте снова               │
│         (15sp/pt, secondary)                │
│                                             │
│      Ожидание:                             │
│      [████████████████░░░░]               │
│                                             │
└─────────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Icon | Warning, 64pt |
| Countdown | Large font, updates every second |
| Progress bar | Visual indicator |
| Resend button | Disabled, hidden |

---

### ERR-06: SMS Send Failed (Screen-01)

```
┌─────────────────────────────────────────────┐
│  ←     АвтоКулибин                          │
│                                             │
│  Введите номер телефона                     │
│                                             │
│  +7  (999) 123-45-67                       │
│  ─────────────────────────────────         │
│                                             │
│  ⚠️  Не удалось отправить SMS.              │
│      Попробуйте позже или                  │
│      используйте email-авторизацию         │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │      Попробовать снова               │    │
│  └─────────────────────────────────────┘    │
│                                             │
└─────────────────────────────────────────────┘
```

---

## 3. Loading States

### LD-01: Screen-level Skeleton (any list screen)

```
┌─────────────────────────────────────────────┐
│  ←     Загрузка...                          │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │  ████████████████████████████       │    │
│  │  ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒  │    │
│  │  ████████████████████████████       │    │
│  │  ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒  │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │  ████████████████████████████       │    │
│  │  ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒  │    │
│  │  ████████████████████████████       │    │
│  │  ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒  │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │  ████████████████████████████       │    │
│  │  ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒  │    │
│  │  ████████████████████████████       │    │
│  │  ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒  │    │
│  └─────────────────────────────────────┘    │
│                                             │
└─────────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Shimmer colors | `#F1F3F4` → `#E8EAED` → `#F1F3F4` |
| Animation | 1.5s slide left→right, infinite loop |
| Card shape | Matches real card layout |
| Card count | 3 skeletons |
| Replace | Fade out when data loads (400ms) |

---

### LD-02: Spinner — Inline (Screen-06 Diagnose)

```
┌─────────────────────────────────────────────┐
│  ←     Диагностика                          │
│                                             │
│  ─────────────────────────────────────      │
│                                             │
│  Опишите проблему:                         │
│  ┌─────────────────────────────────────┐    │
│  │  Стучит в передних стойках          │    │
│  │  при проезде кочек                  │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │      ◠ Анализирую...               │    │
│  │      Это может занять до 5 секунд   │    │
│  └─────────────────────────────────────┘    │
│                                             │
└─────────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Spinner size | 24pt |
| Text | "Анализирую..." 16sp/pt, Medium |
| Subtext | "Это может занять до 5 секунд" 14sp/pt, secondary |
| Button state | Disabled, spinner replaces icon |
| Min duration | 1s (even if response faster) |
| Max duration | 5s, then show error |

---

### LD-03: Spinner — Full Screen (Screen-12 TechCard)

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

| Property | Value |
|----------|-------|
| Spinner size | 48pt |
| Text | 20sp/pt, Medium |
| Subtext | 15sp/pt, secondary |
| Dismissible | No (must wait for result) |
| Timeout | 60s, then show retry error |

---

### LD-04: Spinner — Centered Card (Screen-06 Processing)

```
┌─────────────────────────────────────────────┐
│  ←     Диагностика                          │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │                                     │    │
│  │          ◠                          │    │
│  │          ◠                         │    │
│  │          ◠                          │    │
│  │                                     │    │
│  │      AI обрабатывает ваш запрос     │    │
│  │      Проверьте подключение...       │    │
│  │                                     │    │
│  └─────────────────────────────────────┘    │
│                                             │
└─────────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Container | Card with elevation-2 |
| Spinner | 48pt, inside card |
| Text | Card body, centered |
| Background | `#FFFFFF` |
| Radius | 12pt |

---

### LD-05: AI Processing Steps (Screen-06/07)

```
[✓] Расшифровка проблемы
[✓] Поиск по базе знаний
[●] Анализ неисправностей...
[ ] Формирование рекомендаций
```

| Property | Value |
|----------|-------|
| Steps | 4 sequential steps |
| Completed | Green checkmark + text |
| Active | Blue spinner + text (highlighted) |
| Pending | Grey circle + text (dimmed) |
| Connector | 2px line between steps |
| Animation | Next step activates after previous completes |

---

### LD-06: Button Loading State

```
┌─────────────────────────────────────┐
│     ◠ Отправить код                 │
└─────────────────────────────────────┘
  ↑ button text, spinner replaces icon
  ↑ button disabled during loading
```

| Property | Value |
|----------|-------|
| Spinner size | 20pt (inside button) |
| Text | Remains visible |
| Button state | Disabled |
| Animation | 1 rotation per second |
| Remove | When request completes |

---

### LD-07: List Item Shimmer (Screen-05, 09, 11, 13)

```
┌─────────────────────────────────────┐
│  ████████████████████████████       │  ← car name
│  ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒  │  ← year/VIN
│                                     │
│  [████████]  [███████████████]     │  ← buttons
└─────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Shimmer | 1.5s cycle |
| Card count | 3 shimmer cards |
| Height | Matches real card height |
| Replace | Fade out + fade in real data (300ms) |

---

## 4. Toast Notifications

### TST-01: Success Toast

```
┌─────────────────────────────────────────────┐
│  ✓  Подборка сохранена                      │
└─────────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Background | `#202124` (text-primary) |
| Text | White, 14sp/pt |
| Icon | Green checkmark |
| Position | Bottom center, 16pt from bottom |
| Duration | 3s auto-dismiss |
| Animation | Slide up 250ms, hold 3s, slide down 250ms |
| Radius | 8pt |

---

### TST-02: Error Toast

```
┌─────────────────────────────────────────────┐
│  ✕  Не удалось сохранить                    │
└─────────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Icon | Red X |
| Duration | 4s auto-dismiss |

---

### TST-03: Rate Limit Toast (SEC-01)

```
┌─────────────────────────────────────────────┐
│  ⚠️  Слишком много запросов,                │
│      подождите 2:30                        │
└─────────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Icon | Warning |
| Countdown | Updates every second |
| Duration | Until countdown reaches 0 |

---

## 5. Warning States

### WAR-01: Low Confidence (Screen-08)

```
┌─────────────────────────────────────────────┐
│  ⚠️  Диагностика требует подтверждения      │
│      на СТО                                │
│      Для точной диагностики обратитесь      │
│      в специализированный сервис            │
│                                   [✕]      │
└─────────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Background | `#FEF9C3` |
| Border left | 4px, `#F59E0B` |
| Text | `#92400E` |
| Icon | Warning triangle |
| Dismiss | Yes, per diagnosis |
| Persist | Reappears on new diagnosis |

---

### WAR-02: Tech Card Expiring Soon

```
┌─────────────────────────────────────────────┐
│  ⏰  Техкарта истекает через 1 день         │
│      Сгенерируйте новую при необходимости  │
└─────────────────────────────────────────────┘
```

| Property | Value |
|----------|-------|
| Trigger | 24h before `docx_url_expires_at` |
| Position | Top of Tech Card History screen |
| Dismiss | Per session |

---

## 6. State Summary Matrix

| Screen | Empty | Error (API) | Error (Network) | Error (Auth) | Loading (Skeleton) | Loading (Spinner) | Loading (Button) | Toast | Warning |
|--------|-------|-------------|-----------------|--------------|-------------------|-------------------|-----------------|-------|---------|
| 1. Phone | — | ERR-06 | ERR-01 | — | LD-04 | LD-04 | LD-06 | TST-02 | — |
| 2. SMS | — | ERR-04 | ERR-01 | ERR-04 | LD-04 | LD-04 | LD-06 | TST-02 | — |
| 3. Car Catalog | ES-06 | ERR-02 | ERR-01 | — | LD-07 | LD-05 | LD-06 | TST-02 | — |
| 4. Car Manual | — | ERR-02 | ERR-01 | — | — | LD-04 | LD-06 | TST-02 | — |
| 5. My Cars | ES-01 | ERR-02 | ERR-01 | — | LD-07 | LD-04 | — | TST-02 | — |
| 6. Diagnose | — | ERR-02 | ERR-01 | — | — | LD-02/LD-04 | LD-06 | TST-02 | — |
| 7. Clarifying | — | ERR-02 | ERR-01 | — | — | LD-05 | LD-06 | TST-02 | — |
| 8. Diagnosis Result | — | ERR-02 | ERR-01 | — | LD-07 | LD-04 | — | TST-02 | WAR-01 |
| 9. Diagnosis History | ES-02 | ERR-02 | ERR-01 | — | LD-07 | LD-04 | — | TST-02 | — |
| 10. Parts Search | ES-05 | ERR-02 | ERR-01 | — | LD-07 | LD-04 | LD-06 | TST-02 | — |
| 11. Saved Collections | ES-03 | ERR-02 | ERR-01 | — | LD-07 | LD-04 | — | TST-02 | — |
| 12. TechCard Gen | — | ERR-02 | ERR-01 | — | — | LD-03 | — | TST-02 | — |
| 13. TechCard History | ES-04 | ERR-02 | ERR-01 | — | LD-07 | LD-04 | — | TST-02 | WAR-02 |
| 14. Billing | — | ERR-02 | ERR-01 | — | — | LD-04 | LD-06 | TST-02 | — |
| 15. Profile | — | ERR-02 | ERR-01 | — | LD-07 | LD-04 | — | TST-02 | — |

---

**Status:** ✅ All empty, error, and loading states defined for 15 screens. 6 empty states, 6 error states, 7 loading states, 3 toast types, 2 warning states.

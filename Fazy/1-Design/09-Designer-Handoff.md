# Designer Handoff — АвтоКулибин (Phase 1.3)

**Дата:** 2026-09-29
**От фаза:** 1.2 (Security STRIDE)
**В фаза:** 1.3 (Designer)
**Статус:** ✅ **COMPLETED** — Все артефакты созданы
**Архитектура:** v13 (all security + cross-functional remediations applied)
**Quality Gate:** 4.7/5 → Target: 5/5

---

## 📋 Обновление статуса (2026-09-29)

### Сгенерированные артефакты

| # | Deliverable | Файл | Статус |
|---|-------------|------|--------|
| D1 | User flow diagrams (PlantUML) | `14-User-Flows.md` | ✅ |
| D2 | Low-fidelity wireframes (text-based, ASCII art) | `15-Screen-Specifications.md` | ✅ |
| D3 | Component library/spec | `13-Component-Library-Spec.md` | ✅ |
| D4 | Design tokens | `12-Design-Tokens.md` | ✅ |
| D6 | Empty states (6 шт) | `16-Empty-Error-Loading-States.md` | ✅ |
| D7 | Error states (6 шт) | `16-Empty-Error-Loading-States.md` | ✅ |
| D8 | Loading states (7 шт) | `16-Empty-Error-Loading-States.md` | ✅ |

**D5 (Interactive prototype)** — skipped (text-based specs sufficient for implementation).
**D9 (Dark mode)** — deferred to Post-MVP (see Design Tokens §11).
**D10-D12** — deferred to Post-MVP.

### Все 15 экранов покрыты

Все экраны из §7 имеют:
- Полную спецификацию (layout, elements, validation, states)
- API mapping
- Визуальное представление (ASCII art wireframe)

### Компоненты покрыты

| Component Category | Count | Spec Location |
|--------------------|-------|---------------|
| Buttons | 4 | §1 |
| Badges | 2 | §2 |
| Cards | 3 | §3 |
| Inputs | 3 | §4 |
| Banners/Alerts | 3 | §5 |
| Loading states | 3 | §6 |
| Navigation | 3 | §7 |
| Chat/Message | 3 | §8 |
| Empty states | 6 | `16-Empty-Error-Loading-States.md` |
| Error states | 6 | `16-Empty-Error-Loading-States.md` |
| Toast notifications | 3 | `16-Empty-Error-Loading-States.md` |
| Modal/Dialog | 2 | §11 |
| Settings rows | 1 | §12 |
| Pagination | 1 | §12 |
| Images/Avatars | 1 | §13 |

### Design tokens

| Category | Count | Spec Location |
|----------|-------|---------------|
| Colors | 30+ | `12-Design-Tokens.md` §1-2 |
| Typography | 8 tokens | `12-Design-Tokens.md` §2 |
| Spacing | 7 tokens | `12-Design-Tokens.md` §3 |
| Radius | 5 tokens | `12-Design-Tokens.md` §4 |
| Elevation | 5 tokens | `12-Design-Tokens.md` §5 |
| Dimensions | 15 tokens | `12-Design-Tokens.md` §6 |
| Animation | 4 tokens | `12-Design-Tokens.md` §7 |

### Implementation ready

Все артефакты включают **код-сниппеты** для:
- ✅ iOS (SwiftUI) — цвета, отступы, типографика
- ✅ Android (Jetpack Compose) — цвета, отступы, типографика
- ✅ CSS variables — для reference/web

---

## 1. Цель Designer-а

Создать UI/UX дизайн-артефакты для MVP (Sprints 0-6), покрывающие 30 MVP-задач из 11 Epic.

**Платформа:** iOS + Android (mobile-first). Responsive на планшетах (US-09-05).
**Backend:** REST API (OpenAPI 3.0, 1755 строк, 35 endpoints) в `01-API-Contract.yaml`.

---

## 2. Входные данные (архитектура v12)

### Документы-источники

| Файл | Роль для дизайнера |
|------|-------------------|
| `01-API-Contract.yaml` | **Главный источник API:** 35 endpoints, request/response schemas, auth flows, pagination |
| `02-Data-Model.md` | 15 таблиц, ENUM-статусы, поля для отображения (confidence, status, prices) |
| `03-State-Machines.md` | 6 state machines, 46 transitions — основа UX flow (диагностика → техкарта) |
| `04-Integration-Specs.md` | 6 внешних сервисов (GigaChat, SMS, Payment, MinIO, pgvector, Redis) — mock-first pattern |
| `05-System-Architecture.md` | K8s, HPA, PDB — для дизайна при масштабировании и graceful degradation |
| `07-Backup-Strategy.md` | Не влияет на UI |
| `08-DR-Plan.md` | Не влияет на UI |

### Ключевые API-endpoints для дизайна

| Endpoint | Экран/элемент | Epic |
|----------|--------------|------|
| `POST /auth/request-sms` | Экран ввода номера телефона | EP-04 |
| `POST /auth/verify-sms` | Экран ввода SMS-кода | EP-04 |
| `POST /auth/token/refresh` | Auto — без UI | EP-05 |
| `GET /api/v1/cars` | Список "Мои автомобили" | EP-04 |
| `POST /api/v1/cars` | Форма добавления авто (каталог/ручной ввод) | EP-04 |
| `POST /api/v1/diagnose` | Экран описания проблемы + чат с AI | EP-01 |
| `GET /api/v1/diagnose/{id}` | Результат диагностики (cause list, confidence, color coding) | EP-01 |
| `GET /api/v1/diagnose/{id}/history` | История диагнозов (paginated) | EP-01 |
| `POST /api/v1/parts/search` | Поиск запчастей | EP-02 |
| `POST /api/v1/collections/save` | Сохранение подборки | EP-02 |
| `GET /api/v1/collections` | "Мои подборки" | EP-02 |
| `POST /api/v1/techcards/generate` | Генерация техкарты (spinner, success) | EP-03 |
| `GET /api/v1/techcards/{id}/download` | Скачивание DOCX | EP-03 |
| `POST /api/v1/billing/pay` | Оплата (SBP/card/wallet) | EP-07 |

---

## 3. User Journeys (основные flow для дизайна)

### Flow 1: Регистрация → Добавление авто → Диагностика (Core MVP)

```
[Start]
  │
  ├──► Экран "Введите номер телефона" (E.164 validation, RU format)
  │    │
  │    ├──► SMS отправлен → таймер 30s → "Отправить повторно" (after 30s)
  │    │
  │    └──► Экран "Введите 6-значный код" (auto-detect from SMS)
  │         │
  │         ├──► Неверный код → retry (5 attempts max → block)
  │         │
  │         └──► Успех → JWT issued → redirect
  │
  ├──► Экран "Добавьте автомобиль"
  │    │
  │    ├──► "Из каталога" (search: make → model → year)
  │    │
  │    ├──► "Ввести вручную" (make, model, year, optional VIN)
  │    │
  │    └──► Успех → "Мои автомобили"
  │
  └──► Экран "Опишите проблему"
       │
       ├──► Текстовый input + voice input (future)
       │
       ├──► AI processing state (spinner, "Анализирую...")
       │
       ├──► Если недостаточно информации → clarifying questions (1-3)
       │    │
       │    ├──► User answers → back to analysis (max 3 rounds)
       │    │
       │    └──► После 3-го раунда → best-effort diagnosis
       │
       └──► Экран "Результат диагностики"
            │
            ├──► Список причин (sorted by confidence DESC)
            │   ├── Confidence ≥ 0.8 → green badge
            │   ├── 0.6-0.8 → yellow badge
            │   └── < 0.6 → red badge
            │
            ├──► Confidence < 0.7 → warning: "Требуется подтверждение на СТО"
            │   └── No download button for tech card
            │
            └──► Actions: "Сохранить" | "Подобрать запчасти" | "Поделиться"
```

### Flow 2: Диагностика → Запчасти → Техкарта

```
[From Diagnosis Result]
  │
  ├──► Экран "Подбор запчастей"
  │    │
  │    ├──► Показаны matching parts (make/model/year)
  │    │   ├── Name, OEM article number, price range, availability
  │    │   └── "Показать аналоги" (min 3, different manufacturers)
  │    │
  │    └──► Selection → "Сохранить подборку" → "My Collections"
  │
  ├──► Экран "Генерация техкарты"
  │    │
  │    ├──► Spinner: "Формируем технологическую карту..."
  │    │
  │    └──► Success → Preview / Download DOCX
  │         ├── FileName: auto_kulibin_[car]_[date].docx
  │         ├── Opens in Word / Google Docs
  │         └── Share via email / Telegram
  │
  └──► Экран "История техкарт"
       │
       └──► List with date, car name, diagnosis summary → re-download
```

### Flow 3: Личный кабинет

```
[Navigation Bottom Bar]
  │
  ├──► Диагностика (home)
  ├──► Мои подборки
  ├──► Мои автомобили
  │    ├── список → детали → история ремонтов
  │    └── добавить / удалить
  ├──► Техкарты
  │    ├── история → скачать / поделиться
  │    └── expired (docx_url_expires_at + 7 days → invalid)
  └──► Профиль
       ├── Настройки
       ├── Биометрия (FaceID/TouchID toggle)
       ├── Подписки (future)
       └── Выход
```

---

## 4. Состояния UI (из State Machines)

### Диагностика
| Состояние | UI-экран |
|-----------|----------|
| `pending` | Результат диагностики показан, ожидает подтверждения |
| `analyzing` | Spinner + прогресс "AI обрабатывает..." |
| `complete` | Диагностика завершена, показан результат |
| `confirmed` | Подтверждена пользователем, активна кнопка "Техкарта" |
| `clarified` | Получены уточнения, нужен новый анализ |

### Техкарта
| Состояние | UI-экран |
|-----------|----------|
| `generating` | Spinner "Формируем техкарту..." |
| `ready` | Готово к скачиванию |
| `downloaded` | Скачана (UI update) |
| `expired` | Истекла (docx_url_expires_at + 7 days) → "Техкарта больше не доступна" |

### Auth
| Состояние | UI-экран |
|-----------|----------|
| `active` | Пользователь в системе |
| `revoked` | Сессия отозвана → re-auth |
| `expired` | JWT истёк (2h) → auto refresh или re-auth |

---

## 5. Дизайн-требования (специфичные для проекта)

### 5.1 Цветовое кодирование confidence score (US-01-04)
```
≥ 0.8  →  #22C55E (green)  — "Высокая уверенность"
0.6-0.8 → #EAB308 (yellow)  — "Средняя уверенность"
<  0.6  →  #EF4444 (red)    — "Низкая уверенность"
```

### 5.2 Цветовое кодирование рекомендации СТО (US-01-05)
```
confidence < 0.7 → banner/warning с текстом:
  "Диагностика требует подтверждения на СТО
   Для точной диагностики обратитесь в специализированный сервис"
```

### 5.3 Mock-first pattern (UI не меняется при switch mock→prod)
- UI должен выглядеть одинаково для mock и GigaChat response
- Разница только в latency: mock ~100ms, prod GigaChat ~2-3s
- Дизайн spinner/placeholder должен покрывать 3s latency

### 5.4 Pagination (API Contract)
- `GET /diagnose` paginated: `limit` (default 20, max 100), `offset`
- UI: infinite scroll or "Load more" button

### 5.5 Rate Limiting UI (SEC-01 fix)
- 3 запроса / телефон / 5 минут (SMS)
- Если rate limit hit → disabled button + countdown "Отправить повторно через X:XX"
- Если AI rate limit hit → toast "Слишком много запросов, подождите"

### 5.6 Tech card expiry
- `docx_url_expires_at` = generation time + 7 days
- UI: "Техкарта истекла" + кнопка "Сгенерировать заново"

---

## 6. Что нужно сгенерировать (deliverables)

### Обязательные (MUST)

| # | Deliverable | Формат | Приоритет |
|---|-------------|--------|-----------|
| D1 | **User flow diagrams** — 3 основных flow (регистрация, диагностика, техкарта) | PNG/PDF + mermaid source | P0 |
| D2 | **Low-fidelity wireframes** — все 15 уникальных экранов | PNG/Figma export | P0 |
| D3 | **Component library/spec** — кнопки, карточки, badges, banners, spinners | PNG + CSS tokens | P1 |
| D4 | **Design tokens** — colors (confidence, status), typography, spacing, shadows | JSON / CSS variables | P1 |

### Желательные (SHOULD)

| # | Deliverable | Формат | Приоритет |
|---|-------------|--------|-----------|
| D5 | **Interactive prototype** — clickable flows (Core MVP) | Figma link / HTML | P1 |
| D6 | **Empty states** — no cars, no diagnoses, no collections, expired tech cards | PNG | P1 |
| D7 | **Error states** — network error, rate limit, API error, SMS timeout | PNG | P1 |
| D8 | **Loading states** — skeleton screens, spinners, progress indicators | PNG | P2 |
| D9 | **Dark mode variants** — основных экранов | PNG | P2 |

### Можно отложить (COULD)

| # | Deliverable | Формат | Приоритет |
|---|-------------|--------|-----------|
| D10 | Animation specs | Lottie / video | P2 |
| D11 | Accessibility audit | Report | P2 |
| D12 | Design system docs (Storybook) | Web | P2 |

---

## 7. Уникальные экраны (15 штук для MVP)

| # | Экран | Epic | Notes |
|---|-------|------|-------|
| 1 | Ввод номера телефона | EP-04 | E.164 validation, RU format hint |
| 2 | Ввод SMS-кода | EP-04 | 6 digits, auto-detect, countdown |
| 3 | Добавление авто — каталог | EP-04 | Search → select make/model/year |
| 4 | Добавление авто — ручной ввод | EP-04 | Form: make, model, year, VIN (optional) |
| 5 | Мои автомобили | EP-04 | List with add/delete |
| 6 | Описание проблемы (диагностика) | EP-01 | Text input, AI processing state |
| 7 | Уточняющие вопросы (чёрный ящик AI) | EP-01 | Q&A chat interface, max 3 rounds |
| 8 | Результат диагностики | EP-01 | Confidence scores, color-coded badges, causes list |
| 9 | История диагнозов | EP-01 | Paginated list |
| 10 | Подбор запчастей | EP-02 | Search results, OEM + analogs |
| 11 | Сохранённые подборки | EP-02 | List of collections |
| 12 | Генерация техкарты | EP-03 | Spinner → success → download |
| 13 | История техкарт | EP-03 | List with expired states |
| 14 | Оплата (billing) | EP-07 | SBP/card/wallet selection |
| 15 | Профиль / настройки | EP-04 | Biometric toggle, logout |

---

## 8. Технические ограничения

| Параметр | Значение |
|----------|----------|
| Платформа | iOS + Android (native or Flutter or React Native — TBD) |
| Минимальный iOS | 14.0 |
| Минимальный Android | 8.0 (API 26) |
| Orientations | Portrait only (планшет — P1) |
| Network | Must handle 3G, offline cache for viewed data |
| Offline | Partial: cached diagnoses, retry queue (Sprint 4, US-09-03) |
| Theme | Light mode (dark mode — post-MVP) |

---

## 9. Контекст от Architecture Validation

### Критические решения дизайнера
1. **Mock-first**: UI работает одинаково для mock и GigaChat. Spinner должен быть информативным (2-3s — это нормально).
2. **Rate limiting visible**: SMS rate limit (3/5min) и AI rate limit — пользователь должен видеть countdown/disable.
3. **Tech card expires**: Не просто "скачать", а "сгенерировать заново" после истечения.
4. **Confidence-driven UX**: Цветовое кодирование + CTA-зависимость (confidence < 0.7 → no tech card download).
5. **No admin UI в MVP**: Admin panel — read-only moderation (из Open Items).

### Security-релевантные UI-решения
- SEC-02 (IDOR): UI не меняет nothing — это backend concern (WHERE user_id = JWT). Но дизайнер должен убедиться, что каждый экран показывает ТОЛЬКО данные currentUser.
- SEC-04 (Audit log): Backend concern — не влияет на UI.
- SEC-05 (Payment validation): Payment amount comes from `service_prices` table on backend — UI только показывает, не позволяет редактировать.

---

## 10. Связь с Sprints.md (Local Board)

Дизайнер должен работать с задачами из Sprints.md. Основной фокус — Sprints 0-6 (MVP).

**Задачи, требующие дизайн-артефактов:**
- Sprint 0: UI framework setup (0.2)
- Sprint 2: Auth screens (2.1-2.2)
- Sprint 3: Diagnosis screens (3.1-3.2)
- Sprint 4: Parts + tech card screens (4.1-4.2)
- Sprint 5: Billing screen (5.1)
- Sprint 6: GigaChat prod validation (UI looks the same — no new screens)

---

## 11. Open Items для дизайнера

| # | Вопрос | Решение |
|---|--------|---------|
| 1 | Admin Panel scope в MVP | Read-only moderation — минимальный UI, одна страница |
| 2 | Payment Gateway provider | Не выбран — UI generic (SBP/card/wallet) |
| 3 | Biometric auth — нативный или кроссплатформенный | TBD (Flutter: local_auth, RN: react-native-biometrics) |
| 4 | Voice input для описания проблемы | Not in MVP (future) |
| 5 | Sharing tech card — native share sheet или кастомный | Native share sheet (iOS) / ShareIntent (Android) |

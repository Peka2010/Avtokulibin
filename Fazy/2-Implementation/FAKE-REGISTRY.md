# 🎭 Fake Registry — Реестр макетных объектов АвтоКулибин

**Дата создания:** 2026-10-29  
**Версия:** 1.0  
**Проект:** DTSNSSUM — AI-агент «Автоконсультант АвтоКулибин»  
**Фаза:** 2.0 (Implementation)

---

## 1. Назначение документа

Этот файл — **единственный источник правды** по всем mock/stub/fake/placeholder объектам в проекте.

### Правила ведения

1. **Каждая замена** макета на реальную реализацию должна быть зафиксирована в **Разделе 3 (Replacement Log)**
2. **После каждой замены** — обновить статус в соответствующем разделе (1 или 2)
3. **Статусы:**
   - `🔴 ACTIVE` — макет работает, блокирует релиз
   - `🟠 ACTIVE` — макет работает, требует замены до коммерческого релиза
   - `🟡 ACTIVE` — макет работает, не критичен сейчас
   - `🟢 ACTIVE` — макет работает, чистка по возможности
   - `✅ REPLACED` — заменён на реальную реализацию (дата, автор, PR)
   - `🗑️ REMOVED` — удалён как мёртвый код

### Автоматическая актуализация

При каждой замене макетного объекта на реальный:
1. Обновить строку в **Разделе 3** (дата, объект, что было, что стало)
2. Переместить строку из `🔴/🟠/🟡/🟢 ACTIVE` в `✅ REPLACED`
3. Убедиться, что **Blocker Matrix** в Разделе 4 корректен

---

## 2. Реестр макетных объектов

### 🔴 КРИТИЧЕСКИЕ — Блокируют MVP (4 объекта)

| ID | Где | Что эмулирует | Статус | Заменён |
|----|-----|---------------|:------:|:-------:|
| **F-001** | `src/backend/src/routers/diagnosis.py` — `_mock_ai_analysis()` | **AI-диагностика** — 10 ключевых слов (`stuki`→`амортизаторы`, `torm`→`колодки`), probability × 0.9 | 🔴 ACTIVE | — |
| **F-002** | `src/backend/src/gateways/mock.py` — `MockAIModel` | AI-модель для diagnosis: keyword matching + 50ms latency + seeded 1536-dim embeddings | 🔴 ACTIVE | — |
| **F-003** | `src/backend/src/routers/diagnosis.py` line 290 | Streaming endpoint вызывает `_mock_ai_analysis()` напрямую, минуя `AIClientFactory` | 🔴 ACTIVE | — |
| **F-004** | `src/backend/src/gateways/factory.py` lines 64, 80 | SMS-шлюз + платёжный шлюз — fallback на `MockSMSGateway`/`MockPaymentGateway` | 🔴 ACTIVE | — |

### 🟠 ВЫСОКИЙ — Блокирует коммерческий релиз (6 объектов)

| ID | Где | Что эмулирует | Статус | Заменён |
|----|-----|---------------|:------:|:-------:|
| **F-005** | `src/backend/src/services/ai_client_factory.py` line 182 | `ProductionAIClient.analyze()` — ответ GigaChat усечён до 200 символов, hardcoded `confidence=0.75` | 🟠 ACTIVE | — |
| **F-006** | `src/backend/src/services/ai_client_factory.py` line 202 | GigaChat fallback → `_mock_ai_analysis()` при любой ошибке | 🟠 ACTIVE | — |
| **F-007** | `src/backend/src/gateways/mock.py` line 139 — `MockSMSGateway` | SMS-код логируется в stdout, никогда не отправляется | 🟠 ACTIVE | — |
| **F-008** | `src/backend/src/gateways/mock.py` line 166 — `MockPaymentGateway` | Интенты с `mock-intent-*` ID, checkout → `mock-pay.autokulibin.internal` (нерутизируемый), webhook always True | 🟠 ACTIVE | — |
| **F-009** | iOS `BillingViewModel.swift` line 61 + `PaymentFlowView.swift` line 119 | Статус платежа — сразу "completed" без API-вызова | 🟠 ACTIVE | — |
| **F-010** | `src/backend/src/services/ai_client_factory.py` line 121 — `MockAIClient.stream()` | SSE-поток разбивает текст по словам с 50ms задержкой | 🟠 ACTIVE | — |

### 🟡 СРЕДНИЙ — Ограничивает UX (6 объектов)

| ID | Где | Что эмулирует | Статус | Заменён |
|----|-----|---------------|:------:|:-------:|
| **F-011** | `src/backend/src/routers/collections.py` line 238 | Поиск parts в коллекции — stub, всегда пустой список | 🟡 ACTIVE | — |
| **F-012** | iOS `CollectionsView.swift` lines 19-127 | `MockCollection` — 3 жёстко заданные коллекции (тормоза, подвеска, фильтры) | 🟡 ACTIVE | — |
| **F-013** | Android `OfflineSyncWorker.kt` lines 90-102 | Sync cars + collections — `print("placeholder")` | 🟡 ACTIVE | — |
| **F-014** | iOS `AutoKulibinApp.swift` lines 84-130 | Login/Onboarding — stub-кнопка, сразу в приложение | 🟡 ACTIVE | — |
| **F-015** | `src/backend/src/routers/cars.py` line 254 | Каталог поиска parts — mock note, future API | 🟡 ACTIVE | — |
| **F-016** | `src/backend/src/routers/users.py` (stub) | Admin/user management router — пустой файл | 🟡 ACTIVE | — |

### 🟢 НИЗКИЙ — Чистка (12 объектов)

| ID | Где | Что эмулирует | Статус | Заменён |
|----|-----|---------------|:------:|:-------:|
| **F-017** | Android `DiagnosisViewModel.kt` lines 262-365 | `simulateStreaming()` — deprecated, не вызывается (dead code) | 🟢 ACTIVE | — |
| **F-018** | iOS `AddCarView.swift` lines 321,346 + Android `AddCarViewModel.kt` lines 71-78 | Mock-каталог авто (6 make/model/year) | 🟢 ACTIVE | — |
| **F-019** | iOS `MainTabView.swift` lines 140-260 | `PlaceholderView` — "Coming soon" | 🟢 ACTIVE | — |
| **F-020** | Android `AutoKulibinApp.kt` lines 105,131 | Mock deep-link car (`"Auto"`) + payment ID (`"pay-mock-001"`) | 🟢 ACTIVE | — |
| **F-021** | Android `CollectionsScreen.kt` line 54 | Placeholder для SnackbarHost | 🟢 ACTIVE | — |
| **F-022** | iOS `TechCardDetailView.swift` line 209 | `alert("Для mock: показать alert")` | 🟢 ACTIVE | — |
| **F-023** | iOS `TechCardListView.swift` lines 126-146 | Плейсхолдеры пустого списка | 🟢 ACTIVE | — |
| **F-024** | Android `SMSCodeScreen.kt` line 138 | TODO: кнопка переключения на ручной ввод | 🟢 ACTIVE | — |
| **F-025** | `src/backend/src/core/config.py` lines 47-59 | `MOCK_GIGACHAT=False`, `MOCK_SMS=False`, `MOCK_PAYMENT=False` (флаги уже False) | 🟢 ACTIVE | — |
| **F-026** | `infrastructure/helm/.../ingress.yaml` lines 77-90 | Dev-пароли с предупреждением `# Dev-only` | 🟢 ACTIVE | — |
| **F-027** | `infrastructure/helm/.../report-designer.yaml` lines 194-196 | DOCX placeholder | 🟢 ACTIVE | — |
| **F-028** | `src/backend/src/services/auth_service.py` line 753 | TODO: `update_display_name` не реализован | 🟢 ACTIVE | — |

---

## 3. Replacement Log — Журнал замен

> **Формат строки:**  
> `| Дата | ID | Объект | Было | Стало | Автор | PR/Ticket |`

| Дата | ID | Объект | Было | Стало | Автор | PR/Ticket |
|------|----|--------|------|-------|-------|-----------|
| 2026-11-05 | — | **Mobile Buildable (S39)** | `src/mobile/ios/` — 46 `.swift` без Xcode проекта; `src/mobile/android/` — 52 `.kt` без Gradle файлов | Сгенерированы `AutoKulibin.xcodeproj`, `build.gradle.kts`, `settings.gradle.kts`, `AndroidManifest.xml`, `Info.plist`, `libs.versions.toml`. **Mobile projects now buildable.** Agent GigaCode | N/A |
| *—* | *—* | *—* | *—* | *—* | *—* | *—* |

*(Этот раздел будет заполняться по мере замены макетов на реальные реализации)*

---

## 4. Блокер-матрица — Что блокирует релиз

### Для MVP (2026-12-07)

| Блокер | Требует замены | Спринт | Статус |
|--------|---------------|:------:|--------|
| AI-диагностика работает как keyword matching | F-001, F-002, F-003 | Sprint 8 | 🔴 Не начато |
| SMS-вход не работает | F-007 | Sprint 8 | 🔴 Не начато |
| Платежи фейковые | F-008 | Sprint 8 | 🔴 Не начато |
| GigaChat возвращает обрезанные ответы | F-005 | Sprint 8-9 | 🟠 Не начато |
| GigaChat fallback до mock | F-006 | Sprint 8-9 | 🟠 Не начато |
| Billing UI показывает immediate success | F-009 | Sprint 9 | 🟠 Не начато |

### Для Production Release

| Блокер | Требует замены | Спринт | Статус |
|--------|---------------|:------:|--------|
| Collections UI без API | F-011, F-012, F-013 | Sprint 9-10 | 🟡 Не начато |
| Offline sync non-functional | F-013 | Sprint 9-10 | 🟡 Не начато |
| Mock feature flags рискуют prod | F-025 | Sprint 8 | 🟢 Не начато |
| Dead code cleanup | F-017, F-018, F-019 | Sprint 10 | 🟢 Не начато |

---

## 5. Оценка усилий по замене (SP)

### Sprint 8 (P0) — 40 SP

| Задача | ID | SP | Зависимости |
|--------|----|:--:|------------|
| Подключить `AIClientFactory` в `diagnosis.py` | F-001, F-003 | 10 | Нет |
| Выбрать SMS-провайдера + интегрировать | F-007 | 8 | Нет |
| Выбрать платёжный шлюз (Yookassa) + интегрировать | F-008 | 12 | Yookassa sandbox |
| MockAIModel → GigaChat (production mode) | F-002 | 10 | GigaChat credentials |

### Sprint 8-9 (P1) — 35 SP

| Задача | ID | SP | Зависимости |
|--------|----|:--:|------------|
| Fix `ProductionAIClient` JSON parsing | F-005 | 8 | Нет |
| Убрать fallback до mock при ошибке GigaChat | F-006 | 5 | Нет |
| iOS Billing → real payment API | F-009 | 5 | Нет |
| MockAIClient.stream() → real streaming | F-010 | 8 | F-005 |

### Sprint 9-10 (P2) — 25 SP

| Задача | ID | SP | Зависимости |
|--------|----|:--:|------------|
| Collections API integration (iOS + Android) | F-011, F-012 | 10 | Нет |
| OfflineSyncWorker рефакторинг | F-013 | 8 | F-011 |
| Login/Onboarding real flow | F-014 | 7 | Нет |

### Sprint 10 (P3) — 8 SP

| Задача | ID | SP | Зависимости |
|--------|----|:--:|------------|
| Чистка dead code | F-017, F-018, F-019 | 3 | Нет |
| Mock flags audit | F-025 | 2 | Нет |
| Dev secrets CI-prevention | F-026 | 3 | Нет |

---

## 6. Критерии приёмки для замены макета

Для каждой замены макета на реальный объект должны быть выполнены:

### Для AI-модулей (F-001 — F-006)
- [ ] Unit-тесты покрывают 90%+ новой логики
- [ ] GigaChat credentials в `.env` переключают mode в `production`
- [ ] Fallback-поведение документируется (что будет при ошибке)
- [ ] Response-structure validation (Pydantic) для GigaChat JSON

### Для SMS/Payment (F-007, F-008)
- [ ] Sandbox-провайдер настроен + интеграция пройдена
- [ ] Webhook-verification работает с реальным签名
- [ ] Error-paths протестированы (таймаут, 4xx/5xx)
- [ ] Rate-limit enforced на production

### Для iOS/Android Billing (F-009)
- [ ] API-вызов к платёжной системе
- [ ] Loading/error states в UI
- [ ] Retry-logic при сетевых ошибках
- [ ] Mock-success удалён из production-кода

### Для UI-заглушек (F-011 — F-028)
- [ ] API-вызовы заменены
- [ ] Mock-data удалены
- [ ] Loading/error states реализованы
- [ ] Tests updated (если были)

---

*Последнее обновление: 2026-11-05 (Session 39 — Mobile Buildable)*
*Следующая актуализация: при каждой замене F-001 — F-028*

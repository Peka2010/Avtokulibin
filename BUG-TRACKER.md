# Bug Tracker — АвтоКулибин

**Дата создания:** 2026-11-09
**Версия:** 1.0
**Owner:** PM Agent (автоматическое заполнение AI Agents)
**Правило:** Все замечания по UX/UI/баг-ам, обнаруженные при тестировании, регистрируются в этом документе как задачи и добавляются в бэклог плана проекта.

> 📎 [📋 Project Index](PROJECT-INDEX.md) — Навигация по всем артефактам проекта

---

## Executive Summary

| Метрика | Значение |
|---------|----------|
| **Total Active Bugs** | **0** |
| **P0 Critical** | **0** |
| **P1 High** | **0** |
| **P2 Medium** | **0** |
| **P3 Low** | **0** |
| **Source** | Manual Testing (Session 58-61) |
| **Assigned Sprint** | Sprint 20 |
| **Sprint 20 Status** | ✅ **COMPLETE** (25 SP used, 1 SP buffer) |
| **Session 61** | ✅ **COMPLETE** — All bugs verified + 5 new features implemented |

---

## 1. Bug Registry — Active

**Нет активных багов. Все исправления выполнены в Sprint 20 и верифицированы в Session 61.**

---

## 2. Resolved Bugs (Session 58-59 → Sprint 20)

| ID | Баг | Исправление | Статус |
|----|-----|-------------|:------:|
| B-BUG-01 | Model field не активируется после выбора марки | `addNewMakeToCatalog()` теперь устанавливает `selectedMake` + `modelInput.disabled = false` + `validateRequiredFields()` | ✅ RESOLVED |
| B-BUG-02 | VIN поле — нет маски ввода | Добавлен `oninput` фильтр: `toUpperCase().replace(/[^A-HJ-NPR-Z0-9]/g,'')` | ✅ RESOLVED |
| B-BUG-03 | Гос. номер — нет маски ввода | Добавлен `oninput` фильтр: `toUpperCase()` | ✅ RESOLVED |
| B-BUG-04 | Save button disabled при заполненной форме | Улучшен селектор кнопки (`button[onclick="saveCar()"]`), добавлена защита от `saveBtn = null` | ✅ RESOLVED |

## 3. UX Improvements (Session 59)

| ID | Замечание | Исправление | Статус |
|----|-----------|-------------|:------:|
| UX-01 | Dropdown марки показывает весь список | Dropdown уже фильтруется по введенным символам (работает) | ✅ VERIFIED |
| UX-02 | Стрелки прокрутки на поле «Пробег» | `type="number"` → `type="text"` + `inputmode="numeric"` + CSS hide spinners | ✅ RESOLVED |
| UX-03 | Пустой экран диагностики — заменить текст на 2 кнопки | Добавлены кнопки «В гараж» + «Добавить Авто» | ✅ RESOLVED |
| BUG-05 | Parts Search — Car ID required error | Graceful fallback: показывается «Выберите автомобиль» вместо ошибки | ✅ RESOLVED |
| BUG-06 | Ошибка «Car ID is required» | Тот же fallback, обработка `isCarIdError` в catch | ✅ RESOLVED |
| BUG-07 | "undefined элементов" в Подборках | `partsCount = collection.parts_count ?? (collection.parts?.length ?? 0)` | ✅ RESOLVED |
| BUG-08 | Кнопка «Создать» не работает | Уже вызывала `openCreateCollection()` — верифицировано | ✅ VERIFIED |
| UX-04 | «Коллекции» → «Подборки» в заголовке | Заголовок изменён на «Подборки» | ✅ RESOLVED |
| BUG-09 | Techcard History «undefined» | `tcId = techcard.id ?? \`tc-${Date.now()}\`` | ✅ RESOLVED |
| BUG-10 | Нет кнопки «Назад» в Техкартах | Добавлена кнопка «Назад» → navigateTo('dashboard') | ✅ RESOLVED |
| BUG-11 | Invalid Date в истории платежей | Проверка `dateRaw` + `isNaN(date.getTime())` → группировка в «Другое» | ✅ RESOLVED |
| UX-05 | Порядок способов оплаты | МИР на первое место, по умолчанию CARD checked | ✅ RESOLVED |
| UX-06 | Apple Pay → SberPay | Текст заменён на «Оплата через SberPay» | ✅ RESOLVED |
| BUG-12 | Profile Save button | Email поле уже есть, saveProfile() уже работает | ✅ VERIFIED |
| BUG-13 | Notifications toggle не двигается | Добавлен `id="notifications-toggle"` + `onchange="toggleNotifications()"` + slider state CSS | ✅ RESOLVED |
| UX-07 | Avatar initials «П» → «ИП» | dev_server mock: `display_name: "Пользователь"` → `"Иван Петров"` | ✅ RESOLVED |
| UX-08 | Anglicisms diagnosis/techcards | Подзаголовок Подборок: «diagnosis и techcards» → «диагностики и техкарты» | ✅ RESOLVED |
| UX-09 | Иконка помощи ⚙️ → 💡 | `supportBtn.textContent = '💡'` | ✅ RESOLVED |

### 🟠 HIGH (Blocks UX / Core Functionality)

| ID | Баг | Экран | Зависимые задачи | Статус | Owner | Спринт | Обновлено |
|----|-----|-------|------------------|:------:|:-----:|:------:|:----------|
| — | — | — | — | — | — | — | — |
| *(Нет HIGH-багов после Sprint 20)* |

### 🟡 MEDIUM (Limits UX / Validation)

| ID | Баг | Экран | Зависимые задачи | Статус | Owner | Спринт | Обновлено |
|----|-----|-------|------------------|:------:|:-----:|:------:|:----------|
| **B-BUG-14** | **Symptom chips — event listeners accumulate on re-entry** — обработчики кликов добавляются через addEventListener() в startDiagnosis() без удаления старых. При повторном выборе автомобиля каждый клик по чипу срабатывает N раз (N = количество вызовов startDiagnosis). | Диагностика → Ввод | FE-21-01 (use removeEventListener или onclick = ) | 🟡 **OPEN** | Frontend | Sprint 21 | **2026-11-11** |
| **B-BUG-15** | **Clarifying questions — submitClarification() is a no-op** — ответ на уточняющий вопрос только логирует в console.log и показывает toast, не отправляет данные в API. Потеря контекста диагноза. | Диагностика → Стриминг/Результат | FE-21-02 (POST /diagnose/{id}/clarify) | 🟡 **OPEN** | Full-Stack | Sprint 21 | **2026-11-11** |
| **B-BUG-16** | **History filter chips — missing data-value on static chips** — chips для status, period, sort в HTML не имеют атрибута data-value (только data-filter). При клике selectFilterChip получит data-value=undefined. Карточный фильтр работает, но сортировка/период могут вести себя некорректно. | История диагностики | FE-21-03 (add data-value="" к статическим чипам) | 🟡 **OPEN** | Frontend | Sprint 21 | **2026-11-11** |
| **B-BUG-19** | **Parts detail — analogs use wrong ID field** — в viewPartDetail() аналоги кликабельны, но передаётся `a.id` вместо `a.part_id`. API требует `GET /parts/{part_id}/analogs`, что сломает переход по аналогам. | Запчасти → Детальная | FE-21-06 (a.part_id → a.id) | 🟡 **OPEN** | Frontend | Sprint 21 | **2026-11-11** |
| **B-BUG-20** | **"Добавить в коллекцию" и "Купить" — нет обработчиков клика** — на экране детальной запчасти 3 кнопки: "Добавить в корзину" (работает), "Добавить в коллекцию" (no-op), "Купить" (no-op). По S-37 нужна навигация в Подборки, по S-60 — переход к оплате. | Запчасти → Детальная | FE-21-07 (addToCollection + navigateTo billing) | 🟡 **OPEN** | Frontend | Sprint 21 | **2026-11-11** |

### 🔵 LOW (Cosmetic / Minor UX)

| ID | Баг | Экран | Зависимые задачи | Статус | Owner | Спринт | Обновлено |
|----|-----|-------|------------------|:------:|:-----:|:------:|:----------|
| **B-BUG-17** | **Car cards in diagnosis start — no image/avatar placeholder** — карточки автомобилей отображаются только с текстом (make, model, year, color). Нет визуального отличия между карточками, нет иконки автомобиля. | Диагностика → Старт | FE-21-04 (добавить SVG placeholder) | 🔵 **OPEN** | Frontend | Sprint 21 | **2026-11-11** |
| **B-BUG-18** | **Diagnosis input — back navigation loses car selection context** — кнопка «Назад» на экране ввода перенаправляет на diagnosis-start, теряя информацию о выбранном автомобиле. Пользователь видит пустой список снова. | Диагностика → Ввод | FE-21-05 (сохранять/carId в AppState) | 🔵 **OPEN** | Frontend | Sprint 21 | **2026-11-11** |
| **B-BUG-21** | **Parts search — category chips (Подвеска/Тормоза…) don't affect search query** — клик по чипу категории просто перезапускает текущий поиск, не фильтруя результаты по категории. Пользователь может ожидать фильтрации. | Запчасти → Поиск | FE-21-08 (category filter logic) | 🔵 **OPEN** | Frontend | Sprint 21 | **2026-11-11** |
| **B-BUG-22** | **Cart item — uses generic car icon, not part image** — карточки товаров в корзине показывают иконку 🚗 (SVG car icon), а не фото запчасти или нейтральную иконку детали. | Корзина | FE-21-09 (заменить на gear icon) | 🔵 **OPEN** | Frontend | Sprint 21 | **2026-11-11** |
| **B-BUG-23** | **"Добавить в коллекцию" — устаревший термин** — кнопка использует слово "коллекция" вместо "подборка" (согласовано в User-Scenarios-Web.md v2.1). | Запчасти → Детальная | FE-21-10 (переименовать в "Подборка") | 🔵 **OPEN** | Frontend | Sprint 21 | **2026-11-11** |
| **B-BUG-24** | **Collections — outdated terminology "коллекция" in empty state** — текст "Коллекций пока нет" и "Создайте первую коллекцию для организации запчастей" использует слово "коллекция" вместо "подборка". | Подборки → Список | FE-21-11 (коллекций→подборок) | 🔵 **OPEN** | Frontend | Sprint 21 | **2026-11-11** |
| **B-BUG-25** | **Payment Result — no receipt/order number displayed** — после оплаты нет номера заказа/чека, только сумма, метод и дата. Пользователь не может идентифицировать платёж в будущем. | Оплата → Результат | FE-21-12 (добавить order_id) | 🔵 **OPEN** | Full-Stack | Sprint 21 | **2026-11-11** |
| **B-BUG-34** | **Техкарты — error banner виден вместо empty state, нет кнопки "Создать"** — ошибка генерации видна постоянно, кнопка "Сгенерировать" непонятна | Техкарты | FE-34-01 (error → empty state + "Создать") | ✅ **FIXED** | Frontend | Sprint 21 | **2026-11-11** |
| **B-BUG-35** | **Набор статусов техкарты избыточен (4 статуса)** — "В ожидании", "В работе", "Завершена", "Отменена" — для прототипа слишком сложно | Техкарты | FE-34-02 (精简 статусов до 2) | ✅ **FIXED** | Frontend | Sprint 21 | **2026-11-11** |
| **B-BUG-36** | **При создании нового авто — дублирование в dashboard-primary + all-cars** | Dashboard | FE-36-01 (filter primary out) | ✅ **FIXED** | Frontend | Sprint 21 | **2026-11-11** |
| **B-BUG-37** | **set-primary — browser confirm() + не сбрасывает is_primary у других** | Car Detail | FE-36-02 (custom modal + fix API) | ✅ **FIXED** | Frontend | Sprint 21 | **2026-11-11** |

---

## 1. Bug Registry — Active (Session 65 — Dashboard Manual Testing 2026-11-13)

### 🟡 MEDIUM (Limits UX / Validation)

| ID | Баг | Экран | Зависимые задачи | Статус | Owner | Спринт | Обновлено |
|----|-----|-------|------------------|:------:|:-----:|:------:|:----------|
| **B-BUG-41** | **Dashboard: missing `engine` field in all car cards** — `engine` (объём двигателя) отсутствует в карточках ВСЕХ автомобилей на Dashboard: (1) Primary car card (`/api/v1/cars` не возвращает `engine`, FE не рендерит), (2) Non-primary cards в "Мой гараж (N)" (тот же API gap). Spec wireframe Экран 0.1 чётко показывает: `Toyota Camry 2020 · 2.5L`. | Dashboard (все секции) | FE-41-01 (add `engine` to mock cars + FE rendering) | 🟡 **OPEN** | Full-Stack | Sprint 22 | **2026-11-13** |
| **B-BUG-42** | **Dashboard "Мой гараж (N)" — no error banner on API failure** — при ошибке `CarsAPI.list()` (line 1785 index.html) только `console.error()`. Пользователь видит пустой блок. Нет retry кнопки, нет визуальной индикации проблемы. | Dashboard → Мой гараж (N) | FE-42-01 (error state UI) | 🟡 **OPEN** | Frontend | Sprint 22 | **2026-11-13** |
| **B-BUG-43** | **Dashboard "Последние Diagnoses" — viewDiagnosis() не открывает конкретный диагноз** — клик на diagnosis в карточке вызывает `navigateTo('diagnosis-history')`, что показывает СПИСОК истории, а НЕ конкретный диагноз. `diagnosisId` логируется но не используется. Экран `diagnosis-result` не принимает ID. | Dashboard → Последние Diagnoses | FE-43-01 (viewDiagnosis → load specific detail) | 🟡 **OPEN** | Frontend | Sprint 22 | **2026-11-13** |

### 🔵 LOW (Cosmetic / Minor UX)

| ID | Баг | Экран | Зависимые задачи | Статус | Owner | Спринт | Обновлено |
|----|-----|-------|------------------|:------:|:-----:|:------:|:----------|
| **B-BUG-44** | **Dashboard "Последние Diagnoses" — confidence color mapping не соответствует traffic-light scheme** — spec wireframe использует 🔴🟡🟢 (красный/жёлтый/зелёный). Реализация: `<0.6` → warning (жёлтый), `0.6-0.8` → primary (синий), `≥0.8` → success (зелёный). Несоответствие: 0.6-0.8 должно быть 🟡 ЖЁЛТЫЙ, но реализовано 🔵 СИНИЙ. | Dashboard → Последние Diagnoses | FE-44-01 (traffic-light colors) | 🔵 **OPEN** | Frontend | Sprint 22 | **2026-11-13** |
| **B-BUG-45** | **Dashboard Primary Car Card — missing section title "🚗 Ваш автомобиль"** — spec wireframe показывает: `🚗 Ваш автомобиль` + `Toyota Camry 2020 · 2.5L`. Реализация: только `Toyota Camry` (без иконки и заголовка секции). | Dashboard → Primary Car | FE-45-01 (add section header) | 🔵 **OPEN** | Frontend | Sprint 22 | **2026-11-13** |
| **B-BUG-46** | **Dashboard Last Diagnoses — section title wording mismatch** — spec: "Последние диагнозы:", реализация: "Последние диагностики". Семантически близко, но не консистентно. | Dashboard → Последние Diagnoses | FE-46-01 (rename title) | 🔵 **OPEN** | Frontend | Sprint 22 | **2026-11-13** |
| **B-BUG-47** | **🔴 CRITICAL: Экран 3.2 Ввод симптомов — реализация полностью НЕ соответствует спецификации** — spec Экран 3.2 (S-21, S-22, S-23) ОПРЕДЕЛЯЕТ два поля: (1) `symptom_tags` — Symptoms (стук, запах, гул, дым), (2) `location_tags` — Location/область (мотор, подвеска, кузов, салон). Механика: динамические теги (Enter/запятая), max 50 символов, автодополнение по словарю. **Фактическая реализация:** статичные чипы (6 hardcoded: "Стучит подвеска", "Свистит ремень"...), одно textarea "Подробное описание". ДВУХ ПОЛЕЙ НЕТ. НЕТ механики добавления тегов. НЕТ отдельных справочников симптомов и локаций. Пользователь не может формировать собственные теги — нет накопления базы знаний. | Экран 3.2 (diagnosis-input) | FE-47-01 (complete rewrite: symptom_tags + location_tags inputs), FE-47-02 (API POST /diagnose: send symptom_tags[] + location_tags[]) | 🟡 **IN PROGRESS** | Full-Stack | Sprint 22 | **2026-11-13** |
| **B-BUG-48** | **🔵 LOW: Экран 3.4 Результат диагностики — кнопки разных размеров на одном экране** — "Уточнить диагноз" (ak-button--secondary, default size), "Подтвердить диагноз" (ak-button--primary, min-width:200px), "Новая диагностика" (ак-кнопка--primary ak-button--sm). Три кнопки на одном экране с разной высотой/шириной. **Решение:** Все кнопки сделать одинакового размера — `ak-button ak-button--sm min-width:200px`. | Экран 3.4 (diagnosis-result) | FE-48-01 (standardize button sizes) | 🔵 **IN PROGRESS** | Frontend | Sprint 22 | **2026-11-13** |

---

## 2. Infrastructure & Performance Bugs

| ID | Баг | Экран | Зависимые задачи | Статус | Owner | Спринт | Обновлено |
|----|-----|-------|------------------|:------:|:-----:|:------:|:----------|
| **B-BUG-49** | **✅ FIXED: Token usage tracking IMPLEMENTED** — TokenLogger middleware deployed. Captures all GigaChat API calls (GigaChatModel, GigaChatClient, ProductionAIClient, RAG). JSONL logging to logs/token-usage.jsonl. Metrics calculated by calculate-token-metrics.sh. Context vars for tagging (task_id, sp, role, agent_name, context). **Enabled via:** `GIGACHAT_LOG_TOKENS=true` environment variable. | Все | N/A (middleware deployed) | ✅ **FIXED** | Architect/DevOps | Sprint 22 | **2026-11-19** |
| **B-BUG-50** | **🔵 LOW: Navigation labels show hyperlink tooltip on hover — click works only on text, not on full button area** — nav items use `<a href="#">` elements. Browser shows hyperlink tooltip on hover and cursor is only pointer on text. Clicking on icon or empty area does nothing. **Expected:** Full button area (icon + text) is clickable, no hyperlink tooltip. **Fix:** Replace `<a href="#">` with `<button>` elements, add `cursor: pointer` to `.app-bottom-nav__item`. | Навигация (bottom tabs) | FE-50-01 (replace `<a>` with `<button>`, add cursor: pointer) | 🔵 **IN PROGRESS** | Frontend | Sprint 22 | **2026-11-19** |
| **B-BUG-51** | **🔵 LOW: Excessive spacing between symptom/location labels and input fields** — Between the label "Симптомы" (or "Область проявления") and the actual input field for the dictionary there is a large gap (~24px+). The gap is caused by: (1) label `margin-bottom:8px`, (2) container for selected tags with `padding:8px` + `min-height:40px`, (3) `margin-top:8px` on input wrapper. **Expected:** Consistent spacing matching design system. Label should be closer to its associated input, with selected tags below as a separate visual group. | Диагностика → Ввод (Симптомы, Области) | FE-51-01 (reduce label→input spacing, refactor tag container + input layout) | 🔵 **IN PROGRESS** | Frontend | Sprint 22 | **2026-11-19** |
| **B-BUG-52** | **🟡 MEDIUM: Dictionary dropdown labels are ambiguous — users cannot see which header belongs to which input** — The dropdown panels show "Справочник симптомов" / "Справочник областей" as inner headers, but these are hidden until the dropdown opens. The main labels ("Симптомы", "Область проявления") are at the top but users can't associate them with the dropdown content. **Expected:** Each input field should have a clear inline label or placeholder indicating which dictionary it belongs to (e.g., "Введите симптом или выберите из справочника..."). | Диагностика → Ввод (Симптомы, Области) | FE-52-01 (add contextual labels/placeholders to inputs, or add visible dictionary headers above each input) | 🔵 **IN PROGRESS** | Frontend | Sprint 22 | **2026-11-19** |
| **B-BUG-53** | **🟡 MEDIUM: Dropdown doesn't open on input focus — user must click arrow button** — Clicking/focusing on the input field does NOT trigger dropdown to open. Only the arrow button on the right opens the dropdown via `toggleDropdown()`. **Expected:** Focusing the input should open the dropdown list, matching standard UX patterns for autocomplete/combobox components. **Fix:** Add `onfocus="toggleDropdown('symptoms')"` and `onfocus="toggleDropdown('locations')"` to respective inputs. | Диагностика → Ввод (Симптомы, Области) | FE-53-01 (add onfocus handlers to symptom/location inputs) | 🔵 **IN PROGRESS** | Frontend | Sprint 22 | **2026-11-19** |

---

## 2. Resolved Bugs (Session 65 — Dashboard Manual Testing 2026-11-13)

| ID | Описание | Статус |
|----|----------|:------:|
| **DASHBOARD-01** | Quick Actions — все 3 кнопки работают корректно (navigation, icons, labels) | ✅ VERIFIED |
| **DASHBOARD-02** | Primary car card — click handler + delete button (stopPropagation) работают | ✅ VERIFIED |
| **DASHBOARD-03** | Empty states — "нет автомобилей" + "нет диагнозов" работают | ✅ VERIFIED |
| **DASHBOARD-04** | Route mapping — diagnosis-start, collections, techcards все навигации корректны | ✅ VERIFIED |
| **DASHBOARD-05** | Sprint 20 fix B-BUG-36 — primary car дублирование в "Мой гараж" исправлено | ✅ VERIFIED |

---

## 2. Resolved Bugs (Historical)

| ID | Баг | Решён в | Дата | Решение |
|----|-----|---------|:----:|---------|
| — | — | — | — | Нет завершённых багов пока |

---

## 3. Dependencies & Impact Analysis

### B-BUG-01: Model field not activating

**Impact:** Пользователь не может выбрать модель, форма невалидна,_save_ не активен.

**Root Cause:** JavaScript обработчик `handleDropdownSelect()` вызывается при клике на dropdown, но событие `input` на поле модели не триггерит `disabled` снятие.

**Fix Plan:**
- Проверить `initModelAutocomplete()` — disabled устанавливается на true при инициализации
- Убедиться, что `handleDropdownSelect('make')` вызывает `modelInput.disabled = false`
- Добавить event listener на `car-make-input` для автоматического снятия disabled

**SP Estimate:** 2

### B-BUG-02: VIN field no mask

**Impact:** Пользователь может ввести невалидный VIN, что приведёт к ошибкам валидации на бэкенде.

**Fix Plan:**
- Добавить regex валидацию: `/^[A-HJ-NPR-Z0-9]{17}$/`
- Ограничить maxlength="17"
- Добавить подсказку с примером формата
- Включить событие `oninput` для фильтрации допустимых символов

**SP Estimate:** 1

### B-BUG-03: License plate no mask

**Impact:** Пользователь может ввести случайный текст вместо формата гос. номера.

**Fix Plan:**
- Добавить mask: `[А-Я]{1}\d{3}[А-Я]{2}\d{2}` (упрощённо для RU)
- Использовать `pattern="[А-ЯA-Z]\d{3}[А-ЯA-Z]{2}\d{2}"` для HTML5 валидации
- Добавить placeholder "А123БВ77" (уже есть)
- Добавить `oninput` обработчик для автоматического uppercase

**SP Estimate:** 1

### B-BUG-04: Save button validation broken

**Impact:** Save disabled при пустой модели, хотя модель может быть введена вручную.

**Root Cause:** `validateRequiredFields()` проверяет `model.length >= 2`, но disabled устанавливается на основе валидации, которая не обновляется при ручном вводе.

**Fix Plan:**
- Синхронизировать валидацию между `validateRequiredFields()` и disabled state кнопки
- Добавить debounce на валидацию (300ms)
- Обновить disable logic для handle модели вручную (не только из dropdown)

**SP Estimate:** 2 (combined with B-BUG-01)

---

## 4. Sprint 20 Buffer Plan (26 SP)

| Задача | ID | SP | Описание |
|--------|-----|:--:|----------|
| Fix model field enabling + validation | FE-BUG-01 | 2 | B-BUG-01 + B-BUG-04 |
| Add VIN mask/validator | FE-BUG-02 | 1 | B-BUG-02 |
| Add license plate mask | FE-BUG-03 | 1 | B-BUG-03 |
| **Итого** | | **4 SP** | |

**Остаток Sprint 20:** 22 SP (free buffer для новых багов/фич)

---

## 5. Bug Tracking Rule (NEW)

### Правила регистрации и обработки багов

**RULE-BUG-01: Mandatory Bug Registration**
> Все замечания по UX/UI/баг-ам, обнаруженные при ручном или автоматическом тестировании, должны быть зарегистрированы в `BUG-TRACKER.md` в течение 1 часа с момента обнаружения.

**RULE-BUG-02: Priority Classification**
> Каждый баг должен быть классифицирован:
> - **P0 Critical** — блокирует MVP, падение системы, потеря данных
> - **P1 High** — блокирует UX, основная функциональность неработает
> - **P2 Medium** — ограничение UX, можно работать с workaround
> - **P3 Low** — cosmetic, minor UX improvements

**RULE-BUG-03: Sprint Assignment**
> Баги P0/P1 назначаются в ближайший спринт (или создаётся emergency sprint).
> Баги P2/P3 назначаются в Sprint 20+ (buffer) или в плановой спринт.

**RULE-BUG-04: Root Cause Analysis**
> Каждый баг должен содержать:
> - Описание
> - Ожидаемое поведение
> - Фактическое поведение
> - Root Cause (причина, если известна)
> - Fix Plan (план исправления)
> - SP Estimate

**RULE-BUG-05: Status Transitions**
> Статусы: OPEN → IN PROGRESS → IN REVIEW → RESOLVED → VERIFIED

**RULE-BUG-06: No "Fix Later" Without PO Approval**
> Баги не могут быть отложены "на потом" без подтверждения Product Owner.

---

## 6. File Index

| Документ | Путь | Связь |
|----------|------|-------|
| **Этот документ** | `BUG-TRACKER.md` | Centralized bug registry |
| **Checkpoint** | `DEV-CHECKPOINT.md` | Sprint status, Session tracking |
| **Implementation Plan** | `SPRINT-IMPLEMENTATION-PLAN.md` | Sprint 17-19 plan, Sprint 20 buffer |
| **Blockers** | `BLOCKERS-AND-CRITICAL-PATHS.md` | Architecture/infra blockers |

---

**Дата создания:** 2026-11-09
**Автор:** QA Automation (AI)
**Статус:** ⏳ 4 active bugs, Sprint 20 buffer plan created
**Следующий шаг:** Добавить B-BUG-01..B-BUG-04 в бэклог Sprint 20, назначить Frontend Developer

## 4. Session 61 — Web Manual Testing & UX Fixes (2026-11-10)

### Verified Fixes (Sprint 20)

| ID | Исправление | Статус | Примечание |
|----|-------------|:------:|------------|
| FE-20-01 | Модель разблокируется после марки | ✅ VERIFIED | Исправлен `activeDropdown === 'make'` → `'car-make'` |
| FE-20-02 | Пробег — маска только цифры | ✅ VERIFIED | Добавлен `oninput` фильтр |
| FE-20-03 | VIN — маска только латиница+цифры | ✅ VERIFIED | Уже работала, проверена |
| FE-20-04 | Гос. номер — uppercase | ✅ VERIFIED | Уже работала, проверена |
| — | Год разблокирует "Сохранить" | ✅ VERIFIED | `type="number"` → `type="text"` + маска + валидация |
| — | Save button активна при заполнении | ✅ VERIFIED | Красная рамка на неверных полях |

### Implemented Features (Session 61)

| Фича | Описание | Статус |
|------|----------|:------:|
| 🚗 Car Detail Screen | Новый экран `screen-car-detail` с полной информацией | ✅ DONE |
| 📊 Dashboard All-Cars | Секция "Мой гараж (N)" со списком всех авто | ✅ DONE |
| ✏️ Inline Car Editing | Toggle view/edit на деталях авто | ✅ DONE |
| 🔢 Model Count Display | `(5 моделей)` + collapsible list | ✅ DONE |
| 👆 Car Click Handler | Клик → открытие деталей + `_selectedCarId` | ✅ DONE |

### Backend Fixes

| Файл | Изменение | Статус |
|------|-----------|:------:|
| `dev_server.py` | Auto `is_primary` на первом авто | ✅ DONE |
| `api-cars.js` | `list()` парсит `{ items }` | ✅ DONE |

### Git Commits

| Commit | Message |
|--------|---------|
| `cd7f5f4` | `fix(backend): Sprint 20 bug fixes — model unlock, validation, API parsing` |
| `855c27f` | `feat(web): car detail screen with inline editing + dashboard all-cars list` |

---

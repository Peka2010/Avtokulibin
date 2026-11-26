# Manual Test 01 — Dashboard: Quick Actions Block

**Дата:** 2026-11-13
**Тестировщик:** AI Agent (Code Review + Specification Analysis)
**Экран:** 0.1 (Dashboard / Главный экран)
**Секция:** Quick Actions (Быстрые действия)
**Спецификация:** `Fazy/1-Design/Screen-Forms-Specification.md` § Экран 0.1

---

## 1. Спецификация (expected behavior)

### Wireframe (из spec, Экран 0.1)
```
┌─────────────────────────────────────────┐
│  Быстрые действия:                       │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🔧 Начать диагностику              │  │  <-- Экран 3.1
│  └────────────────────────────────────┘  │
│  ┌────────────────────────────────────┐  │
│  │  📦 Подборки                        │  │  <-- Экран 5.1
│  └────────────────────────────────────┘  │
│  ┌────────────────────────────────────┐  │
│  │  📋 Техкарты                        │  │  <-- Экран 8.2
│  └────────────────────────────────────┘  │
└─────────────────────────────────────────┘
```

### Требуемое поведение
| # | Кнопка | Иконка | Навигация | Target Screen |
|---|--------|--------|-----------|---------------|
| 1 | Начать диагностику | 🔧 | `navigateTo('diagnosis-start')` | Экран 3.1 |
| 2 | Подборки | 📦 | `navigateTo('collections')` | Экран 5.1 |
| 3 | Техкарты | 📋 | `navigateTo('techcards')` | Экран 8.2 |

### Layout
- Контейнер: `flex`, `gap: 12px`, `flex-wrap: wrap`
- Каждая кнопка: `flex: 1`, `min-width: 180px`
- Первая кнопка: `ak-button--primary` (синяя)
- Остальные: `ak-button--secondary` (серая)

---

## 2. Реализация (actual code)

### HTML container (index.html:182-184)
```html
<div id="dashboard-quick-actions" style="margin-bottom:32px; display:flex; gap:12px; flex-wrap:wrap;">
```

### Render function (index.html:2048-2060)
```javascript
quickActionsEl.innerHTML = `
  <button class="ak-button ak-button--primary" onclick="navigateTo('diagnosis-start')" style="flex:1; min-width:180px;">
    🔧 Начать диагностику
  </button>
  <button class="ak-button ak-button--secondary" onclick="navigateTo('collections')" style="flex:1; min-width:180px;">
    📦 Подборки
  </button>
  <button class="ak-button ak-button--secondary" onclick="navigateTo('techcards')" style="flex:1; min-width:180px;">
    📋 Техкарты
  </button>
`;
```

### Route mapping (index.html:1456-1469)
```javascript
const ScreenMap = {
  'diagnosis-start': 'screen-diagnosis-start',
  'collections': 'screen-collections',
  'techcards': 'screen-techcards',
};
```

---

## 3. Результаты проверки

### 3.1 Icon & Label Match ✅ PASS

| Ожидалось | Получено | Статус |
|-----------|----------|:------:|
| 🔧 Начать диагностику | 🔧 Начать диагностику | ✅ |
| 📦 Подборки | 📦 Подборки | ✅ |
| 📋 Техкарты | 📋 Техкарты | ✅ |

### 3.2 Route Mapping ✅ PASS

| Кнопка | Route | Screen ID | Screen exists | Статус |
|--------|-------|-----------|:-------------:|:------:|
| Начать диагностику | `diagnosis-start` | `screen-diagnosis-start` | ✅ | ✅ |
| Подборки | `collections` | `screen-collections` | ✅ | ✅ |
| Техкарты | `techcards` | `screen-techcards` | ✅ | ✅ |

### 3.3 Navigation Logic ✅ PASS

All three buttons use `navigateTo()` which:
1. Hides all `.screen` elements
2. Removes `.hidden` from target screen
3. Updates `AppState.currentRoute`
4. Updates sidebar active state

**Status: Working as designed.**

### 3.4 Layout / Styling ✅ PASS

| Parameter | Spec | Actual | Статус |
|-----------|------|--------|:------:|
| Container display | `flex` | `flex` | ✅ |
| Container gap | `12px` | `12px` | ✅ |
| Container wrap | `flex-wrap` | `flex-wrap` | ✅ |
| Button flex | `flex: 1` | `flex: 1` | ✅ |
| Button min-width | `180px` | `180px` | ✅ |
| Primary button | 1st | `ak-button--primary` (1st) | ✅ |
| Secondary buttons | 2-3 | `ak-button--secondary` (2nd, 3rd) | ✅ |

### 3.5 Quick Actions Visibility (no car) ⚠️ INFORMATIONAL

When `primary_car` is `null`, `renderDashboard()` still renders all 3 quick actions. The "Start Diagnosis" button navigates to `diagnosis-start` which requires car selection.

**Impact:** Low — users can still navigate to Collections and Techcards. Diagnosis requires manual car selection, but this is already documented as design gap R-01.

**Status: No action required.**

---

## 4. Найденные issues

### M-01: Нет явного разграничения секций (Quick Actions vs Last Diagnoses)
**Severity:** Low
**Description:** В спецификации wireframe есть визуальные разделители `───────────────────────────` между секциями:
```
  ──────────────────────────────────
  Быстрые действия:
  ...
  ──────────────────────────────────
  Последние диагнозы:
```
В реализации эти разделители отсутствуют. Секции идут просто одна за другой с `margin-bottom: 32px`.

**Recommendation:** Добавить CSS-класс `.section-divider` с `height: 1px; background: var(--ak-border-color); margin: 24px 0;` между `dashboard-quick-actions` и `dashboard-last-diagnoses`, ИЛИ между каждой секцией.

**Решено?** ❌ НЕТ — Low severity, non-blocking.

### M-02: Quick actions не адаптируются к состоянию API
**Severity:** Low
**Description:** Кнопки всегда интерактивны, даже если API недоступен (error state в `loadDashboard()`). Нет disabled-состояния для кнопок при ошибке загрузки dashboard.

**Recommendation:** Добавить флаг `dashboardError` и `disabled` на кнопки при ошибке API.

**Решено?** ❌ НЕТ — Low severity, non-blocking.

---

## 5. Итог

| Категория | Результат |
|-----------|:---------:|
| Icons & Labels | ✅ 3/3 match |
| Route mapping | ✅ 3/3 correct |
| Navigation | ✅ Working |
| Layout / Styling | ✅ Matches spec |
| Edge cases | ⚠️ Info (no car, API error) |
| **ИТОГО** | **✅ PASS (2 blockers: 0, warnings: 2 informational)** |

---

## 6. Следующий шаг

Перейти к тестированию блока **"Мой гараж (N)"** — список всех автомобилей на Dashboard (секция под быстрыми действиями).

**Файл для ручного теста:** `src/web/index.html` → `#dashboard-all-cars`

---

*Generated: 2026-11-13*

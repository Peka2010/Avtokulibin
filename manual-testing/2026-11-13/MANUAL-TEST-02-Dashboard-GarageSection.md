# Manual Test 02 — Dashboard: Мой гараж (N) Block

**Дата:** 2026-11-13
**Тестировщик:** AI Agent (Code Review + Specification Analysis)
**Экран:** 0.1 (Dashboard / Главный экран)
**Секция:** "Мой гараж (N)" — список всех автомобилей
**Спецификация:** `Fazy/1-Design/Screen-Forms-Specification.md` § Экран 2.1 (связан) + Wireframe Экран 0.1

---

## 1. Спецификация (expected behavior)

### Wireframe (из spec, Экран 0.1)
```
┌─────────────────────────────────────────┐
│  ──────────────────────────────────     │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🚗  Toyota Camry                  │  │
│  │      2020 · 2.5L                   │  │
│  │      Гос: 001ААР799                │  │
│  │      Основная · 3 диагностики       │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🚗  Honda CR-V                    │  │
│  │      2018 · 1.5T                   │  │
│  │      Гос: 777ВВВ123                │  │
│  │      1 диагностика                 │  │
│  └────────────────────────────────────┘  │
│                                          │
└─────────────────────────────────────────┘
```

### Требуемые поля карточки
| Поле | Тип | Описание |
|------|-----|----------|
| `make` | string | Марка |
| `model` | string | Модель |
| `year` | number | Год |
| `engine` | string? | Объём двигателя (опц.) |
| `plate` | string | Гос. номер |
| `is_primary` | boolean | Флаг основного |
| `diagnosis_count` | number | Количество диагнозов |
| `mileage` | number | Пробег |

### Механика
- Карточка кликабельна → навигация на `screen-car-detail` (режим просмотра)
- Свайп-удаление (Swipe-to-Delete) — для экранов гаража (не для Dashboard)

---

## 2. Реализация (actual code)

### Render function (index.html:1753-1786)
```javascript
async function renderAllCarsOnDashboard(container, primaryCarId = null) {
  try {
    const cars = await CarsAPI.list();
    if (!cars || cars.length === 0) {
      container.innerHTML = '';
      return;
    }
    container.innerHTML = `
      <h3 style="margin-bottom:12px; font-size:16px;">Мой гараж (${cars.length})</h3>
      <div class="grid--cars" style="display:grid; grid-template-columns:repeat(auto-fill, minmax(280px, 1fr)); gap:16px;"></div>
    `;
    const grid = container.querySelector('.grid--cars');
    // Filter out primary car — already shown in dashboard-primary-car section
    const nonPrimaryCars = cars.filter(c => c.car_id !== primaryCarId);
    nonPrimaryCars.forEach(car => {
      const card = document.createElement('div');
      card.className = 'ak-card ak-card--interactive';
      card.style.borderLeft = '4px solid var(--ak-border-color)';
      card.style.cursor = 'pointer';
      card.onclick = function() { viewCar(car.car_id); };
      card.innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:start; margin-bottom:8px;">
          <h4 style="margin:0;">${car.make || 'Авто'} ${car.model || ''}</h4>
          <span class="ak-badge ak-badge--secondary">Не основной</span>
        </div>
        <p class="body-small" style="color:var(--ak-text-secondary); margin:0;">
          ${car.year || '???'} • ${car.plate ? car.plate : '—'}
        </p>
        ${car.mileage ? `<p class="body-small" style="color:var(--ak-text-hint); margin:4px 0 0;">${car.mileage.toLocaleString('ru-RU')} км</p>` : ''}
      `;
      grid.appendChild(card);
    });
  } catch (err) {
    console.error('[Dashboard] Failed to load cars for all-cars section:', err);
  }
}
```

### Container (index.html:178-179)
```html
<div id="dashboard-all-cars" style="margin-bottom:32px;">
```

---

## 3. Результаты проверки

### 3.1 Header & Title ✅ PASS

| Parameter | Spec | Actual | Статус |
|-----------|------|--------|:------:|
| Title | "Мой гараж (N)" | "Мой гараж (${cars.length})" | ✅ |
| Count sync | N = total cars | cars.length from API | ✅ |

### 3.2 Card Fields ❌ FAIL — Missing fields

| Поле | Ожидается | Получено | Статус |
|------|-----------|----------|:------:|
| `make` + `model` | ✅ Toyota Camry | ✅ `${car.make} ${car.model}` | ✅ |
| `year` | ✅ 2020 | ✅ `${car.year}` | ✅ |
| `engine` (объём) | ✅ 2.5L | ❌ **Отсутствует** | ❌ |
| `plate` | ✅ 001ААР799 | ✅ `${car.plate}` | ✅ |
| `is_primary` | ✅ "Основная" | ✅ "Не основной" badge | ✅ |
| `diagnosis_count` | ✅ "3 диагностики" | ❌ **Отсутствует** | ❌ |
| `mileage` | ✅ пробег | ✅ `${car.mileage} км` | ✅ |

### 3.3 Card Interaction ⚠️ PARTIAL

| Механика | Spec | Actual | Статус |
|----------|------|--------|:------:|
| Карточка кликабельна | Да → карточка | ✅ `onclick = viewCar(car.car_id)` | ✅ |
| Навигация | `screen-car-detail` (просмотр) | ✅ `viewCar()` → `navigateTo('car-detail')` | ✅ |
| Swipe-to-Delete | Да (для удаления) | ❌ **Отсутствует** | ❌ |
| Inline editing | Да (при тапе на карточку) | ✅ `viewCar()` → `renderCarDetail()` с toggle edit | ✅ |

### 3.4 Error Handling ❌ FAIL

| Сценарий | Ожидалось | Получено | Статус |
|----------|-----------|----------|:------:|
| API error (cars endpoint) | Error banner + retry button | ❌ **Только console.error** | ❌ |
| Empty cars (length = 0) | Section hidden | ✅ `container.innerHTML = ''` | ✅ |
| API error (dashboard) | Error message visible | ✅ Error banner | ✅ |

### 3.5 Visual Styling ✅ PASS

| Parameter | Spec | Actual | Статус |
|-----------|------|--------|:------:|
| Card style | `ak-card ak-card--interactive` | ✅ | ✅ |
| Left border | Цвет для primary | `4px solid var(--ak-border-color)` | ✅ |
| Grid layout | `auto-fill, minmax(280px, 1fr)` | ✅ | ✅ |
| Gap | `16px` | ✅ | ✅ |

---

## 4. Найденные issues

### G-01: Отсутствуют поля `engine` и `diagnosis_count` в карточке
**Severity:** **Medium**
**Spec violation:** Wireframe Экран 0.1 чётко показывает:
```
│  │      2020 · 2.5L                   │  │
│  │      Основная · 3 диагностики       │  │
```

**Текущая реализация:**
```
Toyota Camry                    Не основной
2020 · AHK123
45 230 км  (опционально)
```

**Проблема:**
- `engine` (объём двигателя) — поле `engine` из API ответа есть, но не рендерится
- `diagnosis_count` — **API не возвращает это поле**. `GET /cars` возвращает `{car_id, user_id, make, model, year, color, plate, mileage, is_primary}`, но НЕ `diagnosis_count`

**Recommendation:**
1. **API:** Добавить `diagnosis_count` в response `GET /api/v1/cars` (нужноJOIN к таблице diagnosis или count подзапрос)
2. **FE:** Добавить `engine` в card rendering: `${car.engine ? car.engine + ' · ' : ''}`
3. **FE:** Заглушка для diagnosis_count — можно считать через `GET /diagnose/history` фильтруя по `car_id`

**Решено?** ❌ НЕТ

### G-02: Нет error banner при ошибке загрузки cars
**Severity:** **Medium**

При ошибке API `CarsAPI.list()` (line 1785) — только `console.error()`. Пользователь видит пустой блок "Мой гараж (N)".

**Recommendation:** Добавить error banner:
```javascript
container.innerHTML = `
  <div style="text-align:center; padding:20px; color:var(--ak-error);">
    <p>Не удалось загрузить список авто</p>
    <button class="ak-button ak-button--secondary" style="margin-top:8px;" onclick="renderAllCarsOnDashboard(document.getElementById('dashboard-all-cars'), '${primaryCarId}')">Повторить</button>
  </div>
`;
```

**Решено?** ❌ НЕТ

### G-03: Нет визуального разделителя между секциями
**Severity:** **Low**

Wireframe показывает разделитель `───────────────────────────`:
```
  [Quick Actions]
  ──────────────────────────────────
  [Мой гараж (N)]
```

В реализации — только `margin-bottom: 32px` без линии.

**Решено?** ❌ НЕТ — Low severity, non-blocking.

### G-04: `viewCar()` устанавливает `_isEditing = false` принудительно
**Severity:** **Low**

```javascript
function viewCar(carId) {
  _currentCarId = carId;
  _isEditing = false;  // Всегда false при входе
  ...
  renderCarDetail(car);  // renderCarDetail(car) проверяет _isEditing для режима просмотра
}
```

Это корректно — `viewCar()` должен открывать режим просмотра, а не редактирования. Edit-режим переключается отдельно (кнопка "Изменить" в карточке).

**Решено?** ✅ Да — это корректное поведение.

### G-05: Primary car не показан в "Мой гараж (N)" — фильтруется
**Severity:** **Info**

```javascript
const nonPrimaryCars = cars.filter(c => c.car_id !== primaryCarId);
```

Это корректно — primary car показан выше в секции `dashboard-primary-car`. Фильтрация предотвращает дублирование.

**Известный баг (Sprint 20):** B-BUG-36 — primary car дублировался в "Мой гараж" до фикса Sprint 20. Сейчас исправлено.

**Решено?** ✅ Да — исправлено в Sprint 20.

---

## 5. API-контракт (cars list response)

### GET /api/v1/cars — текущий ответ dev server
```json
{
  "items": [
    {
      "car_id": "uuid",
      "user_id": "user-1",
      "make": "Toyota",
      "model": "Camry",
      "year": 2020,
      "color": "Белый",
      "plate": "AHK123",
      "mileage": 45230,
      "is_primary": true
    }
  ],
  "total": 3,
  "page": 1,
  "page_size": 50
}
```

### Missing fields per spec
| Поле | В spec | В API | Статус |
|------|--------|:-----:|:------:|
| `engine` | ✅ "2.5L" | ❌ | ❌ |
| `diagnosis_count` | ✅ "3 диагностики" | ❌ | ❌ |
| `created_at` | ✅ дата создания | ❌ | ❌ |

---

## 6. Итог

| Категория | Результат |
|-----------|:---------:|
| Header & Title | ✅ 100% |
| Card Fields | ⚠️ 5/7 (missing engine + diagnosis_count) |
| Card Interaction | ✅ Navigation, ❌ Swipe-to-delete |
| Error Handling | ❌ No error banner |
| Visual Styling | ✅ Matches spec |
| **ИТОГО** | **❌ FAIL (2 medium: G-01, G-02)** |

---

## 7. Следующий шаг

Перейти к тестированию блока **"Последние диагнозы"** — секция под "Мой гараж (N)".

**Файл для ручного теста:** `src/web/index.html` → `#dashboard-last-diagnoses` + `renderDashboard()` (line ~2062)

---

*Generated: 2026-11-13*

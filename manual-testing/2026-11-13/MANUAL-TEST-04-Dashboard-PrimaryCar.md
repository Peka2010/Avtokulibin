# Manual Test 04 — Dashboard: Primary Car Card (Ваш автомобиль)

**Дата:** 2026-11-13
**Тестировщик:** AI Agent (Code Review + Specification Analysis)
**Экран:** 0.1 (Dashboard / Главный экран)
**Секция:** Primary car card — "Ваш автомобиль"
**Спецификация:** `Fazy/1-Design/Screen-Forms-Specification.md` § Экран 0.1

---

## 1. Спецификация (expected behavior)

### Wireframe (из spec, Экран 0.1)
```
│  ┌────────────────────────────────────┐  │
│  │  🚗  Ваш автомобиль                │  │
│  │  Toyota Camry 2020 · 2.5L         │  │
│  │  Гос: 001ААР799 · Основная          │  │
│  └────────────────────────────────────┘  │
```

### Требуемые поля
| Поле | Тип | Описание |
|------|-----|----------|
| `title` | string | "Ваш автомобиль" |
| `make` + `model` | string | Марка + Модель |
| `year` | number | Год |
| `engine` | string? | Объём двигателя (опц.) |
| `color` | string | Цвет |
| `plate` | string | Гос. номер |
| `is_primary` | boolean | Бейдж "Основная"/"Основной" |
| `mileage` | number? | Пробег (опц.) |

### Механика
- Клик на карточку → `viewCar(car_id)` → **Экран 2.3 (Детали автомобиля)**
- Кнопка "Удалить" (🗑) → `showDeleteCarConfirm(car_id, isPrimary=true)` → модалка подтверждения

---

## 2. Реализация (actual code)

### Render logic (index.html:2021-2039)
```javascript
const car = data.primary_car;
if (car) {
  primaryCarEl.innerHTML = `
    <div class="ak-card" style="display:flex; justify-content:space-between; align-items:center; cursor:pointer;" onclick="viewCar('${car.car_id || car.id}')">
      <div>
        <div style="display:flex; align-items:center; gap:8px; margin-bottom:4px;">
          <h2 style="margin:0;">${car.make} ${car.model}</h2>
          <span class="ak-badge ak-badge--primary">Основной</span>
        </div>
        <p class="body-medium" style="color:var(--ak-text-secondary); margin:0;">
          ${car.year} • ${car.color || 'Цвет не указан'} • ${car.plate || 'Гос. номер не указан'}
        </p>
        ${car.mileage ? `<p class="body-small" style="color:var(--ak-text-hint); margin-top:4px;">Пробег: ${car.mileage.toLocaleString('ru-RU')} км</p>` : ''}
      </div>
      <button class="ak-button ak-button--danger ak-button--sm" onclick="event.stopPropagation(); showDeleteCarConfirm('${car.car_id || car.id}', true)" title="Удалить автомобиль">🗑</button>
    </div>
  `;
} else {
  // Empty state
  primaryCarEl.innerHTML = `
    <div class="ak-card" style="text-align:center; padding:24px;">
      <p class="body-medium">У вас нет автомобилей</p>
      <button class="ak-button ak-button--primary" style="margin-top:12px;" onclick="navigateTo('garage-add')">Добавить авто</button>
    </div>
  `;
}
```

---

## 3. Результаты проверки

### 3.1 Card Fields ✅ PASS (with caveats)

| Поле | Spec | Actual | Статус |
|------|------|--------|:------:|
| `make` + `model` | ✅ Toyota Camry | ✅ `${car.make} ${car.model}` | ✅ |
| `year` | ✅ 2020 | ✅ `${car.year}` | ✅ |
| `engine` | ✅ "2.5L" | ❌ **Отсутствует** | ❌ |
| `color` | ✅ Белый | ✅ `${car.color}` | ✅ |
| `plate` | ✅ 001ААР799 | ✅ `${car.plate}` | ✅ |
| `is_primary` badge | ✅ "Основная" | ✅ "Основной" (муж. род) | ✅ |
| `mileage` | опц. | ✅ `${car.mileage} км` | ✅ |

### 3.2 Interactions ✅ PASS

| Action | Expected | Actual | Статус |
|--------|----------|--------|:------:|
| Клик на карточку | `viewCar(car_id)` | ✅ `onclick="viewCar(...)"` | ✅ |
| Клик на 🗑 | `showDeleteCarConfirm(..., true)` | ✅ `onclick="event.stopPropagation(); showDeleteCarConfirm(...)"` | ✅ |
| Stop propagation | Не вызывать viewCar | ✅ `event.stopPropagation()` | ✅ |

### 3.3 Empty State ✅ PASS

| Сценарий | Expected | Actual | Статус |
|----------|----------|--------|:------:|
| Нет primary car | "У вас нет автомобилей" + "Добавить авто" | ✅ | ✅ |

### 3.4 Section Title ⚠️ PARTIAL

| Spec | Actual | Статус |
|------|--------|:------:|
| "🚗 Ваш автомобиль" | `${car.make} ${car.model}` (без заголовка секции) | ⚠️ |

**Comment:** В spec wireframe есть заголовок секции "🚗 Ваш автомобиль". В реализации — только имя авто. Это упрощение, но не ошибка.

---

## 4. Найденные issues

### P-01: Отсутствует поле `engine` (объём двигателя)
**Severity:** **Medium**

Spec wireframe чётко показывает: `Toyota Camry 2020 · 2.5L`
Реализация: `Toyota Camry` (без объёма)

**Root cause:**
1. **API:** `GET /api/v1/cars` не возвращает `engine` в response
2. **Mock server:** cars list не содержит `engine` поле
3. **FE:** не рендерит `engine` даже если бы он был в response

**Recommendation:**
1. Добавить `engine` в mock cars в `dev_server.py`:
```python
{"car_id": str(uuid.uuid4()), "user_id": "user-1",
 "make": "Toyota", "model": "Camry", "year": 2020,
 "engine": "2.5L", "color": "Белый", "plate": "AHK123", "mileage": 45230,
 "is_primary": True},
```
2. Добавить в FE rendering: `${car.engine ? ' · ' + car.engine : ''}`

**Решено?** ❌ НЕТ

### P-02: Отсутствует заголовок секции "🚗 Ваш автомобиль"
**Severity:** **Low**

Spec wireframe:
```
│  🚗  Ваш автомобиль                │
│  Toyota Camry 2020 · 2.5L         │
```

Реализация:
```
Toyota Camry              [Основной]
2020 · Белый · AHK123
```

Отсутствует:
1. Иконка 🚗
2. Заголовок секции "Ваш автомобиль"

**Recommendation:** Добавить перед h2:
```html
<p style="font-size:0.75rem; color:var(--ak-text-secondary); margin-bottom:4px;">
  🚗 Ваш автомобиль
</p>
```

**Решено?** ❌ НЕТ — Low severity.

---

## 5. Итог

| Категория | Результат |
|-----------|:---------:|
| Card Fields | ⚠️ 6/7 (missing engine) |
| Interactions | ✅ Все работают |
| Empty State | ✅ Correct |
| Section Title | ⚠️ Simplified |
| **ИТОГО** | **❌ FAIL (1 medium: P-01)** |

---

## 6. Сводка всех ручных тестов Dashboard

| Тест | Секция | Result | Issues |
|------|--------|:------:|--------|
| MANUAL-TEST-01 | Quick Actions | ✅ PASS | 2 info |
| MANUAL-TEST-02 | Мой гараж (N) | ❌ FAIL | 2 medium (G-01, G-02) |
| MANUAL-TEST-03 | Последние Diagnoses | ❌ FAIL | 2 medium (D-01, D-02) |
| MANUAL-TEST-04 | Primary Car Card | ❌ FAIL | 1 medium (P-01) |

**Всего:** 4 теста, 5 medium issues, 2 info

---

*Generated: 2026-11-13*

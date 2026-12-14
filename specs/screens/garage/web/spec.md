---
spec: garage-web
version: "1.0.0"
status: approved
owner: Frontend Agent
approved_by: Product Owner
approved_date: "2026-11-13"
last_updated: "2026-11-13"
platform: web
base_spec: "../spec.md"
implementation_status: implemented
implementation_date: "2026-11-10"
file_location: "src/web/index.html"
css_files: ["css/base.css", "css/components.css", "css/design-tokens.css", "css/layout.css"]
js_files: ["js/api.js", "js/api-cars.js"]
related_tests: ["src/web/tests/tests/navigation.spec.ts", "src/web/tests/fixtures/page-objects/dashboard-page.ts"]
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "Web platform spec created"
---

# Garage Screens — Web Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** Web SPA (Vanilla JS + HTML + CSS)

---

## Screen Implementation

### Garage Overview (2.1) — Web Platform

#### HTML Structure

```html
<section id="screen-21" class="screen" data-screen="garage" style="display: none;">
  <div class="header">
    <h1 class="screen-title">Мои автомобили</h1>
    <button class="btn-add-car" onclick="navigateTo('screen-22')" aria-label="Add car">+ Add</button>
  </div>

  <div class="content">
    <!-- Smart search -->
    <div class="search-group">
      <input
        type="text"
        id="car-search"
        class="input-field search-input"
        placeholder="🔍 Поиск автомобиля..."
        oninput="debounceSearch(this.value)"
        debounce="300"
      />
      <p class="search-type-hint" id="search-type-hint"></p>
    </div>

    <!-- Car list -->
    <div class="car-list" id="car-list">
      <!-- Car cards rendered here -->
    </div>

    <!-- Add car card -->
    <div class="add-car-card" onclick="navigateTo('screen-22')" aria-label="Add new car">
      <div class="add-icon">+</div>
      <div class="add-text">Добавить автомобиль</div>
    </div>

    <!-- Support button -->
    <button class="btn-support" onclick="openSupport()" aria-label="Open support menu">&#9881;</button>
  </div>
</section>
```

### Add Car (2.2) — Web Platform

```html
<section id="screen-22" class="screen" data-screen="add-car" style="display: none;">
  <div class="header">
    <button class="btn-back" onclick="goBack()" aria-label="Back">&#8592;</button>
    <h1 class="screen-title">Добавьте автомобиль</h1>
    <button class="btn-done" onclick="submitCar()" disabled id="done-btn">✓ Done</button>
  </div>

  <div class="content">
    <!-- Catalog search -->
    <div class="search-group">
      <input
        type="text"
        id="catalog-search"
        class="input-field search-input"
        placeholder="🔍 Поиск: Toyota Camry 2020"
        oninput="debounceCatalogSearch(this.value)"
        debounce="300"
      />
    </div>

    <!-- Catalog results -->
    <div class="catalog-results" id="catalog-results" style="display: none;"></div>

    <div class="or-divider">─────── ИЛИ ───────</div>

    <!-- Manual form -->
    <form id="add-car-form" onsubmit="return false;">
      <div class="form-group">
        <label class="form-label">Марка:</label>
        <select class="input-field select-field" id="car-make" onchange="loadModels()">
          <option value="">Выберите марку</option>
        </select>
      </div>
      <div class="form-group">
        <label class="form-label">Модель:</label>
        <select class="input-field select-field" id="car-model" onchange="loadYears()">
          <option value="">Выберите модель</option>
        </select>
      </div>
      <div class="form-group">
        <label class="form-label">Год:</label>
        <select class="input-field select-field" id="car-year">
          <option value="">Выберите год</option>
        </select>
      </div>
      <div class="form-group">
        <label class="form-label">VIN (optional):</label>
        <input
          type="text"
          id="car-vin"
          class="input-field"
          placeholder="4T1B__________"
          maxlength="17"
          pattern="[A-HJ-NPR-Z0-9]{17}"
          oninput="validateVin(this.value)"
        />
      </div>
    </form>

    <button class="btn-primary" id="continue-btn" disabled onclick="submitCar()">
      Продолжить
    </button>

    <button class="btn-link" onclick="skipCar()">Пропустить</button>

    <!-- Support button -->
    <button class="btn-support" onclick="openSupport()" aria-label="Open support menu">&#9881;</button>
  </div>
</section>
```

### Car Details (2.3) — Web Platform

```html
<section id="screen-23" class="screen" data-screen="car-details" style="display: none;">
  <div class="header">
    <button class="btn-back" onclick="goBack()" aria-label="Back">&#8592;</button>
    <h1 class="screen-title" id="car-details-title"></h1>
    <button class="btn-edit" onclick="toggleEditMode()">[Edit]</button>
    <button class="btn-more" onclick="showMoreOptions()">[•••]</button>
  </div>

  <div class="content">
    <!-- Car info card -->
    <div class="car-info-card" id="car-info-card">
      <h2 id="car-display-name"></h2>
      <div class="car-details">
        <div class="detail-row"><span class="label">Год:</span> <span id="car-year"></span></div>
        <div class="detail-row"><span class="label">Гос. номер:</span> <span id="car-plate"></span></div>
        <div class="detail-row"><span class="label">VIN:</span> <span id="car-vin" class="masked"></span></div>
      </div>
      <div class="primary-badge" id="primary-badge">Статус: [Основной авто] ✓</div>
    </div>

    <div class="divider"></div>

    <!-- Statistics -->
    <div class="stats-section">
      <h3>📊 Статистика</h3>
      <div id="car-stats"></div>
    </div>

    <div class="divider"></div>

    <!-- Quick actions -->
    <div class="quick-actions vertical">
      <button class="btn-action" onclick="startDiagnosis()">🔧 Начать диагностику</button>
      <button class="btn-action" onclick="navigateTo('screen-82')">📋 История техкарт</button>
      <button class="btn-action" onclick="navigateTo('screen-51')">📦 Заказы</button>
    </div>

    <div class="divider"></div>

    <button class="btn-set-primary" onclick="setPrimary()" id="set-primary-btn">
      Сделать основным
    </button>

    <button class="btn-delete" onclick="confirmDelete()">
      Удалить
    </button>

    <!-- Support button -->
    <button class="btn-support" onclick="openSupport()" aria-label="Open support menu">&#9881;</button>
  </div>
</section>
```

### Delete Confirmation (2.4) — Web Platform

```html
<section id="screen-24" class="screen" data-screen="delete-confirm" style="display: none;">
  <div class="modal-overlay" id="delete-overlay" onclick="closeDeleteModal()"></div>
  <div class="modal delete-modal" onclick="event.stopPropagation()">
    <h3 class="modal-title">Удаление</h3>
    <p id="delete-message">Убрать Toyota Camry 2020 из гаража?</p>
    <p class="delete-hint">Вы потеряете доступ к этому автомобилю.</p>
    <div class="modal-actions">
      <button class="btn-secondary" onclick="closeDeleteModal()">Отмена</button>
      <button class="btn-danger" onclick="executeDelete()">Удалить</button>
    </div>
  </div>
</section>
```

#### CSS Classes

| Element | CSS Class | Styles |
|---------|-----------|--------|
| Car card | `.car-card` | `display: flex; align-items: center; padding: 16px; background: #F9FAFB; border-radius: 8px; margin: 8px 0;` |
| Car card (primary) | `.car-card.primary` | `border-left: 4px solid #1E40AF;` |
| Add car card | `.add-car-card` | `display: flex; align-items: center; justify-content: center; padding: 24px; border: 2px dashed #D1D5DB; border-radius: 8px; cursor: pointer;` |
| Search input | `.search-input` | `width: 100%; padding: 12px 16px; border: 1px solid #D1D5DB; border-radius: 8px; font-size: 16px;` |
| Form group | `.form-group` | `margin-bottom: 16px;` |
| Form label | `.form-label` | `display: block; font-weight: 500; margin-bottom: 4px; color: #374151;` |
| Select field | `.select-field` | `width: 100%; padding: 12px; border: 1px solid #D1D5DB; border-radius: 8px; font-size: 16px;` |
| Modal overlay | `.modal-overlay` | `position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,0.5); z-index: 200;` |
| Modal | `.modal` | `position: fixed; top: 50%; left: 50%; transform: translate(-50%, -50%); background: white; border-radius: 16px; padding: 24px; z-index: 201; max-width: 400px; width: 90%;` |
| Delete button | `.btn-danger` | `background: #EF4444; color: white; border: none; border-radius: 8px; padding: 12px 24px;` |
| Car details | `.car-info-card` | `padding: 16px; background: #F9FAFB; border-radius: 8px; margin: 16px 0;` |
| Detail row | `.detail-row` | `display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid #E5E7EB;` |
| Stats section | `.stats-section` | `padding: 16px 0;` |
| Vertical actions | `.quick-actions.vertical` | `display: flex; flex-direction: column; gap: 8px;` |
| Primary badge | `.primary-badge` | `display: inline-block; padding: 4px 12px; background: #DBEAFE; color: #1E40AF; border-radius: 16px; font-size: 14px;` |
| Delete link | `.btn-delete` | `display: block; width: 100%; padding: 12px; background: none; border: none; color: #EF4444; cursor: pointer; font-size: 16px; text-align: center;` |

#### JavaScript API Client

```javascript
// File: js/api-cars.js

class CarsAPI {
  constructor() {
    this.baseUrl = '/api/v1';
  }

  // Get car list (with optional search)
  async getCarList(query, type) {
    const params = query ? `?q=${encodeURIComponent(query)}&type=${type || 'mixed'}` : '';
    const response = await fetch(`${this.baseUrl}/cars${params}`, {
      method: 'GET',
      headers: { 'Authorization': `Bearer ${auth.getToken()}` }
    });
    return response.json();
  }

  // Create car
  async createCar(make, model, year, vin) {
    const response = await fetch(`${this.baseUrl}/cars`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${auth.getToken()}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ make, model, year, vin: vin || null })
    });
    return response.json();
  }

  // Get single car
  async getCar(carId) {
    const response = await fetch(`${this.baseUrl}/cars/${carId}`, {
      method: 'GET',
      headers: { 'Authorization': `Bearer ${auth.getToken()}` }
    });
    return response.json();
  }

  // Update car
  async updateCar(carId, data) {
    const response = await fetch(`${this.baseUrl}/cars/${carId}`, {
      method: 'PATCH',
      headers: {
        'Authorization': `Bearer ${auth.getToken()}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(data)
    });
    return response.json();
  }

  // Delete car
  async deleteCar(carId, newPrimaryId) {
    const body = newPrimaryId ? { new_primary_id: newPrimaryId } : {};
    const response = await fetch(`${this.baseUrl}/cars/${carId}`, {
      method: 'DELETE',
      headers: {
        'Authorization': `Bearer ${auth.getToken()}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(body)
    });
    return response.json();
  }

  // Set primary car
  async setPrimary(carId) {
    const response = await fetch(`${this.baseUrl}/cars/${carId}/set-primary`, {
      method: 'PATCH',
      headers: { 'Authorization': `Bearer ${auth.getToken()}` }
    });
    return response.json();
  }

  // Catalog search
  async searchCatalog(query) {
    const response = await fetch(`${this.baseUrl}/cars/catalog/search?q=${encodeURIComponent(query)}`, {
      method: 'GET',
      headers: { 'Authorization': `Bearer ${auth.getToken()}` }
    });
    return response.json();
  }
}
```

#### Navigation

| Action | Navigation | Code |
|--------|-----------|------|
| Garage → Add Car | `showScreen('screen-22')` | `document.getElementById('screen-22').style.display = 'block';` |
| Add Car → Garage | `goBack()` → `showScreen('screen-21')` | On success/skip |
| Garage → Car Details | `showScreen('screen-23')` | `document.getElementById('screen-23').style.display = 'block';` |
| Car Details → Delete | `showScreen('screen-24')` | `document.getElementById('screen-24').style.display = 'block';` |
| Car Details → Diagnosis | `showScreen('screen-31')` | `document.getElementById('screen-31').style.display = 'block';` |

#### Accessibility

| Element | ARIA Role | ARIA Label |
|---------|-----------|------------|
| Car card | `role="button"` | "View {car name} details" |
| Search input | `role="searchbox"` | "Search cars" |
| Add car card | `role="button"` | "Add new car" |
| Delete button | `role="button"` | "Delete car" |
| Delete modal | `role="dialog"` | "Confirm car deletion" |
| Support button | `role="button"` | "Open support menu" |
| Form inputs | `role="combobox"` | Contextual labels |

---

## Implementation Checklist

- [x] HTML section with id="screen-21" through "screen-24"
- [x] CSS class mapping (base.css → components.css)
- [x] JS API client methods for all car actions
- [x] Navigation handlers (goBack, showScreen)
- [x] ARIA roles/labels for accessibility
- [x] Error handling (try/catch with error banner)
- [x] Loading states (skeleton cards)
- [x] Support button [⚙️] in header
- [x] Smart search with debouncing (300ms)
- [x] Swipe-to-delete mechanic (simulated via click flow)
- [x] VIN validation (17 chars, regex)
- [x] Mobile responsive (touch targets >= 44px)

---

## Test Coverage

| Test File | Tests | Status |
|-----------|-------|:------:|
| `tests/tests/navigation.spec.ts` | Garage navigation, car list | ✅ |
| `tests/fixtures/page-objects/dashboard-page.ts` | Dashboard car card tap → garage | ✅ |

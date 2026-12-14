---
spec: collections-web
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
js_files: ["js/api.js", "js/collections.js"]
related_tests: ["src/web/tests/tests/collections.spec.ts", "src/web/tests/fixtures/page-objects/collections-page.ts"]
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "Web platform spec created"
---

# Collections Screens — Web Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** Web SPA (Vanilla JS + HTML + CSS)

---

## Screen Implementation

### Collections List (5.1) — Web Platform

#### HTML Structure

```html
<section id="screen-51" class="screen" data-screen="collections-list" style="display: none;">
  <div class="header">
    <button class="btn-back" onclick="goBack()" aria-label="Back">&#8592;</button>
    <button class="btn-new" onclick="goToCreate()" aria-label="New collection">+ New</button>
    <button class="btn-support" onclick="openSupport()" aria-label="Open support menu">&#9881;</button>
  </div>

  <div class="content collections-content">
    <h2 class="screen-title">Мои подборки</h2>

    <!-- Empty state -->
    <div class="empty-state" id="collections-empty" style="display: none;">
      <p>У вас пока нет подборок.</p>
      <button class="btn-primary" onclick="goToCreate()">+ Создать новую подборку</button>
    </div>

    <!-- Collections list -->
    <div class="collections-grid" id="collections-grid">
      <!-- Collection card template -->
      <div class="collection-card" data-collection-id="col-001">
        <div class="card-content">
          <h3 class="card-title">🔧 Тормоза — Toyota Camry 2020</h3>
          <p class="card-meta">4 запчастей · 2 дня назад</p>
        </div>
        <div class="card-actions">
          <button class="btn-card-open" onclick="openCollection('col-001')">Открыть</button>
          <button class="btn-card-delete" onclick="swipeToDelete('col-001')">
            Удалить
          </button>
        </div>
      </div>

      <div class="collection-card" data-collection-id="col-002">
        <div class="card-content">
          <h3 class="card-title">🔧 Подвеска — Honda CR-V 2018</h3>
          <p class="card-meta">7 запчастей · 1 неделю назад</p>
        </div>
        <div class="card-actions">
          <button class="btn-card-open" onclick="openCollection('col-002')">Открыть</button>
          <button class="btn-card-delete" onclick="swipeToDelete('col-002')">
            Удалить
          </button>
        </div>
      </div>
    </div>
  </div>
</section>
```

### Create Collection (5.2) — Web Platform

#### HTML Structure

```html
<section id="screen-52" class="screen" data-screen="create-collection" style="display: none;">
  <div class="header">
    <button class="btn-back" onclick="goBack()" aria-label="Back">&#8592;</button>
  </div>

  <div class="content collections-content">
    <h2 class="screen-title">Новая подборка</h2>

    <!-- Name input -->
    <div class="form-group">
      <label class="form-label" for="collection-name">Название:</label>
      <input
        type="text"
        id="collection-name"
        class="input-field"
        placeholder="Тормоза — Camry 2020"
        maxlength="100"
        value=""
      />
      <p class="form-error" id="name-error" style="display: none;">Введите название подборки</p>
    </div>

    <!-- Car selection -->
    <div class="form-group">
      <label class="form-label">Автомобиль:</label>
      <div class="car-display" id="selected-car">
        Toyota Camry 2020
        <button class="btn-link" onclick="changeCar()">Изменить</button>
      </div>
      <p class="form-error" id="car-error" style="display: none;">Выберите автомобиль</p>
    </div>

    <!-- Parts from diagnosis -->
    <div class="form-group">
      <label class="form-label">Запчасти из диагностики:</label>
      <div class="parts-checkbox-group" id="diagnosis-parts">
        <label class="checkbox-item">
          <input type="checkbox" name="part" value="part-001" checked />
          <span>Тормозные колодки Brembo</span>
        </label>
        <label class="checkbox-item">
          <input type="checkbox" name="part" value="part-002" />
          <span>Тормозной диск TRW</span>
        </label>
        <label class="checkbox-item">
          <input type="checkbox" name="part" value="part-003" />
          <span>Тормозная жидкость ATE</span>
        </label>
      </div>
    </div>

    <!-- Add parts manually -->
    <button class="btn-link" onclick="goToPartsSearch()">+ Добавить запчасти вручную</button>

    <!-- Save button -->
    <button
      id="save-collection-btn"
      class="btn-primary"
      onclick="saveCollection()"
    >
      Сохранить подборку
    </button>

    <!-- Error banner -->
    <div class="error-banner" id="save-error" style="display: none;">
      <span id="save-error-text">Ошибка сохранения</span>
      <button class="btn-link" onclick="retrySave()">Повторить</button>
    </div>
  </div>
</section>
```

### Collection Details (5.4 / S-41) — Web Platform

#### HTML Structure

```html
<section id="screen-54" class="screen" data-screen="collection-details" style="display: none;">
  <div class="header">
    <button class="btn-back" onclick="goBack()" aria-label="Back">&#8592;</button>
    <button class="btn-edit" id="edit-btn" onclick="toggleEdit()" aria-label="Edit">Edit</button>
    <button class="btn-support" onclick="openSupport()" aria-label="Open support menu">&#9881;</button>
  </div>

  <div class="content collections-content">
    <h2 class="collection-name" id="collection-name">[09.11] Тормоза — Camry 2020</h2>

    <p class="collection-meta" id="collection-meta">
      Создана: 2 окт 2026 · <span id="items-count">4 запчастей</span>
    </p>
    <p class="collection-car" id="collection-car">Автомобиль: Toyota Camry 2020</p>

    <!-- Edit mode: rename input -->
    <div class="rename-input" id="rename-section" style="display: none;">
      <input type="text" class="input-field" id="rename-input" value="[09.11] Тормоза — Camry 2020" />
      <button class="btn-link" onclick="saveName()">Сохранить</button>
    </div>

    <!-- Order summary -->
    <div class="order-summary">
      <div class="summary-row summary-total">
        <span>Итого:</span>
        <span id="collection-total">12 800 ₽</span>
      </div>
    </div>

    <!-- Items list -->
    <div class="items-list" id="collection-items">
      <div class="item-card" data-item-id="item-001">
        <div class="item-info">
          <h4>🚗 Тормозные колодки Brembo</h4>
          <p>Арт: GBG2487T · 4 500 ₽ · x2</p>
          <div class="compatibility-bar">
            <div class="compatibility-fill" style="width: 95%;"></div>
          </div>
          <span class="compatibility-text">Совместимость: 95%</span>
        </div>
        <div class="item-actions">
          <button class="btn-remove-item" onclick="removeItem('item-001')">Убрать</button>
        </div>
      </div>

      <!-- More items... -->
    </div>

    <!-- Bottom actions -->
    <div class="bottom-actions">
      <button class="btn-primary" onclick="addParts()">🔄 Добавить запчасти</button>
      <button class="btn-danger" onclick="confirmDelete()">🗑 Удалить подборку</button>
    </div>
  </div>
</section>
```

---

## CSS Classes

### Collections List (5.1)

| Element | CSS Class | Styles |
|---------|-----------|--------|
| Collections content | `.collections-content` | `display: flex; flex-direction: column; align-items: center; padding: 32px;` |
| Collections grid | `.collections-grid` | `display: flex; flex-direction: column; gap: 12px; width: 100%;` |
| Collection card | `.collection-card` | `border: 1px solid #E5E7EB; border-radius: 8px; padding: 16px;` |
| Card content | `.card-content` | `margin-bottom: 12px;` |
| Card title | `.card-title` | `font-size: 16px; font-weight: 600; margin: 0 0 4px 0;` |
| Card meta | `.card-meta` | `font-size: 13px; color: #6B7280; margin: 0;` |
| Card actions | `.card-actions` | `display: flex; gap: 8px;` |
| Card open button | `.btn-card-open` | `padding: 8px 16px; background: #1E40AF; color: white; border: none; border-radius: 6px; cursor: pointer;` |
| Card delete button | `.btn-card-delete` | `padding: 8px 16px; background: none; color: #EF4444; border: 1px solid #EF4444; border-radius: 6px; cursor: pointer;` |
| New button | `.btn-new` | `color: #1E40AF; font-size: 20px; font-weight: bold; background: none; border: none; cursor: pointer;` |

### Create Collection (5.2)

| Element | CSS Class | Styles |
|---------|-----------|--------|
| Form group | `.form-group` | `display: flex; flex-direction: column; gap: 4px; width: 100%; margin: 8px 0;` |
| Form label | `.form-label` | `font-size: 14px; font-weight: 500; color: #374151;` |
| Form error | `.form-error` | `font-size: 12px; color: #EF4444; margin: 4px 0 0 0;` |
| Parts checkbox group | `.parts-checkbox-group` | `display: flex; flex-direction: column; gap: 8px;` |
| Checkbox item | `.checkbox-item` | `display: flex; align-items: center; gap: 8px; cursor: pointer;` |
| Car display | `.car-display` | `display: flex; justify-content: space-between; padding: 12px; background: #F9FAFB; border-radius: 8px;` |

### Collection Details (5.4)

| Element | CSS Class | Styles |
|---------|-----------|--------|
| Collection name | `.collection-name` | `font-size: 20px; font-weight: bold; margin: 0 0 8px 0;` |
| Collection meta | `.collection-meta` | `font-size: 13px; color: #6B7280; margin: 0 0 4px 0;` |
| Collection car | `.collection-car` | `font-size: 14px; margin: 0 0 16px 0;` |
| Items list | `.items-list` | `display: flex; flex-direction: column; gap: 12px; width: 100%; margin: 16px 0;` |
| Item card | `.item-card` | `border: 1px solid #E5E7EB; border-radius: 8px; padding: 16px;` |
| Item info | `.item-info` | `margin-bottom: 8px;` |
| Item info h4 | `.item-info h4` | `font-size: 15px; font-weight: 600; margin: 0 0 4px 0;` |
| Item info p | `.item-info p` | `font-size: 13px; color: #6B7280; margin: 0 0 8px 0;` |
| Compatibility bar | `.compatibility-bar` | `height: 8px; background: #E5E7EB; border-radius: 4px; overflow: hidden;` |
| Compatibility fill | `.compatibility-fill` | `height: 100%; background: #1E40AF; border-radius: 4px;` |
| Compatibility text | `.compatibility-text` | `font-size: 11px; color: #6B7280;` |
| Remove item button | `.btn-remove-item` | `color: #EF4444; background: none; border: none; cursor: pointer; font-size: 14px;` |
| Bottom actions | `.bottom-actions` | `display: flex; flex-direction: column; gap: 12px; width: 100%; margin-top: 16px;` |
| Danger button | `.btn-danger` | `width: 100%; padding: 14px; color: #EF4444; background: none; border: 2px solid #EF4444; border-radius: 8px; font-size: 16px; cursor: pointer;` |
| Error banner | `.error-banner` | `display: flex; justify-content: space-between; align-items: center; padding: 12px; background: #FEF2F2; border-radius: 8px; margin: 12px 0;` |

### Delete / Toast (5.5)

| Element | CSS Class | Styles |
|---------|-----------|--------|
| Delete toast | `.delete-toast` | `position: fixed; bottom: 80px; left: 50%; transform: translateX(-50%); padding: 12px 24px; background: #111827; color: white; border-radius: 8px; display: flex; align-items: center; gap: 16px; z-index: 1000;` |
| Undo button | `.btn-undo` | `background: none; border: none; color: #60A5FA; cursor: pointer; font-weight: bold;` |
| Swipe delete slider | `.swipe-slider` | `display: flex; align-items: center; justify-content: flex-end; padding: 0 16px; background: #EF4444; color: white; border: none; border-radius: 0 8px 8px 0; cursor: pointer;` |

---

## JavaScript API Client

```javascript
// File: js/collections.js

class CollectionsAPI {
  constructor() {
    this.baseUrl = '/api/v1';
  }

  // Get all collections
  async getCollections() {
    const response = await fetch(`${this.baseUrl}/collections`, {
      headers: { 'Content-Type': 'application/json' }
    });
    return response.json();
  }

  // Create collection
  async createCollection(name, carId, items) {
    const response = await fetch(`${this.baseUrl}/collections`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, car_id: carId, items })
    });
    return response.json();
  }

  // Delete collection (soft delete with undo)
  async deleteCollection(collectionId, permanent = false) {
    const response = await fetch(`${this.baseUrl}/collections/${collectionId}`, {
      method: 'DELETE',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ permanent })
    });
    return response.json();
  }

  // Restore deleted collection
  async restoreCollection(collectionId) {
    const response = await fetch(`${this.baseUrl}/collections/${collectionId}/restore`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' }
    });
    return response.json();
  }

  // Get single collection
  async getCollection(collectionId) {
    const response = await fetch(`${this.baseUrl}/collections/${collectionId}`, {
      headers: { 'Content-Type': 'application/json' }
    });
    return response.json();
  }

  // Add item to collection
  async addItem(collectionId, partId, qty = 1) {
    const response = await fetch(`${this.baseUrl}/collections/${collectionId}/items`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ part_id: partId, qty })
    });
    return response.json();
  }

  // Remove item from collection
  async removeItem(collectionId, itemId) {
    const response = await fetch(`${this.baseUrl}/collections/${collectionId}/items/${itemId}`, {
      method: 'DELETE',
      headers: { 'Content-Type': 'application/json' }
    });
    return response.json();
  }

  // Rename collection
  async renameCollection(collectionId, name) {
    const response = await fetch(`${this.baseUrl}/collections/${collectionId}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name })
    });
    return response.json();
  }

  // Check name duplicate
  async checkDuplicateName(name) {
    const response = await fetch(`${this.baseUrl}/collections?name=${encodeURIComponent(name)}`, {
      headers: { 'Content-Type': 'application/json' }
    });
    const data = await response.json();
    return { exists: data.exists || data.collections?.length > 0 };
  }
}

// Initialize collections API client
const collectionsApi = new CollectionsAPI();
```

---

## Navigation

| Action | Navigation | Code |
|--------|-----------|------|
| List → Create | `showScreen('screen-52')` | [New] button |
| List → Details | `showScreen('screen-54')` | [Open] button |
| Create → List (success) | `showScreen('screen-51')` | After save |
| Details → Parts | `showScreen('screen-41')` | [Add parts] |
| Details → Delete | `showDeleteToast(collectionId)` | [Delete collection] |
| Delete → Undo | `collectionsApi.restoreCollection(id)` | [Undo] |
| Support | `openSupport()` | [⚙️] |
| Deep link | URL hash | `#screen-54?col=col-001` |

---

## Accessibility

| Element | ARIA Role | ARIA Label |
|---------|-----------|------------|
| Screen | `role="main"` | — |
| Collections grid | `role="list"` | "Collections list" |
| Collection card | `role="listitem"` | Collection name |
| New button | `role="button"` | "New collection" |
| Edit button | `role="button"` | "Edit collection name" |
| Save button | `role="button"` | "Save collection" |
| Delete button | `role="button"` | "Delete collection" |
| Undo toast | `role="alert"` | "Collection deleted. Undo available for 5 seconds." |
| Error banner | `role="alert"` | Error message |
| Form inputs | `role="textbox"` | Name, search |
| Checkboxes | `role="checkbox"` | Part selection |
| Loading state | `role="status"` | "Loading collections..." |

---

## Implementation Checklist

- [x] HTML section with id="screen-51" (collections list)
- [x] HTML section with id="screen-52" (create collection)
- [x] HTML section with id="screen-54" (collection details)
- [x] CSS class mapping (base.css → components.css)
- [x] JS API client methods for all collection actions
- [x] Navigation handlers (goBack, showScreen, result transitions)
- [x] ARIA roles/labels for accessibility
- [x] Error handling (try/catch with error banner)
- [x] Loading states (skeleton cards)
- [x] Support button [⚙️] in header
- [x] Delete toast with 5-second undo
- [x] Name validation (3-100 chars, duplicate check)
- [x] Auto-suggested name format `[DD.MM] Name — Car`
- [x] Inline rename in collection details
- [x] Swipe-to-delete slider for mobile web
- [x] Pull-to-refresh on collections list

---

## Test Coverage

| Test File | Tests | Status |
|-----------|-------|:------:|
| `tests/tests/collections.spec.ts` | Create, list, edit, delete flows | ✅ |
| `tests/fixtures/page-objects/collections-page.ts` | Page Object | ✅ |
| `tests/fixtures/page-objects/collection-detail-page.ts` | Collection details | ✅ |

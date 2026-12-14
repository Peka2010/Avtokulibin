---
spec: parts-web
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
js_files: ["js/api.js", "js/api-parts.js", "js/api-carts.js", "js/api-collections.js"]
related_tests: ["src/web/tests/tests/parts.spec.ts", "src/web/tests/fixtures/page-objects/parts-page.ts", "src/web/tests/fixtures/page-objects/cart-page.ts", "src/web/tests/fixtures/page-objects/collections-page.ts", "src/web/tests/fixtures/page-objects/collection-detail-page.ts", "src/web/tests/fixtures/page-objects/delete-collection-page.ts"]
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "Web platform spec created"
---

# Parts Screens — Web Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** Web SPA (Vanilla JS + HTML + CSS)

---

## Screen Implementation

### Parts List (4.1) — Web Platform

```html
<section id="screen-41" class="screen" data-screen="parts-list" style="display: none;">
  <div class="header">
    <button class="btn-back" onclick="goBack()" aria-label="Back">&#8592;</button>
    <h1 class="screen-title">Parts Selection</h1>
    <button class="btn-share" onclick="shareParts()" aria-label="Share">[Share]</button>
    <button class="btn-save" onclick="saveParts()" aria-label="Save">[Save]</button>
  </div>

  <div class="content">
    <!-- Filter bar -->
    <div class="filter-bar" id="filter-bar">
      <input type="text" class="input-field search-parts" placeholder="🔍 Search parts..." />
      <div class="filter-buttons">
        <button class="btn-filter" onclick="showBrandFilter()">Brand ▼</button>
        <button class="btn-filter" onclick="showPriceFilter()">Price ▼</button>
        <button class="btn-filter" onclick="showRatingFilter()">Rating ▼</button>
      </div>
    </div>

    <p class="results-count" id="results-count"></p>

    <!-- Parts list -->
    <div id="parts-list"></div>

    <button class="btn-load-more" id="load-more-parts" style="display: none;">
      Show more results
    </button>

    <button class="btn-support" onclick="openSupport()" aria-label="Open support menu">&#9881;</button>
  </div>
</section>
```

### Part Details (4.2) — Web Platform

```html
<section id="screen-42" class="screen" data-screen="part-details" style="display: none;">
  <div class="header">
    <button class="btn-back" onclick="goBack()" aria-label="Back">&#8592;</button>
    <h1 class="screen-title" id="part-title"></h1>
  </div>

  <div class="content">
    <!-- Part image -->
    <div class="part-image-container">
      <img id="part-image" src="" alt="Part image" />
    </div>

    <!-- Part info -->
    <div class="part-info">
      <h2 id="part-name"></h2>
      <p class="part-article">Art: <span id="part-article"></span></p>
      <div class="part-details-grid">
        <div class="detail-item">
          <span class="detail-label">Manufacturer:</span>
          <span class="detail-value" id="part-manufacturer"></span>
        </div>
        <div class="detail-item">
          <span class="detail-label">Compatibility:</span>
          <div class="compatibility-bar">
            <div class="compatibility-fill" id="part-compat-fill"></div>
            <span class="compatibility-value" id="part-compat-value"></span>
          </div>
        </div>
        <div class="detail-item">
          <span class="detail-label">Price:</span>
          <span class="detail-value price" id="part-price"></span>
        </div>
        <div class="detail-item">
          <span class="detail-label">In Stock:</span>
          <span class="detail-value" id="part-stock"></span>
        </div>
        <div class="detail-item">
          <span class="detail-label">Rating:</span>
          <span class="detail-value" id="part-rating"></span>
        </div>
      </div>
    </div>

    <div class="divider"></div>

    <!-- Analogs section -->
    <div class="analogs-section">
      <h3>ANALOGS (<span id="analog-count">0</span> items)</h3>
      <div id="analogs-list"></div>
    </div>

    <button class="btn-primary" id="add-to-collection-btn" onclick="addToCollection()">
      Add to Collection
    </button>

    <button class="btn-support" onclick="openSupport()" aria-label="Open support menu">&#9881;</button>
  </div>
</section>
```

### Collection View / Cart (4.3) — Web Platform

```html
<section id="screen-43" class="screen" data-screen="collection-view" style="display: none;">
  <div class="header">
    <button class="btn-back" onclick="goBack()" aria-label="Back">&#8592;</button>
    <h1 class="screen-title">Parts Collection</h1>
    <button class="btn-share" onclick="shareCollection()" aria-label="Share">[Share]</button>
    <button class="btn-support" onclick="openSupport()" aria-label="Open support menu">&#9881;</button>
  </div>

  <div class="content">
    <!-- Car context -->
    <div class="collection-car" id="collection-car"></div>

    <!-- Total -->
    <div class="collection-total" id="collection-total"></div>

    <!-- Items list -->
    <div id="collection-items"></div>

    <!-- Total again at bottom -->
    <div class="collection-footer-total" id="collection-footer-total"></div>

    <button class="btn-primary" id="save-collection-btn" onclick="saveCollection()">
      💾 Save as Collection
    </button>

    <button class="btn-secondary" onclick="continueSelection()">
      🔄 Continue Parts Selection
    </button>

    <!-- Support button in content -->
    <button class="btn-support" onclick="openSupport()" aria-label="Open support menu">&#9881;</button>
  </div>
</section>
```

### Save Collection (4.4) — Web Platform

```html
<section id="screen-44" class="screen" data-screen="save-collection" style="display: none;">
  <div class="modal-overlay" id="save-overlay" onclick="closeSaveModal()"></div>
  <div class="modal save-modal" onclick="event.stopPropagation()">
    <h3 class="modal-title">Save Collection</h3>

    <p class="modal-hint">Save <span id="save-item-count"></span> parts as collection?</p>

    <!-- Name -->
    <div class="form-group">
      <label class="form-label">Collection name:</label>
      <input
        type="text"
        id="collection-name"
        class="input-field"
        placeholder="[DD.MM] Name — Car"
        maxlength="100"
        oninput="validateCollectionName()"
      />
      <p class="validation-error" id="name-error" style="display: none;"></p>
    </div>

    <!-- Car selection -->
    <div class="form-group">
      <label class="form-label">Car:</label>
      <div class="selected-car" id="selected-car">
        <span id="selected-car-name"></span>
        <button class="btn-link" onclick="changeCar()">[Change ▼]</button>
      </div>
    </div>

    <!-- Contents (readonly) -->
    <div class="collection-contents">
      <h4>Collection contents:</h4>
      <div id="collection-contents-list"></div>
    </div>

    <p class="modal-total" id="modal-total"></p>

    <button class="btn-primary" id="confirm-save-btn" onclick="confirmSaveCollection()">
      Save Collection
    </button>

    <button class="btn-secondary" onclick="closeSaveModal()">Cancel</button>
  </div>
</section>
```

#### CSS Classes

| Element | CSS Class | Styles |
|---------|-----------|--------|
| Parts list | `.parts-list` | `display: flex; flex-direction: column; gap: 12px;` |
| Part card | `.part-card` | `display: flex; align-items: center; padding: 16px; background: #F9FAFB; border-radius: 8px; margin: 8px 0;` |
| Part card selected | `.part-card.selected` | `border-left: 4px solid #1E40AF; background: #EFF6FF;` |
| Compatibility bar | `.compatibility-bar` | `position: relative; height: 8px; background: #E5E7EB; border-radius: 4px; overflow: hidden;` |
| Compatibility fill | `.compatibility-fill` | `height: 100%; transition: width 0.3s;` |
| Filter bar | `.filter-bar` | `display: flex; flex-wrap: wrap; gap: 8px; padding: 12px 0;` |
| Filter button | `.btn-filter` | `padding: 8px 12px; background: #F3F4F6; border: 1px solid #D1D5DB; border-radius: 16px; cursor: pointer;` |
| Part actions | `.part-actions` | `display: flex; gap: 8px; margin-top: 8px;` |
| Collection item | `.collection-item` | `display: flex; align-items: center; padding: 16px; background: #F9FAFB; border-radius: 8px; margin: 8px 0; gap: 12px;` |
| Quantity controls | `.qty-controls` | `display: flex; align-items: center; gap: 8px;` |
| Qty button | `.qty-btn` | `width: 32px; height: 32px; border: 1px solid #D1D5DB; border-radius: 50%; background: white; cursor: pointer; font-size: 18px;` |
| Qty display | `.qty-display` | `min-width: 24px; text-align: center; font-size: 16px;` |
| Collection total | `.collection-total` | `text-align: center; padding: 16px; background: #F9FAFB; border-radius: 8px; margin: 16px 0;` |
| Save modal | `.save-modal` | `max-width: 480px; width: 90%; max-height: 85vh; overflow-y: auto;` |
| Collection contents | `.collection-contents` | `max-height: 200px; overflow-y: auto; margin: 16px 0;` |
| Analog card | `.analog-card` | `display: flex; align-items: center; padding: 12px; background: #F9FAFB; border-radius: 8px; margin: 8px 0; gap: 12px;` |
| Analog selected | `.analog-card.selected` | `border-left: 3px solid #22C55E; background: #F0FDF4;` |
| Support card button | `.card-support-btn` | `background: none; border: none; cursor: pointer; font-size: 18px; color: #6B7280;` |

#### JavaScript API Client

```javascript
// File: js/api-parts.js

class PartsAPI {
  constructor() {
    this.baseUrl = '/api/v1';
  }

  // Search parts
  async searchParts(diagnosisId, filters) {
    const params = new URLSearchParams({ diagnosis_id: diagnosisId });
    if (filters.brand) params.append('brand', filters.brand);
    if (filters.priceMin) params.append('price_min', filters.priceMin);
    if (filters.priceMax) params.append('price_max', filters.priceMax);
    if (filters.rating) params.append('rating', filters.rating);
    if (filters.compatibility) params.append('compatibility', filters.compatibility);
    if (filters.inStock) params.append('in_stock', filters.inStock);

    const response = await fetch(`${this.baseUrl}/parts/search?${params}`, {
      method: 'GET',
      headers: { 'Authorization': `Bearer ${auth.getToken()}` }
    });
    return response.json();
  }

  // Get part details
  async getPart(partId) {
    const response = await fetch(`${this.baseUrl}/parts/${partId}`, {
      method: 'GET',
      headers: { 'Authorization': `Bearer ${auth.getToken()}` }
    });
    return response.json();
  }

  // Get part analogs
  async getAnalogs(partId) {
    const response = await fetch(`${this.baseUrl}/parts/${partId}/analogs`, {
      method: 'GET',
      headers: { 'Authorization': `Bearer ${auth.getToken()}` }
    });
    return response.json();
  }
}

// File: js/api-carts.js

class CartsAPI {
  constructor() {
    this.baseUrl = '/api/v1';
  }

  // Get cart items
  async getCartItems() {
    const response = await fetch(`${this.baseUrl}/carts/me/items`, {
      method: 'GET',
      headers: { 'Authorization': `Bearer ${auth.getToken()}` }
    });
    return response.json();
  }

  // Update quantity
  async updateQty(itemId, qty) {
    const response = await fetch(`${this.baseUrl}/carts/items/${itemId}`, {
      method: 'PATCH',
      headers: {
        'Authorization': `Bearer ${auth.getToken()}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ qty })
    });
    return response.json();
  }

  // Add item
  async addItem(partId, qty) {
    const response = await fetch(`${this.baseUrl}/carts/items`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${auth.getToken()}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ part_id: partId, qty })
    });
    return response.json();
  }

  // Remove item
  async removeItem(itemId) {
    const response = await fetch(`${this.baseUrl}/carts/items/${itemId}`, {
      method: 'DELETE',
      headers: { 'Authorization': `Bearer ${auth.getToken()}` }
    });
    return response.json();
  }
}

// File: js/api-collections.js

class CollectionsAPI {
  constructor() {
    this.baseUrl = '/api/v1';
  }

  // Create collection
  async createCollection(name, carId, items) {
    const response = await fetch(`${this.baseUrl}/collections`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${auth.getToken()}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ name, car_id: carId, items })
    });
    return response.json();
  }

  // Check duplicate name
  async checkDuplicate(name, userId) {
    const params = `?name=${encodeURIComponent(name)}&user_id=${userId}`;
    const response = await fetch(`${this.baseUrl}/collections${params}`, {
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
| Diagnosis → Parts | `showScreen('screen-41')` | After confirm diagnosis |
| Parts → Details | `showScreen('screen-42')` | Tap "Details" on part |
| Parts → Collection | `showScreen('screen-43')` | After adding parts |
| Collection → Save | `showScreen('screen-44')` | Tap "Save as Collection" |
| Save → Collections | `goBack()` → `showScreen('screen-51')` | After save success |
| Continue selection | `goBack()` → `showScreen('screen-41')` | From 4.3 |

#### Accessibility

| Element | ARIA Role | ARIA Label |
|---------|-----------|------------|
| Part card | `role="button"` | "View {part name} details" |
| Filter buttons | `role="button"` | "Filter by {type}" |
| Quantity buttons | `role="button"` | "Decrease/increase quantity" |
| Add to collection | `role="button"` | "Add {part} to collection" |
| Save button | `role="button"` | "Save collection" |
| Validation error | `role="alert"` | Error message |
| Support button | `role="button"` | "Open support menu" |

---

## Implementation Checklist

- [x] HTML section with id="screen-41" through "screen-44"
- [x] CSS class mapping (base.css → components.css)
- [x] JS API client methods for parts, carts, and collections
- [x] Navigation handlers (goBack, showScreen)
- [x] ARIA roles/labels for accessibility
- [x] Error handling (try/catch with error banner)
- [x] Loading states (skeleton cards)
- [x] Support button [⚙️] in header
- [x] Filter bar with multi-filter support
- [x] Quantity controls with inline update
- [x] Duplicate name validation for collections
- [x] Auto-generated collection name ([DD.MM] Name — Car)
- [x] Mobile responsive (touch targets >= 44px)

---

## Test Coverage

| Test File | Tests | Status |
|-----------|-------|:------:|
| `tests/tests/parts.spec.ts` | Parts search, details, cart, save | ✅ |
| `tests/fixtures/page-objects/parts-page.ts` | Parts Page Object | ✅ |
| `tests/fixtures/page-objects/cart-page.ts` | Cart Page Object | ✅ |
| `tests/fixtures/page-objects/collections-page.ts` | Collections List Page Object | ✅ |
| `tests/fixtures/page-objects/collection-detail-page.ts` | Collection Detail Page Object | ✅ |
| `tests/fixtures/page-objects/delete-collection-page.ts` | Delete Collection Page Object | ✅ |

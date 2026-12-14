---
spec: global-web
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
js_files: ["js/api.js", "js/auth.js"]
related_tests: ["src/web/tests/tests/navigation.spec.ts", "src/web/tests/fixtures/page-objects/dashboard-page.ts"]
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "Web platform spec created"
---

# Global Screens — Web Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** Web SPA (Vanilla JS + HTML + CSS)

---

## Screen Implementation

### Dashboard / Home (0.1) — Web Platform

#### HTML Structure

```html
<section id="screen-01" class="screen" data-screen="dashboard" style="display: block;">
  <div class="header">
    <h1 class="screen-title">АвтоКулибин</h1>
    <div class="header-subtitle" id="user-car-context">
      <span id="car-name"></span> · <span id="car-status"></span>
    </div>
  </div>

  <div class="content">
    <!-- Primary car card -->
    <div class="car-card" id="primary-car-card" onclick="navigateTo('screen-21')">
      <div class="car-card-icon">🚗</div>
      <div class="car-card-info">
        <div class="car-card-name" id="primary-car-name"></div>
        <div class="car-card-details" id="primary-car-details"></div>
      </div>
    </div>

    <div class="divider"></div>

    <!-- Quick Actions -->
    <div class="quick-actions">
      <h3>Quick Actions:</h3>
      <button class="btn-action" onclick="navigateTo('screen-31')" data-action="start-diagnosis">
        🔧 Start Diagnosis
      </button>
      <button class="btn-action" onclick="navigateTo('screen-51')" data-action="collections">
        📦 Collections
      </button>
      <button class="btn-action" onclick="navigateTo('screen-82')" data-action="techcards">
        📋 TechCards
      </button>
    </div>

    <div class="divider"></div>

    <!-- Recent Diagnoses -->
    <div class="recent-section">
      <h3>Recent Diagnoses:</h3>
      <div id="recent-diagnoses-list"></div>
    </div>
  </div>
</section>
```

#### CSS Classes

| Element | CSS Class | Styles |
|---------|-----------|--------|
| Screen container | `.screen[data-screen="dashboard"]` | `display: block;` when active |
| Header | `.header` | Flex row, space-between, padding: 16px |
| Title | `.screen-title` | `font-size: 20px; font-weight: 600; color: #111827;` |
| Car card | `.car-card` | `display: flex; align-items: center; padding: 16px; background: #F9FAFB; border-radius: 8px; margin: 8px 0; cursor: pointer;` |
| Quick action buttons | `.btn-action` | `width: 100%; padding: 16px; background: #1E40AF; color: white; border: none; border-radius: 8px; margin: 4px 0; cursor: pointer;` |
| Recent diagnoses | `.recent-section` | `padding: 0 16px;` |
| Divider | `.divider` | `height: 1px; background: #E5E7EB; margin: 16px 0;` |
| Support button | `.btn-support` | SVG gear, font-size: 24px, color: #6B7280 |

#### JavaScript API Client

```javascript
// File: js/api.js

class GlobalAPI {
  constructor() {
    this.baseUrl = '/api/v1';
  }

  // Get dashboard data
  async getDashboard() {
    const response = await fetch(`${this.baseUrl}/dashboard`, {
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
| Navigate to Diagnosis | `showScreen('screen-31')` | `document.getElementById('screen-31').style.display = 'block';` |
| Navigate to Collections | `showScreen('screen-51')` | `document.getElementById('screen-51').style.display = 'block';` |
| Navigate to Garage | `showScreen('screen-21')` | `document.getElementById('screen-21').style.display = 'block';` |
| Navigate to TechCards | `showScreen('screen-82')` | `document.getElementById('screen-82').style.display = 'block';` |
| Navigate to Profile | `showScreen('screen-91')` | `document.getElementById('screen-91').style.display = 'block';` |
| Go back | `goBack()` | `history.back()` or `showLastScreen()` |
| Deep link | URL hash | `#screen-01` |

#### Accessibility

| Element | ARIA Role | ARIA Label |
|---------|-----------|------------|
| Screen | `role="main"` | — |
| Quick action buttons | `role="button"` | Contextual labels |
| Support button | `role="button"` | "Open support menu" |
| Car card | `role="button"` | "View car details" |
| Loading state | `role="status"` | "Loading dashboard..." |

#### Bottom Navigation

```html
<nav class="bottom-nav" id="bottom-navigation">
  <button class="nav-item active" data-screen="screen-01" onclick="navigateTo('screen-01')" aria-label="Dashboard">
    <span class="nav-icon">🔍</span>
    <span class="nav-label">Diag.</span>
  </button>
  <button class="nav-item" data-screen="screen-51" onclick="navigateTo('screen-51')" aria-label="Collections">
    <span class="nav-icon">📦</span>
    <span class="nav-label">Collections</span>
  </button>
  <button class="nav-item" data-screen="screen-21" onclick="navigateTo('screen-21')" aria-label="Garage">
    <span class="nav-icon">🚗</span>
    <span class="nav-label">Garage</span>
  </button>
  <button class="nav-item" data-screen="screen-82" onclick="navigateTo('screen-82')" aria-label="TechCards">
    <span class="nav-icon">📋</span>
    <span class="nav-label">TechCards</span>
  </button>
  <button class="nav-item" data-screen="screen-91" onclick="navigateTo('screen-91')" aria-label="Profile">
    <span class="nav-icon">👤</span>
    <span class="nav-label">Profile</span>
  </button>
</nav>
```

```css
.bottom-nav {
  display: flex;
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  background: white;
  border-top: 1px solid #E5E7EB;
  z-index: 100;
}

.nav-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 8px 0;
  background: none;
  border: none;
  cursor: pointer;
}

.nav-item.active {
  color: #1E40AF;
}

.nav-item .nav-icon {
  font-size: 20px;
}

.nav-item .nav-label {
  font-size: 10px;
  margin-top: 2px;
}
```

#### Support Button (Global)

```html
<button class="btn-support" onclick="openSupport()" aria-label="Open support menu" style="position: fixed; top: 16px; right: 16px; background: none; border: none; cursor: pointer;">
  <svg width="24" height="24" viewBox="0 0 24 24">
    <path d="M19.14 12.94c.04-.3.06-.61.06-.94 0-.32-.02-.64-.07-.94l2.03-1.58a.49.49 0 0 0 .12-.61l-1.92-3.32a.49.49 0 0 0-.59-.22l-2.39.96c-.5-.38-1.03-.7-1.62-.94l-.36-2.54a.484.484 0 0 0-.48-.41h-3.84c-.24 0-.43.17-.47.41l-.36 2.54c-.59.24-1.13.57-1.62.94l-2.39-.96c-.22-.08-.47 0-.59.22L2.74 8.87c-.12.21-.08.47.12.61l2.03 1.58c-.05.3-.07.62-.07.94s.02.64.07.94l-2.03 1.58a.49.49 0 0 0-.12.61l1.92 3.32c.12.22.37.29.59.22l2.39-.96c.5.38 1.03.7 1.62.94l.36 2.54c.05.24.24.41.48.41h3.84c.24 0 .44-.17.47-.41l.36-2.54c.59-.24 1.13-.56 1.62-.94l2.39.96c.22.08.47 0 .59-.22l1.92-3.32c.12-.22.07-.47-.12-.61l-2.01-1.58zM12 15.6A3.6 3.6 0 1 1 12 8.4a3.6 3.6 0 0 1 0 7.2z" fill="#6B7280"/>
  </svg>
</button>
```

---

## Implementation Checklist

- [x] HTML section with id="screen-01"
- [x] CSS class mapping (base.css → layout.css)
- [x] JS API client methods for all actions
- [x] Navigation handlers (goBack, showScreen)
- [x] ARIA roles/labels for accessibility
- [x] Error handling (try/catch with error banner)
- [x] Loading states (skeleton/dashboard)
- [x] Support button [⚙️] in header
- [x] Bottom navigation with 5 tabs
- [x] Mobile responsive (touch targets >= 44px)

---

## Test Coverage

| Test File | Tests | Status |
|-----------|-------|:------:|
| `tests/tests/navigation.spec.ts` | Dashboard nav, tab switching | ✅ |
| `tests/fixtures/page-objects/dashboard-page.ts` | Page Object | ✅ |

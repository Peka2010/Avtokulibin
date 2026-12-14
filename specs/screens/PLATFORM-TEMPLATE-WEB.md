# Template: Web Platform Screen Spec Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** Web SPA (Vanilla JS + HTML + CSS)
> **Governing Rule:** RULE-6 in GIGACODE.md

---

## Feature: {feature-name} — Web Platform

| Field | Value |
|-------|-------|
| **Base Spec** | `spec.md` |
| **Platform** | Web (Vanilla JS + HTML + CSS) |
| **Implementation Status** | ✅ Implemented |
| **Implementation Date** | 2026-11-10 |
| **File Location** | `src/web/index.html` (inline screens) |
| **CSS Files** | `css/base.css`, `css/components.css`, `css/design-tokens.css`, `css/layout.css` |
| **JS Files** | `js/api.js`, `js/api-{feature}.js`, `js/auth.js` |

---

## Screen Implementation

### {Screen Title} ({Screen ID})

#### HTML Structure

```html
<section id="screen-{screen-id}" class="screen" data-screen="{screen-id}">
  <div class="header">
    <button class="btn-back" onclick="goBack()">&#8592;</button>
    <h1 class="screen-title">{Screen Title}</h1>
    <button class="btn-support" onclick="openSupport()">&#9881;</button>
  </div>
  
  <div class="content">
    <!-- Fields and components here -->
  </div>
</section>
```

#### CSS Classes

| Element | CSS Class | Styles |
|---------|-----------|--------|
| Screen container | `.screen` | `display: none;` / `display: block;` when active |
| Header | `.header` | Flex row, space-between, padding: 16px |
| Back button | `.btn-back` | SVG arrow, font-size: 24px |
| Support button | `.btn-support` | SVG gear, font-size: 24px, color: #6B7280 |
| Primary button | `.btn-primary` | Background: #1E40AF, border-radius: 8px, padding: 12px 24px |
| Input field | `.input-field` | Border: 1px solid #D1D5DB, border-radius: 8px, padding: 12px |
| Error banner | `.error-banner` | Background: #FEE2E2, color: #DC2626, padding: 12px |

#### JavaScript API Client

```javascript
// File: js/api-{feature}.js

class {Feature}API {
  constructor() {
    this.baseUrl = '/api/v1';
  }
  
  // Method for each action from shared spec
  async {actionName}(params) {
    const response = await fetch(`${this.baseUrl}/{endpoint}`, {
      method: '{METHOD}',
      headers: { 'Authorization': `Bearer ${auth.getToken()}` },
      body: JSON.stringify(params)
    });
    return response.json();
  }
}
```

#### Navigation

| Action | Navigation | Code |
|--------|-----------|------|
| Navigate to {screen} | `showScreen('{screen-id}')` | `document.getElementById('screen-{screen-id}').style.display = 'block'` |
| Go back | `goBack()` | `history.back()` or `showLastScreen()` |
| Deep link | URL hash | `#screen-{screen-id}` |

#### Accessibility

| Element | ARIA Role | ARIA Label |
|---------|-----------|------------|
| Screen | `role="main"` | — |
| Back button | `role="button"` | "Back to previous screen" |
| Support button | `role="button"` | "Open support menu" |
| Error banner | `role="alert"` | — |
| Loading state | `role="status"` | "Loading..." |

#### Screen-specific CSS

```css
/* {feature-name}-specific styles */
.screen-{screen-id} .{element-class} {
  /* styles */
}
```

---

## Implementation Checklist

- [ ] HTML section with id="screen-{screen-id}"
- [ ] CSS class mapping (base.css → components.css)
- [ ] JS API client methods for all actions
- [ ] Navigation handlers (goBack, showScreen)
- [ ] ARIA roles/labels for accessibility
- [ ] Error handling (try/catch with error banner)
- [ ] Loading states (spinner/skeleton)
- [ ] Support button [⚙️] in header
- [ ] Mobile responsive (max-width, touch targets ≥ 44px)

---

## Test Coverage

| Test File | Tests | Status |
|-----------|-------|:------:|
| `tests/tests/{feature}.spec.ts` | N | ✅ |
| `tests/fixtures/page-objects/{feature}.ts` | Page Object | ✅ |

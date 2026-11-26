---
spec: profile-web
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
js_files: ["js/api.js", "js/profile.js"]
related_tests: ["src/web/tests/tests/profile.spec.ts", "src/web/tests/fixtures/page-objects/profile-page.ts"]
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "Web platform spec created"
---

# Profile Screens — Web Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** Web SPA (Vanilla JS + HTML + CSS)

---

## Screen Implementation

### View Profile (9.1) — Web Platform

#### HTML Structure

```html
<section id="screen-91" class="screen" data-screen="profile-view" style="display: none;">
  <div class="header">
    <button class="btn-back" onclick="goBack()" aria-label="Back">&#8592;</button>
    <button class="btn-edit" onclick="goToEdit()" aria-label="Edit profile">Edit</button>
  </div>

  <div class="content profile-content">
    <!-- Profile card -->
    <div class="profile-card" id="profile-card">
      <div class="avatar" id="avatar-placeholder">
        <div class="avatar-circle">👤</div>
      </div>
      <p class="profile-phone" id="profile-phone"></p>
      <h2 class="profile-name" id="profile-name"></h2>
    </div>

    <!-- Sections -->
    <div class="profile-sections">
      <!-- Personal info -->
      <div class="profile-section">
        <h3 class="section-header">👤 Личные данные</h3>
        <div class="profile-row">
          <span class="row-label">Имя:</span>
          <span class="row-value" id="row-name"></span>
          <span class="row-arrow">→</span>
        </div>
        <div class="profile-row">
          <span class="row-label">Email:</span>
          <span class="row-value" id="row-email"></span>
          <span class="row-arrow">→</span>
        </div>
        <div class="profile-row">
          <span class="row-label">Телефон:</span>
          <span class="row-value" id="row-phone"></span>
          <span class="row-arrow">→</span>
        </div>
      </div>

      <!-- Security -->
      <div class="profile-section">
        <h3 class="section-header">🔐 Безопасность</h3>
        <div class="profile-row">
          <span class="row-label">Биометрия:</span>
          <label class="toggle-switch">
            <input type="checkbox" id="biometric-toggle" checked disabled />
            <span class="toggle-slider"></span>
          </label>
        </div>
        <div class="profile-row">
          <span class="row-label">Сменить пароль:</span>
          <span class="row-value" id="row-change-password">→</span>
        </div>
        <div class="profile-row">
          <span class="row-label">Активные сессии:</span>
          <span class="row-value" id="row-sessions">→</span>
        </div>
      </div>

      <!-- App settings -->
      <div class="profile-section">
        <h3 class="section-header">⚙️ Приложения</h3>
        <div class="profile-row">
          <span class="row-label">Уведомления:</span>
          <label class="toggle-switch">
            <input type="checkbox" id="notifications-toggle" checked />
            <span class="toggle-slider"></span>
          </label>
        </div>
      </div>

      <!-- Legal -->
      <div class="profile-section">
        <h3 class="section-header">ℹ️</h3>
        <div class="profile-row">
          <span class="row-label">📖 Условия использования</span>
          <span class="row-arrow">→</span>
        </div>
        <div class="profile-row">
          <span class="row-label">🔒 Политика конфиденциальности</span>
          <span class="row-arrow">→</span>
        </div>
        <p class="app-version" id="app-version"></p>
      </div>

      <!-- Logout -->
      <div class="profile-section logout-section">
        <button class="btn-logout" onclick="showLogoutDialog()">
          🚪 Выйти из аккаунта
        </button>
      </div>
    </div>
  </div>
</section>
```

### Edit Profile (9.2) — Web Platform

#### HTML Structure

```html
<section id="screen-92" class="screen" data-screen="profile-edit" style="display: none;">
  <div class="header">
    <button class="btn-back" onclick="goBack()" aria-label="Back">&#8592;</button>
    <button class="btn-save" id="save-profile-btn" onclick="saveProfile()" aria-label="Save changes">
      Сохранить
    </button>
  </div>

  <div class="content profile-content">
    <h2 class="screen-title">Редактирование профиля</h2>

    <!-- Avatar -->
    <div class="avatar-edit" id="avatar-edit">
      <div class="avatar-circle">👤</div>
      <button class="btn-link" onclick="changeAvatar()">Изменить фото</button>
    </div>

    <!-- Name -->
    <div class="form-group">
      <label class="form-label" for="edit-name">Имя</label>
      <input
        type="text"
        id="edit-name"
        class="input-field"
        maxlength="100"
        placeholder="Ivan Petrov"
      />
      <p class="form-hint">1–100 символов</p>
      <p class="form-error" id="name-error" style="display: none;"></p>
    </div>

    <!-- Email -->
    <div class="form-group">
      <label class="form-label" for="edit-email">Email</label>
      <input
        type="email"
        id="edit-email"
        class="input-field"
        placeholder="ivan@example.com"
      />
      <p class="form-error" id="email-error" style="display: none;"></p>
    </div>

    <!-- Phone (readonly) -->
    <div class="form-group readonly-field">
      <label class="form-label">Телефон (нельзя изменить)</label>
      <input
        type="text"
        id="edit-phone"
        class="input-field"
        readonly
        value="+7 (*** *)-**-45-67"
        style="background: #F3F4F6; cursor: not-allowed;"
      />
      <p class="form-hint">Телефон привязан к SMS-аутентификации</p>
    </div>

    <!-- Save button -->
    <div class="form-actions">
      <button class="btn-primary" id="save-changes-btn" onclick="saveProfile()">
        Сохранить изменения
      </button>
    </div>

    <!-- Error banner -->
    <div class="error-banner" id="save-error" style="display: none;">
      <span id="save-error-text">Ошибка сохранения</span>
      <button class="btn-link" onclick="retrySave()">Повторить</button>
    </div>
  </div>
</section>
```

### Logout Confirmation (9.3) — Web Platform

#### HTML Structure (Inline Modal)

```html
<!-- Logout confirmation overlay (inline, not a separate screen) -->
<div id="logout-dialog" class="modal-overlay" style="display: none;" role="dialog" aria-modal="true" aria-labelledby="logout-title">
  <div class="modal-content">
    <h3 id="logout-title">Выход</h3>
    <p>Выйти из аккаунта?</p>
    <p class="modal-hint">Все сессии будут удалены.</p>
    <div class="modal-actions">
      <button class="btn-secondary" onclick="cancelLogout()">Отмена</button>
      <button class="btn-danger" id="logout-confirm-btn" onclick="confirmLogout()">Выйти</button>
    </div>
  </div>
</div>
```

---

## CSS Classes

### View Profile (9.1)

| Element | CSS Class | Styles |
|---------|-----------|--------|
| Profile content | `.profile-content` | `display: flex; flex-direction: column; align-items: center; padding: 32px;` |
| Profile card | `.profile-card` | `width: 100%; padding: 24px; background: white; border-radius: 16px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); text-align: center; margin-bottom: 24px;` |
| Avatar | `.avatar` | `margin: 0 auto 12px;` |
| Avatar circle | `.avatar-circle` | `width: 80px; height: 80px; background: #E5E7EB; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 40px; margin: 0 auto;` |
| Profile name | `.profile-name` | `font-size: 20px; font-weight: bold; margin: 4px 0;` |
| Profile phone | `.profile-phone` | `font-size: 14px; color: #6B7280; margin: 0;` |
| Profile sections | `.profile-sections` | `width: 100%; display: flex; flex-direction: column; gap: 16px;` |
| Profile section | `.profile-section` | `background: white; border-radius: 8px; padding: 16px;` |
| Section header | `.section-header` | `font-size: 16px; font-weight: 600; margin: 0 0 12px 0;` |
| Profile row | `.profile-row` | `display: flex; justify-content: space-between; align-items: center; padding: 8px 0;` |
| Row label | `.row-label` | `color: #6B7280;` |
| Row value | `.row-value` | `font-weight: 500;` |
| Row arrow | `.row-arrow` | `color: #D1D5DB;` |
| Logout section | `.logout-section` | `padding: 0; background: none;` |
| Logout button | `.btn-logout` | `width: 100%; padding: 16px; color: #EF4444; background: none; border: none; font-size: 16px; cursor: pointer;` |

### Edit Profile (9.2)

| Element | CSS Class | Styles |
|---------|-----------|--------|
| Form group | `.form-group` | `width: 100%; margin: 12px 0;` |
| Form label | `.form-label` | `display: block; font-size: 14px; font-weight: 500; margin-bottom: 4px;` |
| Form hint | `.form-hint` | `font-size: 12px; color: #6B7280; margin: 2px 0 0 0;` |
| Form error | `.form-error` | `font-size: 12px; color: #EF4444; margin: 2px 0 0 0;` |
| Readonly field | `.readonly-field` | `opacity: 0.7;` |
| Form actions | `.form-actions` | `width: 100%; margin-top: 24px;` |
| Avatar edit | `.avatar-edit` | `text-align: center; margin: 16px 0;` |

### Modal (9.3)

| Element | CSS Class | Styles |
|---------|-----------|--------|
| Modal overlay | `.modal-overlay` | `position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; z-index: 1000;` |
| Modal content | `.modal-content` | `background: white; padding: 24px; border-radius: 16px; max-width: 360px; width: 100%; text-align: center;` |
| Modal actions | `.modal-actions` | `display: flex; gap: 12px; justify-content: center; margin-top: 24px;` |
| Modal hint | `.modal-hint` | `color: #6B7280; font-size: 14px; margin: 8px 0;` |

---

## JavaScript API Client

```javascript
// File: js/profile.js

class ProfileAPI {
  constructor() {
    this.baseUrl = '/api/v1';
  }

  // Get profile data
  async getProfile() {
    const response = await fetch(`${this.baseUrl}/auth/me`, {
      headers: { 'Content-Type': 'application/json' }
    });
    return response.json();
  }

  // Update profile
  async updateProfile(name, email) {
    const body = {};
    if (name) body.name = name;
    if (email) body.email = email;
    const response = await fetch(`${this.baseUrl}/auth/me`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body)
    });
    return response.json();
  }

  // Logout
  async logout() {
    const response = await fetch(`${this.baseUrl}/auth/logout`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' }
    });
    return response.json();
  }
}

// Initialize profile API client
const profileApi = new ProfileAPI();
```

---

## Navigation

| Action | Navigation | Code |
|--------|-----------|------|
| View → Edit | `showScreen('screen-92')` | [Edit] button |
| Edit → View (success) | `showScreen('screen-91')` | After save |
| Edit → View (discard) | `showScreen('screen-91')` | [← Back] |
| View → Logout dialog | `document.getElementById('logout-dialog').style.display = 'flex'` | [Выйти] |
| Logout confirm | POST /logout → `auth.clearTokens()` → `showScreen('screen-11')` | [Выйти] |
| Logout cancel | `document.getElementById('logout-dialog').style.display = 'none'` | [Отмена] |
| Deep link | URL hash | `#screen-91` |

---

## Accessibility

| Element | ARIA Role | ARIA Label |
|---------|-----------|------------|
| Profile card | `role="region"` | "Profile information" |
| Name input | `role="textbox"` | "Name" |
| Email input | `role="textbox"` | "Email address" |
| Phone input | `role="textbox"` | "Phone (readonly)" |
| Logout button | `role="button"` | "Logout from account" |
| Logout dialog | `role="dialog"` | "Confirm logout" |
| Save button | `role="button"` | "Save profile changes" |
| Error banner | `role="alert"` | Error message |
| Toggle switches | `role="switch"` | Biometric / Notifications |
| Loading state | `role="status"` | "Loading profile..." |

---

## Implementation Checklist

- [x] HTML section with id="screen-91" (view profile)
- [x] HTML section with id="screen-92" (edit profile)
- [x] HTML modal for logout confirmation (screen-93)
- [x] CSS class mapping (base.css → components.css)
- [x] JS API client methods for all profile actions
- [x] Navigation handlers (goBack, showScreen, logout flow)
- [x] ARIA roles/labels for accessibility
- [x] Error handling (try/catch with error banner)
- [x] Loading states (skeleton profile card)
- [x] Phone number is readonly in edit mode
- [x] Name validation (1-100 chars)
- [x] Email validation (format)
- [x] Logout confirmation modal with two actions
- [x] Token cleanup on logout

---

## Test Coverage

| Test File | Tests | Status |
|-----------|-------|:------:|
| `tests/tests/profile.spec.ts` | View, edit, logout flows | ✅ |
| `tests/fixtures/page-objects/profile-page.ts` | Page Object | ✅ |

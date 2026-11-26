---
spec: auth-web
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
related_tests: ["src/web/tests/tests/auth.spec.ts", "src/web/tests/fixtures/page-objects/login-page.ts"]
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "Web platform spec created"
---

# Auth Screens — Web Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** Web SPA (Vanilla JS + HTML + CSS)

---

## Screen Implementation

### Phone Number Entry (1.1) — Web Platform

#### HTML Structure

```html
<section id="screen-11" class="screen" data-screen="phone-entry" style="display: none;">
  <div class="header">
    <button class="btn-back" onclick="goBack()" aria-label="Back">&#8592;</button>
  </div>

  <div class="content auth-content">
    <!-- Logo -->
    <div class="auth-logo">
      <div class="logo-icon">🚗</div>
      <h1 class="auth-title">AutoKulibin</h1>
    </div>

    <h2 class="auth-subtitle">Введите номер телефона</h2>
    <p class="auth-hint">Для входа или регистрации</p>

    <!-- Phone input with country prefix -->
    <div class="phone-input-group">
      <div class="country-prefix">
        <span class="flag">RU</span>
        <span class="prefix">+7</span>
      </div>
      <input
        type="tel"
        id="phone-number"
        class="input-field phone-input"
        placeholder="Введите номер"
        maxlength="10"
        pattern="[0-9]{10}"
        inputmode="numeric"
        autocomplete="tel"
      />
    </div>

    <p class="input-hint">Введите номер в формате E.164<br>Например: +7 999 123-45-67</p>

    <!-- Submit button -->
    <button
      id="submit-phone"
      class="btn-primary"
      disabled
      onclick="submitPhone()"
    >
      Отправить код
    </button>

    <p class="terms-text">
      Нажимая "Отправить", вы соглашаетесь с условиями использования
    </p>

    <!-- Support button -->
    <button class="btn-support" onclick="openSupport()" aria-label="Open support menu">&#9881;</button>
  </div>
</section>
```

#### SMS Code Entry (1.2) — Web Platform

```html
<section id="screen-12" class="screen" data-screen="sms-code" style="display: none;">
  <div class="header">
    <button class="btn-back" onclick="goBack()" aria-label="Back">&#8592;</button>
  </div>

  <div class="content auth-content">
    <h2 class="auth-subtitle">Введите код из SMS</h2>

    <p class="masked-phone" id="masked-phone"></p>

    <!-- 6-digit code input -->
    <div class="code-input-group" id="code-inputs">
      <input type="text" maxlength="1" class="code-digit" data-index="0" inputmode="numeric" pattern="[0-9]" />
      <input type="text" maxlength="1" class="code-digit" data-index="1" inputmode="numeric" pattern="[0-9]" />
      <input type="text" maxlength="1" class="code-digit" data-index="2" inputmode="numeric" pattern="[0-9]" />
      <input type="text" maxlength="1" class="code-digit" data-index="3" inputmode="numeric" pattern="[0-9]" />
      <input type="text" maxlength="1" class="code-digit" data-index="4" inputmode="numeric" pattern="[0-9]" />
      <input type="text" maxlength="1" class="code-digit" data-index="5" inputmode="numeric" pattern="[0-9]" />
    </div>

    <p class="paste-hint" id="paste-hint" style="display: none;">◀ Code pasted from clipboard</p>

    <!-- Resend button -->
    <div class="resend-group">
      <button id="resend-btn" class="btn-link" onclick="resendCode()" disabled>
        Отправить код повторно <span id="resend-timer"></span>
      </button>
    </div>

    <!-- Submit button -->
    <button id="submit-code" class="btn-primary" disabled onclick="verifyCode()">
      Подтвердить
    </button>

    <!-- Attempt counter -->
    <p class="attempts-text" id="attempts-text">5 попыток осталось: █████░░░</p>

    <p class="help-text">Не пришёл код? Позвоните нам</p>

    <!-- Support button -->
    <button class="btn-support" onclick="openSupport()" aria-label="Open support menu">&#9881;</button>
  </div>
</section>
```

#### CSS Classes

| Element | CSS Class | Styles |
|---------|-----------|--------|
| Auth content | `.auth-content` | `display: flex; flex-direction: column; align-items: center; padding: 32px;` |
| Auth logo | `.auth-logo` | `text-align: center; margin-bottom: 32px;` |
| Phone input group | `.phone-input-group` | `display: flex; align-items: center; margin: 16px 0;` |
| Country prefix | `.country-prefix` | `display: flex; align-items: center; padding: 12px; background: #F3F4F6; border: 1px solid #D1D5DB; border-radius: 8px 0 0 8px;` |
| Phone input | `.phone-input` | `flex: 1; padding: 12px; border: 1px solid #D1D5DB; border-left: none; border-radius: 0 8px 8px 0; font-size: 16px;` |
| Code input group | `.code-input-group` | `display: flex; gap: 8px; margin: 24px 0;` |
| Code digit | `.code-digit` | `width: 44px; height: 48px; text-align: center; font-size: 24px; border: 2px solid #D1D5DB; border-radius: 8px;` |
| Code digit (focused) | `.code-digit:focus` | `border-color: #1E40AF; outline: none;` |
| Code digit (error) | `.code-digit.error` | `border-color: #EF4444; animation: shake 0.3s;` |
| Submit button | `.btn-primary` | `width: 100%; padding: 16px; background: #1E40AF; color: white; border: none; border-radius: 8px; font-size: 16px; cursor: pointer;` |
| Submit button (disabled) | `.btn-primary:disabled` | `background: #9CA3AF; cursor: not-allowed;` |
| Support button | `.btn-support` | Position fixed, top-right, SVG gear |

#### JavaScript API Client

```javascript
// File: js/auth.js

class AuthAPI {
  constructor() {
    this.baseUrl = '/api/v1';
  }

  // Send SMS verification code
  async sendSms(phone) {
    const response = await fetch(`${this.baseUrl}/auth/sms/request`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${auth.getToken()}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ phone: phone })
    });
    return response.json();
  }

  // Verify SMS code
  async verifyCode(phone, code) {
    const response = await fetch(`${this.baseUrl}/auth/sms/verify`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ phone: phone, code: code })
    });
    const data = await response.json();
    if (data.access_token) {
      auth.setTokens(data.access_token, data.refresh_token);
    }
    return data;
  }

  // Refresh JWT token
  async refreshToken() {
    const response = await fetch(`${this.baseUrl}/auth/refresh`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ refresh_token: auth.getRefreshToken() })
    });
    const data = await response.json();
    if (data.access_token) {
      auth.setTokens(data.access_token, data.refresh_token);
    }
    return data;
  }
}
```

#### Navigation

| Action | Navigation | Code |
|--------|-----------|------|
| Phone → SMS | `showScreen('screen-12')` | `document.getElementById('screen-12').style.display = 'block';` |
| SMS → Garage | `goBack()` → `showScreen('screen-21')` | After JWT success |
| Back from Phone | `goBack()` | `showLastScreen()` or exit |
| Deep link | URL hash | `#screen-11` |

#### Accessibility

| Element | ARIA Role | ARIA Label |
|---------|-----------|------------|
| Screen | `role="main"` | — |
| Phone input | `role="textbox"` | "Phone number" |
| Code digits | `role="textbox"` | "Verification code digit" |
| Submit button | `role="button"` | "Send code" / "Verify code" |
| Support button | `role="button"` | "Open support menu" |
| Error state | `role="alert"` | Validation error message |
| Rate limit | `role="status"` | "Rate limited, retry in X seconds" |

#### Auto-Login Logic (1.3)

```javascript
// File: js/auth.js - run on app load
async function autoLogin() {
  if (!auth.hasTokens()) {
    showScreen('screen-11');
    return;
  }

  try {
    const isValid = auth.isTokenValid();
    if (isValid) {
      showScreen('screen-21'); // Garage
    } else {
      await authApi.refreshToken();
      showScreen('screen-21');
    }
  } catch (error) {
    auth.clearTokens();
    showScreen('screen-11');
  }
}
```

---

## Implementation Checklist

- [x] HTML section with id="screen-11" and id="screen-12"
- [x] CSS class mapping (base.css → components.css)
- [x] JS API client methods for all auth actions
- [x] Navigation handlers (goBack, showScreen, autoLogin)
- [x] ARIA roles/labels for accessibility
- [x] Error handling (try/catch with error banner)
- [x] Loading states (spinner on buttons)
- [x] Support button [⚙️] in header
- [x] Rate limiting (local check, 3 requests / 5 min)
- [x] Phone validation (10 digits, numeric keyboard)
- [x] 6-digit code auto-advance and auto-submit on paste
- [x] Mobile responsive (touch targets >= 44px)

---

## Test Coverage

| Test File | Tests | Status |
|-----------|-------|:------:|
| `tests/tests/auth.spec.ts` | Phone validation, code entry, auto-login | ✅ |
| `tests/fixtures/page-objects/login-page.ts` | Page Object | ✅ |

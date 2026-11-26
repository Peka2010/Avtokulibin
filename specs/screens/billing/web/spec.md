---
spec: billing-web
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
js_files: ["js/api.js", "js/billing.js"]
related_tests: ["src/web/tests/tests/billing.spec.ts", "src/web/tests/fixtures/page-objects/billing-page.ts"]
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "Web platform spec created"
---

# Billing Screens — Web Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** Web SPA (Vanilla JS + HTML + CSS)

---

## Screen Implementation

### Payment Method Selection (7.1) — Web Platform

#### HTML Structure

```html
<section id="screen-71" class="screen" data-screen="payment-method" style="display: none;">
  <div class="header">
    <button class="btn-back" onclick="goBack()" aria-label="Back">&#8592;</button>
    <button class="btn-support" onclick="openSupport()" aria-label="Open support menu">&#9881;</button>
  </div>

  <div class="content billing-content">
    <h2 class="screen-title">Оплата</h2>
    <p class="diagnosis-label" id="diagnosis-label">Диагностика: Износ тормозных колодок</p>

    <!-- Order summary -->
    <div class="order-summary">
      <div class="summary-row">
        <span>Запчасти:</span>
        <span id="parts-cost">5 300 ₽</span>
      </div>
      <div class="summary-row">
        <span>Работы:</span>
        <span id="works-cost">2 000 ₽</span>
      </div>
      <div class="summary-divider"></div>
      <div class="summary-row summary-total">
        <span>Итого:</span>
        <span id="total-amount">7 300 ₽</span>
      </div>
    </div>

    <!-- Payment method selection -->
    <h3 class="section-title">Способ оплаты:</h3>
    <div class="payment-methods" id="payment-methods">
      <label class="payment-method-card">
        <input type="radio" name="payment_method" value="card" />
        <span class="method-icon">💳</span>
        <span class="method-info">
          <span class="method-name">Банковская карта</span>
          <span class="method-detail" id="card-detail">****4567 (Основная)</span>
        </span>
      </label>
      <label class="payment-method-card">
        <input type="radio" name="payment_method" value="sbp" checked />
        <span class="method-icon">📱</span>
        <span class="method-info">
          <span class="method-name">СБП</span>
          <span class="method-detail">Быстрый перевод</span>
        </span>
      </label>
      <label class="payment-method-card">
        <input type="radio" name="payment_method" value="apple_pay" id="apple-pay-radio" />
        <span class="method-icon">🍎</span>
        <span class="method-info">
          <span class="method-name">Apple Pay</span>
          <span class="method-detail">Biometric confirmation</span>
        </span>
      </label>
    </div>

    <!-- Pay button -->
    <button id="pay-btn" class="btn-primary btn-pay" onclick="processPayment()">
      Оплатить <span id="pay-amount">7 300 ₽</span>
    </button>

    <!-- Security note -->
    <p class="security-note">🔒 Данные защищены шифрованием</p>
  </div>
</section>
```

### Payment Result (7.2) — Web Platform

#### HTML Structure (Success)

```html
<section id="screen-72-success" class="screen" data-screen="payment-success" style="display: none;">
  <div class="header">
    <button class="btn-back" onclick="goBack()" aria-label="Back">&#8592;</button>
  </div>

  <div class="content billing-content">
    <!-- Success state -->
    <div class="result-icon success-icon">✅</div>
    <h2 class="result-title">Оплата прошла</h2>

    <div class="result-details">
      <p><strong>Сумма:</strong> <span id="result-amount">7 300 ₽</span></p>
      <p><strong>Способ:</strong> <span id="result-method">💳 Карта ****4567</span></p>
      <p><strong>Дата:</strong> <span id="result-date">2 окт 2026, 14:32</span></p>
      <p class="receipt-sent">Чек отправлен на email</p>
    </div>

    <div class="result-actions">
      <button class="btn-primary btn-result-primary" onclick="goToTechcard()">
        Перейти к техкарте
      </button>
      <button class="btn-secondary btn-result-secondary" onclick="goToParts()">
        🏪 Вернуться в каталог
      </button>
      <a href="#" class="btn-tertiary" onclick="goToDashboard()">На главную</a>
    </div>
  </div>
</section>
```

#### HTML Structure (Error)

```html
<section id="screen-72-error" class="screen" data-screen="payment-error" style="display: none;">
  <div class="header">
    <button class="btn-back" onclick="goBack()" aria-label="Back">&#8592;</button>
  </div>

  <div class="content billing-content">
    <!-- Error state -->
    <div class="result-icon error-icon">❌</div>
    <h2 class="result-title">Оплата не прошла</h2>

    <div class="result-details">
      <p><strong>Сумма:</strong> <span id="result-amount">7 300 ₽</span></p>
      <p><strong>Причина:</strong> <span id="error-reason">Карта отклонена</span></p>
    </div>

    <div class="result-actions">
      <button class="btn-primary btn-result-primary" onclick="retryPayment()">
        🔄 Попробовать снова
      </button>
      <button class="btn-secondary btn-result-secondary" onclick="goToParts()">
        🏪 Вернуться в каталог
      </button>
      <a href="#" class="btn-tertiary" onclick="goToDashboard()">Отмена</a>
    </div>
  </div>
</section>
```

### Payment History (7.3) — Web Platform

#### HTML Structure

```html
<section id="screen-73" class="screen" data-screen="payment-history" style="display: none;">
  <div class="header">
    <button class="btn-back" onclick="goBack()" aria-label="Back">&#8592;</button>
    <button class="btn-filter" onclick="openFilters()" aria-label="Filter">🔍 Фильтры</button>
    <button class="btn-support" onclick="openSupport()" aria-label="Open support menu">&#9881;</button>
  </div>

  <div class="content billing-content">
    <h2 class="screen-title">История платежей</h2>

    <!-- Active filter chips -->
    <div class="filter-chips" id="filter-chips" style="display: none;">
      <span class="chip" data-filter="method">💳 Карта <span class="chip-remove">&times;</span></span>
      <span class="chip" data-filter="status">success <span class="chip-remove">&times;</span></span>
    </div>

    <!-- Date groups -->
    <div id="payment-groups">
      <!-- Today -->
      <h3 class="date-group-title">── Сегодня ──</h3>
      <div class="payment-card success" data-payment-id="pay-001">
        <div class="card-header">
          <span class="card-icon">✅</span>
          <span class="card-status">Оплата прошла</span>
        </div>
        <div class="card-body">
          <p class="card-description">Тормозные колодки Camry</p>
          <div class="card-meta">
            <span class="card-amount">12 800 ₽</span>
            <span class="card-method">💳 Карта ****4567</span>
            <span class="card-time">14:32</span>
          </div>
        </div>
        <div class="card-actions">
          <button class="btn-receipt" onclick="downloadReceipt('pay-001')">Скачать чек</button>
        </div>
      </div>

      <!-- Yesterday / Past dates -->
      <h3 class="date-group-title">── 3 октября ──</h3>
      <div class="payment-card failed" data-payment-id="pay-002">
        <div class="card-header">
          <span class="card-icon">❌</span>
          <span class="card-status">Оплата отклонена</span>
        </div>
        <div class="card-body">
          <p class="card-description">Подборка "Подвеска"</p>
          <div class="card-meta">
            <span class="card-amount">25 400 ₽</span>
            <span class="card-method">💳 Карта ****8901</span>
            <span class="card-time">10:15</span>
            <span class="card-error">Карта отклонена</span>
          </div>
        </div>
        <div class="card-actions">
          <button class="btn-retry" onclick="retryPayment('pay-002')">Попробовать снова</button>
        </div>
      </div>
    </div>

    <!-- Empty state -->
    <div class="empty-state" id="empty-state" style="display: none;">
      <p>Пока нет платежей.</p>
      <button class="btn-primary" onclick="goToPayment()">Начать оплату</button>
    </div>
  </div>
</section>
```

---

## CSS Classes

### Payment Method Selection (7.1)

| Element | CSS Class | Styles |
|---------|-----------|--------|
| Billing content | `.billing-content` | `display: flex; flex-direction: column; align-items: center; padding: 32px;` |
| Order summary | `.order-summary` | `width: 100%; background: #F9FAFB; padding: 16px; border-radius: 8px; margin: 16px 0;` |
| Summary row | `.summary-row` | `display: flex; justify-content: space-between; padding: 4px 0;` |
| Summary total | `.summary-total` | `font-weight: bold; font-size: 18px; border-top: 1px solid #D1D5DB; padding-top: 8px;` |
| Payment methods | `.payment-methods` | `display: flex; flex-direction: column; gap: 8px; margin: 16px 0;` |
| Payment method card | `.payment-method-card` | `display: flex; align-items: center; padding: 12px 16px; border: 2px solid #D1D5DB; border-radius: 8px; cursor: pointer;` |
| Payment method card (selected) | `.payment-method-card:has(input:checked)` | `border-color: #1E40AF; background: #EFF6FF;` |
| Method icon | `.method-icon` | `font-size: 24px; margin-right: 12px;` |
| Pay button | `.btn-pay` | `width: 100%; padding: 16px; background: #1E40AF; color: white; border: none; border-radius: 8px; font-size: 18px; font-weight: bold;` |
| Security note | `.security-note` | `text-align: center; font-size: 12px; color: #6B7280; margin-top: 16px;` |

### Payment Result (7.2)

| Element | CSS Class | Styles |
|---------|-----------|--------|
| Result icon | `.result-icon` | `font-size: 64px; margin: 24px 0;` |
| Success icon | `.success-icon` | `color: #22C55E;` |
| Error icon | `.error-icon` | `color: #EF4444;` |
| Result title | `.result-title` | `font-size: 24px; margin: 16px 0;` |
| Result details | `.result-details` | `width: 100%; margin: 16px 0;` |
| Result actions | `.result-actions` | `display: flex; flex-direction: column; gap: 12px; width: 100%;` |
| Primary result button | `.btn-result-primary` | `width: 100%; padding: 18px; background: #1E40AF; color: white; border: none; border-radius: 8px; font-size: 16px; font-weight: bold;` |
| Secondary result button | `.btn-result-secondary` | `width: 100%; padding: 14px; background: white; color: #1E40AF; border: 2px solid #1E40AF; border-radius: 8px; font-size: 16px;` |
| Tertiary link | `.btn-tertiary` | `color: #6B7280; text-decoration: none; text-align: center;` |

### Payment History (7.3)

| Element | CSS Class | Styles |
|---------|-----------|--------|
| Date group | `.date-group-title` | `font-size: 14px; color: #6B7280; margin: 16px 0 8px 0;` |
| Payment card | `.payment-card` | `border: 1px solid #E5E7EB; border-radius: 8px; padding: 16px; margin: 8px 0;` |
| Payment card (success) | `.payment-card.success` | `border-left: 4px solid #22C55E;` |
| Payment card (failed) | `.payment-card.failed` | `border-left: 4px solid #EF4444;` |
| Payment card (pending) | `.payment-card.pending` | `border-left: 4px solid #EAB308;` |
| Card header | `.card-header` | `display: flex; align-items: center; gap: 8px; margin-bottom: 8px;` |
| Card actions | `.card-actions` | `margin-top: 12px; padding-top: 12px; border-top: 1px solid #F3F4F6;` |
| Filter chips | `.filter-chips` | `display: flex; flex-wrap: wrap; gap: 8px; margin: 8px 0;` |
| Chip | `.chip` | `background: #EFF6FF; color: #1E40AF; padding: 4px 12px; border-radius: 16px; font-size: 12px;` |
| Chip remove | `.chip-remove` | `margin-left: 4px; cursor: pointer;` |

---

## JavaScript API Client

```javascript
// File: js/billing.js

class BillingAPI {
  constructor() {
    this.baseUrl = '/api/v1';
  }

  // Get available payment methods
  async getPaymentMethods() {
    const response = await fetch(`${this.baseUrl}/billing/methods`, {
      method: 'GET',
      headers: { 'Content-Type': 'application/json' }
    });
    return response.json();
  }

  // Process payment
  async processPayment(amount, paymentMethod, idempotencyKey) {
    const response = await fetch(`${this.baseUrl}/billing/pay`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Idempotency-Key': idempotencyKey
      },
      body: JSON.stringify({ amount, payment_method: paymentMethod })
    });
    return response.json();
  }

  // Retry failed payment
  async retryPayment(paymentId) {
    const response = await fetch(`${this.baseUrl}/billing/retry/${paymentId}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' }
    });
    return response.json();
  }

  // Download receipt
  async downloadReceipt(paymentId) {
    const response = await fetch(`${this.baseUrl}/billing/receipt/${paymentId}`, {
      method: 'GET',
      headers: { 'Content-Type': 'application/json' }
    });
    if (response.ok) {
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `receipt_${paymentId}.pdf`;
      a.click();
      window.URL.revokeObjectURL(url);
    }
    return response;
  }

  // Get payment history
  async getPaymentHistory(limit = 20, offset = 0) {
    const response = await fetch(
      `${this.baseUrl}/billing/history?limit=${limit}&offset=${offset}`,
      { headers: { 'Content-Type': 'application/json' } }
    );
    return response.json();
  }
}

// Initialize billing API client
const billingApi = new BillingAPI();

// Generate unique idempotency key
function generateIdempotencyKey() {
  return `bk_${Date.now()}_${Math.random().toString(36).substring(2, 9)}`;
}
```

---

## Navigation

| Action | Navigation | Code |
|--------|-----------|------|
| Payment → Success | `showScreen('screen-72-success')` | After API success response |
| Payment → Error | `showScreen('screen-72-error')` | After API error response |
| Result → TechCard | `showScreen('screen-62')` | "Перейти к техкарте" button |
| Result → Parts | `showScreen('screen-41')` | "Вернуться в каталог" button |
| Result → Dashboard | `showScreen('screen-21')` | "На главную" / "Отмена" |
| History → Payment | `showScreen('screen-71')` | "Попробовать снова" with pre-filled data |
| Deep link | URL hash | `#screen-73` for history |

---

## Accessibility

| Element | ARIA Role | ARIA Label |
|---------|-----------|------------|
| Screen | `role="main"` | — |
| Payment methods | `role="radiogroup"` | "Payment method" |
| Radio inputs | `role="radio"` | Card / SBP / Apple Pay |
| Pay button | `role="button"` | "Pay {amount}" |
| Result icons | `role="img"` | "Payment successful" / "Payment failed" |
| Receipt button | `role="button"` | "Download receipt" |
| Retry button | `role="button"` | "Retry payment" |
| Filter chips | `role="tag"` | Active filter name |
| Error state | `role="alert"` | Error message |
| Loading state | `role="status"` | "Loading payments..." |

---

## Implementation Checklist

- [x] HTML section with id="screen-71" (payment method)
- [x] HTML section with id="screen-72-success" and id="screen-72-error" (payment result)
- [x] HTML section with id="screen-73" (payment history)
- [x] CSS class mapping (base.css → components.css)
- [x] JS API client methods for all billing actions
- [x] Navigation handlers (goBack, showScreen, result transitions)
- [x] ARIA roles/labels for accessibility
- [x] Error handling (try/catch with error banner)
- [x] Loading states (spinner on Pay button)
- [x] Support button [⚙️] in header
- [x] SBP default selection (checked radio)
- [x] Order summary calculation (parts + works = total)
- [x] Idempotency key generation for payment retries
- [x] Date grouping in payment history (Today / Yesterday / Dates)
- [x] Filter chips display and removal
- [x] Receipt download (PDF blob)

---

## Test Coverage

| Test File | Tests | Status |
|-----------|-------|:------:|
| `tests/tests/billing.spec.ts` | Payment method selection, pay flow, result states | ✅ |
| `tests/fixtures/page-objects/billing-page.ts` | Page Object | ✅ |
| `tests/fixtures/page-objects/payment-history-page.ts` | History filtering | ✅ |

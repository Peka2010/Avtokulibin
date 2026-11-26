---
spec: techcards-web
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
js_files: ["js/api.js", "js/techcards.js"]
related_tests: ["src/web/tests/tests/techcards.spec.ts", "src/web/tests/fixtures/page-objects/techcards-page.ts"]
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "Web platform spec created"
---

# TechCards Screens — Web Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** Web SPA (Vanilla JS + HTML + CSS)

---

## Screen Implementation

### Generate TechCard (6.1) — Web Platform

#### HTML Structure

```html
<section id="screen-61" class="screen" data-screen="generate-techcard" style="display: none;">
  <div class="header">
    <button class="btn-back" onclick="goBack()" aria-label="Back">&#8592;</button>
    <button class="btn-support" onclick="openSupport()" aria-label="Open support menu">&#9881;</button>
  </div>

  <div class="content techcards-content">
    <h2 class="screen-title">Формирование техкарты</h2>
    <p class="diagnosis-label" id="diagnosis-label">Диагностика: Износ тормозных колодок</p>
    <p class="car-label" id="car-label">Toyota Camry 2020</p>

    <h3 class="section-title">Выберите подборку:</h3>

    <div class="collections-list" id="collections-list">
      <!-- Collection cards -->
      <div class="collection-card" data-collection-id="col-001">
        <h4 class="card-title">🔧 Тормоза — Camry 2020</h4>
        <p class="card-meta">4 запчастей · 12 800 ₽</p>
        <button class="btn-select" onclick="selectCollection('col-001')">Выбрать</button>
      </div>

      <div class="collection-card" data-collection-id="col-auto">
        <h4 class="card-title">Диагностика: Износ колодок</h4>
        <p class="card-meta">(Авто-сгенерированная) 4 позиции · 12 800 ₽</p>
        <button class="btn-select" onclick="selectCollection('col-auto')">Выбрать</button>
      </div>
    </div>
  </div>
</section>
```

### View TechCard (6.2) — Web Platform

#### HTML Structure

```html
<section id="screen-62" class="screen" data-screen="view-techcard" style="display: none;">
  <div class="header">
    <button class="btn-back" onclick="goBack()" aria-label="Back">&#8592;</button>
    <button class="btn-share" onclick="shareTechcard()" aria-label="Share">Share</button>
    <button class="btn-export" onclick="exportTechcard()" aria-label="Export">Export</button>
    <button class="btn-support" onclick="openSupport()" aria-label="Open support menu">&#9881;</button>
  </div>

  <div class="content techcards-content">
    <h2 class="screen-title">Техкарта</h2>
    <p class="car-name" id="techcard-car">Toyota Camry 2020</p>
    <p class="diagnosis-summary" id="techcard-diagnosis">Диагностика: Износ тормозных колодок</p>
    <p class="generated-date" id="techcard-date">Сгенерирована: 2 окт 2026</p>

    <!-- Works section -->
    <h3 class="section-title">📋 Выполняемые работы:</h3>
    <div class="works-list" id="works-list">
      <div class="work-item" data-step="1">1. Снять колесо</div>
      <div class="work-item" data-step="2">2. Снять суппорт</div>
      <div class="work-item" data-step="3">3. Заменить колодки</div>
      <div class="work-item" data-step="4">4. Проверить диск</div>
      <div class="work-item" data-step="5">5. Сборка и проверка</div>
    </div>

    <!-- Parts section -->
    <h3 class="section-title">📦 Необходимые запчасти:</h3>
    <div class="parts-list" id="techcard-parts">
      <div class="part-item" data-part-id="part-001">
        <span class="part-name">Тормозные колодки Brembo GBG2487</span>
        <span class="part-article">Арт: GBG2487T</span>
        <span class="part-price">4 500 ₽ · x2</span>
      </div>
      <div class="part-item" data-part-id="part-002">
        <span class="part-name">Тормозная жидкость ATE 0.5л</span>
        <span class="part-article">Арт: 13.0441</span>
        <span class="part-price">800 ₽</span>
      </div>
    </div>

    <!-- Total -->
    <div class="order-summary">
      <div class="summary-row summary-total">
        <span>Итого запчастей:</span>
        <span id="total-parts-cost">5 300 ₽</span>
      </div>
    </div>

    <!-- Actions -->
    <div class="action-buttons">
      <button class="btn-primary btn-download" onclick="downloadDocx()">
        ⬇ Скачать DOCX
      </button>
      <div class="action-row">
        <button class="btn-secondary" onclick="openReviewModal()">Пересмотреть</button>
        <button class="btn-danger" onclick="confirmDelete()">Удалить</button>
      </div>
    </div>

    <!-- Re-generate section (if version > 1) -->
    <div class="regenerate-section" id="regenerate-section" style="display: none;">
      <h3 class="section-title">─ История версий ─</h3>
      <div class="version-list" id="version-list">
        <div class="version-item active">
          <span class="version-id">#TK-043</span>
          <span class="version-name">«Износ колодок v2»</span>
          <span class="version-date">сегодня</span>
        </div>
        <div class="version-item">
          <span class="version-id">#TK-042</span>
          <span class="version-name">«Износ колодок»</span>
          <span class="version-date">вчера</span>
        </div>
        <div class="version-item">
          <span class="version-id">#TK-041</span>
          <span class="version-name">«Стук в подвеске»</span>
          <span class="version-date">3 дня</span>
        </div>
      </div>

      <button class="btn-secondary btn-regenerate" id="regenerate-btn" onclick="openRegenerateModal()">
        🔄 Сгенерировать заново (v2)
      </button>
    </div>
  </div>

  <!-- Review modal -->
  <div id="review-modal" class="modal-overlay" style="display: none;">
    <div class="modal-content">
      <h3>Пересмотр</h3>
      <p>Что уточнить?</p>
      <div class="modal-actions">
        <button class="btn-primary" onclick="reviewAddParts()">Добавить запчасти</button>
        <button class="btn-primary" onclick="reviewEditWorks()">Изменить работы</button>
        <button class="btn-primary" onclick="reviewAddNotes()">Добавить замечания</button>
        <button class="btn-secondary" onclick="closeReviewModal()">Отмена</button>
      </div>
    </div>
  </div>

  <!-- Regenerate confirmation modal -->
  <div id="regenerate-modal" class="modal-overlay" style="display: none;">
    <div class="modal-content regenerate-modal">
      <h3>Повторная генерация</h3>
      <p>Сгенерировать новую техкарту?</p>

      <div class="diagnosis-preview">
        <h4>На основе диагностики:</h4>
        <p>📌 Износ тормозных колодок (v2)</p>
        <ul>
          <li>Симптом: Стук в задней части</li>
          <li>Локация: Задняя подвеска</li>
          <li>Раундов уточнений: 2</li>
          <li>Уверенность: 91%</li>
        </ul>
        <p>Запчасти: 4 позиции · 12 800 ₽</p>
        <p class="modal-hint">Старая техкарта будет сохранена в истории</p>
      </div>

      <div class="modal-actions">
        <button class="btn-primary" id="regenerate-confirm-btn" onclick="confirmRegenerate()">
          Сгенерировать
        </button>
        <button class="btn-secondary" onclick="closeRegenerateModal()">Отмена</button>
      </div>
    </div>
  </div>
</section>
```

### TechCard History (8.2) — Web Platform

#### HTML Structure

```html
<section id="screen-82" class="screen" data-screen="techcard-history" style="display: none;">
  <div class="header">
    <button class="btn-back" onclick="goBack()" aria-label="Back">&#8592;</button>
    <button class="btn-support" onclick="openSupport()" aria-label="Open support menu">&#9881;</button>
  </div>

  <div class="content techcards-content">
    <h2 class="screen-title">История техкарт</h2>

    <!-- Empty state -->
    <div class="empty-state" id="techcards-empty" style="display: none;">
      <p>Пока нет техкарт.</p>
    </div>

    <!-- Techcards list -->
    <div class="techcards-list" id="techcards-list">
      <div class="techcard-card" data-techcard-id="tk-001">
        <div class="card-content">
          <h4 class="card-title">Toyota Camry 2020</h4>
          <p class="card-diagnosis">Износ тормозных колодок</p>
          <p class="card-meta">2 окт 2026</p>
        </div>
        <div class="card-actions">
          <button class="btn-card-open" onclick="openTechcard('tk-001')">Открыть</button>
          <button class="btn-card-download" onclick="downloadTechcard('tk-001')">Скачать</button>
        </div>
      </div>
    </div>
  </div>
</section>
```

---

## CSS Classes

### View TechCard (6.2)

| Element | CSS Class | Styles |
|---------|-----------|--------|
| Techcards content | `.techcards-content` | `display: flex; flex-direction: column; align-items: center; padding: 32px;` |
| Works list | `.works-list` | `display: flex; flex-direction: column; gap: 8px; margin: 12px 0;` |
| Work item | `.work-item` | `padding: 8px 12px; background: #F9FAFB; border-radius: 6px; font-size: 14px;` |
| Parts list | `.parts-list` | `display: flex; flex-direction: column; gap: 8px; margin: 12px 0;` |
| Part item | `.part-item` | `display: flex; flex-direction: column; padding: 8px 12px; background: #F9FAFB; border-radius: 6px; gap: 2px;` |
| Part name | `.part-name` | `font-weight: 500;` |
| Part article | `.part-article` | `font-size: 12px; color: #6B7280;` |
| Part price | `.part-price` | `font-size: 12px; color: #6B7280;` |
| Action buttons | `.action-buttons` | `display: flex; flex-direction: column; gap: 12px; width: 100%; margin-top: 16px;` |
| Action row | `.action-row` | `display: flex; gap: 12px;` |
| Download button | `.btn-download` | `width: 100%; padding: 16px; background: #1E40AF; color: white; border: none; border-radius: 8px; font-size: 16px;` |
| Danger button | `.btn-danger` | `padding: 14px; background: none; color: #EF4444; border: 2px solid #EF4444; border-radius: 8px;` |
| Regenerate section | `.regenerate-section` | `width: 100%; margin-top: 24px; padding-top: 16px; border-top: 1px solid #E5E7EB;` |
| Version list | `.version-list` | `display: flex; flex-direction: column; gap: 8px; margin: 8px 0;` |
| Version item | `.version-item` | `display: flex; gap: 12px; padding: 8px 12px; border-radius: 6px; font-size: 13px;` |
| Version item (active) | `.version-item.active` | `background: #EFF6FF;` |

### Modal

| Element | CSS Class | Styles |
|---------|-----------|--------|
| Modal overlay | `.modal-overlay` | `position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,0.5); display: flex; align-items: center; justify-content: center; z-index: 1000;` |
| Modal content | `.modal-content` | `background: white; padding: 24px; border-radius: 16px; max-width: 400px; width: 100%;` |
| Regenerate modal | `.regenerate-modal` | `max-width: 480px;` |
| Diagnosis preview | `.diagnosis-preview` | `padding: 16px; background: #F9FAFB; border-radius: 8px; margin: 12px 0;` |
| Modal hint | `.modal-hint` | `color: #6B7280; font-size: 13px; font-style: italic;` |

### Generate (6.1)

| Element | CSS Class | Styles |
|---------|-----------|--------|
| Collections list | `.collections-list` | `display: flex; flex-direction: column; gap: 12px;` |
| Collection card | `.collection-card` | `border: 1px solid #E5E7EB; border-radius: 8px; padding: 16px;` |
| Select button | `.btn-select` | `padding: 8px 16px; background: #1E40AF; color: white; border: none; border-radius: 6px; cursor: pointer;` |

---

## JavaScript API Client

```javascript
// File: js/techcards.js

class TechcardsAPI {
  constructor() {
    this.baseUrl = '/api/v1';
  }

  // Generate techcard
  async generateTechcard(diagnosisId, carId, parts) {
    const response = await fetch(`${this.baseUrl}/techcards/generate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ diagnosis_id: diagnosisId, car_id: carId, parts })
    });
    return response.json();
  }

  // Get techcard
  async getTechcard(techcardId) {
    const response = await fetch(`${this.baseUrl}/techcards/${techcardId}`, {
      headers: { 'Content-Type': 'application/json' }
    });
    return response.json();
  }

  // Download techcard as DOCX
  async downloadDocx(techcardId) {
    const response = await fetch(`${this.baseUrl}/techcards/${techcardId}/download`, {
      headers: { 'Content-Type': 'application/json' }
    });
    if (response.ok) {
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `autokulibin_techcard_${techcardId}.docx`;
      a.click();
      window.URL.revokeObjectURL(url);
    }
    return response;
  }

  // Delete techcard
  async deleteTechcard(techcardId) {
    const response = await fetch(`${this.baseUrl}/techcards/${techcardId}`, {
      method: 'DELETE',
      headers: { 'Content-Type': 'application/json' }
    });
    return response.json();
  }

  // Re-generate techcard
  async regenerateTechcard(diagnosisId, carId, parts) {
    const response = await fetch(`${this.baseUrl}/techcards/regenerate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ diagnosis_id: diagnosisId, car_id: carId, parts })
    });
    return response.json();
  }

  // Check generation status
  async getTechcardStatus(techcardId) {
    const response = await fetch(`${this.baseUrl}/techcards/${techcardId}/status`, {
      headers: { 'Content-Type': 'application/json' }
    });
    return response.json();
  }

  // Get techcard history
  async getTechcardHistory() {
    const response = await fetch(`${this.baseUrl}/techcards`, {
      headers: { 'Content-Type': 'application/json' }
    });
    return response.json();
  }
}

// Initialize techcards API client
const techcardsApi = new TechcardsAPI();
```

---

## Navigation

| Action | Navigation | Code |
|--------|-----------|------|
| Generate → View | `showScreen('screen-62')` | After POST /generate |
| View → Review | `document.getElementById('review-modal').style.display = 'flex'` | [Пересмотреть] |
| View → Download | `techcardsApi.downloadDocx(id)` | [Скачать DOCX] |
| View → Regenerate | `document.getElementById('regenerate-modal').style.display = 'flex'` | [Сгенерировать заново] |
| View → Delete | Delete API → refresh | [Удалить] |
| History → View | `showScreen('screen-62')` | [Открыть] |
| History → Download | `techcardsApi.downloadDocx(id)` | [Скачать] |
| Support | `openSupport()` | [⚙️] |
| Deep link | URL hash | `#screen-62?tk=tk-001` |

---

## Accessibility

| Element | ARIA Role | ARIA Label |
|---------|-----------|------------|
| Screen | `role="main"` | — |
| Works list | `role="list"` | "List of works" |
| Part item | `role="listitem"` | Part name |
| Download button | `role="button"` | "Download DOCX" |
| Regenerate button | `role="button"` | "Re-generate techcard" |
| Delete button | `role="button"` | "Delete techcard" |
| Review modal | `role="dialog"` | "Review techcard" |
| Regenerate modal | `role="dialog"` | "Re-generate confirmation" |
| Loading spinner | `role="progressbar"` | Generation progress |
| Error banner | `role="alert"` | Error message |

---

## Implementation Checklist

- [x] HTML section with id="screen-61" (generate)
- [x] HTML section with id="screen-62" (view)
- [x] HTML section with id="screen-82" (history)
- [x] Modals: review, regenerate confirmation
- [x] CSS class mapping (base.css → components.css)
- [x] JS API client methods for all techcard actions
- [x] Navigation handlers (goBack, showScreen, modals)
- [x] ARIA roles/labels for accessibility
- [x] Error handling (try/catch with error banner)
- [x] Loading states (spinner during generation)
- [x] Progress bar for regeneration (30/60/85/100%)
- [x] Support button [⚙️] in header
- [x] Version history display
- [x] DOCX download (blob + anchor)
- [x] Re-generation with version tracking

---

## Test Coverage

| Test File | Tests | Status |
|-----------|-------|:------:|
| `tests/tests/techcards.spec.ts` | Generate, view, download, regenerate | ✅ |
| `tests/fixtures/page-objects/techcards-page.ts` | Page Object | ✅ |
| `tests/fixtures/page-objects/techcard-detail-page.ts` | View and edit | ✅ |

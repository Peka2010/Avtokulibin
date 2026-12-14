---
spec: diagnosis-web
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
js_files: ["js/api.js", "js/api-diagnosis.js"]
related_tests: ["src/web/tests/tests/diagnosis.spec.ts", "src/web/tests/fixtures/page-objects/diagnosis-page.ts", "src/web/tests/fixtures/page-objects/diagnosis-filter-page.ts"]
change_log:
  - date: "2026-11-13"
    version: "1.0.0"
    description: "Web platform spec created"
---

# Diagnosis Screens — Web Platform Extension

> **Extends:** `spec.md` (shared base spec)
> **Platform:** Web SPA (Vanilla JS + HTML + CSS)

---

## Screen Implementation

### Select Car for Diagnosis (3.1) — Web Platform

```html
<section id="screen-31" class="screen" data-screen="diagnosis-select-car" style="display: none;">
  <div class="header">
    <button class="btn-back" onclick="goBack()" aria-label="Back">&#8592;</button>
    <h1 class="screen-title">Выберите автомобиль</h1>
  </div>

  <div class="content">
    <div id="car-selection-list"></div>
    <div class="add-new-car-link" onclick="navigateTo('screen-22')">
      Нет подходящего авто? Добавить новый →
    </div>

    <button class="btn-support" onclick="openSupport()" aria-label="Open support menu">&#9881;</button>
  </div>
</section>
```

### Symptom Input (3.2) — Web Platform

```html
<section id="screen-32" class="screen" data-screen="diagnosis-symptom-input" style="display: none;">
  <div class="header">
    <button class="btn-back" onclick="goBack()" aria-label="Back">&#8592;</button>
    <div class="char-counter" id="char-counter">0/2000</div>
  </div>

  <div class="content">
    <div class="car-context" id="car-context"></div>

    <h2>Опишите проблему</h2>
    <p class="hint">Чем подробнее — тем точнее диагностика</p>

    <div class="form-group">
      <textarea
        id="query-text"
        class="input-field textarea-field"
        placeholder="Что происходит с автомобилем?"
        rows="4"
        maxlength="2000"
        oninput="updateCharCounter()"
      ></textarea>
    </div>

    <!-- Symptom tags -->
    <div class="tags-section">
      <h3>Симптомы:</h3>
      <div class="tags-input-group" id="symptom-tags-container">
        <div class="tags-display" id="symptom-tags"></div>
        <input
          type="text"
          id="symptom-tag-input"
          class="input-field tag-input"
          placeholder="Добавить симптом..."
          onkeydown="handleTagInput(event, 'symptom')"
        />
      </div>
      <button class="btn-link" onclick="addSymptomTag()">+ Добавить симптом</button>
    </div>

    <!-- Location tags -->
    <div class="tags-section">
      <h3>Локация:</h3>
      <div class="tags-input-group" id="location-tags-container">
        <div class="tags-display" id="location-tags"></div>
        <input
          type="text"
          id="location-tag-input"
          class="input-field tag-input"
          placeholder="Добавить локацию..."
          onkeydown="handleTagInput(event, 'location')"
        />
      </div>
      <button class="btn-link" onclick="addLocationTag()">+ Добавить локацию</button>
    </div>

    <button class="btn-primary" id="start-diagnosis-btn" disabled onclick="startDiagnosis()">
      Диагностика
    </button>

    <button class="btn-support" onclick="openSupport()" aria-label="Open support menu">&#9881;</button>
  </div>
</section>
```

### Diagnosis Process (3.3) — Web Platform

```html
<section id="screen-33" class="screen" data-screen="diagnosis-process" style="display: none;">
  <div class="header">
    <button class="btn-back" onclick="goBack()" aria-label="Back">&#8592;</button>
    <div class="header-car-context" id="header-car-context"></div>
    <button class="btn-problem" onclick="openProblemSheet()">[Problem]</button>
  </div>

  <!-- Progress bar (always visible) -->
  <div class="diagnosis-progress" id="diagnosis-progress">
    <div class="progress-bar" id="progress-bar">
      <div class="progress-fill" id="progress-fill" style="width: 0%;"></div>
    </div>
    <div class="progress-label" id="progress-label">Analyzing symptoms...</div>
  </div>

  <div class="content">
    <!-- Dynamic content area (changes per phase) -->
    <div id="diagnosis-content">
      <!-- Phase 1: Analyzing - streaming text -->
      <div class="streaming-text" id="streaming-text" style="display: none;">
        <div class="ai-message">
          <span class="message-icon">🤖</span>
          <span class="message-text" id="streaming-content">Searching for information...</span>
          <span class="typing-cursor" id="typing-cursor">|</span>
        </div>
      </div>

      <!-- Phase 2: Clarifying - chat -->
      <div class="chat-container" id="chat-container" style="display: none;">
        <div class="chat-messages" id="chat-messages"></div>
      </div>

      <!-- Phase 3: Synthesizing - progress indicators -->
      <div class="synthesis-progress" id="synthesis-progress" style="display: none;">
        <div class="progress-item" id="progress-parts">
          <div class="progress-spinner"></div>
          <span>Picking analogs...</span>
        </div>
        <div class="progress-item" id="progress-compat">
          <div class="progress-spinner"></div>
          <span>Checking compatibility...</span>
        </div>
      </div>

      <!-- Phase 4: Ready -->
      <div class="ready-section" id="ready-section" style="display: none;">
        <button class="btn-primary" onclick="showResult()">Show Result</button>
      </div>

      <!-- Error state -->
      <div class="error-banner" id="diagnosis-error" style="display: none;">
        <span>Error.</span>
        <button class="btn-link" onclick="retryDiagnosis()">Retry?</button>
      </div>
    </div>
  </div>

  <!-- Footer (visible only in Clarifying phase) -->
  <div class="diagnosis-footer" id="diagnosis-footer" style="display: none;">
    <input
      type="text"
      id="chat-input"
      class="input-field chat-input"
      placeholder="Type answer..."
      onkeydown="handleChatKeyDown(event)"
    />
    <button class="btn-send" id="send-btn" onclick="sendChatAnswer()" disabled>
      Send
    </button>
  </div>

  <!-- Problem overlay sheet -->
  <div class="problem-sheet" id="problem-sheet" style="display: none;" onclick="closeProblemSheet()">
    <div class="problem-sheet-content" onclick="event.stopPropagation()">
      <h3>Problem Description</h3>
      <pre id="problem-text"></pre>
    </div>
  </div>

  <button class="btn-support" onclick="openSupport()" aria-label="Open support menu">&#9881;</button>
</section>
```

### Diagnosis Result (3.4) — Web Platform

```html
<section id="screen-34" class="screen" data-screen="diagnosis-result" style="display: none;">
  <div class="header">
    <button class="btn-back" onclick="navigateTo('screen-21')" aria-label="To Garage">&#8592;</button>
    <h1 class="screen-title">Diagnosis Result</h1>
    <button class="btn-new-diagnosis" onclick="startNewDiagnosis()">🔍New</button>
  </div>

  <div class="content">
    <div class="result-meta" id="result-meta"></div>

    <!-- Overall confidence -->
    <div class="confidence-bar" id="overall-confidence">
      <div class="confidence-label">Overall AI confidence</div>
      <div class="confidence-fill" id="confidence-fill"></div>
      <div class="confidence-value" id="confidence-value"></div>
    </div>

    <!-- Causes list -->
    <div id="causes-list"></div>

    <!-- Action buttons -->
    <div class="result-actions">
      <button class="btn-secondary" onclick="clarifyDiagnosis()">Clarify Diagnosis</button>
      <button class="btn-primary" onclick="confirmDiagnosis()">Confirm Diagnosis</button>
    </div>

    <button class="btn-support" onclick="openSupport()" aria-label="Open support menu">&#9881;</button>
  </div>
</section>
```

### Diagnosis History (8.1) — Web Platform

```html
<section id="screen-81" class="screen" data-screen="diagnosis-history" style="display: none;">
  <div class="header">
    <button class="btn-back" onclick="goBack()" aria-label="Back">&#8592;</button>
    <h1 class="screen-title">Diagnosis History</h1>
    <button class="btn-filter" onclick="showFilterPanel()">[Filter]</button>
    <button class="btn-sort" onclick="openSortMenu()">[Sort]</button>
  </div>

  <div class="content">
    <!-- Active filters -->
    <div class="filter-chips" id="filter-chips"></div>

    <!-- Grouped by date -->
    <div id="history-grouped"></div>

    <button class="btn-load-more" id="load-more-btn" onclick="loadMore()">
      Load More
    </button>

    <button class="btn-support" onclick="openSupport()" aria-label="Open support menu">&#9881;</button>
  </div>
</section>
```

#### CSS Classes

| Element | CSS Class | Styles |
|---------|-----------|--------|
| Textarea | `.textarea-field` | `width: 100%; padding: 12px; border: 1px solid #D1D5DB; border-radius: 8px; resize: vertical; font-size: 16px;` |
| Tags section | `.tags-section` | `margin: 16px 0;` |
| Tags display | `.tags-display` | `display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 8px;` |
| Tag chip | `.tag-chip` | `display: inline-flex; align-items: center; padding: 4px 12px; background: #DBEAFE; color: #1E40AF; border-radius: 16px; font-size: 14px;` |
| Tag remove | `.tag-remove` | `margin-left: 4px; cursor: pointer; color: #EF4444;` |
| Char counter | `.char-counter` | `font-size: 14px; color: #6B7280;` |
| Progress bar | `.diagnosis-progress` | `padding: 16px; background: #F9FAFB;` |
| Progress fill | `.progress-fill` | `height: 4px; background: #1E40AF; transition: width 0.3s;` |
| Progress label | `.progress-label` | `font-size: 14px; color: #374151; margin-top: 8px;` |
| Chat container | `.chat-container` | `flex: 1; overflow-y: auto; padding: 16px;` |
| Chat messages | `.chat-messages` | `display: flex; flex-direction: column; gap: 12px;` |
| AI message | `.ai-message` | `display: flex; align-items: flex-start; gap: 8px; padding: 12px; background: #F9FAFB; border-radius: 12px; max-width: 85%;` |
| User message | `.user-message` | `display: flex; align-items: flex-start; gap: 8px; padding: 12px; background: #DBEAFE; border-radius: 12px; margin-left: auto; max-width: 85%;` |
| Footer | `.diagnosis-footer` | `position: fixed; bottom: 60px; left: 0; right: 0; padding: 12px 16px; background: white; border-top: 1px solid #E5E7EB; display: flex; gap: 8px;` |
| Chat input | `.chat-input` | `flex: 1; padding: 12px; border: 1px solid #D1D5DB; border-radius: 24px; font-size: 16px;` |
| Send button | `.btn-send` | `padding: 12px 20px; background: #1E40AF; color: white; border: none; border-radius: 24px; cursor: pointer;` |
| Problem sheet | `.problem-sheet` | `position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,0.5); z-index: 200;` |
| Problem content | `.problem-sheet-content` | `position: absolute; bottom: 0; left: 0; right: 0; background: white; border-radius: 16px 16px 0 0; padding: 24px; max-height: 70vh; overflow-y: auto;` |
| Confidence bar | `.confidence-bar` | `padding: 16px; background: #F9FAFB; border-radius: 8px; margin: 16px 0;` |
| Confidence fill | `.confidence-fill` | `height: 8px; background: #E5E7EB; border-radius: 4px; overflow: hidden; margin: 8px 0;` |
| Confidence value | `.confidence-value` | `font-weight: 600; font-size: 18px;` |
| Cause card | `.cause-card` | `padding: 16px; background: #F9FAFB; border-radius: 8px; margin: 8px 0;` |
| Cause actions | `.cause-actions` | `display: flex; gap: 8px; margin-top: 12px;` |
| Result actions | `.result-actions` | `display: flex; gap: 8px; margin: 16px 0;` |
| Filter chips | `.filter-chips` | `display: flex; flex-wrap: wrap; gap: 8px; margin: 8px 0;` |

#### JavaScript API Client

```javascript
// File: js/api-diagnosis.js

class DiagnosisAPI {
  constructor() {
    this.baseUrl = '/api/v1';
  }

  // Create diagnosis
  async createDiagnosis(carId, queryText, symptomTags, locationTags) {
    const response = await fetch(`${this.baseUrl}/diagnose`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${auth.getToken()}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        car_id: carId,
        query_text: queryText,
        symptom_tags: symptomTags || [],
        location_tags: locationTags || []
      })
    });
    return response.json();
  }

  // Send clarification answer
  async sendClarification(diagnosisId, answerText) {
    const response = await fetch(`${this.baseUrl}/diagnose/${diagnosisId}/clarify`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${auth.getToken()}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ answer_text: answerText })
    });
    return response.json();
  }

  // Get diagnosis details
  async getDiagnosis(diagnosisId) {
    const response = await fetch(`${this.baseUrl}/diagnose/${diagnosisId}`, {
      method: 'GET',
      headers: { 'Authorization': `Bearer ${auth.getToken()}` }
    });
    return response.json();
  }

  // Confirm diagnosis
  async confirmDiagnosis(diagnosisId) {
    const response = await fetch(`${this.baseUrl}/diagnose/${diagnosisId}/confirm`, {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${auth.getToken()}` }
    });
    return response.json();
  }

  // Get diagnosis history
  async getHistory(carId, limit, offset) {
    const params = `?car_id=${carId || ''}&limit=${limit}&offset=${offset}`;
    const response = await fetch(`${this.baseUrl}/diagnose/history${params}`, {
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
| Diagnosis start | `showScreen('screen-31')` | Car selection |
| Symptom input | `showScreen('screen-32')` | From 3.1 car select |
| Diagnosis process | `showScreen('screen-33')` | After POST /diagnose |
| Diagnosis result | `showScreen('screen-34')` | After synthesis complete |
| History | `showScreen('screen-81')` | From nav or dashboard |
| History filter | `showScreen('screen-83')` | From 8.1 |
| Back to garage | `navigateTo('screen-21')` | From 3.4 |

#### Accessibility

| Element | ARIA Role | ARIA Label |
|---------|-----------|------------|
| Screen | `role="main"` | — |
| Query textarea | `role="textbox"` | "Describe the problem" |
| Tag inputs | `role="textbox"` | Contextual |
| Progress bar | `role="progressbar"` | Diagnosis progress |
| Chat messages | `role="log"` | Message history |
| Send button | `role="button"` | "Send answer" |
| Error banner | `role="alert"` | Error message |
| Cause feedback buttons | `role="button"` | "Fits" / "Doesn't fit" |
| Support button | `role="button"` | "Open support menu" |

#### State Machine Implementation

```javascript
// File: js/api-diagnosis.js - state machine for diagnosis process
class DiagnosisStateMachine {
  constructor() {
    this.phases = ['analyzing', 'clarifying', 'synthesizing', 'ready'];
    this.currentPhase = 0;
    this.round = 0;
    this.maxRounds = 3;
  }

  updateProgress(phaseIndex, label, percentage) {
    const bar = document.getElementById('progress-bar');
    const fill = document.getElementById('progress-fill');
    const labelEl = document.getElementById('progress-label');
    if (bar) bar.style.display = this.currentPhase < this.phases.length ? 'block' : 'none';
    if (fill) fill.style.width = `${percentage}%`;
    if (labelEl) labelEl.textContent = label;
  }

  switchPhase(phase) {
    this.hideAllPhases();
    switch (phase) {
      case 'analyzing':
        document.getElementById('streaming-text').style.display = 'block';
        this.updateProgress(0, 'Analyzing symptoms...', 25);
        break;
      case 'clarifying':
        document.getElementById('chat-container').style.display = 'block';
        document.getElementById('diagnosis-footer').style.display = 'flex';
        this.updateProgress(1, 'Clarifying details...', 50);
        break;
      case 'synthesizing':
        document.getElementById('synthesis-progress').style.display = 'block';
        this.updateProgress(2, 'Generating diagnosis...', 75);
        break;
      case 'ready':
        document.getElementById('ready-section').style.display = 'block';
        this.updateProgress(3, '✅ Diagnosis ready', 100);
        break;
    }
  }

  hideAllPhases() {
    ['streaming-text', 'chat-container', 'synthesis-progress', 'ready-section'].forEach(id => {
      const el = document.getElementById(id);
      if (el) el.style.display = 'none';
    });
    document.getElementById('diagnosis-footer').style.display = 'none';
  }
}
```

---

## Implementation Checklist

- [x] HTML section with id="screen-31" through "screen-34", "screen-81"
- [x] CSS class mapping (base.css → components.css)
- [x] JS API client methods for all diagnosis actions
- [x] Navigation handlers (goBack, showScreen)
- [x] ARIA roles/labels for accessibility
- [x] Error handling (try/catch with error banner)
- [x] Loading states (skeleton, streaming text)
- [x] Support button [⚙️] in header
- [x] Diagnosis state machine (analyzing → clarifying → synthesizing → ready)
- [x] Chat with auto-scroll
- [x] Problem description overlay sheet
- [x] History filtering (8.3)
- [x] Mobile responsive (touch targets >= 44px)

---

## Test Coverage

| Test File | Tests | Status |
|-----------|-------|:------:|
| `tests/tests/diagnosis.spec.ts` | Full diagnosis flow, chat, results | ✅ |
| `tests/fixtures/page-objects/diagnosis-page.ts` | Diagnosis Page Object | ✅ |
| `tests/fixtures/page-objects/diagnosis-filter-page.ts` | Filter Page Object | ✅ |

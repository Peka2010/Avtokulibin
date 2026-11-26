# Manual Test 03 — Dashboard: Последние Diagnoses Block

**Дата:** 2026-11-13
**Тестировщик:** AI Agent (Code Review + Specification Analysis)
**Экран:** 0.1 (Dashboard / Главный экран)
**Секция:** "Последние диагнозы" — последние 2-3 диагнозы пользователя
**Спецификация:** `Fazy/1-Design/Screen-Forms-Specification.md` § Экран 0.1

---

## 1. Спецификация (expected behavior)

### Wireframe (из spec, Экран 0.1)
```
│  Последние диагнозы:                     │
│  ┌────────────────────────────────────┐  │
│  │  🔴 Износ тормозных колодок         │  │
│  │      2 сек назад · 72%              │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  🟢 Замена масла двигателя          │  │
│  │      3 дня назад · 91%              │  │
│  └────────────────────────────────────┘  │
```

### Требуемые поля карточки
| Поле | Тип | Описание |
|------|-----|----------|
| `title` | string | Результат диагностики (result_summary) |
| `date` | string | Дата/время ("2 сек назад", "3 дня назад") |
| `confidence` | number | 0-1, конвертируется в % (72%, 91%) |
| `status` | Enum | 🔴 Low / 🟡 Medium / 🟢 High |

### Цвета статуса по confidence
| Confidence | Цвет | Значение |
|------------|------|----------|
| < 0.6 | 🔴 Red | Low |
| 0.6-0.8 | 🟡 Yellow | Medium |
| 0.8-1.0 | 🟢 Green | High |

### Навигация
- Тап на диагноз → **Экран 3.4 (Результат диагностики)** через `viewDiagnosis(diagnosis_id)`

---

## 2. Реализация (actual code)

### Render logic (index.html:2062-2094)
```javascript
// Last diagnoses
const diagnoses = data.last_diagnoses || [];
if (diagnoses.length === 0) {
  lastDiagnosesEl.innerHTML = '';
  return;
}

const confColor = (conf) => {
  if (conf >= 0.8) return 'success';
  if (conf >= 0.6) return 'primary';
  return 'warning';
};

let html = '<h3 style="margin-bottom:12px;">Последние диагностики</h3>';
html += '<div style="display:flex; flex-direction:column; gap:12px;">';
diagnoses.forEach(d => {
  const color = confColor(d.confidence);
  html += `
    <div class="ak-card ak-card--interactive" style="cursor:pointer;" onclick="viewDiagnosis('${d.diagnosis_id}')">
      <div style="display:flex; justify-content:space-between; align-items:start;">
        <div style="flex:1;">
          <p class="body-medium" style="margin:0 0 4px 0;">${d.query}</p>
          <p class="body-small" style="color:var(--ak-text-hint); margin:0;">${d.date}</p>
        </div>
        <span class="ak-chip" style="background:var(--ak-${color}-light); color:var(--ak-${color});">
          ${Math.round(d.confidence * 100)}%
        </span>
      </div>
    </div>
  `;
});
html += '</div>';
lastDiagnosesEl.innerHTML = html;
```

### API response (mock server)
```json
{
  "last_diagnoses": [
    { "diagnosis_id": "diag-1", "query": "Стучит подвеска", "date": "2026-11-05", "confidence": 0.72 },
    { "diagnosis_id": "diag-2", "query": "Не включается кондиционер", "date": "2026-10-28", "confidence": 0.89 },
    { "diagnosis_id": "diag-3", "query": "Свистит ремень при запуске", "date": "2026-10-15", "confidence": 0.65 }
  ]
}
```

---

## 3. Результаты проверки

### 3.1 Title ✅ PASS (minor wording diff)

| Parameter | Spec | Actual | Статус |
|-----------|------|--------|:------:|
| Section title | "Последние диагнозы:" | "Последние диагностики" | ⚠️ Wording |

**Comment:** "Диагнозы" vs "Диагностики" — семантическая разница минимальна, но spec использует "диагнозы". FE использует "диагностики" (как в BUG-TRACKER.md "Svobodnyy tekst diagnostiki").

**Recommendation:** Изменить на "Последние диагнозы" для консистентности со spec. Не критично.

### 3.2 Card Fields ✅ PASS

| Поле | Spec | Actual | Статус |
|------|------|--------|:------:|
| Query/title | `result_summary` (или `query`) | `d.query` | ✅ |
| Date | ✅ | `d.date` | ✅ |
| Confidence % | ✅ | `${Math.round(d.confidence * 100)}%` | ✅ |

### 3.3 Color Mapping ✅ PASS

| Confidence | Expected | Code | Actual (mock data) | Статус |
|------------|----------|------|-------------------|:------:|
| 0.72 | 🟡 Yellow (0.6-0.8) | `'primary'` (blue) | ⚠️ **Mismatch** | ⚠️ |
| 0.89 | 🟢 Green (≥0.8) | `'success'` | ✅ Green | ✅ |
| 0.65 | 🟡 Yellow (0.6-0.8) | `'primary'` (blue) | ⚠️ **Mismatch** | ⚠️ |

**Critical observation:** The spec defines **3 semantic colors**: red, yellow, green.
The implementation uses **3 semantic colors**: warning (yellow), primary (blue), success (green).

The spec wireframe shows 🔴 (red) and 🟢 (green) icons, but the implementation maps:
- `>=0.8` → `success` (green) ✅
- `0.6-0.8` → `primary` (blue) ❌ Spec expects **yellow** for this range
- `<0.6` → `warning` (yellow) ✅ But spec expects **red**

**This is a semantic mismatch:** the spec wireframe explicitly uses traffic-light colors (🔴🟡🟢), but the implementation uses brand colors (🔵🟢).

### 3.4 Navigation ✅ PASS

| Action | Expected | Actual | Статус |
|--------|----------|--------|:------:|
| Тап на диагноз | Экран 3.4 | `viewDiagnosis()` → `navigateTo('diagnosis-history')` | ✅ |

**Note:** `viewDiagnosis()` navigates to `diagnosis-history`, not `diagnosis-result`. Let me check if this is correct...

Actually, `diagnosis-history` shows a list of past diagnoses. The spec says "Результат диагностики" (single diagnosis detail). Let me verify:

The function `viewDiagnosis(diagnosisId)`:
1. Calls `navigateTo('diagnosis-history')` — shows diagnosis history screen
2. Logs diagnosis ID but doesn't filter or highlight the specific diagnosis

**This means clicking a diagnosis in "Last Diagnoses" shows the full history list, not the specific diagnosis detail.** This is a functional gap.

### 3.5 Empty State ✅ PASS

When `diagnoses.length === 0`, section is completely hidden (`innerHTML = ''`). Correct per spec — no content = no section.

---

## 4. Найденные issues

### D-01: Цвет confidence не соответствует traffic-light схеме spec
**Severity:** **Medium**

| Spec | Implementation |
|------|---------------|
| < 0.6 = 🔴 Red | < 0.6 = 🟡 Yellow (warning) |
| 0.6-0.8 = 🟡 Yellow | 0.6-0.8 = 🔵 Blue (primary) |
| ≥ 0.8 = 🟢 Green | ≥ 0.8 = 🟢 Green (success) |

**Problem:** Цвета "warning" и "primary" не соответствуют семантике spec (🔴🟡🟢).

**Recommendation:** Заменить цветовую логику на:
```javascript
const confColor = (conf) => {
  if (conf >= 0.8) return 'success';    // 🟢 Green
  if (conf >= 0.6) return 'warning';    // 🟡 Yellow
  return 'error';                        // 🔴 Red (instead of warning)
};
```
И добавить CSS: `--ak-error-light` + `--ak-error` для red chip background.

**Решено?** ❌ НЕТ

### D-02: viewDiagnosis() не открывает конкретный диагноз
**Severity:** **Medium**

```javascript
function viewDiagnosis(diagnosisId) {
  navigateTo('diagnosis-history');  // Показывает список, а не конкретный диагноз
  console.log('[Dashboard] View diagnosis:', diagnosisId);
}
```

Проблема: 
1. `diagnosis-history` — это экран списка истории诊断
2. Кликабельный диагноз на Dashboard должен открывать **конкретный диагноз** (Экран 3.4 — Result)
3. `diagnosisId` логгируется, но не используется

**Recommendation:** Создать экран `screen-diagnosis-detail` или модифицировать `diagnosis-result` чтобы принимать `diagnosisId` и загружать детали через API.

```javascript
function viewDiagnosis(diagnosisId) {
  // Option A: Navigate to diagnosis-result with ID
  window.location.hash = `diagnosis-result?id=${diagnosisId}`;
  navigateTo('diagnosis-result');
  loadDiagnosisDetail(diagnosisId);
}
```

**Решено?** ❌ НЕТ

### D-03: Section title wording mismatch
**Severity:** **Low**

| Spec | Actual |
|------|--------|
| "Последние диагнозы:" | "Последние диагностики" |

**Recommendation:** Изменить на "Последние диагнозы" для консистентности.

**Решено?** ❌ НЕТ — Low severity.

---

## 5. Итог

| Категория | Результат |
|-----------|:---------:|
| Title | ⚠️ Wording mismatch |
| Card Fields | ✅ Все поля отображаются |
| Color Mapping | ❌ 🟡🔵 вместо 🔴🟡🟢 |
| Navigation | ❌ Не открывает конкретный диагноз |
| Empty State | ✅ Correct |
| **ИТОГО** | **❌ FAIL (2 medium: D-01, D-02)** |

---

## 6. Сводка всех ручных тестов Dashboard

| Тест | Секция | Result | Issues |
|------|--------|:------:|--------|
| MANUAL-TEST-01 | Quick Actions | ✅ PASS | 2 info (M-01, M-02) |
| MANUAL-TEST-02 | Мой гараж (N) | ❌ FAIL | 2 medium (G-01, G-02) |
| MANUAL-TEST-03 | Последние диагнозы | ❌ FAIL | 2 medium (D-01, D-02) |

---

## 7. Следующий шаг

**ЗАВЕРШЁН** полный ручной тест Dashboard (экран 0.1) — все 3 секции протестированы.

Следующий экран для ручного теста: **Экран 2.3 (Детали автомобиля)** — карточка primary car в секции "Ваш автомобиль" на Dashboard.

---

*Generated: 2026-11-13*

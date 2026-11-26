# Knowledge Base Organization — АвтоКулибин

**Дата:** 2026-09-29  
**Версия:** 1.0  
**Статус:** Active — populated by AI Agent  

---

## 1. Knowledge Base Purpose

**База знаний (KB)** — это структурированная коллекция автомобильных кейсов, используемая AI-агентом для:
- **RAG (Retrieval-Augmented Generation)** — семантический поиск по симптомам и диагнозам
- **Обучение AI** — примеры успешных диагностик с рекомендациями
- **Качество ответов** — повышение точности через релевантные кейсы из прошлого опыта

**Технология:** pgvector на PostgreSQL 15, IVFFlat индекс, 1536-мерные векторы от GigaChat.

---

## 2. KB Data Model

### 2.1 Tables

```sql
-- Core table
kb_entries {
    id: UUID
    make: TEXT          -- e.g., "Toyota"
    model: TEXT         -- e.g., "Camry"
    year: INT           -- e.g., 2020
    status: TEXT        -- draft | published | archived | deleted
    symptoms: JSONB     -- ["Стук при торможении", "Вибрация на скорости"]
    diagnosis: TEXT     -- "Стойки стабилизатора износились"
    solution: TEXT      -- "Замена стоек стабилизатора, 2 часа работы"
    parts_refs: JSONB   -- ["part-uuid-1", "part-uuid-2"]
    embedding: vector   -- 1536 dims (GigaChat)
    created_at: TIMESTAMPTZ
    updated_at: TIMESTAMPTZ
}

-- Link table for diagnosis → KB references
diagnosis_kb_refs {
    diagnosis_id: UUID
    kb_entry_id: UUID
    relevance_score: FLOAT8  -- 0.0 to 1.0
}
```

### 2.2 Status Lifecycle

```
[*] → Draft → Published → {Updated | Archived}
                      ↓
                 Deleted (soft delete, 30d TTL)
```

| Status | RAG Indexed | Description |
|--------|-------------|-------------|
| **Draft** | ❌ No | Admin creates/edits, not visible to AI |
| **Published** | ✅ Yes | Available for semantic search |
| **Archived** | ❌ No | Old case (>1 year), disabled from RAG |
| **Deleted** | ❌ No | Soft delete, recoverable 30d |

---

## 3. KB Entry Structure

### 3.1 Required Fields

| Field | Type | Example | Description |
|-------|------|---------|-------------|
| `make` | TEXT | `"Toyota"` | Car brand |
| `model` | TEXT | `"Camry"` | Car model |
| `year` | INT | `2020` | Manufacturing year |
| `symptoms` | JSONB | `["Стук при торможении", "Вибрация руля"]` | Array of user-reported symptoms |
| `diagnosis` | TEXT | `"Стойки стабилизатора изношены на 80%"` | Expert diagnosis |
| `solution` | TEXT | `"Замена стоек стабилизатора. Время: 2 часа. Стоимость запчастей: 8000 RUB"` | Repair instructions |
| `parts_refs` | JSONB | `["uuid-stabilizer-1", "uuid-stabilizer-2"]` | Related parts (optional) |

### 3.2 Symptoms Guidelines

**Good symptoms:**
- Конкретные, описательные: `"Стук при торможении на скорости > 60 км/ч"`
- Множественные: `["Стук", "Вибрация руля", "Скрип при повороте"]`
- Контекстные: `"Только при холодном двигателе, исчезает через 5 минут"`

**Bad symptoms:**
- Абстрактные: `"Машина стучит"`
- Слишком краткие: `"Стук"`
- Не связанные с авто: `"Не работает кондиционер"` (если не диагностика HVAC)

### 3.3 Diagnosis Guidelines

**Структура diagnosis:**
```
[Компонент]: [Проблема] ([Процент износа])
[Рекомендация]: [Действие]
[Причина]: [Возможная причина]
```

**Пример:**
```
Стойки стабилизатора: износ 80%, замена рекомендуется
Рекомендация: Заменить обе стойки одновременно
Возможная причина: Естественный износ, агрессивная езда по плохим дорогам
```

### 3.4 Solution Guidelines

**Структура solution:**
```
[Операция]: [Описание]
[Время]: [X часов]
[Запчасти]: [Список с ценами]
[Инструменты]: [Необходимый инструмент]
```

**Пример:**
```
Операция: Замена стоек стабилизатора
Время: 2 часа
Запчасти: 
  - Стойка стабилизатора левая (ART-123): 3500 RUB
  - Стойка стабилизатора правая (ART-124): 3500 RUB
  - Втулки (ART-125): 800 RUB
Инструменты: Головка 13мм, ключ динамометрический, поддомкрат
```

---

## 4. KB Creation Workflow

### 4.1 Admin Creates Entry

```bash
# Step 1: Create draft entry
POST /api/v1/admin/kb/entries
{
  "make": "Toyota",
  "model": "Camry",
  "year": 2020,
  "symptoms": ["Стук при торможении", "Вибрация руля"],
  "diagnosis": "Стойки стабилизатора изношены на 80%",
  "solution": "Замена стоек стабилизатора. 2 часа, 8000 RUB",
  "parts_refs": ["uuid-1", "uuid-2"]
}

# Step 2: Generate embedding (automatic on publish)
# Backend calls GigaChat embed API:
# POST /api/v1/ai/embed
# { "text": "Стук при торможении Toyota Camry 2020 стойки стабилизатора" }
# Returns: vector[1536]

# Step 3: Publish entry
PATCH /api/v1/admin/kb/entries/{id}/publish
# Status: draft → published
# Embedding indexed in pgvector
```

### 4.2 AI Auto-Creation (Post-MVP)

```python
# After successful diagnosis, AI can suggest KB entry creation
async def suggest_kb_entry(diagnosis: DiagnoseResponse, user_query: str):
    """AI suggests new KB case for admin review."""
    prompt = f"""
    Based on this diagnosis, should we create a new KB entry?
    
    User query: {user_query}
    Diagnosis: {diagnosis.causes}
    Confidence: {diagnosis.confidence}
    
    If yes, suggest: symptoms, diagnosis, solution
    If no, explain why (insufficient data, duplicate, etc.)
    """
    suggestion = await giga.chat(prompt)
    return suggestion
```

### 4.3 KB Entry Validation

| Rule | Check | Action |
|------|-------|--------|
| **Duplicate detection** | Semantic similarity > 0.85 with existing | Alert admin, suggest merge |
| **Required fields** | make, model, year, symptoms, diagnosis | Block publish |
| **Symptoms count** | 1-10 symptoms | Warn if < 2 or > 5 |
| **Year range** | 1950-2030 | Reject if out of range |
| **Parts references** | UUIDs exist in parts catalog | Warn if not found |

---

## 5. RAG Search Integration

### 5.1 Diagnosis Flow with RAG

```
User Query → AI Diagnosis → RAG Search → KB Results → Enhanced Response
```

```python
async def diagnosis_with_rag(user_query: str, car: Car):
    # 1. Initial AI diagnosis (without KB)
    base_diagnosis = await giga.chat(
        system_prompt=DIAGNOSIS_PROMPT,
        user_query=f"{car.make} {car.model} {car.year}: {user_query}"
    )
    
    # 2. Semantic search in KB
    query_embedding = await giga.embed(user_query)
    kb_results = await db.query("""
        SELECT id, diagnosis, solution, symptoms, 
               1 - (embedding <=> $1) AS similarity
        FROM kb_entries
        WHERE status = 'published'
          AND make = $2
          AND model = $3
        ORDER BY similarity DESC
        LIMIT 5
    """, [query_embedding, car.make, car.model])
    
    # 3. Filter by relevance threshold
    relevant_kbs = [r for r in kb_results if r.similarity >= 0.7]
    
    # 4. Enhance diagnosis with KB context
    enhanced_diagnosis = await giga.chat(
        system_prompt=ENHANCED_DIAGNOSIS_PROMPT,
        user_query=user_query,
        context=f"Relevant KB cases: {relevant_kbs}"
    )
    
    # 5. Link diagnosis to KB
    if relevant_kbs:
        await link_diagnosis_to_kb(diagnosis_id, relevant_kbs)
    
    return enhanced_diagnosis
```

### 5.2 Vector Index Strategy

| Dataset Size | Index Type | Parameters | Performance |
|--------------|------------|------------|-------------|
| **< 10K entries** | HNSW | ef_search=50 | < 10ms |
| **10K-100K entries** | IVFFlat | lists=100 | < 20ms |
| **> 100K entries** | HNSW | ef_search=100 | < 30ms |

**Current (MVP):** IVFFlat, lists=100, ~500 entries expected

---

## 6. KB Maintenance

### 6.1 Auto-Archival

```sql
-- Cron job: archive cases older than 1 year without updates
UPDATE kb_entries
SET status = 'archived'
WHERE status = 'published'
  AND updated_at < NOW() - INTERVAL '1 year';
```

### 6.2 Soft Delete

```sql
-- Soft delete (recoverable 30d)
UPDATE kb_entries SET status = 'deleted' WHERE id = ?;

-- Hard delete after 30d
DELETE FROM kb_entries 
WHERE status = 'deleted' 
  AND updated_at < NOW() - INTERVAL '30 days';
```

### 6.3 Quality Metrics

| Metric | Target | Check Frequency |
|--------|--------|-----------------|
| **Published entries** | ≥ 500 | Weekly |
| **Average similarity** | ≥ 0.7 | Per search |
| **KB usage rate** | ≥ 30% of diagnoses | Daily |
| **Admin review backlog** | < 10 entries | Daily |
| **Duplicate rate** | < 5% | Weekly |

---

## 7. KB Admin Interface

### 7.1 Admin Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/admin/kb/entries` | GET | List all entries (filtered by status) |
| `/api/v1/admin/kb/entries` | POST | Create new draft entry |
| `/api/v1/admin/kb/entries/{id}` | GET | View entry details |
| `/api/v1/admin/kb/entries/{id}` | PUT | Update draft entry |
| `/api/v1/admin/kb/entries/{id}/publish` | PATCH | Publish entry |
| `/api/v1/admin/kb/entries/{id}/archive` | PATCH | Archive entry |
| `/api/v1/admin/kb/entries/{id}/delete` | DELETE | Soft delete entry |
| `/api/v1/admin/kb/search` | POST | Semantic search (admin view) |

### 7.2 Admin Dashboard (Future)

```
KB Admin Dashboard:
├── Entries Overview
│   ├── Total: 523
│   ├── Published: 487
│   ├── Draft: 12
│   ├── Archived: 24
│   └── Deleted (30d): 0
├── Recent Additions (last 7d)
├── Quality Alerts
│   ├── Duplicates: 3
│   ├── Low similarity: 5
│   └── Orphaned (no parts): 2
└── Bulk Actions
    ├── Publish selected
    ├── Archive selected
    └── Delete selected
```

---

## 8. KB File Structure (Future)

When KB migrates to file-based storage (Post-MVP):

```
knowledge-base/
├── entries/
│   ├── toyota-camry-2020-stabilizers.md
│   ├── honda-civic-2019-brakes.md
│   └── ...
├── templates/
│   ├── diagnosis-template.md
│   └── solution-template.md
├── embeddings/
│   └── index.ivf              # IVFFlat index (binary)
├── metadata/
│   ├── stats.json             # Entry counts, quality metrics
│   └── search-log.json        # Audit log of searches
└── README.md
```

### Example KB Entry File

```markdown
---
id: "uuid-123"
make: "Toyota"
model: "Camry"
year: 2020
status: "published"
created_at: "2026-01-15"
updated_at: "2026-06-20"
---

# Toyota Camry 2020 — Стойки стабилизатора

## Симптомы
- Стук при торможении
- Вибрация руля на скорости > 60 км/ч
- Скрип при повороте

## Диагноз
Стойки стабилизатора: износ 80%, замена рекомендуется

## Решение
Замена стоек стабилизатора. 2 часа работы.

### Запчасти
- Стойка стабилизатора левая (ART-123): 3500 RUB
- Стойка стабилизатора правая (ART-124): 3500 RUB

## Связанные запчасти
- ART-123: Стойка стабилизатора левая
- ART-124: Стойка стабилизатора правая
```

---

## 9. Migration from pgvector to File-Based (Post-MVP)

If KB outgrows pgvector (expected > 100K entries):

```bash
# Step 1: Export KB entries
pg_dump --data-only -t kb_entries autokulibin_prod > kb_export.sql

# Step 2: Generate markdown files
python scripts/export_kb_to_md.py --output knowledge-base/entries/

# Step 3: Generate embeddings index
python scripts/export_embeddings.py --output knowledge-base/embeddings/

# Step 4: Setup file-based search (e.g., Meilisearch, Elastic)
# Step 5: Update AI agent to use file-based search
```

---

## 10. KB Quality Assurance

### 10.1 Manual Review Checklist

| Check | Criteria | Pass/Fail |
|-------|----------|-----------|
| **Completeness** | All required fields filled | ☐ |
| **Accuracy** | Diagnosis matches symptoms | ☐ |
| **Specificity** | Symptoms are detailed, not generic | ☐ |
| **Parts linkage** | parts_refs valid and relevant | ☐ |
| **No duplicates** | Similarity < 0.85 with existing | ☐ |
| **Language** | Russian, professional terminology | ☐ |
| **Formatting** | Consistent structure | ☐ |

### 10.2 Automated Checks

```python
def validate_kb_entry(entry: KBEntryCreateRequest) -> ValidationResult:
    errors = []
    
    # Required fields
    if not entry.symptoms or len(entry.symptoms) < 1:
        errors.append("symptoms must have at least 1 item")
    if len(entry.symptoms) > 10:
        errors.append("symptoms must have at most 10 items")
    if not entry.diagnosis:
        errors.append("diagnosis is required")
    if not entry.solution:
        errors.append("solution is required")
    
    # Year range
    if not (1950 <= entry.year <= 2030):
        errors.append("year must be between 1950 and 2030")
    
    # Duplicate check
    duplicate = find_similar_entries(entry, threshold=0.85)
    if duplicate:
        errors.append(f"Similar entry found: {duplicate.id}")
    
    return ValidationResult(errors=errors)
```

---

## 11. KB Integration with Product Agents

| Agent | KB Interaction | Frequency |
|-------|---------------|-----------|
| **Diagnostician** | RAG search on each diagnosis | Always |
| **PartsExpert** | KB → parts_refs for recommendations | When diagnosis has parts |
| **TechCard** | KB → solution template for DOCX | After diagnosis confirmed |
| **LibsManager** | Admin CRUD, quality checks | On admin action |
| **Billing** | KB analytics (usage stats) | Daily |

---

**Document version:** 1.0  
**Last updated:** 2026-09-29  
**Owner:** AI Agent + Admin  
**Next review:** When KB reaches 100 entries

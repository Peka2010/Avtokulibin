# pgvector Dimension Migration Plan
# CF-19: Full migration procedure with rollback
# Task 0.12

---

## Overview

GigaChat embeddings use 1536 dimensions. If we switch to a model with different
dimensions, we need to migrate the pgvector column without downtime.

---

## Migration Procedure

### Pre-migration Checklist

- [ ] New model confirmed (dimensions = N)
- [ ] Embedding generation service updated
- [ ] Rollback plan documented
- [ ] Backup taken before migration
- [ ] Maintenance window scheduled (if needed)

### Step 1: Add New Column

```sql
-- Add new vector column with target dimensions
ALTER TABLE kb_entries ADD COLUMN embedding_new vector(NEW_DIM);
```

### Step 2: Regenerate Embeddings

```sql
-- Regenerate embeddings for all published entries
UPDATE kb_entries
SET embedding_new = generate_embedding(diagnosis || ' ' || solution)
WHERE status = 'published' AND embedding_new IS NULL;

-- Progress tracking
SELECT COUNT(*) as total, SUM(CASE WHEN embedding_new IS NOT NULL THEN 1 ELSE 0 END) as completed
FROM kb_entries WHERE status = 'published';
```

### Step 3: Create New Index

```sql
-- Create new index on new column
CREATE INDEX idx_kb_entries_embedding_new ON kb_entries
USING ivfflat (embedding_new vector_cosine_ops) WITH (lists = 100);
```

### Step 4: Test Search

```sql
-- Test search on new column
SELECT id, diagnosis, embedding_new <=> '[...new embedding...]' AS distance
FROM kb_entries
WHERE status = 'published'
ORDER BY embedding_new <=> '[...new embedding...]'
LIMIT 5;

-- Compare results with old column
SELECT id, diagnosis, embedding <=> '[...old embedding...]' AS distance
FROM kb_entries
WHERE status = 'published'
ORDER BY embedding <=> '[...old embedding...]'
LIMIT 5;
```

### Step 5: Cutover

```sql
-- Option A: Rename columns (minimal downtime)
BEGIN;

-- Disable RAG search (brief)
UPDATE kb_entries SET embedding = embedding WHERE FALSE;  -- No-op, but lock for consistency

ALTER TABLE kb_entries DROP COLUMN embedding;
ALTER TABLE kb_entries RENAME COLUMN embedding_new TO embedding;

-- Drop old index (auto-dropped with column)
-- New index idx_kb_entries_embedding_new already exists
ALTER INDEX idx_kb_entries_embedding_new RENAME TO idx_kb_entries_embedding;

COMMIT;
```

### Step 6: Verify

```sql
-- Check all entries have embeddings
SELECT status, COUNT(*) FROM kb_entries GROUP BY status;

-- Check embedding dimensions
SELECT array_upper(embedding, 1) AS dim, COUNT(*) FROM kb_entries GROUP BY dim;

-- Verify search works
SELECT count(*) FROM kb_entries WHERE embedding IS NOT NULL;
```

---

## Rollback Procedure

```sql
-- If new embeddings are incorrect, rollback:

BEGIN;

ALTER TABLE kb_entries DROP COLUMN embedding;
ALTER TABLE kb_entries RENAME COLUMN embedding_old TO embedding;  -- if kept
ALTER INDEX idx_kb_entries_embedding_new RENAME TO idx_kb_entries_embedding;

COMMIT;
```

### If embedding column was dropped before rollback:

```sql
-- Restore from backup
pg_basebackup -h backup-server -D /restore -Ft -z -P
# Apply WAL archive to PITR
# Verify data integrity
```

---

## Automation Script

```bash
#!/bin/bash
# migrate-pgvector-dim.sh

set -euo pipefail

NEW_DIM="${1:?Usage: migrate-pgvector-dim.sh <new_dimension>}"

echo "Starting pgvector dimension migration: current → ${NEW_DIM}"

# Run Alembic migration
cd src/backend
alembic upgrade head

# Verify
psql -c "SELECT array_upper(embedding, 1) AS dim FROM kb_entries LIMIT 1;"

if [ $? -eq 0 ]; then
    echo "Migration successful!"
else
    echo "Migration failed! Rolling back..."
    alembic downgrade -1
    exit 1
fi
```

---

## Impact Assessment

| Impact | Severity | Mitigation |
|--------|----------|------------|
| RAG search unavailable during cutover | Low (seconds) | Use backend-level cache for 1 min |
| KB entries temporarily have 2 columns | None | Column coexistence during migration |
| Index rebuild I/O | Medium | Run during low-traffic hours |
| Embedding regeneration time | Variable | Depends on KB size (500+ entries) |

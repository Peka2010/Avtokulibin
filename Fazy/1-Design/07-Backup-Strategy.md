# Backup Strategy — АвтоКулибин PostgreSQL (DTSNSSUM)

**Дата:** 2026-09-28
**Версия:** 1.0
**Owner:** DevOps Agent (Phase 1.2)
**Sprint:** Sprint 1

---

## Содержание

1. [Backup Architecture](#1-backup-architecture)
2. [Backup Types](#2-backup-types)
3. [Backup Schedule](#3-backup-schedule)
4. [pg_basebackup Configuration](#4-pg_basebackup-configuration)
5. [WAL Archiving](#5-wal-archiving)
6. [Backup Verification](#6-backup-verification)
7. [Restoration Procedures](#7-restoration-procedures)
8. [Encryption & Security](#8-encryption--security)
9. [Helm Chart: pgBackRest Configuration](#10-helm-chart-pgbackrest-configuration)
10. [Monitoring & Alerts](#10-monitoring--alerts)

---

## 1. Backup Architecture

### 1.1 Backup Flow

```mermaid
graph LR
    subgraph Primary["PostgreSQL Primary"]
        PG[(PostgreSQL<br/>PG 15)]
        WAL[WAL Files<br/>Archive]
    end

    subgraph Backup["Backup Storage"]
        S3[MinIO / S3-Compatible<br/>Backup Bucket]
        WALArchive[WAL Archive<br/>Sequential]
    end

    subgraph Cron["Cron Jobs"]
        Daily[Daily Full Backup<br/>pg_basebackup]
        Continuous[WAL Archiving<br/>Continuous]
        Verify[Weekly Verification<br/>Restore Test]
    end

    PG -->|WAL Segments| Continuous
    Continuous -->|Archive| WALArchive
    PG -->|Full Dump| Daily
    Daily -->|Snapshot| S3
    PG -->|Continuous| WALArchive
    Verify -->|Test| S3
```

### 1.2 Components

| Component | Tool | Purpose |
|-----------|------|---------|
| **Full Backup** | `pg_basebackup` | Physical full backup of PG data directory |
| **WAL Archiving** | `archive_command` + MinIO/S3 | Point-in-Time Recovery (PITR) |
| **Verification** | `pg_restore` test restore | Weekly automated test restore |
| **Retention** | `retention_policy` | Configurable per backup type |

---

## 2. Backup Types

### 2.1 Full Backup (pg_basebackup)

| Parameter | Value |
|-----------|-------|
| **Tool** | `pg_basebackup -Ft -z -P -X stream` |
| **Frequency** | Daily at 03:00 UTC |
| **Compression** | gzip (-z) |
| **Format** | tar (-Ft) |
| **WAL Streaming** | -X stream (includes WAL during backup) |
| **Retention** | 7 daily, 4 weekly |
| **Size estimate** | ~5 GB per backup (MVP) |

### 2.2 Incremental Backup (WAL Archive)

| Parameter | Value |
|-----------|-------|
| **Method** | PostgreSQL native WAL archiving |
| **archive_command** | `cp %p /wal_archive/%f && aws s3 cp /wal_archive/%f s3://autokulibin-wal-archive/` |
| **Archive format** | Raw WAL segments (256 MB each) |
| **Retention** | 14 days |
| **PITR window** | Up to 14 days |

### 2.3 Logical Backup (pg_dumpall)

| Parameter | Value |
|-----------|-------|
| **Tool** | `pg_dumpall --globals-only` + `pg_dump --schema-only` |
| **Frequency** | Weekly (Sunday 04:00 UTC) |
| **Purpose** | Schema export, disaster recovery for small DB |
| **Retention** | 4 weeks |
| **Size estimate** | ~50 KB (schema only) |

---

## 3. Backup Schedule

```mermaid
gantt
    title Backup Schedule (AutoKuLibin MVP)
    dateFormat YYYY-MM-DD
    axisFormat %a

    section Full Backup (pg_basebackup)
    Daily Full    :done, full1, 2026-09-29, 1d
                  :done, full2, 2026-09-30, 1d
                  :done, full3, 2026-10-01, 1d

    section WAL Archive
    Continuous    :active, wal1, 2026-09-29, 3d

    section Verification
    Weekly Test   :crit, verify1, 2026-10-04, 1d
                  :crit, verify2, 2026-10-11, 1d

    section Retention Expiry
    7-day expiry  :done, exp1, 2026-09-29, 7d
```

| Task | Schedule | Window | Owner |
|------|----------|--------|-------|
| Full backup | Daily 03:00 UTC | ≤ 30 min | Cron (automated) |
| WAL archive | Continuous | — | PG server (automatic) |
| Schema dump | Weekly Sunday 04:00 UTC | ≤ 5 min | Cron (automated) |
| Restore verification | Weekly Wednesday 05:00 UTC | ≤ 60 min | DevOps |
| Retention cleanup | Daily 06:00 UTC | ≤ 5 min | Cron (automated) |

---

## 4. pg_basebackup Configuration

### 4.1 PostgreSQL settings (postgresql.conf)

```conf
# WAL configuration for continuous archiving
wal_level = replica           # Enable WAL archiving
max_wal_senders = 3           # Max replication connections
wal_keep_size = 1024          # Keep 1GB of WAL for failover
archive_mode = on             # Enable archiving
archive_command = '/usr/local/bin/wal_archive.sh %p %f'
wal_compression = on          # Compress WAL before archive
```

### 4.2 Backup script

```bash
#!/bin/bash
# /usr/local/bin/backup_full.sh

set -euo pipefail

BACKUP_DIR="/var/lib/postgresql/backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_PATH="${BACKUP_DIR}/${TIMESTAMP}"
S3_BUCKET="s3://autokulibin-backups"
RETENTION_DAYS=7

# 1. Create backup directory
mkdir -p "${BACKUP_PATH}"

# 2. Run pg_basebackup with streaming WAL
echo "[$(date)] Starting pg_basebackup..."
pg_basebackup \
    -D "${BACKUP_PATH}" \
    -Ft \              # tar format
    -z \               # gzip compression
    -P \               # progress
    -X stream \        # stream WAL during backup
    -l autokulibin-${TIMESTAMP} \
    -h localhost \
    -U ${POSTGRES_USER:-postgres}

echo "[$(date)] pg_basebackup completed."

# 3. Upload to S3/MinIO
echo "[$(date)] Uploading to S3..."
aws s3 cp "${BACKUP_PATH}" "${S3_BUCKET}/full/${TIMESTAMP}" --recursive

# 4. Verify upload (random sample)
echo "[$(date)] Verifying upload..."
aws s3 ls "${S3_BUCKET}/full/${TIMESTAMP}/" | head -5

# 5. Cleanup local backup
echo "[$(date)] Cleaning up local backup..."
rm -rf "${BACKUP_PATH}"

# 6. Retention cleanup (delete backups older than RETENTION_DAYS)
echo "[$(date)] Retention cleanup..."
aws s3 ls "${S3_BUCKET}/full/" | \
    awk '{print $4}' | \
    while read dir; do
        dir_date=$(echo "$dir" | cut -d'_' -f1)
        if [ $(date -d "$dir_date" +%s) -lt $(date -d "$RETENTION_DAYS days ago" +%s) ]; then
            echo "[$(date)] Removing old backup: $dir"
            aws s3 rm "${S3_BUCKET}/full/${dir}/" --recursive
        fi
    done

echo "[$(date)] Backup process completed."
```

---

## 5. WAL Archiving

### 5.1 WAL Archive Script

```bash
#!/bin/bash
# /usr/local/bin/wal_archive.sh
# Called by PostgreSQL archive_command for each completed WAL segment

WAL_PATH="$1"  # Full path to WAL segment
WAL_FILE="$2"  # WAL segment filename
S3_BUCKET="s3://autokulibin-wal-archive"

# Copy to local archive directory
mkdir -p /var/lib/postgresql/wal_archive
cp "${WAL_PATH}" "/var/lib/postgresql/wal_archive/${WAL_FILE}"

# Upload to S3/MinIO
aws s3 cp "/var/lib/postgresql/wal_archive/${WAL_FILE}" "${S3_BUCKET}/${WAL_FILE}"

# Cleanup local archive (keep 14 days)
find /var/lib/postgresql/wal_archive -type f -mtime +14 -delete

# Log
echo "$(date) Archived WAL segment: ${WAL_FILE}" >> /var/log/postgresql/wal_archive.log
```

### 5.2 WAL Archive Directory Structure

```
s3://autokulibin-wal-archive/
├── 000000010000000000000001
├── 000000010000000000000002
├── ...
└── 000000010000000000000150
```

### 5.3 PITR (Point-in-Time Recovery)

```bash
#!/bin/bash
# /usr/local/bin/pitr_recovery.sh
# Usage: ./pitr_recovery.sh "2026-10-01 14:30:00"

RECOVERY_TARGET_TIME="$1"
PG_DATA="/var/lib/postgresql/data"
BACKUP_BUCKET="s3://autokulibin-backups"
WAL_BUCKET="s3://autokulibin-wal-archive"
RESTORE_DIR="/tmp/pg_restore"

# 1. Find latest full backup
LATEST_BACKUP=$(aws s3 ls "${BACKUP_BUCKET}/full/" | \
    sort -r | head -1 | awk '{print $4}' | sed 's|s3://autokulibin-backups/full/||')

# 2. Restore full backup
aws s3 sync "${BACKUP_BUCKET}/full/${LATEST_BACKUP}" "${RESTORE_DIR}"
tar -xzf "${RESTORE_DIR}/*.tar" -C "${RESTORE_DIR}"

# 3. Configure recovery
cat > "${RESTORE_DIR}/postgresql.auto.conf" << EOF
restore_command = 'aws s3 cp ${WAL_BUCKET}/%f %p'
recovery_target_time = '${RECOVERY_TARGET_TIME}'
recovery_target_action = 'promote'
EOF

# 4. Start recovery (manual step — requires PG stop)
# mv "${PG_DATA}" "${PG_DATA}.old"
# mv "${RESTORE_DIR}" "${PG_DATA}"
# systemctl start postgresql

echo "PITR configured. Recovery target: ${RECOVERY_TARGET_TIME}"
echo "To execute: Stop PG, replace data directory, restart PG."
```

---

## 6. Backup Verification

### 6.1 Weekly Restore Test

| Step | Action | Tool | Duration |
|------|--------|------|----------|
| 1 | Download latest backup | `aws s3 sync` | 5 min |
| 2 | Extract tar | `tar -xzf` | 3 min |
| 3 | Start test PG instance | Docker container | 2 min |
| 4 | Apply WAL archive | `pg_rewind` | 5 min |
| 5 | Run verification queries | `psql` | 2 min |
| 6 | Compare row counts | SQL diff | 1 min |
| 7 | Cleanup test instance | Docker stop/rm | 1 min |

### 6.2 Verification Queries

```sql
-- Check all tables have data
SELECT table_name, row_estimate
FROM pg_stat_user_tables
ORDER BY table_name;

-- Spot-check critical data
SELECT 'users' AS tbl, count(*) FROM users
UNION ALL SELECT 'cars', count(*) FROM cars
UNION ALL SELECT 'diagnoses', count(*) FROM diagnoses
UNION ALL SELECT 'techcards', count(*) FROM techcards
UNION ALL SELECT 'kb_entries', count(*) FROM kb_entries;

-- Verify data integrity
SELECT count(*) AS null_phones FROM users WHERE phone IS NULL;
SELECT count(*) AS orphan_cars FROM cars WHERE user_id NOT IN (SELECT id FROM users);
SELECT count(*) AS orphan_diagnoses FROM diagnoses WHERE car_id NOT IN (SELECT id FROM cars);
```

### 6.3 Success Criteria

- [ ] All tables restored with correct row counts (± 0 variance)
- [ ] No orphan records (FK integrity)
- [ ] No NULL violations on NOT NULL columns
- [ ] pgvector embeddings intact (check first entry)
- [ ] Time to complete: < 20 min

---

## 7. Restoration Procedures

### 7.1 Full Restore (Data Loss)

| Step | Action | Downtime |
|------|--------|----------|
| 1 | Stop all application traffic | Start |
| 2 | Identify latest full backup | 2 min |
| 3 | Download full backup to new PG | 10 min |
| 4 | Configure WAL restore command | 2 min |
| 5 | Start PG recovery (PITR) | 5 min |
| 6 | Verify data integrity | 5 min |
| 7 | Point application to new PG | 1 min |
| 8 | Resume traffic | End |

**Total estimated downtime:** ~25 min

### 7.2 Partial Restore (Single Table)

```bash
# 1. Restore full backup to temp location
aws s3 sync s3://autokulibin-backups/full/20261001_030000 /tmp/pg_restore

# 2. Extract and start temp PG
tar -xzf /tmp/pg_restore/base.tar.gz -C /tmp/pg_restore

# 3. Start temp PG on alternate port
export PGPORT=5433
pg_ctl -D /tmp/pg_restore start

# 4. Export specific table
pg_dump -h localhost -p 5433 -t diagnoses autokulibin > diagnoses_restore.sql

# 5. Stop temp PG
pg_ctl -D /tmp/pg_restore stop

# 6. Restore to production
psql -d autokulibin -f diagnoses_restore.sql --truncated
```

### 7.3 Schema-Only Restore

```bash
# Schema dump restored from pg_dumpall (weekly)
psql -d autokulibin < schema_dump_20261001.sql
```

---

## 8. Encryption & Security

### 8.1 Encryption at Rest

| Layer | Mechanism | Key Management |
|-------|-----------|----------------|
| **PG data directory** | pgcrypto (application-level) | K8s Secrets |
| **Backup files** | AES-256 (MinIO server-side) | MinIO credentials |
| **WAL archive** | TLS in transit + S3 bucket policy | IAM role |
| **PG connection** | SSL/TLS (SSL mode: verify-full) | Certificate in K8s Secret |

### 8.2 S3 Bucket Policies

```yaml
# MinIO bucket policy for backups
apiVersion: minio.min.io/v1
kind: BucketPolicy
metadata:
  name: autokulibin-backups
spec:
  statements:
    - effect: Allow
      actions:
        - s3:GetObject
        - s3:PutObject
        - s3:ListBucket
      principals:
        - internal-service-account  # Backup cron job
      resources:
        - arn:aws:s3:::autokulibin-backups/*
    - effect: Deny
      actions:
        - s3:DeleteBucket
      principals:
        - '*'
      resources:
        - arn:aws:s3:::autokulibin-backups
```

### 8.3 Access Control

| Role | Access |
|------|--------|
| **DevOps** | Full access to backup bucket (read, write, delete after retention) |
| **Backend** | No direct access to backups |
| **PM/On-call** | Read access (for verification queries) |
| **External** | No access |

---

## 9. Helm Chart: pgBackRest Configuration

> **Note:** We use native WAL archiving (not pgBackRest) for MVP simplicity.
> pgBackRest can be added in Sprint 5+ for more advanced features.

```yaml
# infrastructure/helm/autokulibin/templates/postgres/statefulset.yaml
# Added backup configuration
spec:
  template:
    spec:
      containers:
        - name: postgres
          env:
            - name: PGBACKUP_ENABLED
              valueFrom:
                configMapKeyRef:
                  name: autokulibin-config
                  key: PGBACKUP_ENABLED
            - name: AWS_ACCESS_KEY_ID
              valueFrom:
                secretKeyRef:
                  name: autokulibin-s3-credentials
                  key: access-key
            - name: AWS_SECRET_ACCESS_KEY
              valueFrom:
                secretKeyRef:
                  name: autokulibin-s3-credentials
                  key: secret-key
            - name: S3_BACKUP_BUCKET
              value: "s3://autokulibin-backups"
            - name: S3_WAL_BUCKET
              value: "s3://autokulibin-wal-archive"
          volumeMounts:
            - name: backup-scripts
              mountPath: /usr/local/bin/backup_full.sh
              subPath: backup_full.sh
            - name: backup-scripts
              mountPath: /usr/local/bin/wal_archive.sh
              subPath: wal_archive.sh
      volumes:
        - name: backup-scripts
          configMap:
            name: autokulibin-backup-scripts
            defaultMode: 0755
```

### 9.1 CronJob for Backup

```yaml
# infrastructure/helm/autokulibin/templates/postgres/backup-cronjob.yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: postgres-backup
spec:
  schedule: "0 3 * * *"  # Daily at 03:00 UTC
  concurrencyPolicy: Forbid
  jobTemplate:
    spec:
      template:
        spec:
          containers:
            - name: backup
              image: postgres:15
              command: ["/bin/bash", "/scripts/backup_full.sh"]
              volumeMounts:
                - name: backup-scripts
                  mountPath: /scripts
              envFrom:
                - secretRef:
                    name: autokulibin-s3-credentials
          volumes:
            - name: backup-scripts
              configMap:
                name: autokulibin-backup-scripts
                defaultMode: 0755
          restartPolicy: OnFailure
```

---

## 10. Monitoring & Alerts

### 10.1 Backup Metrics

| Metric | Type | Threshold | Alert |
|--------|------|-----------|-------|
| `pg_backup_duration_seconds` | Histogram | > 1800s (30 min) | Warning |
| `pg_backup_last_success_timestamp` | Gauge | > 36h since last success | Critical |
| `pg_wal_archive_age_seconds` | Gauge | > 300s (5 min) | Warning |
| `pg_backup_size_bytes` | Gauge | > 10 GB | Warning |
| `pg_backup_failure_total` | Counter | Any failure | Critical |

### 10.2 Alert Rules

```yaml
# infrastructure/helm/autokulibin/templates/monitoring/alerts.yaml
groups:
  - name: postgres-backup
    rules:
      - alert: PostgresBackupFailed
        expr: time() - pg_backup_last_success_timestamp > 86400
        for: 1h
        labels:
          severity: critical
        annotations:
          summary: "PostgreSQL backup failed or missed for > 24h"
          description: "Last backup was at {{ $value | humanizeDuration }} ago"

      - alert: PostgresBackupTooLarge
        expr: pg_backup_size_bytes > 10 * 1024 * 1024 * 1024
        for: 10m
        labels:
          severity: warning
        annotations:
          summary: "PostgreSQL backup size > 10 GB"

      - alert: PostgresWALArchiveStuck
        expr: pg_wal_archive_age_seconds > 300
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "WAL archive lag > 5 minutes"
```

### 10.3 Runbook

| Symptom | Action | Escalation |
|---------|--------|------------|
| Backup missed > 24h | 1. Check CronJob logs<br/>2. Check S3 connectivity<br/>3. Run manual backup | DevOps → On-call |
| WAL archive lag > 5min | 1. Check network to S3<br/>2. Check disk I/O on PG<br/>3. Verify archive_command | DevOps → On-call |
| Backup > 10 GB | 1. Check for unexpected data growth<br/>2. Verify pgvector size | DevOps → Architect |
| Restore test failed | 1. Check backup integrity<br/>2. Verify WAL archive<br/>3. Recreate test PG | DevOps → Architect |

---

## Summary

| Aspect | MVP Solution | Sprint 5+ (Enterprise) |
|--------|-------------|----------------------|
| **Full backup** | pg_basebackup + S3 | pgBackRest |
| **WAL archiving** | archive_command + S3 | pgBackRest repo |
| **PITR** | Native PG recovery | pgBackRest restore |
| **Retention** | 7 days (S3 lifecycle) | 30 days (cross-region) |
| **Encryption** | MinIO SSE-S3 | KMS-managed keys |
| **Multi-region** | Single region | Cross-region replication |
| **Verification** | Weekly manual | Daily automated |

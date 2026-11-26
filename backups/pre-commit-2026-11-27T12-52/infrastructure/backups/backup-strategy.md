# Backup Strategy — Autokulibin
# Task 0.13: pg_basebackup + WAL archiving + PITR

---

## Overview

PostgreSQL backup strategy using pg_basebackup for full backups and WAL archiving
for Point-in-Time Recovery (PITR). Target RTO < 1h, RPO < 15m.

---

## Architecture

```
┌──────────────────────┐
│   PostgreSQL Primary  │
│   (StatefulSet)      │
│                      │
│  pg_basebackup ──────┼──▶ MinIO/S3 (base backup)
│  WAL archiver  ──────┼──▶ MinIO/S3 (WAL files)
└──────────────────────┘
```

---

## 1. WAL Archiving

```sql
-- PostgreSQL configuration
wal_level = replica
max_wal_senders = 3
max_wal_size = 1GB
wal_keep_size = 1GB
archive_mode = on
archive_command = 'cp %p /wal_archive/%f'
```

### CronJob for WAL Archiving to S3/MinIO

```yaml
# backup-wal-cronjob.yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: wal-archive
  namespace: autokulibin-dev
spec:
  schedule: "*/5 * * * *"  # Every 5 minutes
  jobTemplate:
    spec:
      template:
        spec:
          containers:
            - name: wal-archive
              image: postgres:15
              command:
                - /bin/bash
                - -c
                - |
                  # Sync WAL archive to S3
                  aws s3 sync /wal_archive/ s3/autokulibin/wal/ \
                    --endpoint-url ${MINIO_ENDPOINT} \
                    --access-key ${MINIO_ACCESS_KEY} \
                    --secret-key ${MINIO_SECRET_KEY}
              envFrom:
                - secretRef:
                    name: autokulibin-secrets
              volumeMounts:
                - name: wal-archive
                  mountPath: /wal_archive
          volumes:
            - name: wal-archive
              persistentVolumeClaim:
                claimName: wal-archive-pvc
          restartPolicy: OnFailure
```

---

## 2. Base Backup (Daily)

```yaml
# base-backup-cronjob.yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: base-backup
  namespace: autokulibin-dev
spec:
  schedule: "0 2 * * *"  # Daily at 2 AM
  jobTemplate:
    spec:
      activeDeadlineSeconds: 3600  # 1 hour timeout
      template:
        spec:
          containers:
            - name: base-backup
              image: postgres:15
              command:
                - /bin/bash
                - -c
                - |
                  # Perform pg_basebackup
                  pg_basebackup -h postgres -U backup_user \
                    -D /backup/base -Ft -z -P -Xs \
                    -P  # Progress
                  # Upload to S3
                  aws s3 sync /backup/base s3/autokulibin/backups/base/ \
                    --endpoint-url ${MINIO_ENDPOINT} \
                    --access-key ${MINIO_ACCESS_KEY} \
                    --secret-key ${MINIO_SECRET_KEY}
                  # Clean up old backups (keep 7 days)
                  aws s3api delete-objects \
                    --bucket autokulibin-backups \
                    --delete "$(aws s3 ls s3/autokulibin/backups/base/ --days-before 7 | awk '{print $3}')"
              envFrom:
                - secretRef:
                    name: autokulibin-secrets
              volumeMounts:
                - name: backup
                  mountPath: /backup
          volumes:
            - name: backup
              emptyDir: {}
          restartPolicy: OnFailure
```

---

## 3. Recovery Procedures

### PITR (Point-in-Time Recovery)

```bash
# Step 1: Find the target recovery point
# Check WAL files in S3 to determine LSN

# Step 2: Restore base backup
aws s3 sync s3://autokulibin/backups/base/latest /var/lib/postgresql/data/

# Step 3: Create recovery signal
echo "recovery_target_time = '2024-01-15 14:30:00 UTC'" >> /var/lib/postgresql/data/postgresql.auto.conf
echo "restore_command = 'aws s3 sync s3://autokulibin/wal/ /wal_archive/ --endpoint-url $MINIO_ENDPOINT'" >> /var/lib/postgresql/data/postgresql.auto.conf
echo "recovery_target_timeline = 'latest'" >> /var/lib/postgresql/data/postgresql.auto.conf
touch /var/lib/postgresql/data/recovery.signal

# Step 4: Start PostgreSQL
pg_ctl start

# Step 5: Verify recovery
psql -c "SELECT pg_is_in_recovery();"
```

### Full Cluster Recovery (RTO < 1h)

```bash
#!/bin/bash
# recover-cluster.sh — Disaster recovery script
# Target RTO: < 1 hour

set -euo pipefail

TIMESTAMP=$(date +%Y%m%d-%H%M%S)
BACKUP_DATE="${1:-latest}"

echo "Starting disaster recovery at $TIMESTAMP"

# Step 1: Create new cluster namespace
kubectl create namespace autokulibin-recovery-${TIMESTAMP}

# Step 2: Restore PostgreSQL from latest backup
helm upgrade --install postgres pgsql-helm/postgresql \
  --set primary.pgdata=/var/lib/postgresql/data/pgdata \
  --namespace autokulibin-recovery-${TIMESTAMP}

# Step 3: Sync base backup
aws s3 sync s3://autokulibin/backups/base/${BACKUP_DATE} /var/lib/postgresql/data/

# Step 4: Apply WAL files for PITR
# (Automated by postgres WAL archiver)

# Step 5: Run migrations
helm upgrade --install autokulibin ./infrastructure/helm/autokulibin \
  -f infrastructure/helm/autokulibin/values/dev.yaml \
  --namespace autokulibin-recovery-${TIMESTAMP}

echo "Recovery complete at $(date)"
```

---

## Retention Policy

| Type | Frequency | Retention | Storage |
|------|-----------|-----------|---------|
| Base Backup | Daily | 7 days | MinIO |
| WAL Archive | Every 5 min | 30 days | MinIO |
| DR Test Log | Each test | Indefinite | Local |

---

## Testing Schedule

| Test | Frequency | RTO Target | RPO Target |
|------|-----------|------------|------------|
| PITR Test | Monthly | < 1h | < 15m |
| Full Restore | Quarterly | < 2h | < 15m |
| Failover Test | Quarterly | < 30m | 0 (with replicas) |

---

## Monitoring

```yaml
# Alert rules for backup health
alerting_rules:
  - alert: BackupFailure
    expr: last(kube_job_status_failed{job="base-backup"}) > 0
    for: 1h
    severity: critical

  - alert: WALArchiveLag
    expr: time() - max(s3_object_timestamp{s3bucket="autokulibin-wal"}) > 900
    for: 10m
    severity: warning

  - alert: StorageUsageHigh
    expr: s3_bucket_size_bytes{s3bucket="autokulibin-backups"} / s3_bucket_max_bytes > 0.8
    for: 1h
    severity: warning
```

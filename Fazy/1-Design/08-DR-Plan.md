# Disaster Recovery Plan — АвтоКулибин (DTSNSSUM)

**Дата:** 2026-09-28
**Версия:** 1.0
**Owner:** DevOps Agent (Phase 1.2)
**Sprint:** Sprint 1
**RTO Target:** < 1 hour
**RPO Target:** < 15 minutes

---

## Содержание

1. [DR Overview](#1-dr-overview)
2. [RTO/RPO Definitions](#2-rtorpo-definitions)
3. [Disaster Scenarios](#3-disaster-scenarios)
4. [DR Procedures](#4-dr-procedures)
5. [Communication Plan](#5-communication-plan)
6. [DR Testing Schedule](#6-dr-testing-schedule)
7. [DR Runbook](#7-dr-runbook)
8. [Infrastructure Dependencies](#8-infrastructure-dependencies)

---

## 1. DR Overview

### 1.1 Scope

This plan covers disaster recovery for the АвтоКулибин MVP platform:

| Component | Criticality | Recovery Priority |
|-----------|-------------|-------------------|
| **PostgreSQL (PG)** | Critical (P1) | Priority 1 |
| **Backend API (FastAPI)** | Critical (P1) | Priority 2 |
| **MinIO (DOCX storage)** | High (P2) | Priority 3 |
| **Redis (caching + rate limiting)** | Medium (P3) | Priority 4 |
| **GigaChat (AI service)** | Medium (P3) | Priority 5 |
| **Ingress / DNS** | Critical (P1) | Priority 1 |

### 1.2 Architecture Assumptions

- **Cluster:** K8s on Yandex Cloud (single region: ru-central-1)
- **Database:** PostgreSQL 15 + pgvector, single primary
- **Storage:** MinIO for DOCX files
- **External services:** GigaChat, SMS Gateway, Payment Gateway
- **Backup storage:** Same-region MinIO (backup bucket)

---

## 2. RTO/RPO Definitions

### 2.1 RTO (Recovery Time Objective)

| Component | RTO | Justification |
|-----------|-----|---------------|
| **PostgreSQL** | < 1h | User data loss unacceptable |
| **Backend API** | < 30 min | State restore from PG |
| **MinIO** | < 1h | DOCX files from backup |
| **Ingress/DNS** | < 15 min | Cloud-managed |

### 2.2 RPO (Recovery Point Objective)

| Component | RPO | Mechanism |
|-----------|-----|-----------|
| **PostgreSQL** | < 15 min | WAL archiving (continuous) |
| **Backend API** | N/A (stateless) | N/A |
| **MinIO** | < 1h | Hourly backup sync |
| **Redis** | < 5 min (acceptable) | Ephemeral (regenerates from PG) |

### 2.3 RTO/RPO Summary

```mermaid
gantt
    title RTO/RPO Timeline (Disaster at T=0)
    dateFormat HH:mm
    axisFormat %H:%M

    section RPO Window
    WAL gap (last backup) :crit, rpo, T-15m, 15m

    section RTO Timeline
    Detect disaster       :detect, T+0m, 5m
    Decision to failover  :decision, after detect, 5m
    Restore PG            :pg, after decision, 30m
    Start Backend         :backend, after pg, 15m
    Verify services       :verify, after backend, 10m
    Resume traffic        :resume, after verify, 0m

    Total RTO             :done, rto-total, T+0m, 65m
```

---

## 3. Disaster Scenarios

### 3.1 Scenario Classification

| ID | Scenario | Probability | Impact | Severity |
|----|----------|-------------|--------|----------|
| **DS-01** | Single node failure | Medium | Low | Low |
| **DS-02** | PG primary crash | Low | Critical | **Critical** |
| **DS-03** | Full cluster loss | Very Low | Critical | **Critical** |
| **DS-04** | Data corruption (SQL) | Medium | High | **High** |
| **DS-05** | Ransomware/Security breach | Low | Critical | **Critical** |
| **DS-06** | Cloud provider outage | Very Low | High | **High** |
| **DS-07** | Network partition | Low | Medium | **Medium** |
| **DS-08** | Accidental data deletion | Medium | High | **High** |

### 3.2 Detailed Scenarios

#### DS-02: PG Primary Crash (Most Likely Critical)

| Parameter | Value |
|-----------|-------|
| **Trigger** | PG process crash, OOM, disk full |
| **Detection** | Liveness probe failure → K8s restart |
| **Auto-recovery** | K8s restarts pod (if node available) |
| **Manual recovery** | Restore from latest backup + WAL |
| **Data loss risk** | Up to 15 min (RPO) via WAL archiving |

#### DS-04: Data Corruption (SQL Injection / Bug)

| Parameter | Value |
|-----------|-------|
| **Trigger** | Corrupting UPDATE/DELETE, buggy migration |
| **Detection** | Data validation fails, user reports anomaly |
| **Recovery** | PITR to point before corruption |
| **Data loss risk** | 0 (if PITR window covers the event) |

#### DS-05: Security Breach

| Parameter | Value |
|-----------|-------|
| **Trigger** | Unauthorized access, PII leak |
| **Detection** | Audit log anomaly, breach notification |
| **Recovery** | Isolate cluster → Restore from verified-clean backup |
| **Data loss risk** | Depends on backup age |

---

## 4. DR Procedures

### 4.1 PG Primary Failure — Full Procedure

```mermaid
flowchart TD
    A[Detect PG pod crash] --> B{K8s restart succeeds?}
    B -->|Yes| C[Verify PG health]
    B -->|No| D[Start new PG in same zone]
    C --> E{Data consistent?}
    E -->|Yes| F[Resume traffic]
    E -->|No| G[Restore from backup]
    D --> G
    G --> H[Download latest full backup]
    H --> I[Apply WAL archive to PITR point]
    I --> J[Start PG on new pod]
    J --> K[Run data verification queries]
    K --> L{Verification passed?}
    L -->|Yes| F
    L -->|No| M[Try earlier backup]
    M --> H
    F --> N[Log incident, post-mortem]
```

#### Step-by-step

| Step | Action | Command / Procedure | Duration |
|------|--------|---------------------|----------|
| 1 | Detect failure | Prometheus alert: `up{job="postgres"} == 0` | 0 min (auto) |
| 2 | Assess damage | Check K8s event logs, PG logs | 5 min |
| 3 | Attempt auto-restart | K8s liveness probe already tried | — |
| 4 | If restart fails → manual restore | Follow PITR procedure | — |
| 5 | Identify latest good backup | `aws s3 ls s3://autokulibin-backups/full/` | 2 min |
| 6 | Download backup | `aws s3 sync ...` | 10 min |
| 7 | Extract and configure recovery | `tar -xzf`, `recovery.signal` | 5 min |
| 8 | Start PG recovery with WAL | `pg_ctl start -o "-c recovery_target_time='...'"` | 5 min |
| 9 | Verify data integrity | Run verification queries (see Backup Strategy) | 5 min |
| 10 | Update service endpoints | Helm upgrade or kubectl edit | 3 min |
| 11 | Resume traffic | Remove maintenance mode | 0 min |
| 12 | Post-incident | Document, review, update plan | Ongoing |

**Total RTO:** ~30 min (steps 4-10) + detection time = **< 1 hour** ✅

### 4.2 Data Corruption Recovery — PITR

```bash
#!/bin/bash
# /runbooks/pitr_recovery.sh

# 1. Identify corruption timestamp (from audit_log or user report)
CORRUPTION_TIME="2026-10-01 14:30:00"
RECOVERY_TIME="2026-10-01 14:29:00"  # 1 minute before

# 2. Stop application writes
kubectl annotate pod/autokulibin-backend-{pod} maintenance=true --overwrite

# 3. Find latest full backup
LATEST=$(aws s3 ls s3://autokulibin-backups/full/ | sort -r | head -1 | awk '{print $4}')

# 4. Download and extract
aws s3 sync "s3://autokulibin-backups/full/${LATEST}" /tmp/pg_restore
tar -xzf /tmp/pg_restore/base.tar.gz -C /tmp/pg_restore

# 5. Configure recovery
cat >> /tmp/pg_restore/postgresql.auto.conf << EOF
restore_command = 'aws s3 cp s3://autokulibin-wal-archive/%f %p'
recovery_target_time = '${RECOVERY_TIME}'
recovery_target_action = 'promote'
EOF

# 6. Replace PG data directory (requires PG stop)
kubectl exec -it statefulset/postgres -- pg_ctl stop -m fast
rm -rf /var/lib/postgresql/data/*
cp -a /tmp/pg_restore/* /var/lib/postgresql/data/
chown -R postgres:postgres /var/lib/postgresql/data

# 7. Start recovery
kubectl exec -it statefulset/postgres -- pg_ctl start

# 8. Verify
kubectl exec -it statefulset/postgres -- psql -c "SELECT count(*) FROM users;"
kubectl exec -it statefulset/postgres -- psql -c "SELECT count(*) FROM diagnoses;"

# 9. Resume traffic
kubectl annotate pod/autokulibin-backend-{pod} maintenance- --overwrite
```

### 4.3 Full Cluster Loss — Redeploy

```bash
#!/bin/bash
# /runbooks/cluster_redploy.sh

# 1. Create new K8s cluster (Yandex Cloud)
yc managed postgresql cluster create \
  --name autokulibin-dr \
  --environment production \
  --disk-type network-ssd \
  --disk-size 100

# 2. Deploy Helm chart (new cluster)
helm upgrade --install autokulibin ./infrastructure/helm/autokulibin \
  --namespace autokulibin-prod \
  -f values-prod-dr.yaml \
  --create-namespace

# 3. Restore data from backup
#    (Run PITR procedure from Section 4.2)

# 4. Update DNS to new cluster
#    Update Cloud DNS A record: api.autokulibin.ru → new IP

# 5. Restore MinIO from backup
#    (Sync from backup bucket)

# 6. Verify all services
#    (Run full smoke test suite)

# 7. Resume traffic
echo "DR deploy complete. Traffic resumed."
```

### 4.4 Redis Failure (Caching Layer)

> **Redis is non-critical** — the system degrades gracefully.

| Scenario | Impact | Recovery |
|----------|--------|----------|
| Redis pod crash | Rate limiting disabled, cache miss | K8s auto-restart (≤ 2 min) |
| Redis data loss | Cache emptied (regenerates) | No data loss (data from PG) |
| Redis OOM | Some requests may be rate-limited by PG | Increase memory limit |

**Action:** No DR procedure needed. K8s handles restarts. Cache regenerates from PG.

> **⚠️ Security note:** During Redis downtime, rate limiting is disabled for all endpoints including `POST /auth/sms/request`.
> Monitor for SMS bombing attacks during Redis outages. If SMS bombing is detected, manually block the offending phone
> numbers or switch to a fallback in-memory rate limiter at reduced accuracy.

---

## 5. Communication Plan

### 5.1 Incident Response Team

| Role | Name | Contact | Escalation |
|------|------|---------|------------|
| **On-call DevOps** | Rotating | Telegram: @devops-oncall | Primary |
| **Architect** | — | Telegram: @architect | Secondary |
| **PM** | — | Telegram: @pm | Tiers 1-2 |
| **CTO** | — | Phone: +7... | Tier 3 |

### 5.2 Severity Levels

| Severity | Criteria | Response Time | Update Frequency |
|----------|----------|---------------|-----------------|
| **SEV-1** | Full outage, data loss | 15 min | Every 30 min |
| **SEV-2** | Partial outage, degraded | 30 min | Every 1 hour |
| **SEV-3** | Minor issue, workaround exists | 2 hours | Every 4 hours |
| **SEV-4** | Non-urgent, planned fix | Next sprint | Daily |

### 5.3 Communication Channels

| Channel | Purpose | Audience |
|---------|---------|----------|
| **Telegram: @devops-oncall** | Immediate alert | On-call DevOps |
| **Telegram: @incident-autokulibin** | Incident coordination | IR Team |
| **Email** | Stakeholder updates | PM, CTO |
| **Post-mortem doc** | Root cause analysis | All stakeholders |

### 5.4 Update Template

```
[INCIDENT UPDATE #N]
Severity: SEV-X
Time: HH:MM UTC
Status: Investigating / Mitigating / Resolved

Summary: [Brief description]

Actions Taken:
- ...

Next Update: HH:MM UTC
```

---

## 6. DR Testing Schedule

### 6.1 Test Matrix

| Test | Frequency | Duration | Risk | Owner |
|------|-----------|----------|------|-------|
| **Backup verification** | Weekly | 30 min | Low | DevOps |
| **PITR test (sandbox)** | Monthly | 2 hours | Low | DevOps |
| **Full DR drill** | Quarterly | 4 hours | Medium | DevOps + Architect |
| **Chaos engineering** | Quarterly | 1 hour | High | DevOps |

### 6.2 Monthly PITR Test (Sandbox)

```bash
# 1. Create sandbox PG from production backup
kubectl create -f - <<EOF
apiVersion: batch/v1
kind: Job
metadata:
  name: pitr-test-$(date +%Y%m%d)
spec:
  template:
    spec:
      containers:
        - name: pitr-test
          image: postgres:15
          command: ["/bin/bash", "/scripts/pitr_test.sh"]
          volumeMounts:
            - name: scripts
              mountPath: /scripts
      volumes:
        - name: scripts
          configMap:
            name: autokulibin-backup-scripts
      restartPolicy: Never
EOF

# 2. Verify test results
kubectl logs job/pitr-test-$(date +%Y%m%d)

# 3. Clean up
kubectl delete job pitr-test-$(date +%Y%m%d)
```

### 6.3 Success Criteria

- [ ] Backup restored within RTO (< 1h)
- [ ] Data verified (row counts match)
- [ ] No data loss beyond RPO (< 15 min)
- [ ] DR runbook updated based on findings
- [ ] Post-mortem documented

---

## 7. DR Runbook

### 7.1 Quick Reference Card

```
╔══════════════════════════════════════════════════════════╗
║  DR QUICK REFERENCE — АвтоКулибин                       ║
╚══════════════════════════════════════════════════════════╝

RTO: < 1 hour | RPO: < 15 minutes

📞 On-call: Telegram @devops-oncall
📦 Backup bucket: s3://autokulibin-backups
📦 WAL bucket: s3://autokulibin-wal-archive

🔧 Common commands:
  Latest backup:  aws s3 ls s3://autokulibin-backups/full/ | sort -r | head -1
  Check PG:       kubectl exec -it statefulset/postgres -- pg_isready
  Check WAL:      kubectl exec -it statefulset/postgres -- ls /var/lib/postgresql/pg_wal/
  Restore:        Inline §4.1 PG Primary Failure procedure (or /runbooks/pitr_recovery.sh if extracted)

📋 DR procedures:
  PG crash:      §4.1 PG Primary Failure — Full Procedure
  Data corrupt:  §4.2 Data Corruption Recovery — PITR
  Full cluster:  §4.3 Full Cluster Loss — Redeploy
  Redis down:    §4.4 Redis Failure (no action needed, auto-restart)
```

### 7.2 Checklist — PG Recovery

```
[ ] 1. Detected PG failure (Prometheus alert or manual check)
[ ] 2. Assessed damage (logs, events, disk usage)
[ ] 3. Auto-restart failed (K8s liveness probe)
[ ] 4. Identified latest good backup
[ ] 5. Downloaded backup to new PG pod
[ ] 6. Configured WAL restore command
[ ] 7. Started PG recovery
[ ] 8. Verified data integrity (row counts, FK checks)
[ ] 9. Updated service endpoints (if needed)
[ ] 10. Resumed application traffic
[ ] 11. Sent incident update
[ ] 12. Scheduled post-mortem
```

---

## 8. Infrastructure Dependencies

### 8.1 External Dependencies

| Dependency | Provider | DR Impact | Fallback |
|------------|----------|-----------|----------|
| **K8s cluster** | Yandex Cloud | Cluster unavailable | Manual K8s on bare metal (extreme case) |
| **S3 storage** | MinIO (internal) | Backup unavailable | Local disk (temporary) |
| **DNS** | Cloud DNS | API unreachable | Update local hosts (emergency) |
| **TLS certs** | Let's Encrypt | HTTPS fails | Internal CA cert (temporary) |

### 8.2 Dependency Matrix

```mermaid
graph TB
    subgraph Autokulibin["АвтоКулибин Platform"]
        Backend[Backend API]
        PG[(PostgreSQL)]
        Minio[(MinIO)]
        Redis[Redis]
    end

    subgraph Cloud["Yandex Cloud"]
        K8s[K8s Cluster]
        DNS[Cloud DNS]
        CNI[CNI Network]
    end

    subgraph External["External"]
        GigaChat[GigaChat API]
        SMS[SMS Gateway]
        Pay[Payment Gateway]
    end

    Backend --> K8s
    PG --> K8s
    Minio --> K8s
    Redis --> K8s
    K8s --> DNS
    K8s --> CNI
    Backend --> GigaChat
    Backend --> SMS
    Backend --> Pay
```

### 8.3 Impact Analysis

| Dependency Failure | Impact | Recovery |
|--------------------|--------|----------|
| K8s cluster down | All services down | Provision new cluster (4-8h) |
| DNS failure | API unreachable | Update DNS records (15 min) |
| MinIO backup bucket inaccessible | No backups, but running system OK | Provision new bucket, resume backups |
| GigaChat down | AI features degraded | Mock mode (already configured) |

---

## Summary

| Aspect | MVP | Sprint 5+ |
|--------|-----|-----------|
| **RTO** | < 1 hour | < 30 min (automated failover) |
| **RPO** | < 15 min (WAL archiving) | < 5 min (streaming replication) |
| **DR location** | Single region (ru-central-1) | Multi-region (ru-central-1 + eu-central-1) |
| **Automated tests** | Weekly backup verification | Daily chaos engineering |
| **Cross-region backup** | No | Yes (S3 replication) |
| **Automated failover** | Manual procedure | Automated (Patroni + etcd) |

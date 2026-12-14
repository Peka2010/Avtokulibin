# System Architecture — АвтоКулибин (DTSNSSUM)

**Дата:** 2026-09-29
**Версия:** 3.0 (v16.0)  # Mobile client layer: единый RN+Expo клиент (ADR-014); EAS Build/Submit
**Owner:** Architect Agent (Phase 1.5)
**Изменения v16.0:** Мобильный трек: две нативные кодовые базы (iOS Swift, Android Kotlin) → единая RN-кодовая база (`src/mobile-rn`, Expo Managed, EAS). Ветка `src/mobile` — архив (тег `mobile-native-final`). API-контракт и SSE (ADR-013) не изменены. Основание: ADR-014, L3-6; детали — `07-Architecture-Change-Log-v16.0.md`.
**Изменения v15.0:** Добавлена Web-платформа как 3-й клиентский канал (iOS/Android/Web). CDN для статических ассетов. SPA deployment через Ingress. CORS, SameSite cookies, Web CSRF protection. Web-specific ingress routing (static vs API). Sprint 9 (Demo) → Sprint 10 (Production).

---

## Содержание

1. [System Context](#1-system-context)
   - [1.1 C4 Context Diagram](#11-c4-context-diagram)
   - [1.2 Component Description](#12-component-description)
   - [1.3 Web Platform Architecture](#13-web-platform-architecture-v150--new)
2. [Container Architecture](#2-container-architecture)
   - [2.1 Container Overview](#21-container-overview)
   - [2.2 Container Specs](#22-container-specs)
   - [2.3 Redis Architecture](#23-redis-architecture)
   - [2.4 PgBouncer Connection Pooling](#24-pgbouncer-connection-pooling)
3. [Network Zones](#3-network-zones)
   - [3.1 Zone Architecture](#31-zone-architecture)
   - [3.2 Network Policies](#32-network-policies)
   - [3.3 Security Boundaries](#33-security-boundaries)
4. [Deployment Topology](#4-deployment-topology)
   - [4.1 Environments](#41-environments)
   - [4.2 Deploy Strategy](#42-deploy-strategy)
   - [4.3 Canary Deployment](#43-canary-deployment)
   - [4.4 Ingress Configuration](#44-ingress-configuration-cf-23-v14)
5. [Scaling Strategy](#5-scaling-strategy)
   - [5.1 Horizontal Pod Autoscaler (HPA)](#51-horizontal-pod-autoscaler-hpa)
   - [5.2 Vertical Scaling](#52-vertical-scaling)
   - [5.3 Read/Write Splitting (Future)](#53-readwrite-splitting-future)
   - [5.4 Liveness & Readiness Probes](#54-liveness--readiness-probes)
   - [5.5 Pod Disruption Budgets](#55-pod-disruption-budgets)
6. [Observability](#6-observability)
   - [6.1 Metrics Architecture](#61-metrics-architecture)
   - [6.2 Key Metrics](#62-key-metrics)
   - [6.2.1 Circuit Breaker Alerts (NEW v5)](#621-circuit-breaker-alerts-new-v5)
   - [6.2.2 Grafana Dashboard — Circuit Breakers](#622-grafana-dashboard--circuit-breakers)
   - [6.3 Logging](#63-logging)
   - [6.4 Tracing](#64-tracing)
7. [Security Architecture](#7-security-architecture)
   - [7.1 Security Controls](#71-security-controls)
   - [7.2 Secrets Management](#72-secrets-management)
   - [7.3 152-ФЗ Compliance](#73-152-ФЗ-compliance)
8. [Infrastructure as Code](#8-infrastructure-as-code)
   - [8.1 Helm Chart Structure](#81-helm-chart-structure)
   - [8.2 Environment Variables](#82-environment-variables)
   - [8.3 Deploy Commands](#83-deploy-commands)

---

## 1. System Context

### 1.1 C4 Context Diagram

```mermaid
graph TB
    subgraph External["Внешние системы"]
        User1[👤 Mobile User RN — iOS]
        User2[👤 Mobile User RN — Android]
        User3[👤 Web User / Browser]
        GigaChat[GigaChat API<br/>Sber AI]
        SMSService[SMS Gateway]
        PaymentGateway[Payment Gateway<br/>SBP / Card]
        OAuthGoogle[Google OAuth]
        OAuthApple[Apple ID]
    end

    subgraph Autokulibin["АвтоКулибин Platform"]
        subgraph Edge["Edge Layer"]
            Ingress[Ingress Controller<br/>nginx / traefik]
            CDN[CDN<br/>Web static assets<br/>CloudFlare / Yandex CDN]
        end

        subgraph App["Application Layer"]
            Backend[Backend API<br/>FastAPI]
            ReportDesigner[Report Designer<br/>DOCX Generator]
            WebApp[Web App<br/>SPA HTML/CSS/JS<br/>Static files]
        end

        subgraph Data["Data Layer"]
            PG[(PostgreSQL<br/>+ pgvector)]
            Pgbouncer[PG Proxy<br/>PgBouncer]
            Minio[MinIO<br/>DOCX storage]
            Redis[(Redis 7<br/>Cache + Rate Limit)]
        end

        subgraph Infra["Infrastructure"]
            K8s[Kubernetes Cluster<br/>3 nodes]
            Prometheus[Prometheus<br/>Metrics]
            Grafana[Grafana<br/>Dashboards]
            ELK[ELK / Loki<br/>Logging]
        end
    end

    User1 -->|HTTPS| Ingress
    User2 -->|HTTPS| Ingress
    User3 -->|HTTPS| CDN
    User3 -->|HTTPS| Ingress
    CDN -->|origin fetch| WebApp
    Ingress -->|HTTP| Backend
    Ingress -->|HTTP| WebApp
    Backend -->|HTTP/REST| GigaChat
    Backend -->|HTTP| SMSService
    Backend -->|HTTP| PaymentGateway
    Backend -->|HTTP| OAuthGoogle
    Backend -->|HTTP| OAuthApple
    Backend -->|TCP 5432| Pgbouncer
    Pgbouncer -->|TCP 5432| PG
    Backend -->|S3| Minio
    Backend -->|TCP| Redis
    Backend -->|Docx gen| ReportDesigner
    K8s -->|Deploy| Backend
    K8s -->|Deploy| ReportDesigner
    K8s -->|Deploy| WebApp
    K8s -->|Deploy| Pgbouncer
    K8s -->|Deploy| Redis
    K8s -->|Deploy| PG
    K8s -->|Deploy| Minio
    Prometheus -->|Scrape| Backend
    Prometheus -->|Scrape| WebApp
    Grafana -->|Query| Prometheus
    ELK -->|Ship logs| Backend
```

### 1.2 Component Description

| Component | Tech | Role | Port |
|-----------|------|------|------|
| **Ingress** | nginx / traefik | HTTPS termination, routing, static file routing | 443 |
| **Backend API** | FastAPI (Python 3.12) | REST API, business logic | 8000 |
| **Mobile App (v16.0)** | React Native 0.7x + TS, Expo Managed | Единый клиент iOS+Android, `src/mobile-rn`; сборки EAS | — (клиент) |
| **Web App** | Vanilla HTML/CSS/JS | SPA web client, 12 screens, static files | 80 (nginx) |
| **Report Designer** | Python DOCX lib | DOCX generation | 8001 |
| **PostgreSQL** | PG 15 + pgvector | Primary datastore | 5432 |
| **PgBouncer** | edoburu/pgbouncer | Connection pooling | 6432 |
| **MinIO** | MinIO S3-compatible | DOCX file storage | 9000 |
| **Redis** | Redis 7 | Cache + Rate limiting | 6379 |
| **Prometheus** | Prometheus 2.x | Metrics collection | 9090 |
| **Grafana** | Grafana 10.x | Dashboards, alerting | 3000 |
| **Loki** | Loki 2.x | Log aggregation | 3100 |

---

## 1.3 Web Platform Architecture (v15.0 — NEW)

> **v15.0 Update:** Web platform added as 3rd client channel alongside iOS and Android. Sprint 9: Demo/Pitch Engine (static HTML). Sprint 10: Production mode (live API integration).

### 1.3.1 Web Client Overview

| Aspect | Specification |
|---------|---------------|
| **Tech Stack** | Vanilla HTML5, CSS3, ES6+ JavaScript (no framework for Sprint 9) |
| **Architecture** | Single Page Application (SPA) with client-side routing |
| **Screens** | 12 interactive screens (`index.html`) + 2 standalone (`screens/*.html`) |
| **Design Tokens** | 1:1 mapping from mobile design system 12-Design-Tokens.md (`css/design-tokens.css`) |
| **API Client** | `fetch()` + JWT Bearer tokens (Sprint 9: mock mode, Sprint 10: live API) |
| **SSE** | EventSource API for diagnosis streaming (Sprint 10) |
| **Responsive** | Mobile-first, supports 320px–1920px breakpoints |

### 1.3.2 Web Project Structure

```
src/web/
├── index.html              ← SPA shell, 12 routes via client-side navigation
├── css/
│   ├── design-tokens.css   ← --ak-primary, --ak-text-primary, etc.
│   ├── base.css            ← Reset + typography
│   ├── components.css      ← Buttons, cards, chips, alerts
│   └── layout.css          ← Header, sidebar, responsive
├── screens/                ← Standalone pages for investor screenshots
│   ├── parts-detail.html
│   └── payment-result.html
├── js/                     ← Sprint 10: api.js, auth.js, router.js
├── assets/                 ← Icons, logo
└── docs/                   ← Documentation
```

### 1.3.3 Web Screens (12 total)

| # | Route | Description | iOS/Android Parity |
|---|-------|-------------|-------------------|
| 1 | `/` (login) | Phone number input, SMS code verify | LoginScreen |
| 2 | `/dashboard` | Garage list, 3 vehicles | GarageListScreen |
| 3 | `/cars/add` | Add new vehicle | AddCarScreen |
| 4 | `/diagnosis/start` | Start diagnosis flow | DiagnosisStartScreen |
| 5 | `/diagnosis/input` | Symptom input form | DiagnosisInputScreen |
| 6 | `/diagnosis/streaming` | Real-time SSE streaming | DiagnosisStreamingScreen |
| 7 | `/diagnosis/result` | Diagnosis result with confidence | DiagnosisResultScreen |
| 8 | `/diagnosis/history` | Past diagnoses list | DiagnosisHistoryScreen |
| 9 | `/parts` | Parts search with filters | PartsSearchScreen |
| 10 | `/collections` | Saved parts collections | CollectionsScreen |
| 11 | `/techcards` | Vehicle tech cards | TechCardsScreen |
| 12 | `/billing` | Payment history, invoices | BillingScreen |

### 1.3.4 Web Deployment Architecture

```
┌─────────────────────────────────────────────────────┐
│                   Internet User                      │
│              (Chrome, Firefox, Safari, Edge)         │
└───────────────────┬─────────────────────────────────┘
                    │ HTTPS (443)
                    ▼
┌─────────────────────────────────────────────────────┐
│                   CDN / Origin                       │
│                                                      │
│  ┌──────────────────────────────────────────────┐   │
│  │   Ingress (nginx) — K8s Cluster               │   │
│  │                                               │   │
│  │  /web/*    → WebApp Static Files (Serving)   │   │
│  │  /api/v1/* → Backend API (Proxy)             │   │
│  │  /health/* → Backend Health                  │   │
│  └───────────────────┬──────────────────────────┘   │
│                      │                              │
│              ┌───────▼───────┐                       │
│              │  WebApp Pod   │                       │
│              │  nginx:alpine │                       │
│              │  :80          │                       │
│              │               │                       │
│              │  /usr/share   │                       │
│              │  /nginx/html  │                       │
│              │  ├── index.html│                      │
│              │  ├── css/     │                       │
│              │  └── js/     │                       │
│              └───────────────┘                       │
└─────────────────────────────────────────────────────┘
```

### 1.3.5 Web Ingress Routing

> **NEW in v15.0:** Ingress must route `/web/*` to WebApp static files and `/api/v1/*` to Backend API.

```yaml
# infrastructure/helm/autokulibin/templates/web/ingress.yaml (NEW)
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: autokulibin-web-ingress
  annotations:
    kubernetes.io/ingress.class: nginx
    # Web SPA: fallback to index.html for client-side routing
    nginx.ingress.kubernetes.io/use-regex: "true"
    nginx.ingress.kubernetes.io/configuration-snippet: |
      if ($uri ~ ^/web/) {
        add_header Cache-Control "public, max-age=3600, immutable";
      }
    # CORS for API proxy (backend serves on same domain via proxy)
    nginx.ingress.kubernetes.io/proxy-connect-timeout: "10"
    nginx.ingress.kubernetes.io/proxy-read-timeout: "300"
    # SSE timeout for diagnosis streaming
    nginx.ingress.kubernetes.io/proxy-send-timeout: "300"
spec:
  tls:
    - hosts:
        - autokulibin.ru
        - www.autokulibin.ru
      secretName: autokulibin-tls
  rules:
    - host: autokulibin.ru
      http:
        paths:
          # Web SPA: static files
          - path: /web/?(.*)
            pathType: ImplementationSpecific
            backend:
              service:
                name: autokulibin-web
                port:
                  number: 80
          # API: proxy to backend
          - path: /api/v1(/.*)?
            pathType: Prefix
            backend:
              service:
                name: autokulibin-backend
                port:
                  number: 80
          # Health
          - path: /health
            pathType: Exact
            backend:
              service:
                name: autokulibin-backend
                port:
                  number: 80
          # Default: serve index.html (SPA fallback)
          - path: /(.*)
            pathType: ImplementationSpecific
            backend:
              service:
                name: autokulibin-web
                port:
                  number: 80
```

### 1.3.6 CORS Configuration (Backend Side)

> **Sprint 10:** When Web App and Backend are separate origins, CORS must be configured.

```python
# src/backend/src/middleware/cors.py (NEW — Sprint 10)
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://autokulibin.ru",
        "https://www.autokulibin.ru",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
    max_age=3600,  # CORS preflight cache: 1 hour
)
```

### 1.3.7 Web Security (v15.0)

| Threat | Mitigation |
|--------|-----------|
| **XSS** | CSP headers via Ingress (no `unsafe-inline`), sanitize user input |
| **CSRF** | SameSite=Strict on cookies, double-submit token pattern (Sprint 10) |
| **Clickjacking** | `X-Frame-Options: DENY` via Ingress |
| **MITM** | HTTPS only (TLS 1.2+), HSTS header via Ingress |
| **CORS abuse** | Strict `allow_origins` whitelist on Backend |
| **Token theft** | JWT stored in `httpOnly` cookie or `localStorage` (Sprint 10 decision) |

```nginx
# Ingress annotations (additional security headers for /web/*)
nginx.ingress.kubernetes.io/configuration-snippet: |
    add_header Content-Security-Policy "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self';" always;
    add_header X-Frame-Options "DENY" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
```

### 1.3.8 Web vs Mobile Platform Parity

> **v16.0 (ADR-014):** iOS и Android — сборки единого RN-приложения; колонка Mobile покрывает обе платформы, платформенные различия — Platform.select/оверрайды.

| Aspect | Mobile (RN + Expo) | Web |
|--------|--------------------|-----|
| **Auth** | SMS → JWT token | SMS → JWT token |
| **Design** | RN StyleSheet/theme + tokens (12-Design-Tokens.md) | HTML/CSS + tokens (1:1) |
| **Navigation** | expo-router | Client-side `history.pushState` |
| **SSE** | `fetch` + потоковый парсер (ADR-013) | `EventSource` API |
| **Storage** | expo-secure-store (токены) | `localStorage` / `httpOnly` cookie |
| **Offline** | AsyncStorage/MMKV (бэкенд-поддержка — G-12, PENDING) | Service Worker + IndexedDB (Sprint 10+) |
| **Deep links** | `autokulibin://` + expo-linking (Universal Links / App Links) | URL routes (`/diagnosis/result`) |

---

## 2. Container Architecture

### 2.1 Container Overview

```mermaid
graph LR
    subgraph K8sCluster["Kubernetes Cluster (K8s)"]
        subgraph Namespace["Namespace: autokulibin"]
            subgraph Deployment["Deployment: autokulibin-backend"]
                Pod1[Pod 1<br/>FastAPI]
                Pod2[Pod 2<br/>FastAPI]
                Pod3[Pod N<br/>FastAPI]
            end

            subgraph WebDeployment["Deployment: autokulibin-web"]
                WebPod1[Pod 1<br/>nginx:alpine]
                WebPod2[Pod 2<br/>nginx:alpine]
            end

            subgraph ReportDeployment["Deployment: autokulibin-report"]
                ReportPod1[Pod 1<br/>DOCX gen]
                ReportPod2[Pod 2<br/>DOCX gen]
            end

            subgraph StatefulSet["StatefulSet: redis"]
                RedisPod[Pod 1<br/>Redis 7]
            end

            subgraph PgBouncer["StatefulSet: pgbouncer"]
                PgBouncerPod1[Pod 1<br/>PgBouncer]
                PgBouncerPod2[Pod 2<br/>PgBouncer]
            end

            subgraph CronJob["CronJob: cleanup"]
                Cleanup[Pod<br/>TTL jobs]
            end
        end

        subgraph Services["Services"]
            BackendSvc[Service: backend<br/>ClusterIP]
            WebSvc[Service: web<br/>ClusterIP]
            ReportSvc[Service: report<br/>ClusterIP]
            PGSvc[Service: postgres<br/>ClusterIP]
            RedisSvc[Service: redis<br/>ClusterIP]
            PgBouncerSvc[Service: pgbouncer<br/>ClusterIP]
        end

        subgraph Storage["Persistent Volumes"]
            PGVol[PVC: postgres-data<br/>100 Gi]
            MinioVol[PVC: minio-data<br/>50 Gi]
            RedisVol[PVC: redis-data<br/>5 Gi]
        end
    end

    Pod1 --> BackendSvc
    Pod2 --> BackendSvc
    Pod3 --> BackendSvc
    WebPod1 --> WebSvc
    WebPod2 --> WebSvc
    ReportPod1 --> ReportSvc
    ReportPod2 --> ReportSvc
    BackendSvc --> PgBouncerSvc
    WebSvc -->|static files| WebSvc
    ReportSvc --> MinioVol
    BackendSvc --> RedisSvc
    PgBouncerSvc --> PGSvc
    RedisSvc --> RedisVol
```

### 2.2 Container Specs

| Container | Image | Ports | Resources | Healthcheck |
|-----------|-------|-------|-----------|-------------|
| **backend** | `ghcr.io/autokulibin/backend:latest` | 8000 | CPU: 500m / 1000m<br/>RAM: 512Mi / 1Gi | `/health/live` → 200 |
| **web** | `nginx:alpine` | 80 | CPU: 50m / 100m<br/>RAM: 32Mi / 64Mi | `/` → 200 |
| **report** | `ghcr.io/autokulibin/report:latest` | 8001 | CPU: 250m / 500m<br/>RAM: 256Mi / 512Mi | `/health` → 200 |
| **postgres** | `postgres:15` | 5432 | CPU: 1000m / 2000m<br/>RAM: 2Gi / 4Gi | pg_isready |
| **minio** | `minio/minio:latest` | 9000 | CPU: 250m / 500m<br/>RAM: 512Mi / 1Gi | `http://:9000/minio/health/live` |
| **redis** | `redis:7-alpine` | 6379 | CPU: 250m / 500m<br/>RAM: 256Mi / 512Mi | `redis-cli ping → PONG` |

### 2.2.1 Web Deployment (v15.0 — NEW)

> **v15.0 Update:** Web App deployed as stateless nginx pods serving static HTML/CSS/JS. No persistent storage needed. Served from ConfigMap or initContainer that copies `src/web/` content.

```yaml
# infrastructure/helm/autokulibin/templates/web/deployment.yaml (NEW)
apiVersion: apps/v1
kind: Deployment
metadata:
  name: autokulibin-web
spec:
  replicas: 2  # Stateless, scale to 2+ for redundancy
  selector:
    matchLabels:
      app: autokulibin-web
  template:
    metadata:
      labels:
        app: autokulibin-web
    spec:
      containers:
        - name: web
          image: nginx:alpine
          ports:
            - containerPort: 80
              name: http
          resources:
            requests:
              cpu: 50m
              memory: 32Mi
            limits:
              cpu: 100m
              memory: 64Mi
          volumeMounts:
            - name: web-content
              mountPath: /usr/share/nginx/html
          livenessProbe:
            httpGet:
              path: /
              port: 80
            initialDelaySeconds: 5
            periodSeconds: 10
          readinessProbe:
            httpGet:
              path: /
              port: 80
            initialDelaySeconds: 3
            periodSeconds: 5
      volumes:
        - name: web-content
          configMap:
            name: autokulibin-web-content
---
# infrastructure/helm/autokulibin/templates/web/service.yaml (NEW)
apiVersion: v1
kind: Service
metadata:
  name: autokulibin-web
  labels:
    app: autokulibin-web
spec:
  type: ClusterIP
  ports:
    - port: 80
      targetPort: 80
      name: http
  selector:
    app: autokulibin-web
---
# infrastructure/helm/autokulibin/templates/web/configmap.yaml (NEW)
apiVersion: v1
kind: ConfigMap
metadata:
  name: autokulibin-web-content
data:
  # Sprint 9: Content from src/web/ is injected here
  # Production: use initContainer with git-sync or CI-built artifact
  index.html: |
    <!-- Injected by CI/CD pipeline -->
  # css/*.css, js/*.js, screens/*.html injected similarly
---
# infrastructure/helm/autokulibin/templates/web/hpa.yaml (NEW)
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: web-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: autokulibin-web
  minReplicas: 2
  maxReplicas: 4  # Stateless, CPU-bound (nginx is lightweight)
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 80
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 60
```

### 2.2.2 Web Content Delivery (CI/CD)

| Phase | Delivery Method | Sprint |
|-------|----------------|--------|
| **Demo (Sprint 9)** | ConfigMap with static HTML from repo | `helm upgrade` triggers reload |
| **Production (Sprint 10)** | nginx Docker image built from `src/web/` in CI | Docker build → push to GHCR → pull in K8s |
| **CDN (Sprint 11+)** | Push to S3/Yandex Object Storage → CDN edge | Origin fetch from S3 |

---

## 2.3 Redis Architecture

> **New in v3:** Added Redis for rate limiting (SMS abuse protection) + caching layer.

### 2.3.1 Dual-Use Pattern

| Use Case | Key Pattern | TTL | Purpose |
|----------|-------------|-----|---------|
| **SMS Rate Limiting** | `rate_limit:sms:{phone}` | 300s (5 min) | Max 3 requests/phone/5min |
| **General Rate Limiting** | `rate_limit:api:{ip}` | 60s | Max 100 requests/IP/min |
| **Diagnosis Cache** | `diag:{car_id}:{hash}` | 3600s (1h) | Cache AI diagnosis results |
| **KB Search Cache** | `kb:{query_hash}` | 1800s (30 min) | Cache RAG search results |
| **Session Lock** | `lock:diag:{user_id}` | 30s | Prevent concurrent diagnosis |

### 2.3.2 Redis Configuration

```conf
# redis.conf (MVP)
maxmemory 256mb
maxmemory-policy allkeys-lru
appendonly yes
appendfsync everysec
save 900 1
save 300 10
save 60 10000
```

### 2.3.3 Redis StatefulSet

> **MVP Limitation:** Redis runs as single instance (`replicas: 1`). This is intentional for MVP — graceful degradation handles failures (rate limiting skips, cache misses).
> **Production:** Upgrade to Redis Sentinel (3-node) or Redis Cluster. See Integration Specs §7.10 for migration plan.

```yaml
# infrastructure/helm/autokulibin/templates/redis/statefulset.yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: redis
spec:
  serviceName: redis
  replicas: 1
  selector:
    matchLabels:
      app: redis
  template:
    spec:
      containers:
        - name: redis
          image: redis:7-alpine
          ports:
            - containerPort: 6379
          resources:
            requests:
              cpu: 250m
              memory: 256Mi
            limits:
              cpu: 500m
              memory: 512Mi
          volumeMounts:
            - name: redis-data
              mountPath: /data
          command: ["redis-server", "--appendonly", "yes"]
          livenessProbe:
            exec:
              command: ["redis-cli", "ping"]
            initialDelaySeconds: 10
            periodSeconds: 10
          readinessProbe:
            exec:
              command: ["redis-cli", "ping"]
            initialDelaySeconds: 5
            periodSeconds: 5
  volumeClaimTemplates:
    - metadata:
        name: redis-data
      spec:
        accessModes: ["ReadWriteOnce"]
        resources:
          requests:
            storage: 5Gi
```

### 2.3.4 Graceful Degradation

> **FIX #8 (v13):** Harmonized with 04-Integration-Specs §7.4.7 — in-memory fallback (previously said "allow all", now uses in-memory rate limiter).

Redis failure **does not block** the system — rate limiting degrades to in-memory fallback:

| Scenario | Behavior |
|----------|----------|
| Redis unavailable | Rate limiting falls back to in-memory limiter (per-process, less accurate but prevents abuse) |
| Redis OOM | LRU evicts least-used keys — new requests handled; in-memory fallback active |
| Network partition | Backend falls back to in-memory limiter (per-process, limited accuracy) |

---

## 2.4 PgBouncer Connection Pooling

> **v5 Update:** Added PgBouncer StatefulSet for connection pooling. Prevents PG connection exhaustion.

### 2.4.1 Why PgBouncer

| Without PgBouncer | With PgBouncer |
|-------------------|----------------|
| Each backend pod opens direct PG connection | Pool of 20-50 connections shared across all pods |
| 10 pods × 10 req/s = 100 concurrent connections | Max 50 connections to PG (configurable) |
| PG max_connections = 100 (default) | Safe headroom for PG operations |
| Connection storm during scale-up | Smooth connection distribution |

### 2.4.2 PgBouncer Configuration

```conf
# pgbouncer.ini
[databases]
autokulibin = host=postgres port=5432 dbname=autokulibin

[pgbouncer]
listen_addr = *
listen_port = 6432
unix_socket_dir = /var/run/pgbouncer
auth_type = scram-sha-256
auth_file = /etc/pgbouncer/users.txt
pool_mode = transaction
max_client_conn = 500
default_pool_size = 25
min_pool_size = 10
reserve_pool_size = 5
reserve_pool_timeout = 3
server_round_robin = 1
server_lifetime = 3600
server_idle_timeout = 600
server_connect_timeout = 15
server_login_retry = 2
query_timeout = 120
query_wait_timeout = 120
client_idle_timeout = 0
client_login_timeout = 60
log_connections = 0
log_disconnections = 0
admin_users = pgbouncer
stats_users = pgbouncer
```

### 2.4.3 PgBouncer StatefulSet

```yaml
# infrastructure/helm/autokulibin/templates/pgbouncer/statefulset.yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: pgbouncer
spec:
  serviceName: pgbouncer
  replicas: 2  # High availability for connection pool
  selector:
    matchLabels:
      app: pgbouncer
  template:
    metadata:
      labels:
        app: pgbouncer
    spec:
      containers:
        - name: pgbouncer
          image: edoburu/pgbouncer:1.21.0
          ports:
            - containerPort: 6432
              name: pgbouncer
          resources:
            requests:
              cpu: 100m
              memory: 128Mi
            limits:
              cpu: 250m
              memory: 256Mi
          env:
            - name: PgBouncer_AUTH_TYPE
              value: "scram-sha-256"
            - name: PgBouncer_POOL_MODE
              value: "transaction"
            - name: PgBouncer_MAX_CLIENT_CONN
              value: "500"
            - name: PgBouncer_DEFAULT_POOL_SIZE
              value: "25"
            - name: PgBouncer_DATABASE_URL
              value: "postgresql://pgbouncer:${PGBOUNCER_PASSWORD}@postgres:5432/autokulibin"
            - name: PgBouncer_ADMIN_USERS
              value: "pgbouncer"
            - name: PgBouncer_STATS_USERS
              value: "pgbouncer"
          volumeMounts:
            - name: pgbouncer-config
              mountPath: /etc/pgbouncer/pgbouncer.ini
              subPath: pgbouncer.ini
            - name: pgbouncer-auth
              mountPath: /etc/pgbouncer/users.txt
              subPath: users.txt
          livenessProbe:
            exec:
              command: ["sh", "-c", "pg_isready -h 127.0.0.1 -p 6432"]
            initialDelaySeconds: 15
            periodSeconds: 10
            timeoutSeconds: 5
            failureThreshold: 3
          readinessProbe:
            exec:
              command: ["sh", "-c", "pg_isready -h 127.0.0.1 -p 6432"]
            initialDelaySeconds: 10
            periodSeconds: 5
            timeoutSeconds: 3
            failureThreshold: 2
      volumes:
        - name: pgbouncer-config
          configMap:
            name: pgbouncer-config
        - name: pgbouncer-auth
          secret:
            secretName: pgbouncer-auth
```

### 2.4.4 PgBouncer Service

```yaml
# infrastructure/helm/autokulibin/templates/pgbouncer/service.yaml
apiVersion: v1
kind: Service
metadata:
  name: pgbouncer
  labels:
    app: pgbouncer
spec:
  type: ClusterIP
  ports:
    - port: 6432
      targetPort: 6432
      name: pgbouncer
  selector:
    app: pgbouncer
```

### 2.4.5 Backend DB URL Update

> Backend pods connect to PgBouncer instead of direct PG:

| Before | After |
|--------|-------|
| `DATABASE_URL=postgresql://user:pass@postgres:5432/autokulibin` | `DATABASE_URL=postgresql://user:pass@pgbouncer:6432/autokulibin` |

### 2.4.6 PgBouncer Monitoring

| Metric | Prometheus Export | Alert |
|--------|------------------|-------|
| Connected clients | `pgbouncer_clients{type="active"}` | > 400 |
| Server connections | `pgbouncer_clients{type="server"}` | > pool_size × replicas |
| Avg waiting time | `pgbouncer_server_runaway` | > 0 |
| Transaction rate | `pgbouncer_transactions_total` | — |

---

## 3. Network Zones

### 3.1 Zone Architecture

```mermaid
graph TB
    subgraph PublicZone["🌐 Public Zone (0.0.0.0/0)"]
        Internet[Internet]
        CDN[CDN<br/>Web static assets<br/>CloudFlare / Yandex CDN]
    end

    subgraph DMZ["🔒 DMZ (Ingress)"]
        Ingress[Ingress Controller<br/>nginx / traefik<br/>TLS termination]
        WAF[WAF (optional)<br/>ModSecurity]
    end

    subgraph AppZone["🛡️ Application Zone (K8s Pods)"]
        Backend[Backend API<br/>FastAPI]
        Report[Report Designer<br/>DOCX]
        WebApp[Web App<br/>nginx:alpine]
        Pgbouncer[PgBouncer<br/>Connection Pool]
    end

    subgraph DataZone["🔐 Data Zone (Private)"]
        PG[(PostgreSQL<br/>pgvector)]
        Minio[(MinIO<br/>S3 storage)]
    end

    subgraph ExternalZone["📡 External Services"]
        GigaChat[GigaChat API<br/>Sber AI]
        SMS[SMS Gateway]
        Payment[Payment Gateway]
        OAuth[OAuth Providers]
    end

    Internet -->|443 HTTPS| CDN
    Internet -->|443 HTTPS| Ingress
    CDN -->|origin fetch| WebApp
    Ingress -->|8080 HTTP| Backend
    Ingress -->|8080 HTTP| WebApp
    Ingress -->|8080 HTTP| Report
    Backend -->|5432 TCP| Pgbouncer
    Pgbouncer -->|5432 TCP| PG
    Backend -->|S3| Minio
    Backend -->|HTTPS| GigaChat
    Backend -->|HTTPS| SMS
    Backend -->|HTTPS| Payment
    Backend -->|HTTPS| OAuth
    WebApp -->|proxies| Backend
```

### 3.2 Network Policies

| Policy | Direction | Ports | Source | Destination |
|--------|-----------|-------|--------|-------------|
| **ingress-allow** | In → Pod | 8080 | Ingress controller | Backend, Web, Report |
| **web-to-backend** | Pod → Pod | 8000 | WebApp | Backend (API proxy) |
| **backend-to-pgbouncer** | Pod → Pod | 6432 | Backend, Report | Pgbouncer |
| **backend-to-pg** | Pod → Pod | 5432 | Backend, Report | PG (if bypass needed) |
| **backend-to-minio** | Pod → Pod | 9000 | Backend, Report | MinIO |
| **backend-to-external** | Pod → External | 443 | Backend | GigaChat, SMS, Payment, OAuth |
| **web-to-external** | Pod → External | 443 | WebApp | (none — proxied via Backend) |
| **pg-internal** | Pod → Pod | 5432 | Pgbouncer only | PG |
| **monitoring** | Pod → Pod | 9090, 3000 | Prometheus, Grafana | Backend, Web, Report, PG, Pgbouncer |

```yaml
# infrastructure/helm/autokulibin/templates/postgres/network-policy.yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: pg-network-policy
spec:
  podSelector:
    matchLabels:
      app: postgres
  policyTypes:
    - Ingress
  ingress:
    # Только Pgbouncer может подключаться к PG
    - from:
        - podSelector:
            matchLabels:
              app: pgbouncer
      ports:
        - port: 5432
    # Prometheus для health check
    - from:
        - podSelector:
            matchLabels:
              app: prometheus
      ports:
        - port: 5432
```

### 3.3 Security Boundaries

| Boundary | Mechanism | Purpose |
|----------|-----------|---------|
| **Internet → Ingress** | TLS 1.2+, WAF | HTTPS termination, basic protection |
| **Ingress → Pods** | NetworkPolicy | Restrict to whitelisted pods |
| **Pods → DB** | NetworkPolicy + Auth | No direct external access |
| **External APIs** | Outbound proxy | Controlled egress, audit |
| **Config** | K8s Secrets + Vault | No hardcoded credentials |

---

## 4. Deployment Topology

### 4.1 Environments

| Environment | Cluster | Nodes | Purpose | Access | PG Provider | Web |
|-------------|---------|-------|---------|--------|-------------|-----|
| **dev** | K8s (local/minikube) | 1 node (4CPU, 8Gi) | Development, testing | All team | Self-hosted PG (via Helm) | Local `python3 -m http.server 8080` |
| **ift** | K8s (Cloud Yandex) | 2 nodes (4CPU, 8Gi each) | Integration tests, QA | Dev + QA | YC Managed PostgreSQL | Deployed via Helm (demo) |
| **prod** | K8s (K8s cluster) | 3 nodes (8CPU, 16Gi each) | Production | Restricted (PM + DevOps) | YC Managed PostgreSQL | Deployed via Helm + CDN |

> **CF-22 (v14):** PG Provider distinction resolved. Dev uses self-hosted (Postgres Operator or Helm chart) for full control. IFT/Prod use YC Managed PostgreSQL for reliability and automatic backups.
> **v15.0 (Web):** Web platform deployed in all environments. Dev: local server. IFT: Helm ConfigMap. Prod: nginx image + Yandex CDN.

**PG Provider per environment:**
- **dev:** Self-hosted PG 15 via Helm chart (same version as prod) — enables local testing of pgvector, pgcrypto extensions
- **ift:** YC Managed PostgreSQL 15 — closest to prod, automated backups
- **prod:** YC Managed PostgreSQL 15 + pgvector extension — high availability with auto-failover, automated backups

---

## 4.3 Ingress Configuration (CF-23, v14)

> **Gap identified:** Ingress defined without TLS termination, timeout limits, or rate limiting. SSL certs not managed.

```yaml
# infrastructure/helm/autokulibin/templates/ingress/ingress.yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: autokulibin-ingress
  annotations:
    # TLS management via cert-manager (Let's Encrypt / Sber CA)
    kubernetes.io/ingress.class: nginx
    cert-manager.io/cluster-issuer: letsencrypt-prod
    # SSE: increase timeout for streaming endpoints
    nginx.ingress.kubernetes.io/proxy-read-timeout: "300"
    nginx.ingress.kubernetes.io/proxy-send-timeout: "300"
    # General limits
    nginx.ingress.kubernetes.io/proxy-connect-timeout: "10"
    nginx.ingress.kubernetes.io/proxy-next-upstream-timeout: "30"
    # Rate limiting (100 req/min per IP)
    nginx.ingress.kubernetes.io/limit-rps: "5"
    # Custom error pages
    nginx.ingress.kubernetes.io/default-backend: autokulibin-error-page
spec:
  tls:
    - hosts:
        - api.autokulibin.ru
      secretName: autokulibin-tls
    - hosts:
        - api-ift.autokulibin.ru
      secretName: autokulibin-ift-tls
  rules:
    - host: api.autokulibin.ru
      http:
        paths:
          - path: /api/v1
            pathType: Prefix
            backend:
              service:
                name: autokulibin-backend
                port:
                  number: 80
          - path: /health
            pathType: Exact
            backend:
              service:
                name: autokulibin-backend
                port:
                  number: 80
    - host: api-ift.autokulibin.ru
      http:
        paths:
          - path: /api/v1
            pathType: Prefix
            backend:
              service:
                name: autokulibin-backend
                port:
                  number: 80
```

**Ingress security headers (added via ConfigMap):**
```yaml
# infrastructure/helm/autokulibin/templates/ingress/configmap.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: nginx-configuration
data:
  ssl-protocols: "TLSv1.2 TLSv1.3"
  ssl-ciphers: "ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384"
  hsts: "true"
  hsts-max-age: "31536000"
  hsts-include-subdomains: "true"
  redirect-http-to-https: "true"
```

### 4.2 Deploy Strategy

```mermaid
graph LR
    PR[Pull Request] --> CI[CI Pipeline]
    CI --> Lint[Lint + Format]
    CI --> Test[Test + Coverage ≥ 80%]
    CI --> Security[bandit + trivy]
    CI --> Build[Docker build → GHCR]
    
    Build -->|main branch| DevDeploy[Auto-deploy to dev]
    DevDeploy -->|manual| IftDeploy[Deploy to ift]
    IftDeploy -->|manual| ProdDeploy[Deploy to prod<br/>Canary 10% → Full]
    
    DevDeploy -->|Green for 24h| IftDeploy
    IftDeploy -->|Green for 7 days| ProdDeploy
```

### 4.3 Canary Deployment

| Stage | Traffic | Duration | Criteria |
|-------|---------|----------|----------|
| **Canary 10%** | 10% prod | 1 hour | Error rate < 1%, latency p95 < 500ms |
| **Canary 50%** | 50% prod | 2 hours | Error rate < 0.5%, no crashes |
| **Full** | 100% prod | — | All metrics green |
| **Rollback** | 100% old version | — | Any metric degrades > threshold |

---

## 5. Scaling Strategy

### 5.1 Horizontal Pod Autoscaler (HPA)

| Service | Min Pods | Max Pods | CPU Target | Memory Target | Notes |
|---------|----------|----------|------------|---------------|-------|
| **Backend** | 2 | 10 | 70% | 80% | Memory-based scaling для AI-operations |
| **Web** | 2 | 4 | 80% | 80% | Stateless nginx, CPU-light |
| **Report** | 1 | 5 | 80% | 80% | DOCX generation CPU-heavy |
| **PG (stateful)** | 1 | 1 | — | — (Vertical scaling) | |
| **MinIO** | 1 | 3 | 70% | 80% | |

```yaml
# infrastructure/helm/autokulibin/templates/backend/hpa.yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: backend-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: autokulibin-backend
  minReplicas: 2
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
    - type: Resource
      resource:
        name: memory
        target:
          type: Utilization
          averageUtilization: 80
  # Limit concurrent requests per pod
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 300
    scaleUp:
      stabilizationWindowSeconds: 60
      policies:
        - type: Pods
          value: 2
          periodSeconds: 60
```

### 5.2 Vertical Scaling

| Service | Current | Scale-Up Threshold | Max |
|---------|---------|-------------------|-----|
| PostgreSQL | 2 CPU, 2 Gi RAM | CPU > 80% sustained | 8 CPU, 16 Gi RAM |
| MinIO | 0.5 CPU, 512 Mi RAM | CPU > 70% | 4 CPU, 8 Gi RAM |

### 5.3 Read/Write Splitting (Future)

```
Writer: 1 PostgreSQL Primary (all writes)
Reader: 2 PostgreSQL Replicas (reads, pgvector queries)

Split rules:
- Auth, CRUD → Primary
- KB search (pgvector) → Reader
- Diagnosis → Primary (writes results) + Reader (reads KB)
```

---

## 5.4 Liveness & Readiness Probes

> **v5 Update:** Added comprehensive health probes to all deployments. Prevents traffic routing to unhealthy pods.

### 5.4.1 Probe Configuration Matrix

| Service | Liveness | Readiness | Startup |
|---------|----------|-----------|---------|
| **Backend** | `/health/live` HTTP 200 | `/health/ready` HTTP 200 + DB check | `/health/live` HTTP 200 |
| **Report** | `/health/live` HTTP 200 | `/health/ready` HTTP 200 + MinIO check | `/health/live` HTTP 200 |
| **PostgreSQL** | `pg_isready` | `pg_isready` + `SELECT 1` | `pg_isready` |
| **Redis** | `redis-cli ping → PONG` | `redis-cli ping → PONG` | — |
| **PgBouncer** | `pg_isready -h 127.0.0.1 -p 6432` | `pg_isready -h 127.0.0.1 -p 6432` | — |
| **MinIO** | `/minio/health/live` | `/minio/health/live` + `/minio/health/drive` | — |

### 5.4.2 Backend Probe Specs

```yaml
# infrastructure/helm/autokulibin/templates/backend/deployment.yaml
spec:
  template:
    spec:
      containers:
        - name: backend
          # Startup probe: slow start on cold boot (DB connection, etc.)
          startupProbe:
            httpGet:
              path: /health/live
              port: 8000
            initialDelaySeconds: 30
            periodSeconds: 5
            failureThreshold: 30  # 150s max startup time
            successThreshold: 1

          # Liveness probe: restart if deadlocked
          livenessProbe:
            httpGet:
              path: /health/live
              port: 8000
            initialDelaySeconds: 15
            periodSeconds: 10
            timeoutSeconds: 3
            failureThreshold: 3
            successThreshold: 1

          # Readiness probe: stop sending traffic if not ready
          readinessProbe:
            httpGet:
              path: /health/ready
              port: 8000
            initialDelaySeconds: 10
            periodSeconds: 5
            timeoutSeconds: 3
            failureThreshold: 3
            successThreshold: 1
```

### 5.4.3 Backend Health Endpoints

```python
from fastapi import FastAPI, HTTPException
import redis.asyncio as redis

app = FastAPI()

@app.get("/health/live")
async def health_live():
    """Liveness check: is the process alive?"""
    return {"status": "alive"}

@app.get("/health/ready")
async def health_ready():
    """Readiness check: can we serve traffic?
    
    v6 Fix: Only check PG. Redis failure is graceful degradation,
    NOT a readiness failure — system continues working without cache/rate limiting.
    """
    errors = []

    # Check PostgreSQL (critical — all data operations depend on it)
    try:
        await db.execute("SELECT 1")
    except Exception as e:
        errors.append(f"pg: {e}")

    # NOTE: Redis is NOT checked here. Per v3+ architecture design:
    # - Redis failure → rate limiting skips (allows all)
    # - Redis failure → cache misses (degraded performance, not broken)
    # - Redis failure → system continues working
    # Therefore: Redis failure is NOT a readiness condition.

    if errors:
        raise HTTPException(
            status_code=503,
            detail={"errors": errors}
        )

    return {"status": "ready"}
```

---

## 5.5 Pod Disruption Budgets

> **v5 Update:** Added PDBs for all critical services. Prevents voluntary disruptions from taking down the cluster.

### 5.5.1 PDB Configuration

```yaml
# infrastructure/helm/autokulibin/templates/backend/pdb.yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: backend-pdb
spec:
  minAvailable: 1  # At least 1 pod must be available
  selector:
    matchLabels:
      app: autokulibin-backend
---
# infrastructure/helm/autokulibin/templates/report/pdb.yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: report-pdb
spec:
  minAvailable: 1  # At least 1 report pod must be available
  selector:
    matchLabels:
      app: autokulibin-report
---
# infrastructure/helm/autokulibin/templates/postgres/pdb.yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: postgres-pdb
spec:
  maxUnavailable: 0  # Never voluntarily disrupt PG
  selector:
    matchLabels:
      app: postgres
---
# infrastructure/helm/autokulibin/templates/pgbouncer/pdb.yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: pgbouncer-pdb
spec:
  minAvailable: 1  # At least 1 PgBouncer must be available
  selector:
    matchLabels:
      app: pgbouncer
---
# infrastructure/helm/autokulibin/templates/redis/pdb.yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: redis-pdb
spec:
  minAvailable: 0  # Redis can tolerate 0 minAvailable (single instance)
  maxUnavailable: 1  # Allow draining 1 pod
  selector:
    matchLabels:
      app: redis
---
# infrastructure/helm/autokulibin/templates/web/pdb.yaml (NEW)
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: web-pdb
spec:
  minAvailable: 1  # At least 1 web pod must be available
  selector:
    matchLabels:
      app: autokulibin-web
```

### 5.5.2 PDB Summary

| Service | PDB Type | Value | Impact if breached |
|---------|----------|-------|-------------------|
| **Backend** | `minAvailable: 1` | 1 pod minimum | Scale-down blocked until 1 pod available |
| **Web** | `minAvailable: 1` | 1 pod minimum | Web UI still accessible |
| **Report** | `minAvailable: 1` | 1 pod minimum | DOCX generation still works |
| **PostgreSQL** | `maxUnavailable: 0` | 0 pods | StatefulSet upgrades require manual drain |
| **PgBouncer** | `minAvailable: 1` | 1 pod minimum | Connection pool still works |
| **Redis** | `maxUnavailable: 1` | 1 pod | Temporary cache miss, no data loss |

### 5.5.3 PDB vs HPA Interaction

| Scenario | HPA action | PDB blocks? | Result |
|----------|-----------|-------------|--------|
| Scale down from 3→2 | Yes | No (minAvailable=1) | Proceeds |
| Scale down from 2→1 | Yes | **Blocks** (would violate minAvailable) | Waits |
| Node drain (voluntary) | — | **Blocks** until pod count ≥ minAvailable | Drainer waits or force-kill |
| Rolling update | — | Depends on strategy | `maxSurge` must respect PDB |

---

## 6. Observability

### 6.1 Metrics Architecture

```mermaid
graph TB
    subgraph Collectors["Metric Collectors"]
        Prometheus[Prometheus<br/>Scrapes: /metrics]
        exporters[exporters:<br/>pg_stat, node, k8s]
    end
    
    subgraph Storage["Storage"]
        TSDB[(Prometheus TSDB<br/>Retention: 30 days)]
    end
    
    subgraph Visualization["Visualization"]
        Grafana[Grafana<br/>Dashboards]
        AlertManager[Alertmanager<br/>Email / Telegram]
    end
    
    subgraph Services["Monitored Services"]
        Backend[Backend API<br/>Prometheus metrics]
        PG[(PostgreSQL<br/>pg_stat_statements)]
        K8s[K8s nodes + pods]
    end
    
    Backend -->|Scrape| Prometheus
    PG -->|Scrape| exporters
    K8s -->|Scrape| exporters
    Prometheus -->|Store| TSDB
    Prometheus -->|Alert| AlertManager
    Grafana -->|Query| TSDB
    AlertManager -->|Notify| Users[PM / DevOps]
```

### 6.2 Key Metrics

| Service | Metric | Type | Threshold | Alert |
|---------|--------|------|-----------|-------|
| **Backend** | `http_request_duration_seconds{p95}` | Histogram | > 500ms | Warning |
| **Backend** | `http_requests_total{status=~"5.."}` | Counter | > 1% | Critical |
| **Backend** | `go_goroutines` | Gauge | > 1000 | Warning |
| **PostgreSQL** | `pg_stat_activity_count` | Gauge | > 100 | Warning |
| **PostgreSQL** | `pg_stat_database_tup_frozen` | Gauge | > 10M | Warning |
| **GigaChat** | `gigachat_request_duration_seconds` | Histogram | > 3s | Warning |
| **System** | `node_cpu_usage_percent` | Gauge | > 80% | Warning |

### 6.2.1 Circuit Breaker Alerts (NEW v5)

> **v5 Update:** Added Circuit Breaker metrics and Prometheus/Grafana alerts.

| Service | Metric | Type | Threshold | Alert |
|---------|--------|------|-----------|-------|
| **GigaChat CB** | `circuit_breaker_state{service="gigachat"}` | Gauge | == 1 (OPEN) | **Critical** — AI service unavailable |
| **GigaChat CB** | `circuit_breaker_failures_total{service="gigachat"}` | Counter | > 5 in 10m | **Warning** — degradation approaching (monitoring window; implementation threshold is 5 failures in 10s, see 04-Integration-Specs §6.3) |
| **GigaChat CB** | `circuit_breaker_queue_size{service="gigachat"}` | Gauge | > 100 | **Critical** — async queue backing up |
| **SMS CB** | `circuit_breaker_state{service="sms"}` | Gauge | == 1 (OPEN) | **Warning** — SMS sending impacted |
| **Payment CB** | `circuit_breaker_state{service="payment"}` | Gauge | == 1 (OPEN) | **Critical** — monetization down |

```yaml
# infrastructure/helm/autokulibin/templates/monitoring/alerts.yaml
groups:
  - name: circuit-breaker
    rules:
      # GigaChat CB OPEN = critical — AI service is completely down
      - alert: GigaChatCircuitBreakerOpen
        expr: circuit_breaker_state{service="gigachat"} == 1
        for: 0m  # Immediate alert
        labels:
          severity: critical
        annotations:
          summary: "GigaChat circuit breaker is OPEN"
          description: "GigaChat API has failed {{ $value | humanize }} times in a row. All requests are queued for async processing."
          runbook: "https://wiki.autokulibin.internal/runbooks/gigachat-circuit-breaker"

      # GigaChat CB approaching failure threshold
      - alert: GigaChatCircuitBreakerApproachingThreshold
        expr: circuit_breaker_failures_total{service="gigachat"} > 3
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "GigaChat failures approaching circuit breaker threshold"
          description: "GigaChat has {{ $value }} consecutive failures (threshold: 5). Circuit breaker may OPEN soon."

      # Async queue backing up
      - alert: GigaChatQueueBacklog
        expr: circuit_breaker_queue_size{service="gigachat"} > 100
        for: 2m
        labels:
          severity: critical
        annotations:
          summary: "GigaChat async queue backlog > 100"
          description: "{{ $value }} requests queued for async processing. Users experiencing delays."

      # SMS CB OPEN
      - alert: SMSCircuitBreakerOpen
        expr: circuit_breaker_state{service="sms"} == 1
        for: 0m
        labels:
          severity: warning
        annotations:
          summary: "SMS gateway circuit breaker is OPEN"
          description: "Users cannot receive SMS codes. Fallback to app notification."

      # Payment CB OPEN
      - alert: PaymentCircuitBreakerOpen
        expr: circuit_breaker_state{service="payment"} == 1
        for: 0m
        labels:
          severity: critical
        annotations:
          summary: "Payment gateway circuit breaker is OPEN"
          description: "Users cannot complete payments. Revenue impact."
```

### 6.2.2 Grafana Dashboard — Circuit Breakers

| Panel | Description |
|-------|-------------|
| **CB State (gauge)** | Current state: CLOSED (0), OPEN (1), HALF_OPEN (2) per service |
| **CB Failures (rate)** | Rate of failures over 5m window |
| **CB Queue Size (gauge)** | Number of requests queued for async processing |
| **CB Transition History (timeseries)** | State transitions over time (visual timeline) |
| **Error Rate by Service (table)** | Top services by error count |

### 6.3 Logging

| Layer | Tool | Format | Retention |
|-------|------|--------|-----------|
| **Application** | structlog (JSON) | JSON lines | 30 days |
| **K8s** | Fluentd → Loki | JSON | 30 days |
| **Ingress** | nginx access.log | Combined | 7 days |

### 6.4 Tracing

| Tool | Purpose | Integration |
|------|---------|-------------|
| **OpenTelemetry** | Distributed tracing | Backend SDK |
| **Jaeger** | Trace visualization | K8s deployment |
| **Trace context** | `traceparent` header | HTTP → HTTP, gRPC → gRPC |

---

## 7. Security Architecture

### 7.1 Security Controls

| Control | Implementation |
|---------|---------------|
| **TLS** | 1.2+ everywhere, Let's Encrypt / internal CA |
| **Auth** | JWT (access 2h, refresh 30d), OAuth2 |
| **Secrets** | K8s Secrets + Hashicorp Vault (future) |
| **Network** | NetworkPolicies, Pod Security Policies |
| **Images** | Signed images (cosign), SBOM generation |
| **Supply chain** | GitHub Actions OIDC, SBOM |
| **152-ФЗ** | PII encrypted at rest, access audit log |

### 7.2 Secrets Management

> **Security Fix (v11):** Added Vault migration timeline (F-003).
> **FIX #16 (v13):** Expanded Vault migration scope to include ALL secrets (PGP key, S3 backup credentials, GigaChat, SMS, Payment, OAuth).

```
Current (MVP):
  K8s Secrets (base64 encoded, etcd encryption-at-rest REQUIRED)
  PGP_ENCRYPTION_KEY, S3_ACCESS_KEY, S3_SECRET_KEY injected as env vars
  Monthly key rotation documented
  Key readable via /proc/<pid>/environ if pod compromised

Sprint 6+ (Vault integration — ALL secrets):
  HashiCorp Vault
  - Dynamic PGP key rotation (auto-renewal every 24h)
  - S3 backup credentials via dynamic secrets
  - GigaChat, SMS, Payment, OAuth API keys via Vault
  - Vault agent sidecar for key injection (not env var)
  - Audit logging for all secret access
  - KMS-integrated etcd encryption (not default static key)

Timeline:
  Sprint 0-1: Document monthly key rotation process + etcd encryption-at-rest
  Sprint 2-3: Provision Vault cluster + policies
  Sprint 4-5: Migrate PGP key + S3 credentials to Vault (dynamic secrets)
  Sprint 6+: Migrate all remaining secrets (GigaChat, SMS, Payment, OAuth)
```

### 7.3 152-ФЗ Compliance

> **v5 Update:** pgcrypto encryption fully implemented for `users.phone` and `cars.vin`.

| Requirement | Implementation | Notes |
|-------------|---------------|-------|
| **PII storage** | **pgcrypto AES-256** | `users.phone_encrypted` + `cars.vin_encrypted`. Helper functions: `encrypt_pii()` / `decrypt_pii()`. Encryption key via K8s Secret env var. |
| **Consent** | User agreement on registration | Stored in users table |
| **Access audit** | audit_log table, RBAC | All user actions logged |
| **Data localization** | PG in Russian datacenter | Datacenter in Russia |
| **Right to deletion** | Soft delete + purge PII after 30 days | Configured |
| **Breach notification** | Alertmanager → Telegram → PM | Configured |

```sql
-- pgcrypto extension (created in Data Model v5)
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- PII columns are encrypted at rest:
-- users.phone_encrypted — pgp_sym_encrypt(phone, key)
-- users.phone_index — indexed column for lookups (also encrypted)
-- cars.vin_encrypted — pgp_sym_encrypt(vin, key)
-- cars.vin_index — indexed column for lookups

-- Encryption key stored in K8s Secrets:
-- kubectl create secret generic autokulibin-encryption-key \
--   --from-literal=PGP_ENCRYPTION_KEY="<32-byte-hex-key>"
-- Injected as env var: PGP_ENCRYPTION_KEY
```

---

## 8. Infrastructure as Code

### 8.1 Helm Chart Structure

```
infrastructure/helm/autokulibin/
├── Chart.yaml                    # app version 1.0.0
├── values.yaml                   # shared defaults
├── values-dev.yaml               # dev overrides
├── values-ift.yaml               # ift overrides
├── values-prod.yaml              # prod overrides
├── templates/
│   ├── namespace.yaml
│   ├── service-account.yaml
│   ├── backend/
│   │   ├── deployment.yaml
│   │   ├── service.yaml
│   │   ├── hpa.yaml
│   │   └── network-policy.yaml
│   ├── web/                      # (NEW v15.0)
│   │   ├── deployment.yaml
│   │   ├── service.yaml
│   │   ├── configmap.yaml
│   │   ├── hpa.yaml
│   │   ├── ingress.yaml
│   │   └── pdb.yaml
│   ├── report/
│   │   ├── deployment.yaml
│   │   ├── service.yaml
│   │   └── hpa.yaml
│   ├── postgres/
│   │   ├── statefulset.yaml
│   │   ├── pvc.yaml
│   │   └── service.yaml
│   ├── minio/
│   │   ├── statefulset.yaml
│   │   ├── pvc.yaml
│   │   └── service.yaml
│   ├── monitoring/
│   │   ├── prometheus/
│   │   ├── grafana/
│   │   └── alertmanager/
│   └── ingress/
│       ├── ingress.yaml
│       └── tls-secret.yaml
```

### 8.2 Environment Variables

| Env Var | dev | ift | prod |
|---------|-----|-----|------|
| `DATABASE_URL` | `postgresql://dev:dev@pg:5432/autokulibin_dev` | `postgresql://ift:ift@pg:5432/autokulibin_ift` | `postgresql://${vault:db:username}@pg:5432/autokulibin_prod` |
| `GIGACHAT_ENDPOINT` | `mock://` | `https://giga.internal` | `https://giga.prod` |
| `MINIO_ENDPOINT` | `minio:9000` | `minio:9000` | `minio:9000` |
| `LOG_LEVEL` | `DEBUG` | `INFO` | `WARNING` |
| `PGBACKUP_ENABLED` | `false` | `true` | `true` |

### 8.3 Deploy Commands

```bash
# Dev
helm upgrade --install autokulibin ./infrastructure/helm/autokulibin \
  --namespace autokulibin-dev \
  -f values-dev.yaml \
  --create-namespace

# IFT
helm upgrade --install autokulibin ./infrastructure/helm/autokulibin \
  --namespace autokulibin-ift \
  -f values-ift.yaml

# Prod (manual approval)
helm upgrade --install autokulibin ./infrastructure/helm/autokulibin \
  --namespace autokulibin-prod \
  -f values-prod.yaml \
  --atomic --timeout 10m
```

---

## Summary

| Layer | Component | Tech | Replicas |
|-------|-----------|------|----------|
| **Edge** | Ingress | nginx | 2 |
| **Edge** | **CDN** | **CloudFlare / Yandex CDN** | **v15.0** |
| **App** | Backend API | FastAPI | 2-10 (HPA) |
| **App** | **Web App** | **nginx:alpine** | **2-4 (HPA)** |
| **App** | Report Designer | Python DOCX | 1-5 (HPA) |
| **Data** | PostgreSQL | PG 15 + pgvector | 1 (Vertical) |
| **Data** | MinIO | S3-compatible | 1-3 |
| **Data** | **Redis** | **Redis 7** | **1 (StatefulSet)** |
| **Data** | **PgBouncer** | **PgBouncer** | **2 (StatefulSet)** |
| **Infra** | **Liveness/Readiness Probes** | **All services** | **v5 mandatory** |
| **Infra** | **PDB** | **All services** | **v5 mandatory** |
| **Monitoring** | Prometheus | Metrics | 1 |
| **Monitoring** | Grafana | Dashboards | 1 |
| **Monitoring** | **Circuit Breaker Alerts** | **Prometheus** | **v5** |
| **Logging** | Loki | Log aggregation | 1 |

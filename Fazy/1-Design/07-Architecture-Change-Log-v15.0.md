# Architecture Change Log — АвтоКулибин

**Дата:** 2026-11-05
**Версия:** 15.0 (v14.2 → v15.0)
**Автор:** Architect Agent (Session 40 → Web Platform Addition)

---

## Содержание

1. [Резюме изменений](#1-резюме-изменений)
2. [Изменённые документы](#2-изменённые-документы)
3. [Детализация изменений по каждому документу](#3-детализация-изменений-по-каждому-документу)
4. [Миграционный план](#4-миграционный-план)
5. [Таблица трассировки изменений](#5-таблица-трассировки-изменений)

---

## 1. Резюме изменений

### Источник изменений

Session 40 (2026-11-05) создал Web-прототип как 3-й клиентский канал. Sprint 9: Demo/Pitch Engine. Sprint 10: Production mode. Архитектура обновлена с v14.2 до v15.0 для отражения Web-платформы и соответствующей инфраструктуры.

### Ключевые архитектурные сдвиги

| # | Область | Было | Стало | Severity |
|---|---------|------|-------|----------|
| 1 | **Client Platforms** | iOS + Android | iOS + Android + **Web** (SPA) | P0 |
| 2 | **Edge Layer** | CDN (generic static) | CDN (**Web static assets**, CloudFlare / Yandex CDN) | P1 |
| 3 | **Ingress Routing** | /api → Backend, / → Backend | /web/* → **WebApp**, /api/* → Backend, / → WebApp (SPA fallback) | P0 |
| 4 | **Web Deployment** | N/A | nginx:alpine pods, ConfigMap → Docker Image → CDN (phased) | P0 |
| 5 | **CORS** | N/A | Backend CORS middleware, allow_origins whitelist | P1 |
| 6 | **Web Security** | N/A | CSP, X-Frame-Options, SameSite cookies, CSRF protection | P1 |
| 7 | **Network Policies** | Backend-only egress | Web → Backend proxy only (no direct external) | P1 |
| 8 | **HPA/PDB** | Backend/Report | **+ Web** (2-4 pods, CPU 80%) | P2 |
| 9 | **Helm Chart** | backend/report/postgres/minio | **+ web/** (deployment, service, configmap, hpa, ingress, pdb) | P1 |
| 10 | **Mobile DI / JSON** | TD-06, TD-07 fixed | Unchanged (still valid) | — |
| 11 | **Redis Async** | TD-09 fixed | Unchanged (still valid) | — |

---

## 2. Изменённые документы

### 05-System-Architecture.md (v2.1 → v2.2 / v14 → v15.0)

**Изменения:**
- **Section 1.1 C4 Context Diagram** — добавлен Web User, WebApp pod, CDN → WebApp origin fetch, WebApp → Backend proxy
- **Section 1.2 Component Description** — добавлен Web App (Vanilla HTML/CSS/JS, nginx, port 80)
- **Section 1.3** — **NEW: Web Platform Architecture** (8 subsections)
- **Section 2.1 Container Overview** — добавлен WebDeployment (2 pods nginx:alpine), WebSvc
- **Section 2.2 Container Specs** — добавлена строка web (nginx:alpine, 80, 50m/100m CPU, 32Mi/64Mi RAM)
- **Section 2.2.1** — **NEW: Web Deployment** (deployment.yaml, service.yaml, configmap.yaml, hpa.yaml)
- **Section 2.2.2** — **NEW: Web Content Delivery** (ConfigMap → Docker Image → CDN phased approach)
- **Section 3.1 Zone Architecture** — добавлен WebApp в AppZone, CDN → WebApp, Ingress → WebApp, WebApp → Backend proxy
- **Section 3.2 Network Policies** — добавлены web-to-backend, web-to-external (none), ingress-allow → Web
- **Section 4.1 Environments** — добавлена колонка Web (dev: local, ift: Helm, prod: CDN)
- **Section 5.1 HPA** — добавлена строка Web (2-4 pods, CPU 80%)
- **Section 5.5 PDB** — добавлен web-pdb (minAvailable: 1)
- **Section 8.1 Helm Chart Structure** — добавлен templates/web/ (6 файлов)
- **Summary table** — добавлены CDN и Web App

---

## 3. Детализация изменений по каждому документу

### 3.1 05-System-Architecture.md

#### Изменение 1: C4 Context Diagram — добавление Web-платформы

**Было:**
```
User1 (iOS) --> Ingress
User2 (Android) --> Ingress
Ingress --> Backend
```

**Стало:**
```
User1 (iOS) --> Ingress
User2 (Android) --> Ingress
User3 (Web) --> CDN (static assets)
User3 (Web) --> Ingress (fallback)
CDN --> WebApp (origin fetch)
Ingress --> Backend
Ingress --> WebApp
WebApp --> Backend (proxies API)
```

**Root Cause:** Session 40 — Web prototype (12 screens, vanilla HTML/CSS/JS)
**Severity:** P0 (ключевой канал для инвесторов)
**Impact:** Все downstream-компоненты (Ingress, NetworkPolicies, CDN) требуют обновления

#### Изменение 2: Новый раздел 1.3 — Web Platform Architecture

**Добавлена полная секция:**

```
1.3 Web Platform Architecture (v15.0 — NEW)
├── 1.3.1 Web Client Overview (tech stack, 12 screens)
├── 1.3.2 Web Project Structure (src/web/)
├── 1.3.3 Web Screens (12 routes, iOS/Android parity)
├── 1.3.4 Web Deployment Architecture (nginx pod diagram)
├── 1.3.5 Web Ingress Routing (yaml spec)
├── 1.3.6 CORS Configuration (backend middleware)
├── 1.3.7 Web Security (XSS, CSRF, CSP, SameSite)
└── 1.3.8 Web vs Mobile Platform Parity (7 аспектов)
```

**Root Cause:** Sprint 9 (Demo) + Sprint 10 (Production)
**Severity:** P0 (новый клиентский канал)

#### Изменение 3: Web Ingress Routing

**Добавлен Ingress YAML:**
```yaml
# infrastructure/helm/autokulibin/templates/web/ingress.yaml
# /web/* → WebApp static files
# /api/v1/* → Backend API (proxy)
# / → SPA fallback to index.html
```

**Root Cause:** SPA требует fallback на index.html для client-side routing
**Severity:** P0 (без этого Web не работает)

#### Изменение 4: Web Deployment Manifests

**Добавлены 4 файла Helm:**
| Файл | Назначение |
|------|-----------|
| `deployment.yaml` | 2 pods nginx:alpine, liveness/readiness probes |
| `service.yaml` | ClusterIP Service, port 80 |
| `configmap.yaml` | Static content (Sprint 9) → Docker image (Sprint 10) |
| `hpa.yaml` | 2-4 pods, CPU 80% target |

**Root Cause:** Stateless nginx должен деплоиться как K8s Deployment
**Severity:** P0

#### Изменение 5: Web Security

**Добавлены заголовки безопасности:**
```nginx
Content-Security-Policy: default-src 'self'; script-src 'self'; ...
X-Frame-Options: DENY
X-Content-Type-Options: nosniff
X-XSS-Protection: 1; mode=block
Referrer-Policy: strict-origin-when-cross-origin
```

**CORS Middleware (Backend, Sprint 10):**
```python
app.add_middleware(CORSMiddleware, allow_origins=[...], allow_credentials=True)
```

**Root Cause:** Web требует защиты от XSS, CSRF, clickjacking
**Severity:** P1

#### Изменение 6: Network Policies — Web-to-Backend Proxy

**Добавлена политика:**
```yaml
# web-to-backend: WebApp → Backend (port 8000)
# web-to-external: WebApp → (none — proxied via Backend)
```

**Root Cause:** Web не должен иметь прямого доступа к внешним API (GigaChat, SMS, Payment)
**Severity:** P1

#### Изменение 7: Helm Chart Structure

**Добавлена директория `templates/web/`:**
```
templates/web/
├── deployment.yaml
├── service.yaml
├── configmap.yaml
├── hpa.yaml
├── ingress.yaml
└── pdb.yaml
```

**Root Cause:** Все компоненты должны быть в Helm chart для `helm upgrade --install`
**Severity:** P1

---

## 4. Миграционный план

### Sprint 9 — Demo (Web in ConfigMap)

| Шаг | Действие | Файл |
|-----|----------|------|
| 1 | Создать `templates/web/` директорию | Helm chart |
| 2 | Добавить `configmap.yaml` с content из `src/web/` | `templates/web/configmap.yaml` |
| 3 | Добавить `deployment.yaml` + `service.yaml` | `templates/web/deployment.yaml` |
| 4 | Добавить `hpa.yaml` + `pdb.yaml` | `templates/web/hpa.yaml`, `templates/web/pdb.yaml` |
| 5 | Обновить Ingress: `/web/*` → Web, `/` → SPA fallback | `templates/web/ingress.yaml` |
| 6 | `helm upgrade --install` в dev/ift | — |

### Sprint 10 — Production (Web in Docker Image)

| Шаг | Действие | Файл |
|-----|----------|------|
| 1 | Добавить CORS middleware в Backend | `src/backend/src/middleware/cors.py` |
| 2 | Создать `Dockerfile.web` для CI build | `Dockerfile.web` |
| 3 | Заменить ConfigMap → Docker image в Deployment | `templates/web/deployment.yaml` |
| 4 | Добавить SSE EventSource в `js/` | `src/web/js/` |
| 5 | Добавить JWT auth в Web (httpOnly cookie) | `src/web/js/auth.js` |

### Sprint 11+ — CDN

| Шаг | Действие | Файл |
|-----|----------|------|
| 1 | Настроить Yandex CDN + Origin (S3) | Yandex Cloud console |
| 2 | CI: `s3 sync src/web/ s3://autokulibin-web/` | CI pipeline |
| 3 | Обновить Ingress: CDN CNAME | DNS settings |

---

## 5. Таблица трассировки изменений

| Изменение | Область | Документ | Статус | Sprint |
|-----------|---------|----------|--------|--------|
| Web в C4 Context | System Context | 05-System-Architecture §1.1 | ✅ | Sprint 9+ |
| Web Platform Architecture | NEW SECTION | 05-System-Architecture §1.3 | ✅ | Sprint 9+ |
| Web Ingress Routing | Ingress | 05-System-Architecture §1.3.5 | ✅ | Sprint 9 |
| Web Deployment YAMLs | K8s Deploy | 05-System-Architecture §2.2.1 | ✅ | Sprint 9 |
| Web Content Delivery | CI/CD | 05-System-Architecture §2.2.2 | ✅ | Sprint 9-11 |
| Web Security | Security | 05-System-Architecture §1.3.7 | ✅ | Sprint 10 |
| CORS Middleware | Backend | 05-System-Architecture §1.3.6 | ✅ | Sprint 10 |
| Network Policies — Web | Network | 05-System-Architecture §3.2 | ✅ | Sprint 9 |
| HPA/PDB — Web | Scaling | 05-System-Architecture §5.1, §5.5 | ✅ | Sprint 9 |
| Helm Chart — web/ | IaC | 05-System-Architecture §8.1 | ✅ | Sprint 9 |
| Mobile DI (Hilt) | Android | 04-Integration-Specs §9.1 | ✅ (v14.2) | Sprint 2.3 |
| Mobile JSON (Moshi) | Android | 04-Integration-Specs §9.2 | ✅ (v14.2) | Sprint 2.3 |
| Redis Async | Backend | 04-Integration-Specs §7.4 | ✅ (v14.2) | Sprint 5.2 |

---

*Автор: Architect Agent*
*Дата: 2026-11-05*
*Связанный чекпоинт: DEV-CHECKPOINT.md (Session 40)*

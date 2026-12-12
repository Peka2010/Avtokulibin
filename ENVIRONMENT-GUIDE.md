# Environment Setup Guide — АвтоКулибин

**Дата:** 2026-09-29 · **Ревизия:** 2026-12-12 (ADR-014/015: RN+Expo, гибрид-среды)  
**Версия:** 2.0  
**Статус:** Active — requires updates as infrastructure evolves  

---

## 1. Prerequisites

### Required Software

| Tool | Minimum Version | Purpose | Install |
|------|----------------|---------|---------|
| **Python** | 3.12 | Backend development | pyenv, winget |
| **Node.js** | LTS ≥ 20 | Mobile RN (Expo), JS tooling | winget / nvm-windows |
| **Expo CLI / EAS CLI** | latest | RN-проект, облачные сборки (ADR-014) | `npm i -g eas-cli` |
| **JDK 17 + Android Studio/emulator** | Hedgehog+ | RN Android на Windows | android.com |
| **PostgreSQL** | 15 | Local database | winget, docker |
| **pgvector extension** | 0.5+ | Vector search | PG extension |
| **Redis** | 7 | Cache + rate limiting | docker (WSL2) |
| **Docker** | 24+ | Containerization | docker.com |
| **Docker Compose** | 2.20+ | Local stack | docker.com |
| **minikube** | 1.30+ | Local K8s | winget |
| **kubectl** | 1.28+ | K8s management | winget |
| **Helm** | 3.13+ | K8s package manager | winget |
| **Git** | 2.40+ | Version control | winget |

### Optional Tools

| Tool | Purpose |
|------|---------|
| **pgAdmin** / **DBeaver** | Database GUI |
| **Postman** / **Insomnia** | API testing |
| **Visual Studio Code** | Code editor |
| **ESLint + Prettier** | Mobile RN / web code quality (ADR-014) |
| **Maestro CLI** | RN E2E (50-testing.md) |
| **Стенды/доступы** | реестр: `infrastructure/ENVIRONMENTS.md` |

---

## 2. Local Development Stack (Docker Compose)

### 2.1 Clone Repository

```bash
git clone <repo-url> autokulibin
cd autokulibin
```

### 2.2 Environment Configuration

```bash
# Copy example env
cp .env.example .env

# Edit .env with local values
# Required:
# - DATABASE_URL=postgresql://autokulibin:dev@localhost:5432/autokulibin_dev
# - REDIS_URL=redis://localhost:6379/0
# - GATEWAY_MODE=mock
# - LOG_LEVEL=DEBUG
```

### 2.3 Start Infrastructure

```bash
# Option A: Docker Compose (recommended for local dev)
docker-compose up -d

# Option B: Minikube (if K8s testing needed)
minikube start --cpus=4 --memory=8192
kubectl create namespace autokulibin-dev
```

### 2.4 Infrastructure Services

| Service | Port | URL | Purpose |
|---------|------|-----|---------|
| **PostgreSQL** | 5432 | `localhost:5432` | Primary database |
| **PgBouncer** | 6432 | `localhost:6432` | Connection pooling |
| **Redis** | 6379 | `localhost:6379` | Cache + rate limiting |
| **MinIO** | 9000 | `http://localhost:9000` | S3-compatible storage |
| **MinIO Console** | 9001 | `http://localhost:9001` | Web UI (minio:minio123) |
| **Backend API** | 8000 | `http://localhost:8000` | FastAPI application |
| **API Docs** | 8000 | `http://localhost:8000/docs` | Swagger UI |
| **Prometheus** | 9090 | `http://localhost:9090` | Metrics |
| **Grafana** | 3000 | `http://localhost:3000` | Dashboards |

---

## 3. Backend Development

### 3.1 Install Dependencies

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Install pre-commit hooks
pre-commit install
```

### 3.2 Database Setup

```bash
# Create database
createdb autokulibin_dev

# Apply migrations
alembic upgrade head

# Seed demo data (optional)
python scripts/seed_demo_data.py

# Reset database (WARNING: deletes all data)
alembic downgrade base && alembic upgrade head
```

### 3.3 Run Backend

```bash
# Development server with auto-reload
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Production server
uvicorn src.main:app --workers 4 --host 0.0.0.0 --port 8000
```

### 3.4 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run linting
ruff check src/

# Format code
ruff format src/

# Type checking
mypy src/
```

---

## 4. Mobile Development (React Native + Expo, ADR-014)

> Единая кодовая база `src/mobile-rn` (создаётся Sprint 24, G-26). iOS-сборки — EAS cloud (macOS не требуется); Android — локальный эмулятор на Windows или EAS. Архивный нативный трек `src/mobile` — reference-only (тег `mobile-native-final`).

### 4.1 Prerequisites

| Tool | Version | Install |
|------|---------|---------|
| **Node.js** | LTS >= 20 | winget / nvm-windows |
| **Expo CLI** | latest | `npx expo` (внутри проекта) |
| **EAS CLI** | latest | `npm i -g eas-cli && eas login` |
| **JDK** | 17 | winget (Temurin) |
| **Android Studio + emulator** | Hedgehog+ | SDK: C:\Users\<user>\AppData\Local\Android\Sdk |

### 4.2 Project Setup (после G-26)

```powershell
cd src/mobile-rn
npm install            # или yarn
npx expo start         # Metro + dev-client / Expo Go
```

### 4.3 API Configuration

```typescript
// src/mobile-rn/config/api.ts - единый клиент для iOS/Android
export const API_BASE_URL =
  Platform.OS === 'android'
    ? 'http://10.0.2.2:8000/api/v1'    // Android emulator -> localhost хоста
    : 'http://<host-ip>:8000/api/v1';  // iOS: устройство по LAN / EAS dev-сборка
// production: https://api.autokulibin.ru/api/v1 (APP_ENV / expo-constants)
```

### 4.4 Running Mobile App

1. `npx expo start` в `src/mobile-rn`
2. Android: эмулятор (API 34), запуск клавишей `a`
3. iOS: Expo Go / dev-client на физическом устройстве (QR) или `eas build --profile development -p ios`

### 4.5 Mobile Testing

```powershell
npm run test -- --coverage   # Jest + RNTL, gate >= 80% (50-testing.md)
npx eslint .; npx tsc --noEmit
maestro test .maestro/auth_diagnosis.yaml          # E2E, после G-32
eas build --profile development --platform android # сборки - EAS/локально, не xcodebuild/gradle
```

---

## 6. Multi-Account Setup

### 6.1 Creating Test Accounts

```bash
# Register via API
curl -X POST http://localhost:8000/api/v1/auth/sms/request \
  -H "Content-Type: application/json" \
  -d '{"phone": "+79991234567"}'

# Verify code (use SMS gateway logs)
curl -X POST http://localhost:8000/api/v1/auth/sms/verify \
  -H "Content-Type: application/json" \
  -d '{"phone": "+79991234567", "code": "123456"}'
```

### 6.2 Creating Test Cars

```bash
# Login (get JWT from /auth/sms/verify)
TOKEN="eyJhbGc..."

# Add car
curl -X POST http://localhost:8000/api/v1/cars \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"make": "Toyota", "model": "Camry", "year": 2020, "vin": "JTDKN3DU5A0123456"}'
```

### 6.3 Test Data Seeds

```bash
# Seed demo data (cars, diagnoses, techcards)
python scripts/seed_demo_data.py --account-count 5 --cars-per-account 2

# Seed KB entries
python scripts/seed_kb_entries.py --count 100
```

---

## 7. Mock vs Production Switch

### 7.1 Mock Mode (Default)

```bash
# .env
GATEWAY_MODE=mock
LOG_LEVEL=DEBUG
```

Mock client returns predefined responses. No API keys needed.

### 7.2 Production Mode (GigaChat)

```bash
# .env
GATEWAY_MODE=production
GIGACHAT_ENDPOINT=https://giga.internal
GIGACHAT_API_KEY=<from-Sber>
LOG_LEVEL=INFO
```

Production client calls real GigaChat API. Requires API key.

### 7.3 Switching

```bash
# Update .env
echo "GATEWAY_MODE=production" >> .env

# Restart backend
pkill -f uvicorn
uvicorn src.main:app --reload
```

---

## 8. Common Issues & Solutions

### Issue 1: PostgreSQL connection refused

```bash
# Check if PostgreSQL is running
brew services list  # If using Homebrew
# or
docker ps  # If using Docker

# Start PostgreSQL
brew services start postgresql@15
# or
docker-compose up -d postgres
```

### Issue 2: Redis connection refused

```bash
# Check if Redis is running
redis-cli ping  # Should return PONG

# Start Redis
brew services start redis
# or
docker-compose up -d redis
```

### Issue 3: PgBouncer connection errors

```bash
# Check PgBouncer status
psql -h localhost -p 6432 -U autokulibin -d autokulibin_dev

# Verify pgcrypto extension
psql autokulibin_dev -c "SELECT extname FROM pg_extension WHERE extname = 'pgcrypto';"
# Should return: pgcrypto
```

### Issue 4: iOS-устройство (RN) не видит локальный бэкенд

```bash
# Use host.docker.internal instead of localhost
# В src/mobile-rn/config/api.ts (Platform.select):
static let baseURL = "http://host.docker.internal:8000/api/v1"

# If host.docker.internal doesn't work, use computer IP
ipconfig   # Windows: IPv4 машины в LAN (wifi/ethernet)
# Use returned IP: http://<IP>:8000/api/v1
```

### Issue 5: Android emulator can't reach localhost

```bash
# Use 10.0.2.2 for Android emulator
# В src/mobile-rn/config/api.ts (ветка android):
const val BASE_URL = "http://10.0.2.2:8000/api/v1"

# For physical device, use computer's IP
adb shell ip addr show wlan0   # сеть эмулятора
```

### Issue 6: Alembic migration errors

```bash
# Check current migration version
alembic current

# Downgrade to specific version
alembic downgrade base

# Upgrade to head
alembic upgrade head

# Generate new migration (if schema changes)
alembic revision --autogenerate -m "description"
```

---

## 9. Debugging Tips

### 9.1 Backend Logging

```bash
# Enable debug logging
export LOG_LEVEL=DEBUG

# Check logs
tail -f logs/backend.log

# Or use Docker logs
docker-compose logs -f backend
```

### 9.2 Database Queries

```bash
# Connect to database
psql autokulibin_dev

# Monitor slow queries
SELECT query, calls, total_exec_time
FROM pg_stat_statements
ORDER BY total_exec_time DESC
LIMIT 10;

# Check indexes
SELECT tablename, indexname, indexdef
FROM pg_indexes
WHERE tablename LIKE '%diagnos%';
```

### 9.3 Network Debugging

```bash
# Test API endpoint
curl -v http://localhost:8000/health

# Check open ports
lsof -i :8000  # Backend
lsof -i :5432  # PostgreSQL
lsof -i :6379  # Redis

# Test WebSocket/SSE
curl -N http://localhost:8000/api/v1/diagnose/stream
```

---

## 10. CI/CD Local Testing

### 10.1 Run Pipeline Locally

```bash
# Install act (local GitHub Actions runner)
brew install act

# Run pipeline
act push --env.GITHUB_TOKEN=<your-token>

# Run specific job
act push --job lint
act push --job test
act push --job build
```

### 10.2 Helm Chart Testing

```bash
# Install Helm
brew install helm

# Lint chart
helm lint infrastructure/helm/autokulibin/

# Dry run deploy
helm install autokulibin-test infrastructure/helm/autokulibin/ \
  --namespace autokulibin-dev \
  --values infrastructure/helm/autokulibin/values-dev.yaml \
  --dry-run --debug

# Deploy to minikube
minikube start
kubectl create namespace autokulibin-dev
helm install autokulibin infrastructure/helm/autokulibin/ \
  --namespace autokulibin-dev \
  --values infrastructure/helm/autokulibin/values-dev.yaml
```

---

## 11. Troubleshooting Checklist

| Symptom | Check | Solution |
|---------|-------|----------|
| Backend won't start | `uvicorn src.main:app --reload` | Check .env, dependencies, DB connection |
| Frontend can't connect | `curl localhost:8000/health` | Check CORS, BASE_URL, network |
| Database migrations fail | `alembic current` | Check schema, extensions, permissions |
| iOS build fails | `eas build` logs (EAS cloud) | Проверить credentials/profile; повтор `eas build --profile development -p ios` |
| Android build fails | `npx expo run:android` / EAS logs | JDK/SDK env; повтор `eas build --profile development -p android` |
| SSE streaming stops | Server logs, browser console | Check heartbeat, proxy timeouts |
| Rate limiting blocks | Redis logs, rate limit headers | Check Redis connection, fallback |

---

## 12. Useful Commands

```bash
# Full stack status
docker-compose ps

# Full stack restart
docker-compose restart

# Full stack stop
docker-compose down

# Full stack stop + remove volumes (WARNING: data loss!)
docker-compose down -v

# Database backup
pg_dump autokulibin_dev > backup_$(date +%Y%m%d).sql

# Database restore
psql autokulibin_dev < backup_YYYYMMDD.sql

# Run all tests
pytest; cd src/mobile-rn; npm run test -- --coverage   # Backend + RN (Jest/RNTL, ADR-014)

# Generate API docs
# Swagger UI: http://localhost:8000/docs
# ReDoc: http://localhost:8000/redoc

# View Prometheus metrics
curl http://localhost:9090/api/v1/query?query=up

# View Grafana dashboards
open http://localhost:3000
```

---

**Document version:** 1.0  
**Last updated:** 2026-09-29  
**Next review:** When infrastructure changes (new services, new environments)

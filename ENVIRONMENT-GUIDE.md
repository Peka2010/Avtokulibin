# Environment Setup Guide — АвтоКулибин

**Дата:** 2026-09-29  
**Версия:** 1.0  
**Статус:** Active — requires updates as infrastructure evolves  

---

## 1. Prerequisites

### Required Software

| Tool | Minimum Version | Purpose | Install |
|------|----------------|---------|---------|
| **Python** | 3.12 | Backend development | pyenv, brew |
| **PostgreSQL** | 15 | Local database | brew, docker |
| **pgvector extension** | 0.5+ | Vector search | PG extension |
| **Redis** | 7 | Cache + rate limiting | brew, docker |
| **Docker** | 24+ | Containerization | docker.com |
| **Docker Compose** | 2.20+ | Local stack | docker.com |
| **minikube** | 1.30+ | Local K8s | brew |
| **kubectl** | 1.28+ | K8s management | brew |
| **Helm** | 3.13+ | K8s package manager | brew |
| **Git** | 2.40+ | Version control | brew |

### Optional Tools

| Tool | Purpose |
|------|---------|
| **pgAdmin** / **DBeaver** | Database GUI |
| **Postman** / **Insomnia** | API testing |
| **Visual Studio Code** | Code editor |
| **SwiftLint** | iOS code quality |
| **Ktlint** | Android code quality |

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

## 4. iOS Development

### 4.1 Prerequisites

| Tool | Version | Install |
|------|---------|---------|
| **Xcode** | 15+ | App Store |
| **Swift** | 5.9+ | Xcode CLI tools |
| **Swift Package Manager** | Built-in | Xcode |
| **CocoaPods** (if needed) | Latest | `sudo gem install cocoapods` |

### 4.2 Project Setup

```bash
# Open in Xcode
open ios/Autokulibin.xcodeproj

# Or use Swift Package Manager
swift package update
```

### 4.3 API Configuration

```swift
// Configuration for local dev
struct APIConfig {
    static let baseURL = "http://localhost:8000/api/v1"  // Local
    // static let baseURL = "https://api.autokulibin.ru/api/v1"  // Production
}

// For simulator (localhost doesn't work on simulator)
#if targetEnvironment(simulator)
    static let baseURL = "http://host.docker.internal:8000/api/v1"
#endif
```

### 4.4 Running iOS App

1. Open Xcode project
2. Select target device (iPhone 15, iPhone 15 Pro)
3. Click Run (▶)
4. App launches on simulator

### 4.5 iOS Testing

```bash
# Run unit tests
xcodebuild test -project Autokulibin.xcodeproj \
  -scheme Autokulibin \
  -destination 'platform=iOS Simulator,name=iPhone 15,OS=17.0'

# Run UI tests
xcodebuild test -project Autokulibin.xcodeproj \
  -scheme AutokulibinUITests \
  -destination 'platform=iOS Simulator,name=iPhone 15,OS=17.0'
```

---

## 5. Android Development

### 5.1 Prerequisites

| Tool | Version | Install |
|------|---------|---------|
| **Android Studio** | Hedgehog+ | android.com |
| **JDK** | 17 | Android Studio bundled |
| **Gradle** | 8.4+ | Android Studio bundled |
| **Emulator** | API 34 (Android 14) | Android Studio AVD Manager |

### 5.2 Project Setup

```bash
# Open in Android Studio
open android/AutokulibinAndroid

# Or sync via Gradle
./gradlew sync
```

### 5.3 API Configuration

```kotlin
// Configuration for local dev
object APIConfig {
    const val BASE_URL = "http://10.0.2.2:8000/api/v1"  // Android emulator
    // const val BASE_URL = "https://api.autokulibin.ru/api/v1"  // Production
}

// For physical device (use computer's IP)
// const val BASE_URL = "http://192.168.1.100:8000/api/v1"
```

### 5.4 Running Android App

1. Open Android Studio
2. Create/emulator (API 34 recommended)
3. Click Run (▶)
4. App deploys to emulator

### 5.5 Android Testing

```bash
# Run unit tests
./gradlew test

# Run instrumentation tests
./gradlew connectedAndroidTest

# Generate coverage report
./gradlew jacocoTestReport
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

### Issue 4: iOS Simulator can't reach localhost

```bash
# Use host.docker.internal instead of localhost
# In iOS app Configuration.swift:
static let baseURL = "http://host.docker.internal:8000/api/v1"

# If host.docker.internal doesn't work, use computer IP
ipconfig getifaddr en0  # Mac
# Use returned IP: http://<IP>:8000/api/v1
```

### Issue 5: Android emulator can't reach localhost

```bash
# Use 10.0.2.2 for Android emulator
# In Android app APIConfig.kt:
const val BASE_URL = "http://10.0.2.2:8000/api/v1"

# For physical device, use computer's IP
adb shell netcfg  # Find emulator network config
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
| iOS build fails | Xcode build logs | Clean build folder, update SPM packages |
| Android build fails | `./gradlew clean build` | Update Gradle, sync project |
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
pytest && xcodebuild test -project ios/Autokulibin.xcodeproj && ./gradlew test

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

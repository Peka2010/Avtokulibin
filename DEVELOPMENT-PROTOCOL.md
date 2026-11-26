# Development Protocols — АвтоКулибин

**Дата:** 2026-09-29  
**Версия:** 1.0  
**Статус:** Active — enforced by CI/CD gates  

---

## 1. Code Review Protocol

### 1.1 Review Requirements

| Change Type | Reviewers | Approval Required |
|-------------|-----------|-------------------|
| **Bug fix** | 1 peer | 1 approval |
| **Feature** | 1 peer + architect (if architectural) | 2 approvals |
| **Security** | Security agent + 1 peer | 2 approvals + security sign-off |
| **Refactor** | 1 peer | 1 approval |
| **Docs** | 1 peer (if affects users) | 1 approval |

### 1.2 Review Checklist

**Backend (Python/FastAPI):**
- [ ] Type hints on all functions
- [ ] Pydantic models for all requests/responses
- [ ] Error handling (try/except + proper HTTP status)
- [ ] No hardcoded secrets (use settings/env vars)
- [ ] Database queries use parameters (no SQL injection)
- [ ] Tests added/updated (coverage ≥ 80%)
- [ ] Logging at appropriate levels
- [ ] Comments only for complex logic

**iOS (Swift/SwiftUI):**
- [ ] SwiftUI preferred over UIKit
- [ ] NavigationStack for iOS 16+
- [ ] State management: @StateObject/@ObservedObject
- [ ] No force unwrapping (!)
- [ ] Error handling with Result/throw
- [ ] Unit tests for view models
- [ ] UI tests for critical flows
- [ ] Design tokens used (no hardcoded colors)

**Android (Kotlin/Compose):**
- [ ] Kotlin preferred over Java
- [ ] Jetpack Compose for UI
- [ ] MVVM architecture (ViewModel + StateFlow)
- [ ] Hilt for DI
- [ ] Coroutines + Flow for async
- [ ] No lateinit without init check
- [ ] Error handling with Result/throw
- [ ] Unit tests for view models
- [ ] M3 design tokens used

**DevOps (Helm/K8s):**
- [ ] SecurityContext on all deployments
- [ ] Health checks (liveness + readiness)
- [ ] Resource limits set
- [ ] PDBs configured
- [ ] Values per environment (dev/ift/prod)
- [ ] No hardcoded credentials
- [ ] Helm lint passes

### 1.3 Review SLA

| Priority | Response Time | Approval Deadline |
|----------|--------------|-------------------|
| **Critical bug** | < 2h | < 4h |
| **High priority** | < 8h | < 24h |
| **Medium priority** | < 24h | < 48h |
| **Low priority** | < 48h | < 1 week |

---

## 1.4 Cross-Platform Parity Rules

Проект АвтоКулибин имеет два мобильных клиента (iOS SwiftUI + Android Jetpack Compose), работающих с общим бэкендом. Для обеспечения консистентности поведения, качества и покрытия всех платформ действуют следующие правила.

### 1.4.1 Congruent Changes

> **Правило:** Любое изменение в коде и бизнес-логике системы, вводимое для работы на macOS/iOS, должно влечь за собой конгруэнтное (соответствующее) изменение в Android-коде, и наоборот.

| Сценарий | Требование |
|----------|-----------|
| Добавлена новая фича на iOS | Конгруэнтная фича должна быть реализована на Android |
| Добавлена новая фича на Android | Конгруэнтная фича должна быть реализована на iOS |
| Изменён API-контракт бэкенда | Оба клиента должны быть обновлены для работы с новой схемой |
| Изменена бизнес-логика (бэкенд, iOS или Android) | Влияние на все платформы должно быть проанализировано и применено конгруэнтно |
| Изменён data model / схема БД | Миграция + обновления моделей на обеих мобильных платформах |

**Исключения** (когда конгруэнтность не требуется):
- Платформо-специфичные возможности (Push Notifications, Biometrics, Deep Link URI format)
- Ошибки платформенного фреймворка, не имеющие аналога на другой платформе
- Фичи, явно спроектированные как платформо-специфичные (обоснование в PR)

> Исключения должны быть задокументированы в описании PR.

### 1.4.2 Cross-Platform Bug Testing

> **Правило:** Ошибка, обнаруженная при тестировании на macOS/iOS, должна влечь за собой целенаправленное тестирование на Android на предмет повторения аналогичной ошибки в коде и логике, и наоборот.

| Сценарий | Требование |
|----------|-----------|
| Найден баг на iOS | Перед закрытием задачи проверить аналогичный сценарий на Android |
| Найден баг на Android | Перед закрытием задачи проверить аналогичный сценарий на iOS |
| Найден баг в API-контракте бэкенда | Проверить, что оба клиента корректно обрабатывают исправленный контракт |
| Найден баг в модели данных | Проверить десериализацию на обеих платформах (mapping, nullability, defaults) |
| Найден баг в UI/UX | Проверить визуальное отображение и поведение на обеих платформах |

**Процесс при обнаружении бага:**

1. Описать баг в трекере с указанием платформы
2. Добавить тег `cross-platform-check` к задаче
3. При review PR с фиксом — проверить конгруэнтный код на другой платформе
4. Если конгруэнтный баг найден — создать связанную задачу и не закрывать оригинал

### 1.4.3 PR Checklist — Cross-Platform

При создании PR, затрагивающего общий код, логику или API-контракт, автор обязан:

- [ ] Подтвердить, что конгруэнтное изменение применено к другой мобильной платформе
- [ ] Проверить, что исправление бага на одной платформе протестировано на другой
- [ ] Если изменение платформо-специфично — объяснить почему в описании PR
- [ ] Убедиться, что бэкенд-изменения протестированы с обоими клиентами

---

## 2. Git Workflow

### 2.1 Branch Naming

| Type | Pattern | Example |
|------|---------|---------|
| **Feature** | `feature/description` | `feature/sse-streaming` |
| **Bug fix** | `fix/description` | `fix/payment-amount-snapshot` |
| **Hotfix** | `hotfix/description` | `hotfix/redis-connection` |
| **Task** | `task/ST-NNN` | `task/ST-123` |
| **Release** | `release/vX.Y.Z` | `release/v1.0.0` |
| **Security** | `security/description` | `security/vault-integration` |

### 2.2 Branch Protection

```yaml
# main branch protection rules:
- Require pull request reviews: 2 approvals
- Require status checks to pass: CI/CD pipeline
- Require branches to be up to date: yes
- Include administrators: no
- Dismiss stale reviews: yes
- Require linear history: yes (no merge commits)
```

### 2.3 Commit Convention

```
<type>(<scope>): <subject>

types:
  - feat: new feature
  - fix: bug fix
  - docs: documentation
  - refactor: code refactor
  - test: tests
  - chore: maintenance
  - perf: performance improvement
  - security: security fix

scope: module or component (backend, ios, android, infra)

examples:
  feat(backend): add SSE streaming for diagnosis
  fix(android): resolve token refresh concurrency
  docs(api): update OpenAPI spec for payments
  refactor(backend): unify pgcrypto encryption service
  test(backend): add unit tests for auth module
  security(infra): add SecurityContext to all deployments
```

### 2.4 PR Template

```markdown
## Description
<!-- What does this PR do? -->

## Type of Change
- [ ] Bug fix (non-breaking)
- [ ] New feature (non-breaking)
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Manual testing done
- [ ] Coverage ≥ 80%

## Affected Components
- [ ] Backend
- [ ] iOS
- [ ] Android
- [ ] Infrastructure
- [ ] Documentation

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review done
- [ ] Comments added for complex logic
- [ ] Documentation updated
- [ ] No debug code left
```

---

## 3. API Development Protocol

### 3.1 OpenAPI Contract First

```yaml
# Step 1: Define endpoint in 01-API-Contract.yaml
/api/v1/diagnose/stream:
  get:
    summary: SSE streaming diagnosis
    responses:
      200:
        description: SSE stream
        content:
          text/event-stream:
            schema:
              $ref: '#/components/schemas/SSEChunk'

# Step 2: Generate mock server
openapi-python-path --spec 01-API-Contract.yaml --output mocks/

# Step 3: Implement backend
# Step 4: Generate SDKs for iOS/Android
openapi-generator generate -g swift5 -i 01-API-Contract.yaml -o ios/
openapi-generator generate -g java -i 01-API-Contract.yaml -o android/

# Step 5: Validate implementation against contract
openapi-validator validate --spec 01-API-Contract.yaml --target src/
```

### 3.2 Error Code Standard

| Category | Prefix | Examples |
|----------|--------|----------|
| **Auth** | `AUTH_001` to `AUTH_099` | AUTH_001: SMS expired, AUTH_002: Invalid code |
| **Diagnosis** | `DIAG_001` to `DIAG_099` | DIAG_001: AI timeout, DIAG_002: Invalid query |
| **Parts** | `PARTS_001` to `PARTS_099` | PARTS_001: Catalog unavailable |
| **Payment** | `PAY_001` to `PAY_099` | PAY_001: Amount mismatch, PAY_002: Gateway error |
| **TechCard** | `TECH_001` to `TECH_099` | TECH_001: DOCX generation failed |
| **Rate Limit** | `RATE_001` to `RATE_099` | RATE_001: Rate limit exceeded |
| **Cache** | `CACHE_001` to `CACHE_099` | CACHE_001: Redis unavailable |
| **Validation** | `VALID_001` to `VALID_099` | VALID_001: Invalid input |
| **System** | `SYS_001` to `SYS_099` | SYS_001: Internal error |

### 3.3 Response Format

```json
{
  "status": "success",
  "data": { /* response payload */ },
  "meta": {
    "request_id": "uuid-123",
    "timestamp": "2026-09-29T10:00:00Z",
    "version": "v1"
  }
}
```

```json
{
  "status": "error",
  "error": {
    "code": "AUTH_001",
    "message": "SMS code expired. Request new code.",
    "details": {
      "expires_at": "2026-09-29T09:55:00Z",
      "retry_after": 300
    }
  },
  "meta": {
    "request_id": "uuid-123",
    "timestamp": "2026-09-29T10:00:00Z"
  }
}
```

---

## 4. Database Protocol

### 4.1 Migration Rules

| Rule | Description |
|------|-------------|
| **Always reversible** | Every migration has upgrade() and downgrade() |
| **Add, don't remove** | Add new columns/indexes before dropping old ones |
| **No data loss** | Never use DROP COLUMN in prod without backup |
| **Concurrent indexes** | Use CREATE INDEX CONCURRENTLY in prod |
| **Alembic versioning** | Every change gets migration file, never manual SQL in prod |

### 4.2 Index Strategy

```sql
-- Always add indexes for:
-- 1. Foreign keys
CREATE INDEX idx_table_fk ON table(foreign_key_column);

-- 2. WHERE clause columns (partial indexes if selective)
CREATE INDEX idx_table_status ON table(status) WHERE status = 'active';

-- 3. ORDER BY columns
CREATE INDEX idx_table_created_at ON table(created_at DESC);

-- 4. Composite indexes for common queries
CREATE INDEX idx_user_status ON users(user_id, status, created_at DESC);

-- 5. pgvector indexes
CREATE INDEX idx_kb_embedding ON kb_entries
    USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);
```

### 4.3 Data Retention

| Data Type | Retention | Archive | Delete |
|-----------|-----------|---------|--------|
| **Diagnoses** | 2 years | After 1 year | After 2 years |
| **TechCards** | 2 years | After 1 year | After 2 years |
| **Payments** | 7 years | After 5 years | After 7 years (legal) |
| **Auth sessions** | 30 days | - | Expired/revoked |
| **KB entries** | Indefinite | After 1 year inactive | 30d after soft delete |
| **Audit log** | 3 years | After 1 year | After 3 years |
| **Cache** | TTL-based | - | Evicted by LRU |

---

## 5. Security Protocol

### 5.1 Secret Management

```yaml
# NEVER do:
DATABASE_URL: "postgresql://user:password@host/db"  # ❌
API_KEY: "sk-1234567890"  # ❌

# ALWAYS do:
DATABASE_URL: ${VAULT:db:username}  # ✅ Vault injection
API_KEY: ${VAULT:api:key}  # ✅ Vault injection
PIE_CRYPTO_KEY: ${K8S_SECRET:pgp-key}  # ✅ K8s Secret (temporary)
```

**Vault Integration Timeline:**
- **Sprint 0-1:** Vault deployed in dev/ift, first batch of secrets
- **Sprint 6+:** All secrets migrated to Vault, dynamic secrets

### 5.2 Input Validation

| Input Type | Validation | Sanitization |
|------------|------------|--------------|
| **Phone** | E.164 format, regex | Strip spaces/dashes |
| **VIN** | 17 chars, alphanumeric | Uppercase, no dashes |
| **Query** | 10-2000 chars, trim | Escape HTML, strip scripts |
| **Amount** | > 0, 2 decimal places | Validate against service_prices |
| **File upload** | MIME type, size limit | Scan for malware |

### 5.3 Authentication/Authorization

```python
# ALWAYS check ownership
@app.get("/api/v1/diagnoses/{id}")
async def get_diagnosis(id: UUID, user: User = Depends(get_current_user)):
    diagnosis = await db.get_diagnosis(id)
    if diagnosis.user_id != user.id:
        raise HTTPException(403, "DIAG_003: Access denied")
    return diagnosis

# ALWAYS use idempotency keys for payments
@app.post("/api/v1/billing/payments")
async def create_payment(payment: PaymentRequest):
    # Check idempotency_key
    existing = await db.get_payment_by_idempotency(payment.idempotency_key)
    if existing:
        return existing
    
    # Create payment
    payment = await db.create_payment(payment)
    return payment
```

---

## 6. Mobile Development Protocol

### 6.1 iOS Conventions

| Rule | Description |
|------|-------------|
| **SwiftUI first** | Use SwiftUI over UIKit for new screens |
| **NavigationStack** | iOS 16+ preferred, TabView + NavigationStack |
| **State management** | @StateObject for owned state, @ObservedObject for shared |
| **Network layer** | URLSession + async/await, no callbacks |
| **Offline** | Core Data for persistent cache |
| **Design tokens** | Use colors/typography from 12-Design-Tokens.md |
| **Accessibility** | Dynamic Type, VoiceOver labels, 44pt touch targets |

### 6.2 Android Conventions

| Rule | Description |
|------|-------------|
| **Jetpack Compose** | Compose over XML layouts |
| **MVVM** | ViewModel + StateFlow for state |
| **DI** | Hilt for dependency injection |
| **Async** | Coroutines + Flow, no callbacks |
| **Offline** | Room DB for persistent cache |
| **Design tokens** | Material 3 theme, colors from 12-Design-Tokens.md |
| **Accessibility** | 48dp touch targets, contentDescription, TalkBack |

### 6.3 Mobile API Client

```swift
// iOS example
protocol APIClientProtocol {
    func getDiagnosis(id: UUID, completion: @escaping (Result<Diagnosis, APIError>) -> Void)
    func streamDiagnosis(carId: UUID, query: String) -> AsyncThrowingStream<SSEChunk, Error>
}

class APIClient: APIClientProtocol {
    private let baseURL = APIConfig.baseURL
    private let session = URLSession.shared
    
    func streamDiagnosis(carId: UUID, query: String) -> AsyncThrowingStream<SSEChunk, Error> {
        // SSE streaming implementation
    }
}
```

```kotlin
// Android example
interface APIClient {
    suspend fun getDiagnosis(@Path("id") id: UUID): Diagnosis
    fun streamDiagnosis(@Query("carId") carId: UUID, @Query("query") query: String): Flow<SSEChunk>
}

class APIClientImpl(
    @Named("apiBase") private val baseUrl: String
) : APIClient {
    // SSE streaming implementation
}
```

---

## 7. Testing Protocol

### 7.1 Test Pyramid

```
        /\
       /  \      E2E Tests (5-10%)
      /----\
     /      \    Integration Tests (10-15%)
    /--------\
   /          \  Unit Tests (75-85%)
  /------------\
```

### 7.2 Coverage Requirements

| Component | Minimum Coverage | Tool |
|-----------|-----------------|------|
| **Backend** | ≥ 80% | pytest-cov |
| **iOS** | ≥ 70% | Xcode Coverage |
| **Android** | ≥ 70% | JaCoCo |
| **Infra** | N/A (integration tests) | Helm test |

### 7.3 Test Naming Convention

```python
# Backend
def test_auth_sends_sms_on_valid_phone():
    """Feature: SMS auth -> Scenario: valid phone -> Should: send SMS"""

# iOS
func test_whenUserEntersValidPhone_thenSMSButtonEnabled() {
    // Given-When-Then format
}

# Android
@Test
fun `when user enters valid phone then SMS button should be enabled`() {
    // Given-When-Then format
}
```

### 7.4 CI/CD Gates

```yaml
# .github/workflows/pipeline.yml
jobs:
  lint:
    steps:
      - ruff check src/          # Backend lint
      - swiftlint lint           # iOS lint
      - ktlint                   # Android lint

  test:
    steps:
      - pytest --cov=src --cov-fail-under=80  # Coverage gate
      - xcodebuild test                              # iOS tests
      - ./gradlew test                               # Android tests

  security:
    steps:
      - bandit -r src/ -f json -o bandit-report.json  # SAST
      - trivy image --severity CRITICAL,HIGH          # Image scan

  build:
    needs: [lint, test, security]  # All must pass
    steps:
      - docker build -t ghcr.io/...
```

---

## 8. Deployment Protocol

### 8.1 Environment Strategy

| Environment | Deploy Trigger | Approval | Rollback |
|-------------|---------------|----------|----------|
| **dev** | Push to develop | Auto | Auto (helm rollback) |
| **ift** | Manual from dev | PM approval | Manual (helm rollback) |
| **prod** | Manual from ift | PO + Architect approval | Manual (canary rollback) |

### 8.2 Canary Deployment

```bash
# Stage 1: Canary 10%
kubectl set image deployment/autokulibin-backend \
  autokulibin-backend=ghcr.io/autokulibin/backend:canary

# Monitor for 1 hour
# Error rate < 1%, latency p95 < 500ms

# Stage 2: Canary 50%
kubectl scale deployment/autokulibin-backend --replicas=5

# Monitor for 2 hours

# Stage 3: Full rollout
kubectl rollout undo deployment/autokulibin-backend  # if issues
# or proceed to 100%
```

### 8.3 Rollback Criteria

| Metric | Threshold | Action |
|--------|-----------|--------|
| **Error rate** | > 1% for 5 min | Rollback |
| **Latency p95** | > 500ms for 5 min | Rollback |
| **CPU usage** | > 90% sustained | Scale up first |
| **Memory usage** | > 85% sustained | OOMKill → Rollback |
| **Disk usage** | > 80% | Cleanup → Scale up |

---

## 9. Monitoring & Alerting Protocol

### 9.1 Key Metrics

| Metric | Threshold | Alert Level |
|--------|-----------|-------------|
| **API error rate** | > 1% | Critical |
| **API latency p95** | > 500ms | Warning |
| **AI response latency** | > 3s | Warning |
| **DB connection pool** | > 80% | Warning |
| **Redis memory** | > 80% | Warning |
| **Disk usage** | > 80% | Warning |

### 9.2 Dashboards

| Dashboard | Purpose | Update Frequency |
|-----------|---------|-----------------|
| **API Health** | Error rate, latency, throughput | 1 min |
| **AI Performance** | Response time, accuracy, cost | 5 min |
| **DB Health** | Connections, queries, replication | 1 min |
| **Infra Health** | CPU, memory, disk, pods | 1 min |
| **Business Metrics** | Diagnoses, payments, users | 1 hour |

---

## 10. Incident Response Protocol

### 10.1 Severity Levels

| Severity | Description | Response Time | Update Frequency |
|----------|-------------|---------------|-----------------|
| **S1 - Critical** | Production down, data loss | < 15 min | Every 30 min |
| **S2 - High** | Major feature broken | < 1 hour | Every 2 hours |
| **S3 - Medium** | Minor feature broken | < 4 hours | Daily |
| **S4 - Low** | Cosmetic, enhancement | Next sprint | Weekly |

### 10.2 Escalation Path

```
S1/S2 Incident:
  1. On-call engineer → diagnose & mitigate
  2. If not resolved in 30 min → Architect + PM
  3. If not resolved in 1 hour → CTO + PO
  
S3/S4 Incident:
  1. Assigned developer → fix in current/near sprint
```

### 10.3 Post-Incident Review

```markdown
# Post-Incident Report: [Incident ID]

## Timeline
- [HH:MM] Incident detected
- [HH:MM] Response started
- [HH:MM] Root cause identified
- [HH:MM] Fix deployed
- [HH:MM] Verified resolved

## Root Cause
<!-- What caused the incident? -->

## Impact
<!-- What was affected? How many users? -->

## Mitigation
<!-- What was done to fix it? -->

## Prevention
<!-- What will prevent recurrence? -->

## Action Items
- [ ] Task 1 (owner, deadline)
- [ ] Task 2 (owner, deadline)
```

---

**Document version:** 1.0  
**Last updated:** 2026-09-29  
**Owner:** Architect Agent + DevOps Agent  
**Next review:** When new technology adopted or team grows

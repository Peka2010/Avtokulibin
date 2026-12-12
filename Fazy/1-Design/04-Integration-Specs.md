# Integration Specifications — АвтоКулибин (DTSNSSUM)

**Дата:** 2026-09-29
**Версия:** 2.1 (v14)  # SSE streaming, HMAC webhook, offline cache (CF-07), FastAPI lifespan (CF-27), Redis HA migration (CF-21)
**Owner:** Architect Agent (Phase 1.4)

---

## Содержание

1. [GigaChat AI Service](#1-gigachat-ai-service)
2. [SMS Gateway](#2-sms-gateway)
3. [Payment Gateway](#3-payment-gateway)
4. [OAuth Providers](#4-oauth-providers)
5. [Report Designer (DOCX)](#5-report-designer-docx)
6. [Integration Error Handling](#6-integration-error-handling)
7. [Mock vs Production Strategy](#7-mock-vs-production-strategy)

---

## 1. GigaChat AI Service

### 1.1 Overview

| Parameter | Value |
|-----------|-------|
| **Service** | GigaChat API (Sber AI) |
| **Models** | gigachat:default / gigachat:precision / gigachat:fast |
| **Usage** | Diagnosis, KB embeddings, Parts suggestions |
| **Current State** | Mock client (dev), Production TBD |
| **Rate Limit** | 1000 RPM (configurable) |

### 1.2 API Contract (Mock → Production)

```python
# Abstract interface (agentic contract)
class AIModel(ABC):
    async def chat(self, system_prompt: str, user_query: str, **kwargs) -> ChatResponse

    async def embed(self, text: str) -> EmbeddingResponse

    async def chat_streaming(self, system_prompt: str, user_query: str) -> AsyncIterator[ChatChunk]
    # FIX #1 (v13): SSE streaming for diagnosis — returns chunks during AI processing.
    # UI receives status='analyzing' via first chunk, final result via last chunk.
    # Timeout: 30s per chunk. Circuit breaker opens if 5 failures in 10s.

class ChatResponse:
    content: str           # AI response text
    usage: TokenUsage      # prompt_tokens, completion_tokens
    model: str             # model used
    finish_reason: str     # stop / length / error

class EmbeddingResponse:
    embedding: List[float]  # vector, 1536 dims
    usage: TokenUsage
    model: str

class ChatChunk:
    delta: str             # partial response chunk
    finish: bool           # last chunk?
    usage: Optional[TokenUsage]
```

### 1.3 Model Selection Strategy

| Task | Model | Why |
|------|-------|-----|
| Diagnosis (system prompt) | `gigachat:precision` | Higher accuracy, slower |
| Parts catalog queries | `gigachat:fast` | Speed over accuracy |
| KB embeddings | `gigachat:default` | Balance cost/quality |
| Follow-up questions | `gigachat:fast` | Low-stakes, needs speed |

### 1.4 Prompt Templates

#### Diagnosis Prompt

```
Ты — AI-диагностик «АвтоКулибин». Эксперт по автотехнике.

ВХОДНЫЕ ДАННЫЕ:
- Автомобиль: {make} {model} {year} {vin}
- Симптомы: {query}
- История: {recent_diagnoses}

ВЫХОД: JSON array причин:
[
  {
    "description": "Краткое описание причины",
    "probability": 0.75,
    "recommended_action": "Рекомендуемое действие"
  }
]

ПРАВИЛА:
1. Вероятности: сумма ≤ 1.0
2. Минимум 1 причина, максимум 5
3. confidence = max(probability)
4. При confidence < 0.7 → needs_stc = true
5. NEVER asserts diagnosis with confidence < 0.7 without "requires STC"
```

#### Parts Suggestion Prompt

```
Ты — эксперт по запчастям «АвтоКулибин».

ВХОД:
- Автомобиль: {make} {model} {year}
- Диагноз: {diagnosis}
- Запрос: {parts_query}
- Бюджет: {budget_min}-{budget_max}

ВЫХОД: JSON array запчастей:
[
  {
    "name": "Название",
    "article": "OEM12345",
    "is_original": true,
    "manufacturer": "Toyota",
    "price_min": 5000,
    "price_max": 7000,
    "online_stores": ["https://..."]
  }
]
```

### 1.5 Mock Implementation

```python
class MockGigaChatClient:
    """Mock для разработки. Полностью совместим с Production API."""
    
    async def chat(self, system_prompt, user_query, **kwargs) -> ChatResponse:
        # Keyword-based context-aware responses
        if "диагноз" in user_query.lower():
            return DiagnosticResponse(...)
        if "запча" in user_query.lower():
            return PartsResponse(...)
        return GenericResponse(...)
    
    async def embed(self, text) -> EmbeddingResponse:
        # Returns fixed 1536-dim vector for mock
        return EmbeddingResponse(
            embedding=[random.uniform(-1, 1) for _ in range(1536)],
            usage=TokenUsage(prompt_tokens=len(text), completion_tokens=1536)
        )
```

### 1.6 Production Requirements

| Requirement | Status | Notes |
|-------------|--------|-------|
| Internal endpoint | ⏳ Pending | Request from network team |
| Credentials | ⏳ Pending | API key from Sber |
| Rate limiting | ✅ Configurable | 1000 RPM default |
| Retry policy | ✅ Implemented | Exponential backoff, max 3 |
| Cost tracking | ✅ Implemented | Token accounting |
| Fallback | ✅ Mock | Dev environment |

---

## 2. SMS Gateway

### 2.1 Overview

| Parameter | Value |
|-----------|-------|
| **Service** | SMS gateway (TBD: SberSMS, Twilio, etc.) |
| **Usage** | Phone verification, password reset |
| **Format** | E.164 |
| **Code Length** | 6 digits |
| **TTL** | 5 minutes |

### 2.2 API Contract

```python
class SMSGateway(ABC):
    async def send_code(self, phone: str, code: str) -> SMSResponse
    
    async def verify_code(self, phone: str, code: str) -> VerifyResponse

class SMSResponse:
    success: bool
    message_id: str
    error: Optional[str]

class VerifyResponse:
    verified: bool
    error: Optional[str]
```

### 2.3 Integration Flow

```mermaid
sequenceDiagram
    participant App as iOS/Android App
    participant Backend as FastAPI Backend
    participant DB as PostgreSQL
    participant SMSService as SMS Gateway
    participant User as User
    
    App->>Backend: POST /auth/sms/request {phone}
    Backend->>DB: INSERT auth_sessions (code_hash, expires_at)
    Backend->>SMSService: send_code(phone, code)
    SMSService-->>Backend: SMSResponse {success}
    Backend-->>App: 200 "SMS sent"
    
    App->>User: "Enter 6-digit code"
    User->>App: "123456"
    App->>Backend: POST /auth/sms/verify {phone, code}
    Backend->>DB: Validate code_hash, check TTL
    alt Code valid & not expired
        DB-->>Backend: OK
        Backend->>DB: Create user if new
        Backend->>DB: Issue JWT tokens
        Backend-->>App: TokenResponse {access, refresh}
    else Code invalid or expired
        DB-->>Backend: FAIL
        Backend-->>App: 401 "Invalid or expired code"
    end
```

### 2.4 Security Requirements

| Requirement | Value |
|-------------|-------|
| **Code generation** | Cryptographic random (6 digits, 10^6 space) |
| **Code storage** | SHA-256 hash (never plain text) |
| **Rate limiting** | 3 requests per phone per 5 minutes |
| **Max attempts** | 5 per session |
| **TTL** | 5 minutes (enforced by DB query) |
| **Logging** | phone (hashed), timestamp, success/fail |

### 2.5 SMS Gateway Providers (TBD)

| Provider | Cost/SMS | Russia coverage | API maturity | Notes |
|----------|----------|-----------------|--------------|-------|
| SberSMS | TBD | Full | High | Preferred if available |
| Twilio | ~$0.05 | Good | High | International |
| SMS.ru | ~2 RUB | Full | Medium | Low-cost option |

---

## 3. Payment Gateway

### 3.1 Overview

| Parameter | Value |
|-----------|-------|
| **Service** | Payment gateway (TBD) |
| **Methods** | SBP, card, wallet |
| **Currency** | RUB |
| **Compliance** | PCI DSS, 152-ФЗ |

### 3.2 API Contract

```python
class PaymentGateway(ABC):
    async def create_payment(self, amount: float, method: str, customer_id: str) -> PaymentIntent
    
    async def confirm_payment(self, intent_id: str) -> PaymentResult
    
    async def refund_payment(self, intent_id: str, amount: float) -> RefundResult

class PaymentIntent:
    id: str
    amount: float
    status: str  # pending, processing
    checkout_url: str  # for SBP / redirect
    expires_at: datetime

class PaymentResult:
    status: str  # paid, failed
    transaction_id: str
    error: Optional[str]
```

### 3.3 Integration Flow

```mermaid
sequenceDiagram
    participant App as iOS/Android App
    participant Backend as FastAPI Backend
    participant DB as PostgreSQL
    participant PayGateway as Payment Gateway
    participant User as User
    
    App->>Backend: POST /billing/payments {amount, method}
    Backend->>DB: Create payment {status: pending}
    Backend->>PayGateway: create_payment(amount, method, customer)
    PayGateway-->>Backend: PaymentIntent {checkout_url}
    Backend->>DB: Update payment {checkout_url, status: processing}
    Backend-->>App: PaymentIntent {checkout_url}
    
    App->>User: Redirect to payment
    User->>PayGateway: Complete payment
    PayGateway-->>Backend: Webhook {event: paid, intent_id}
    Backend->>DB: Update payment {status: paid, paid_at}
    Backend-->>PayGateway: 200 OK
    Backend->>App: Notification {payment: paid}
```

### 3.4 Payment Methods

| Method | Flow | Fee | Notes |
|--------|------|-----|-------|
| **SBP** | QR code / bank app | ~1-2% | Preferred for Russia |
| **Card** | 3D Secure redirect | ~2-3% | Visa/MC/MIR |
| **Wallet** | Internal balance | ~1% | Future: YooMoney, QIWI |

### 3.5 PCI DSS Requirements

| Requirement | Implementation |
|-------------|---------------|
| **Card data** | Never stored, use gateway tokens |
| **TLS** | 1.2+ for all payment traffic |
| **Webhooks** | Signature verification — HMAC-SHA256 (see below) |
| **Logging** | No PAN, CVV, or full card numbers |
| **Access control** | RBAC for payment endpoints |

### 3.5.1 Webhook HMAC Signature Verification (FIX #4 — v13)

> **FIX #4 (SEC-10):** Added webhook endpoint to API contract + HMAC-SHA256 verification spec.
> Without this, any attacker can forge `{event: "paid"}` webhooks → free diagnosis.

```python
import hmac
import hashlib

WEBHOOK_SECRET = settings.VAULT["payment_gateway_webhook_secret"]  # Vault Sprint 6+
ALLOWED_CLOCK_SKEW = 300  # 5 minutes

def verify_webhook_signature(payload: bytes, signature: str, secret: str) -> bool:
    """Verify HMAC-SHA256 signature from payment gateway.
    
    Signature format: signature=HMAC-SHA256(payload, secret)
    Sent in header: X-Webhook-Signature: hex_encoded_signature
    """
    expected = hmac.new(
        secret.encode(),
        payload,
        hashlib.sha256
    ).hexdigest()
    
    # Use constant-time comparison to prevent timing attacks
    return hmac.compare_digest(expected, signature)

def validate_webhook_timestamp(header_value: str) -> bool:
    """Validate timestamp to prevent replay attacks."""
    timestamp = int(header_value)
    return abs(timestamp - time.time()) <= ALLOWED_CLOCK_SKEW
```

| Header | Required | Description |
|--------|----------|-------------|
| `X-Webhook-Signature` | Yes | HMAC-SHA256 hex signature |
| `X-Webhook-Timestamp` | Yes | Unix epoch timestamp |
| `X-Webhook-Event` | Yes | Event type (paid, failed, refunded) |

**Rejection behavior:**
- Missing signature → 400 Bad Request
- Invalid signature → 401 Unauthorized (logged for audit)
- Stale timestamp (>5min) → 400 Bad Request
- Unknown event → 400 Bad Request
- All rejections logged to `audit_log` with `entity_type='webhook', action='read', metadata={reason, ip}`

---

## 4. OAuth Providers

### 4.1 Google OAuth

| Parameter | Value |
|-----------|-------|
| **Endpoint** | `https://oauth2.googleapis.com/tokeninfo?id_token={token}` |
| **Scopes** | `openid`, `email`, `profile` |
| **Callback URL** | `https://api.autokulibin.ru/api/v1/auth/oauth/google/callback` |
| **Flow** | ID token verification → user lookup/create → JWT issued |

```python
async def verify_google_token(id_token: str) -> GoogleUserInfo:
    # Verify with Google APIs
    payload = await google.oauth2.id_token.verify_token(
        id_token, 
        google.auth.transport.requests.Request(),
        audience=settings.GOOGLE_CLIENT_ID
    )
    return GoogleUserInfo(
        email=payload['email'],
        name=payload['name'],
        picture=payload.get('picture'),
        sub=payload['sub']  # Google user ID
    )
```

### 4.2 Apple ID

| Parameter | Value |
|-----------|-------|
| **Endpoint** | `https://appleid.apple.com/auth/keys` (JWK) |
| **Scopes** | `openid`, `email`, `name` |
| **Callback URL** | Native app (deeplink) |
| **Flow** | ID token verification → user lookup/create → JWT issued |

```python
async def verify_apple_token(id_token: str) -> AppleUserInfo:
    # Verify with Apple JWK
    payload = await verify_apple_id_token(
        id_token,
        audience=settings.APPLE_CLIENT_ID
    )
    return AppleUserInfo(
        email=payload.get('email'),
        name=payload.get('name'),
        sub=payload['sub']  # Apple user ID
    )
```

### 4.3 OAuth Integration Rules

| Rule | Value |
|------|-------|
| **Account linking** | If user exists with same email → link |
| **Conflict** | If different user has same email → prompt to merge |
| **Password policy** | OAuth users can set password later |
| **Biometric** | Native device biometric (FaceID/Fingerprint) |
| **Token refresh** | Same as SMS flow (JWT pair) |

---

## 5. Report Designer (DOCX)

### 5.1 Overview

| Parameter | Value |
|-----------|-------|
| **Service** | DOCX generation (internal) |
| **Usage** | Tech card generation |
| **Format** | Office Open XML (.docx) |
| **Template** | Repair procedure template |
| **Max generation time** | 5 seconds |

### 5.2 Template Structure

```
Технологическая карта ремонта
────────────────────────────
Автомобиль: {make} {model} {year}
VIN: {vin}
Диагноз: {diagnosis}
Дата: {created_at}

Операция 1: {operation_name}
  Материалы: {materials}
  Инструменты: {tools}
  Время: {duration}
  Стоимость: {cost}

Выбранные запчасти:
{parts_table}

Предупреждения:
{safety_warnings}
```

### 5.3 Generation Flow

```python
async def generate_tech_card(diagnosis: DiagnoseResponse, parts: List[PartItem]) -> str:
    """Generate DOCX from template."""
    # 1. Load template
    template = await docx_template.load("repair_template.docx")
    
    # 2. Fill variables
    context = {
        "car": diagnosis.car,
        "diagnosis": diagnosis.cause_description,
        "parts": parts,
        "created_at": datetime.now(),
        "operations": generate_operations(diagnosis)
    }
    
    # 3. Generate DOCX
    docx = await template.render(context)
    
    # 4. Store to S3/minio
    url = await storage.save(f"techcards/{uuid}.docx", docx)
    
    return url
```

---

## 6. Integration Error Handling

### 6.1 Error Classification

| Category | Codes | Action |
|----------|-------|--------|
| **Transient** | 429, 502, 503, timeout | Retry with exponential backoff |
| **Permanent** | 400, 401, 403, 404 | Fail immediately, user notification |
| **Rate limit** | 429 | Queue + retry after cooldown |
| **Auth failure** | 401 | Refresh token, re-auth |

### 6.2 Retry Policy

| Service | Max Retries | Backoff | Timeout |
|---------|-------------|---------|---------|
| GigaChat | 3 | 1s, 2s, 4s | 30s |
| SMS Gateway | 2 | 1s, 2s | 10s |
| Payment Gateway | 2 | 1s, 2s | 30s |
| OAuth | 1 | 1s | 10s |
| Report Designer | 2 | 1s, 2s | 5s |

### 6.3 Circuit Breaker

> **Note:** Threshold is "5 failures in **10s** window" — this is the implementation-level circuit breaker logic.
> Monitoring alert (05-System-Architecture §6.2.1) uses a different window (10m) on the `circuit_breaker_failures_total` counter
> to detect slow degradation. The two serve different purposes and are **intentionally different**.

```python
# Circuit breaker pattern for external services
class CircuitBreaker:
    CLOSED → OPEN (after 5 failures in 10s window)
    OPEN → HALF_OPEN (after 30s cooldown)
    HALF_OPEN → CLOSED (after 1 success)
    HALF_OPEN → OPEN (after 1 failure)
```

---

## 7. Mock vs Production Strategy

### 7.1 Mock-First Implementation

| Service | Mock | Production | Connection |
|---------|------|------------|------------|
| GigaChat | ✅ | ⏳ Sprint 6 | Когда blocking (retry_count ≥ 3 или SLA breach) |
| SMS Gateway | ✅ (mock) | TBD | Когда SMS provider выбран |
| Payment Gateway | ✅ (mock) | TBD | Sprint 5+ |
| OAuth | ✅ (mock) | TBD | Sprint 5+ |
| Report Designer | ✅ (internal) | Same | Always internal |

### 7.2 Abstraction Layer + Factory Pattern

```python
# ALL external services use abstract interfaces
# Gateway Factory паттерн для seamless mock → production switch

class SMSGateway:      # → SmssGateway / TwilioGateway
class PaymentGateway:   # → SBPGateway / YooMoneyGateway
class AIModel:          # → GigaChatClient / MockGigaChatClient
class ReportDesigner:   # → DOCXGenerator (always internal)

class GatewayFactory:
    @staticmethod
    def get_sms_gateway() -> SMSGateway:
        if settings.GATEWAY_MODE == "mock":
            return MockSMSGateway()
        return SmssGateway(api_key=settings.SMS_API_KEY)
    
    @staticmethod
    def get_ai_model() -> AIModel:
        if settings.GATEWAY_MODE == "mock":
            return MockGigaChatClient()
        return GigaChatClient(
            model=settings.DEFAULT_MODEL,
            endpoint=settings.GIGACHAT_ENDPOINT,
            circuit_breaker=GigaChatCircuitBreaker()
        )
    
    @staticmethod
    def get_payment_gateway() -> PaymentGateway:
        if settings.GATEWAY_MODE == "mock":
            return MockPaymentGateway()
        return SBPGateway(api_key=settings.PAYMENT_API_KEY)
```

### 7.3 GigaChat Circuit Breaker (NEW v2)

> **Проблема:** Если GigaChat падает, система блокируется. Нет production fallback.
> **Решение:** Circuit breaker + async queue.

```python
class GigaChatCircuitBreaker:
    """Circuit breaker для GigaChat API. Предотвращает cascading failure."""
    
    CLOSED = "closed"       # Работает нормально
    OPEN = "open"           # Fallback: queue requests
    HALF_OPEN = "half_open" # Testing recovery
    
    def __init__(self, failure_threshold=5, recovery_timeout=30):
        self.failure_count = 0
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.state = self.CLOSED
    
    async def call(self, func, *args, **kwargs):
        if self.state == self.OPEN:
            # Queue request для async processing
            await self._enqueue_for_async_processing(func, args, kwargs)
            return {"status": "queued", "message": "AI service unavailable, will process shortly"}
        
        try:
            result = await func(*args, **kwargs)
            self._on_success()
            return result
        except Exception:
            self._on_failure()
            if self.state == self.OPEN:
                await self._notify_admin("GigaChat circuit breaker OPEN")
            raise
    
    def _on_success(self):
        self.failure_count = 0
        self.state = self.CLOSED
    
    def _on_failure(self):
        self.failure_count += 1
        if self.failure_count >= self.failure_threshold:
            self.state = self.OPEN
    
    async def _enqueue_for_async_processing(self, func, args, kwargs):
        """Queue для async processing когда GigaChat недоступен."""
        await ai_queue.put((func, args, kwargs, datetime.now()))
```

### 7.3.1 Backend DB URL (PgBouncer)

> **v6 Update:** Backend connects to PgBouncer, not direct PG. All DB connections go through pool.

| Environment | DATABASE_URL |
|-------------|-------------|
| **dev** | `postgresql://autokulibin:dev@pgbouncer:6432/autokulibin_dev` |
| **ift** | `postgresql://autokulibin:ift@pgbouncer:6432/autokulibin_ift` |
| **prod** | `postgresql://autokulibin:${vault:db:username}@pgbouncer:6432/autokulibin_prod` |

PgBouncer configuration:
- **pool_mode:** transaction (shared connections)
- **max_client_conn:** 500
- **default_pool_size:** 25 per backend
- **min_pool_size:** 10
- **reserve_pool_size:** 5
- **auth_type:** scram-sha-256

### 7.4 Redis Rate Limiting & Caching (NEW v3)

> **Проблема (v2):** Базовый rate limiting только для SMS. Нет общего кэширования.
> **Решение (v3):** Redis как единый слой для rate limiting + кэширования.

#### 7.4.1 Rate Limiting Strategies

| Endpoint | Strategy | Limit | Window | Redis Key |
|----------|----------|-------|--------|-----------|
| `POST /auth/sms/request` | Fixed window | 3 req | 5 min | `rl:sms:{phone}` |
| `POST /auth/sms/verify` | Fixed window | 5 req | 5 min | `rl:sms-verify:{phone}` |
| `POST /api/v1/diagnose` | Sliding window | 10 req | 1 min | `rl:diag:{user_id}` |
| `GET /api/v1/parts/search` | Sliding window | 30 req | 1 min | `rl:parts:{user_id}` |
| `POST /api/v1/billing/payments` | Token bucket | 5 req | 1 min | `rl:pay:{user_id}` |
| All authenticated endpoints | IP-based | 100 req | 1 min | `rl:ip:{ip}` |

#### 7.4.2 SMS Rate Limiting (detailed)

```python
from fastapi import Request, HTTPException
import redis.asyncio as redis

# Redis connection (from app startup)
redis_client: redis.Redis

class SMSRateLimiter:
    """Rate limiter for SMS code requests. Prevents SMS bombing."""

    MAX_REQUESTS = 3
    WINDOW_SECONDS = 300  # 5 minutes
    KEY_PREFIX = "rate_limit:sms:"

    @staticmethod
    async def is_allowed(phone: str) -> bool:
        key = f"{SMSRateLimiter.KEY_PREFIX}{phone}"
        current = await redis_client.get(key)

        if current and int(current) >= SMSRateLimiter.MAX_REQUESTS:
            return False

        pipe = redis_client.pipeline()
        pipe.incr(key)
        pipe.expire(key, SMSRateLimiter.WINDOW_SECONDS)
        await pipe.execute()

        return True

    @staticmethod
    async def get_remaining(phone: str) -> int:
        key = f"{SMSRateLimiter.KEY_PREFIX}{phone}"
        current = await redis_client.get(key)
        if not current:
            return SMSRateLimiter.MAX_REQUESTS
        return max(0, SMSRateLimiter.MAX_REQUESTS - int(current))

    @staticmethod
    async def get_retry_after(phone: str) -> int:
        """Returns seconds until the rate limit resets."""
        key = f"{SMSRateLimiter.KEY_PREFIX}{phone}"
        ttl = await redis_client.ttl(key)
        return max(0, ttl)
```

#### 7.4.3 General Rate Limiting (Middleware)

```python
from fastapi import Request, HTTPException, Response
from starlette.middleware.base import BaseHTTPMiddleware
import time

class RateLimitMiddleware(BaseHTTPMiddleware):
    """General rate limiting middleware using sliding window algorithm."""

    def __init__(self, app, redis_client: redis.Redis):
        super().__init__(app)
        self.redis = redis_client

    async def dispatch(self, request: Request, call_next):
        # Skip rate limiting for health checks
        if request.url.path in ("/health", "/metrics"):
            return await call_next(request)

        # Identify client
        client_ip = request.client.host
        user_id = request.headers.get("x-user-id", "anonymous")

        # Determine rate limit based on endpoint
        limit, window = self._get_limits(request.url.path)

        # Sliding window using Redis sorted sets
        key = f"rate_limit:{client_ip}:{user_id}"
        now = time.time()
        window_start = now - window

        pipe = self.redis.pipeline()
        pipe.zremrangebyscore(key, 0, window_start)
        pipe.zadd(key, {str(now): now})
        pipe.zcard(key)
        pipe.expire(key, window)
        results = await pipe.execute()

        request_count = results[2]

        if request_count > limit:
            retry_after = int(window - (now - results[1])) if results[1] else window
            return Response(
                content='{"error": "rate_limit_exceeded"}',
                status_code=429,
                media_type="application/json",
                headers={"Retry-After": str(retry_after), "X-RateLimit-Limit": str(limit)}
            )

        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(limit)
        response.headers["X-RateLimit-Remaining"] = str(max(0, limit - request_count))
        return response

    def _get_limits(self, path: str) -> tuple[int, int]:
        """Returns (limit, window_seconds) for the given path."""
        if path.startswith("/api/v1/diagnose"):
            return (10, 60)
        if path.startswith("/api/v1/parts"):
            return (30, 60)
        if path.startswith("/api/v1/billing"):
            return (5, 60)
        # Default: 100 req/min
        return (100, 60)
```

#### 7.4.4 Caching Layer

| Layer | Key | TTL | Invalidation |
|-------|-----|-----|--------------|
| **Diagnosis results** | `cache:diag:{car_id}:{query_hash}` | 1h | On confirm |
| **KB search results** | `cache:kb:{query_hash}` | 30 min | On KB publish |
| **Car catalog** | `cache:car:{make}:{model}` | 24h | Never (static) |
| **User profile** | `cache:user:{user_id}` | 10 min | On update |
| **Parts prices** | `cache:parts:{part_id}` | 1h | On price update |

```python
class CacheLayer:
    """Redis-based caching layer for API responses."""

    def __init__(self, redis: redis.Redis):
        self.redis = redis
        self.default_ttl = 300  # 5 min

    async def get(self, key: str):
        data = await self.redis.get(key)
        return json.loads(data) if data else None

    async def set(self, key: str, value: Any, ttl: int = None):
        ttl = ttl or self.default_ttl
        await self.redis.set(key, json.dumps(value), ex=ttl)

    async def invalidate_pattern(self, pattern: str):
        """Invalidate all keys matching pattern."""
        cursor = 0
        while True:
            cursor, keys = await self.redis.scan(cursor, match=pattern, count=100)
            if keys:
                await self.redis.delete(*keys)
            if cursor == 0:
                break

    async def diagnosis_cache_key(self, car_id: str, query: str) -> str:
        query_hash = hashlib.sha256(query.encode()).hexdigest()[:16]
        return f"cache:diag:{car_id}:{query_hash}"

    async def get_cached_diagnosis(self, car_id: str, query: str):
        key = await self.diagnosis_cache_key(car_id, query)
        return await self.get(key)

    async def cache_diagnosis(self, car_id: str, query: str, result: dict):
        key = await self.diagnosis_cache_key(car_id, query)
        await self.set(key, result, ttl=3600)  # 1h for diagnosis
```

#### 7.4.5 Redis Deployment

See System Architecture v3, Section 2.3 for Redis StatefulSet spec.

| Parameter | Value |
|-----------|-------|
| Image | `redis:7-alpine` |
| Replicas | 1 (StatefulSet) |
| Memory | 256 Mi / 512 Mi limit |
| Persistence | AOF (appendonly yes) |
| PVC | 5 Gi |
| Health check | `redis-cli ping → PONG` |

#### 7.4.6 Graceful Degradation

> **Security Fix (v11):** Added in-memory fallback for Redis failure (F-002). Previously, Redis failure disabled ALL rate limiting, allowing SMS bombing.

Redis failure **does not block** the system — rate limiting degrades to in-memory fallback:

| Scenario | Behavior | Priority |
|----------|----------|----------|
| Redis unavailable | Rate limiting falls back to in-memory limiter (per-process, less accurate but prevents abuse) | Security preserved |
| Redis OOM | LRU evicts keys — new requests handled; in-memory fallback active | Cache miss → more DB load |
| Cache layer fail | All requests go to DB directly | Performance degraded |
| Network partition | Backend falls back to in-memory limiter | Limited per-process rate limiting |

#### 7.4.7 In-Memory Rate Limiter Fallback (NEW v11)

> **Security Fix (v11):** Fallback when Redis unavailable. Prevents SMS bombing and API flooding during Redis outages.

```python
from fastapi import Request, HTTPException
import time
from collections import defaultdict

# Fallback rate limiter (per-process, less accurate than Redis but prevents abuse)
_in_memory_rate_limits: dict[str, list[float]] = defaultdict(list)
_IN_MEMORY_SMS_WINDOW = 300  # 5 minutes
_IN_MEMORY_SMS_MAX = 3
_IN_MEMORY_API_WINDOW = 60  # 1 minute
_IN_MEMORY_API_MAX = 100

async def fallback_rate_limit(phone: str = None, user_id: str = None, ip: str = None) -> bool:
    """In-memory rate limiter fallback when Redis is unavailable."""
    # Identify client
    key = phone or user_id or "anonymous"
    window = _IN_MEMORY_SMS_WINDOW if phone else _IN_MEMORY_API_WINDOW
    max_requests = _IN_MEMORY_SMS_MAX if phone else _IN_MEMORY_API_MAX
    
    now = time.time()
    
    # Clean old entries
    _in_memory_rate_limits[key] = [
        t for t in _in_memory_rate_limits[key]
        if now - t < window
    ]
    
    if len(_in_memory_rate_limits[key]) >= max_requests:
        return False
    
    _in_memory_rate_limits[key].append(now)
    return True

async def check_rate_limit(request: Request, redis_client=None):
    """Primary rate limiter with fallback."""
    if redis_client:
        # Use Redis (primary)
        return await redis_rate_limit(request, redis_client)
    else:
        # Fallback to in-memory
        phone = request.headers.get("X-Phone")
        user_id = request.headers.get("X-User-Id")
        ip = request.client.host
        if not await fallback_rate_limit(phone=phone, user_id=user_id, ip=ip):
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
```

**Ограничения in-memory fallback:**
- Пер-process (при scale-up каждый pod имеет свой лимит — менее точный)
- Нет shared state между pod'ами
- Предотвращает abuse, но не гарантирует точный rate limit
- **Production:** Upgrade Redis to Sentinel/Cluster (MVP limitation)

### 7.5 Payment Idempotency (NEW v2)

> **Проблема:** Нет idempotency ключей. Double-click на кнопке оплаты создаст 2 платежа.
> **Решение:** `idempotency_key` UNIQUE constraint в payments таблице.

```python
@app.post("/api/v1/billing/payments")
async def create_payment(payment: PaymentRequest):
    # Генерируем idempotency_key если не передан
    idem_key = payment.idempotency_key or str(uuid.uuid4())
    
    # Проверяем дубликат
    existing = await db.execute(
        "SELECT id FROM payments WHERE idempotency_key = :key",
        {"key": idem_key}
    )
    if existing:
        return {"status": "already_created", "payment_id": existing.id}
    
    # Создаём платёж
    payment = await db.execute(
        "INSERT INTO payments (..., idempotency_key) VALUES (:data)",
        {"data": payment.model_dump() | {"idempotency_key": idem_key}}
    )
    return payment
```

### 7.6 Report Designer Resource Limits (NEW v2)

> **Проблема:** Нет resource limits на Report Designer pod. One DOCX generation может занять все CPU.
> **Решение:** Добавить CPU limits в deployment spec.

```yaml
# infrastructure/helm/autokulibin/templates/report/deployment.yaml
spec:
  template:
    spec:
      containers:
        - name: report-designer
          resources:
            requests:
              cpu: "250m"
              memory: "256Mi"
            limits:
              cpu: "500m"    # Max CPU на pod
              memory: "512Mi"
```

### 7.7 Migration Checklist

| Step | Action | Owner | Sprint |
|------|--------|-------|--------|
| 1 | Choose SMS provider | PM | 0 |
| 2 | Choose Payment provider | PM | 4 |
| 3 | Integration tests for SMS | Backend | 1 |
| 4 | Integration tests for Payment | Backend | 5 |
| 5 | GigaChat production endpoint | DevOps | 6 |
| 6 | OAuth configuration | Backend | 5 |
| 7 | End-to-end test with real services | QA | 6 |

---

## 7.8 Offline Cache Strategy (CF-07, v14; ред. v16.0 ADR-014)

> **Gap identified:** No offline cache strategy defined. Mobile (RN) клиент не может функционировать без сети; бэкенд-поддержка оффлайна — G-12 (PENDING).

### 7.8.1 Offline Data Tiers

| Entity | Cache | Invalidation | Storage (Mobile RN, ADR-014) | Sync |
|--------|-------|-------------|------------------------------|------|
| Cars | ✅ Full | On change | AsyncStorage / MMKV (RN) | Last-write-wins |
| Diagnosis List | ✅ Read-only | 24h TTL | AsyncStorage / MMKV | Last-write-wins |
| Diagnosis Detail | ✅ Read-only | 24h TTL | AsyncStorage / MMKV | Last-write-wins |
| Collections | ✅ Read-only | 1h TTL | AsyncStorage / MMKV | Last-write-wins |
| TechCard History | ✅ Read-only | 24h TTL | AsyncStorage / MMKV | Last-write-wins |
| Auth Tokens | ❌ Never в AsyncStorage | On logout | expo-secure-store (токены) | N/A |
| Diagnosis Requests | ❌ Never | N/A | Retry queue | WorkManager (Android) / OperationQueue (iOS) |
| Payment Data | ❌ Never | N/A | N/A | N/A |

### 7.8.2 Sync Strategy

```
Online → Fetch from API → Overwrite cached data
Offline  → Serve from cache → Show "last updated X ago" badge

Conflict resolution: Last-write-wins (timestamp-based)
Auth state: Never cached offline — always verify with backend
```

### 7.8.3 UI Indicators

| State | Indicator |
|-------|-----------|
| Online | Normal UI |
| Offline | Banner: "No connection — showing cached data" |
| Stale cache (>24h) | Badge: "Data may be outdated" |
| Cache invalid | Retry button with circular progress |

---

## 7.9 FastAPI Lifespan Spec (CF-27, v14)

> **Gap identified:** No startup/shutdown hooks defined for DB pools, Redis connections, SSE worker cleanup.

### 7.9.1 Lifespan Context Manager

```python
from contextlib import asynccontextmanager
from fastapi import FastAPI
import redis.asyncio as redis
from motor.motor_asyncio import AsyncIOMotorClient  # if needed
import logging

logger = logging.getLogger(__name__)

# Global app state
redis_client: redis.Redis | None = None
db_pool = None
sse_workers: set = set()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── Startup ─────────────────────────────────────────────
    logger.info("Starting up Autokulibin backend...")

    # 1. Initialize Redis connection
    global redis_client
    redis_client = redis.from_url(
        settings.REDIS_URL,
        encoding="utf-8",
        decode_responses=False,
        max_connections=50,
    )
    await redis_client.ping()
    logger.info("Redis connected")

    # 2. Initialize DB connection pool (SQLAlchemy async)
    from sqlalchemy.ext.asyncio import create_async_engine
    db_pool = create_async_engine(
        settings.DATABASE_URL,
        pool_size=20,
        max_overflow=30,
        pool_pre_ping=True,
        pool_recycle=3600,
    )
    logger.info("DB pool initialized")

    # 3. Start SSE background workers
    from .sse_workers import start_sse_workers, stop_sse_workers
    start_sse_workers()

    logger.info("Startup complete")
    yield

    # ── Shutdown ────────────────────────────────────────────
    logger.info("Shutting down...")

    # 1. Stop SSE workers (drain active streams)
    stop_sse_workers()

    # 2. Close Redis connection
    if redis_client:
        await redis_client.aclose()
        logger.info("Redis disconnected")

    # 3. Dispose DB pool
    if db_pool:
        await db_pool.dispose()
        logger.info("DB pool disposed")

    logger.info("Shutdown complete")

app = FastAPI(lifespan=lifespan)
```

### 7.9.2 Health Check Integration

The `/health/ready` endpoint (from System Architecture §5.4.3) uses the global state:

```python
@app.get("/health/ready")
async def health_ready():
    errors = []

    if not redis_client:
        errors.append("redis: not connected")
    else:
        try:
            await redis_client.ping()
        except Exception as e:
            errors.append(f"redis: {e}")

    if not db_pool:
        errors.append("db: pool not initialized")
    else:
        try:
            await db_pool.connect()
            await db_pool.dispose()
        except Exception as e:
            errors.append(f"db: {e}")

    if errors:
        from fastapi import HTTPException
        raise HTTPException(status_code=503, detail={"errors": errors})

    return {"status": "ready"}
```

---

## 7.10 Redis HA Migration Plan (CF-21, v14)

> **Current state (MVP):** Single Redis instance (StatefulSet, 1 replica). Graceful degradation on failure.
> **Target state (prod):** Redis Cluster with automatic failover.

### 7.10.1 Migration Path

| Phase | Architecture | Replicas | Failover | Implementation |
|-------|-------------|----------|----------|----------------|
| **MVP** | Single instance | 1 | Manual (Restic backup) | Current: `redis:7-alpine` StatefulSet |
| **Phase 1** | Sentinel | 3 nodes | Sentinel auto-failover (~30s) | Add Redis Sentinel + 2 replicas |
| **Phase 2** | Cluster | 6 nodes (3 shards × 2 replicas) | Cluster slot migration | Redis Cluster mode |

### 7.10.2 Phase 1: Sentinel Migration

```yaml
# infra/helm/autokulibin/templates/redis-sentinel/statefulset.yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: redis-sentinel
spec:
  serviceName: redis
  replicas: 3
  selector:
    matchLabels:
      app: redis-sentinel
  template:
    spec:
      containers:
        - name: redis
          image: redis:7-alpine
          command: ["redis-server", "--slaveof", "redis-master", "6379"]
          ports:
            - containerPort: 6379
        - name: sentinel
          image: redis:7-alpine
          command:
            - "redis-sentinel"
            - "/etc/redis/sentinel.conf"
          ports:
            - containerPort: 26379
          volumeMounts:
            - name: sentinel-config
              mountPath: /etc/redis
      initContainers:
        - name: init-sentinel
          image: redis:7-alpine
          command:
            - "sh"
            - "-c"
            - |
              cat > /data/sentinel.conf <<EOF
              sentinel monitor mymaster redis-master 6379 2
              sentinel failover-timeout mymaster 60000
              sentinel parallel-syncs mymaster 1
              sentinel down-after-milliseconds mymaster 5000
              EOF
          volumeMounts:
            - name: sentinel-config
              mountPath: /data
      volumes:
        - name: sentinel-config
          emptyDir: {}
```

**Backend code change for Sentinel:**
```python
# Before (direct Redis):
redis_client = redis.from_url(settings.REDIS_URL)

# After (Sentinel):
from redis.sentinel import Sentinel
sentinel = Sentinel(
    [("redis-sentinel-0", 26379), ("redis-sentinel-1", 26379), ("redis-sentinel-2", 26379)],
    socket_timeout=0.5,
)
master = sentinel.master_for("mymaster", socket_timeout=0.5)
```

### 7.10.3 Migration Execution Steps

1. Deploy Sentinel StatefulSet alongside current single Redis
2. Configure current Redis as master of Sentinel cluster
3. Update backend to connect via Sentinel (read/write)
4. Monitor for 72 hours
5. Add 2nd and 3rd Redis replicas as slaves
6. Test failover: `kubectl delete pod redis-master-0`
7. Verify Sentinel auto-promotes slave within 30s
8. Update Helm values for prod

**Rollback:** Switch backend Redis URL back to single instance URL.
| 4 | Integration tests for Payment | Backend | 5 |
| 5 | GigaChat production endpoint | DevOps | 6 |
| 6 | OAuth configuration | Backend | 5 |
| 7 | End-to-end test with real services | QA | 6 |

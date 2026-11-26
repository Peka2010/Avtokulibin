# Architecture Change Log — АвтоКулибин

**Дата:** 2026-10-21
**Версия:** 14.2 (v14.1 → v14.2)
**Автор:** Architect Agent (на основе Cross-Code-Review CCR-01)

---

## Содержание

1. [Резюме изменений](#1-резюме-изменений)
2. [Изменённые документы](#2-изменённые-документы)
3. [Детализация изменений по каждому документу](#3-детализация-изменений-по-каждому-документу)
4. [Миграционный план](#4-миграционный-план)
5. [Таблица трассировки находок → изменений](#5-таблица-трассировки-находок-→-изменений)

---

## 1. Резюме изменений

### Источники изменений

Cross-Code-Review (CCR-01, 2026-10-21) выявил **64 finding** (13 Critical + 20 High + 22 Medium + 9 Low). Из них **15 требуют архитектурных изменений**. 29 — локальные код-фиксы.

### Ключевые архитектурные сдвиги

| # | Область | Было | Стало | Severity |
|---|---------|------|-------|----------|
| 1 | **Payment Webhook HMAC** | Pydantic reconstruction (`model_dump_json()`) | Raw request body bytes | P0 |
| 2 | **Data Persistence Layer** | 5 in-memory dicts (mock-first) | Real DB queries via `DatabaseManager` | P1 |
| 3 | **Redis Client** | Sync `redis.Redis()` | Async `redis.asyncio.Redis()` | P0 |
| 4 | **Service Connection Pooling** | Per-call `DatabaseManager()` | DI-injected singleton | P1 |
| 5 | **Session Management** | Revoke ALL sessions on logout | Single-session revoke | P1 |
| 6 | **Mobile DI (Android)** | No DI (broken `@Inject`) | Hilt with modules | P0 |
| 7 | **Mobile JSON Serialization** | `toString()` (not JSON) | Moshi adapter | P0 |
| 8 | **Mobile CoreData Threading** | `newBackgroundContext()` for `mainContext` | `viewContext` for main | P1 |
| 9 | **Mobile Offline Sync Merge** | No merge to mainContext | `automaticallyMergesChangesFromParent` | P1 |
| 10 | **Mobile Room Migrations** | `fallbackToDestructiveMigration()` | Explicit migration paths | P3 |
| 11 | **Caching Layer** | `redis_kb_cache.py` stubbed | Wired to `rag_search` service | P1 |
| 12 | **Mobile Network Awareness** | Optimistic `isConnected = true` | Real Reachability (iOS) / NetworkCallback (Android) | P2 |
| 13 | **Mobile Data Flow** | Mock-only screens (Collections, Profile) | Real API wiring | P2 |

### Обновлённые документы

| Документ | Статус | Изменения |
|----------|--------|-----------|
| `01-API-Contract.yaml` | ✅ Обновлено | Payment webhook HMAC spec, request body serialization |
| `02-Data-Model.md` | ✅ Обновлено | Session management model, data persistence layer |
| `03-State-Machines.md` | ⚠️ Минимальные | Auth session lifecycle (single-session revoke) |
| `04-Integration-Specs.md` | ✅ Обновлено | HMAC pattern, Redis async, DI architecture, JSON serialization, caching layer |
| `05-System-Architecture.md` | ✅ Обновлено | Mobile Architecture Patterns (CoreData, Room, DI, Offline Sync, Network) |
| **НОВЫЙ** | **📄 Создан** | `07-Architecture-Change-Log-v14.2.md` (этот документ) |

---

## 2. Изменённые документы

### 01-API-Contract.yaml (OpenAPI 3.0.3)

**Изменения:**
- **Section: POST /billing/webhook** — HMAC verification spec изменён с `model_dump_json()` на raw body bytes
- **Section: Request Body Serialization** — добавлено требование к мобильным клиентам: JSON serialization через Moshi/Gson, не `toString()`

### 02-Data-Model.md (v3.1 → v14.2)

**Изменения:**
- **Section: auth_sessions** — добавлена секция "Session Management Model": single-session vs multi-device revoke
- **Section: Data Persistence Architecture** — добавлена новая секция о переходе от in-memory к DB persistence

### 03-State-Machines.md (v1.1 → v14.2)

**Изменения:**
- **Section: Auth Session Lifecycle** — обновлён переход logout: теперь не `all_sessions → revoked`, а `single_session → revoked`

### 04-Integration-Specs.md (v2.1 → v14.2)

**Изменения:**
- **Section: Payment Gateway — HMAC Verification** — паттерн изменён с Pydantic reconstruction на raw body bytes
- **Section: Redis Layer** — клиент заменён с sync на async
- **Section: Service Connection Pooling** — новая секция о DI-инжектинге DatabaseManager
- **Section: Mobile Architecture Patterns** — новая полная секция: Android DI (Hilt), iOS CoreData, JSON serialization, Offline Sync, Network Monitoring, Room Migrations

### 05-System-Architecture.md (v2.1 → v14.2)

**Изменения:**
- **Section: Mobile Architecture** — добавлена новая полная секция (CoreData, Room, DI, Offline Sync, Network)
- **Section: Caching Layer** — redis_kb_cache wiring spec

---

## 3. Детализация изменений по каждому документу

### 3.1 01-API-Contract.yaml

#### Изменение 1: Payment Webhook HMAC Verification

**Было (неверно):**
```yaml
/webhook:
  post:
    x-webhook-hmac:
      algorithm: HMAC-SHA256
      verification: "reconstruct from Pydantic model"
```

**Стало (верно):**
```yaml
/webhook:
  post:
    x-webhook-hmac:
      algorithm: HMAC-SHA256
      verification: "raw_request_body_bytes"
      description: |
        HMAC-верификация выполняется НАД RAW request body bytes,
        полученными через await request.body().
        НЕЛЬЗЯ использовать reconstructed JSON из Pydantic модели —
        порядок ключей, дополнительные поля, precision могут отличаться
        от того, что отправил gateway.
      security_note: "Без этой спецификации все вебхуки провайдера будут отвергаться."
```

**Root Cause:** TD-03, TD-13
**Severity:** P0 (блокирует обработку платежей)
**Migration:** Требует замены бэкенд-кода + обновления спецификации для payment gateway провайдера

#### Изменение 2: Request Body Serialization Requirement

**Добавлено в раздел "Mobile Client Contract Requirements":**
```yaml
mobile-serialization-requirements:
  android:
    json_library: "Moshi (squareup.moshi:moshi:1.15.1)"
    adapter_pattern: "moshi.adapter(T::class.java).toJson(data)"
    forbidden: "toString() — returns 'DataClass(a=1, b=2)', NOT valid JSON"
    example: |
      // WRONG: body.toString().toRequestBody()
      // CORRECT:
      val json = moshi.adapter(DiagnoseRequest::class.java).toJson(request)
      json.toRequestBody(mediaTypeJson)

  ios:
    json_library: "Foundation.JSONEncoder"
    pattern: "JSONEncoder().encode(data)"
    note: "iOS JSONEncoder уже корректен — проблемы нет"
```

**Root Cause:** TD-07
**Severity:** P0 (блокирует все POST/PUT запросы с Android)
**Migration:** Добавить Moshi dependency, создать adapter modules, заменить все `toString()` вызовы

### 3.2 02-Data-Model.md

#### Изменение 3: Session Management Model

**Добавлено в раздел auth_sessions:**
```markdown
### Session Management Model (v14.2)

> **v14.2 Update:** Session logout changed from "revoke all" to "single-session revoke".

#### Model: Single-Session Revoke

| Operation | Behavior | API Endpoint |
|-----------|----------|--------------|
| `POST /auth/logout` | Revokes only the current session (matching access token) | `DELETE FROM auth_sessions WHERE id = ?` |
| `POST /auth/logout-all` | Revokes ALL sessions for user (optional, user-initiated) | `UPDATE auth_sessions SET status='revoked' WHERE user_id = ?` |
| Server-initiated token revocation | Revokes ALL sessions (e.g., suspicious activity) | `UPDATE auth_sessions SET status='revoked' WHERE user_id = ? AND id != ?` |

#### Rationale

- **UX:** Logout с телефона не должен выходить из планшета
- **Security:** Server-side revocation (suspicious activity) — revoke all
- **User Control:** User can explicitly "logout from all devices"

#### Data Model Support

- `auth_sessions.id` — PK, используется для single-session revoke
- `auth_sessions.user_id` — FK, используется для global revoke
- `auth_sessions.status` — ENUM, обновляется при logout
```

**Root Cause:** TD-15
**Severity:** P1 (UX defect — logout отключает все устройства)

#### Изменение 4: Data Persistence Architecture

**Новая секция после раздела Alembic Migration Plan:**
```markdown
## Data Persistence Architecture (v14.2)

> **v14.2 Update:** All routers must use real database queries via `DatabaseManager`.
> In-memory data stores (mock-first during development) are NOT acceptable for production.

### Architecture Pattern

```
┌─────────────────────────────────────────────────┐
│                  API Router                      │
│  (parts.py, techcards.py, billing.py, etc.)     │
├─────────────────────────────────────────────────┤
│                  Service Layer                   │
│  (service methods with DB queries)              │
├─────────────────────────────────────────────────┤
│              DatabaseManager (singleton)         │
│  (asyncpg connection pool, DI-injected)         │
├─────────────────────────────────────────────────┤
│            PostgreSQL 15 (pgvector + pgcrypto)   │
└─────────────────────────────────────────────────┘
```

### Current State (v14.1 — INCORRECT)

| Router | Data Store | Production Ready? |
|--------|-----------|-------------------|
| `parts.py` | `_PARTS_DB` (dict, 3 items) | ❌ NO |
| `techcards.py` | `_TECHCARDS_DB` (dict, 2 items) | ❌ NO |
| `billing.py` | `_PAYMENTS_DB` (dict, 1 item) | ❌ NO |
| `collections.py` | `_COLLECTIONS_DB` (dict, 2 items) | ❌ NO |
| `kb_entries.py` | `_KB_DB` (dict, 3 items) | ❌ NO |

### Required State (v14.2)

| Router | Data Store | Implementation |
|--------|-----------|----------------|
| `parts.py` | `parts` table (m015) | `SELECT ... FROM parts WHERE ...` |
| `techcards.py` | `techcards` + `techcard_parts` tables | `SELECT ... FROM techcards JOIN techcard_parts ...` |
| `billing.py` | `payments` table (m007) | `SELECT ... FROM payments WHERE user_id = ...` |
| `collections.py` | `collections` + `collection_parts` tables (m005) | `SELECT ... FROM collections WHERE user_id = ...` |
| `kb_entries.py` | `kb_entries` table (m006) | `SELECT ... FROM kb_entries WHERE ...` |

### Migration Steps

1. **Phase 1:** Remove in-memory dicts, add `DatabaseManager` dependency to each router
2. **Phase 2:** Implement CRUD operations using `DatabaseManager.execute()`
3. **Phase 3:** Add integration tests (no more mock-first for these routers)
```

**Root Cause:** TD-14
**Severity:** P1 (data loss on every server restart)

### 3.3 03-State-Machines.md

#### Изменение 5: Auth Session Lifecycle

**Обновлённая таблица переходов для logout:**

**Было:**
| Состояние 1 | Переход | Состояние 2 | Триггер | Действие |
|-------------|---------|-------------|---------|----------|
| Active | → | Active (all revoking) | `POST /auth/logout` | `revoke_all_user_sessions(user_id)` |

**Стало:**
| Состояние 1 | Переход | Состояние 2 | Триггер | Действие |
|-------------|---------|-------------|---------|----------|
| Active | → | Active (one revoked) | `POST /auth/logout` | `UPDATE auth_sessions SET status='revoked' WHERE id = :session_id AND user_id = :user_id` |
| Active | → | Active (all revoked) | `POST /auth/logout-all` | `UPDATE auth_sessions SET status='revoked' WHERE user_id = :user_id` |
| Active | → | Active (all revoked) | Server security event | `UPDATE auth_sessions SET status='revoked' WHERE user_id = :user_id AND id != :current_session_id` |

**Root Cause:** TD-15
**Severity:** P1

### 3.4 04-Integration-Specs.md

#### Изменение 6: Payment Gateway — HMAC Verification

**Обновлённый паттерн верификации:**

**Было (неверно):**
```python
# INCORRECT: reconstructing from Pydantic model
payload_bytes = request_body.model_dump_json().encode("utf-8")
expected_hmac = hmac.new(SECRET, payload_bytes, hashlib.sha256).hexdigest()
```

**Стало (верно):**
```python
# CORRECT: verify against raw request body
raw_body = await request.body()  # bytes — exact bytes sent by gateway
signature = request.headers.get("X-Signature")
expected_hmac = hmac.new(SECRET.encode(), raw_body, hashlib.sha256).hexdigest()
if not hmac.compare_digest(signature, expected_hmac):
    raise HTTPException(status_code=401, detail="Invalid webhook signature")
# THEN parse the body
request_body: PaymentWebhookRequest = PaymentWebhookRequest(**json.loads(raw_body))
```

**Root Cause:** TD-03, TD-13
**Severity:** P0

#### Изменение 7: Redis Client — Async Architecture

**Обновлённый паттерн подключения:**

**Было (неверно):**
```python
# INCORRECT: sync client used with await
class RedisManager:
    def __init__(self):
        self._client = redis.Redis(...)  # sync client!
    
    async def rate_limit(self, key, window):
        lua_script = "..."
        result = await self._client.eval(lua_script, 1, key, str(window))
        # TypeError: can't await on sync Redis client
```

**Стало (верно):**
```python
# CORRECT: async client everywhere
import redis.asyncio as redis

class RedisManager:
    def __init__(self):
        self._client = redis.Redis(...)  # async client
    
    async def rate_limit(self, key, window):
        lua_script = "..."
        result = await self._client.eval(lua_script, 1, key, str(window))
        # Works correctly with async client
    
    async def close(self):
        await self._client.close()
```

**Root Cause:** TD-09
**Severity:** P0

#### Изменение 8: Service Connection Pooling

**Новая секция:**
```markdown
## Service Connection Pooling (v14.2)

> **v14.2 Update:** Database connections must be managed via DI-injected singleton,
> NOT created per-call.

### Anti-pattern (CURRENT — INCORRECT)

```python
async def rag_search(query: str, filters: dict):
    db = DatabaseManager()  # NEW connection per call!
    # Under load: N concurrent searches = N connections = pool exhausted
    results = await db.fetch("SELECT ... WHERE embedding <=> %s", [embedding])
```

### Correct Pattern (v14.2)

```python
class RagSearchService:
    def __init__(self, db: DatabaseManager):  # DI-injected
        self._db = db
    
    async def search(self, query: str, filters: dict):
        results = await self._db.fetch("SELECT ... WHERE embedding <=> %s", [embedding])
```

```python
# In app.py lifespan:
db_manager = DatabaseManager()  # Create ONCE
app.state.db_manager = db_manager
# DI container provides db_manager to all services

# In lifespan shutdown:
await db_manager.close()  # Proper cleanup
```

**Root Cause:** TD-11
**Severity:** P1

#### Изменение 9: Mobile Architecture Patterns

**Новая полная секция:**
```markdown
## Mobile Architecture Patterns (v14.2)

> **v14.2 Update:** Comprehensive mobile architecture specification covering DI,
> serialization, data persistence, offline sync, and network monitoring.

### 9.1 Android Dependency Injection

#### Architecture: Hilt (Dagger 2)

```
┌─────────────────────────────────────────────────┐
│                  App.kt (@HiltAndroidApp)        │
├─────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐              │
│  │ @Module     │  │ @Module     │              │
│  │ NetworkModule│  │ DatabaseModule│             │
│  │ @Provides   │  │ @Provides   │              │
│  │ ApiClient   │  │ AppDatabase │              │
│  └──────┬──────┘  └──────┬──────┘              │
│         └────────┬────────┘                     │
│                  ▼                               │
│  ┌─────────────────────────────┐               │
│  │  @Inject ViewModels         │               │
│  │  - LoginViewModel           │               │
│  │  - DiagnosisViewModel       │               │
│  │  - PartsViewModel           │               │
│  │  - TechCardViewModel        │               │
│  └─────────────────────────────┘               │
└─────────────────────────────────────────────────┘
```

**Required Modules:**
- `NetworkModule`: provides `@Singleton ApiClient`, `@Singleton TokenStore`
- `DatabaseModule`: provides `@Singleton AppDatabase`, `@Singleton OfflineRepository`
- `TokenModule`: provides `@Singleton TokenRefresher`

**Root Cause:** TD-06

### 9.2 JSON Serialization

#### Android: Moshi (REQUIRED)

```kotlin
// build.gradle.kts
implementation("com.squareup.moshi:moshi:1.15.1")
implementation("com.squareup.moshi:moshi-kotlin:1.15.1")

// ApiClient.kt
private val moshi = Moshi.Builder().build()

suspend fun <T> request(
    endpoint: String,
    method: String = "GET",
    body: Any? = null,
    deserializer: (String) -> T = { json -> 
        val adapter = moshi.adapter(typeToken.type)
        adapter.fromJson(json) as T
    }
): T {
    val requestBody = body?.let {
        val json = moshi.adapter(it::class.java).toJson(it)
        json.toRequestBody(mediaTypeJson)
    }
    // ... rest of request
}
```

**Root Cause:** TD-07

#### iOS: JSONEncoder (ALREADY CORRECT)

```swift
// iOS JSONEncoder is correctly implemented — no changes needed
let json = try JSONEncoder().encode(request)
```

### 9.3 iOS CoreData Architecture

#### Architecture: Correct Threading Model

```
┌─────────────────────────────────────────────────┐
│                  UI Layer (MainActor)            │
│  @MainActor ViewModels, SwiftUI Views           │
├─────────────────────────────────────────────────┤
│              viewContext (main queue)            │
│  container.viewContext — bound to .mainQueue    │
├─────────────────────────────────────────────────┤
│         backgroundContext (private queue)        │
│  container.newBackgroundContext() — for sync    │
└─────────────────────────────────────────────────┘
```

**Changes:**
```swift
// BEFORE (INCORRECT — TD-17):
private var mainContext: NSManagedObjectContext {
    container.newBackgroundContext()  // Creates background context!
}

// AFTER (CORRECT):
private var mainContext: NSManagedObjectContext {
    container.viewContext  // Main-queue bound context
}
```

**Root Cause:** TD-17, TD-18

### 9.4 Offline Sync Merge

**Change:**
```swift
// BEFORE (INCORRECT — TD-18):
// backgroundContext saves changes, mainContext doesn't see them

// AFTER (CORRECT):
private var mainContext: NSManagedObjectContext {
    let ctx = container.viewContext
    ctx.automaticallyMergesChangesFromParent = true  // SEE backgroundContext changes
    return ctx
}
```

**Root Cause:** TD-18

### 9.5 Network Monitoring

**Architecture:**
```kotlin
// Android — NetworkCallback
class NetworkMonitor @Inject constructor(context: Context) {
    private val connectivityManager = context.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
    private val networkCallback = object : ConnectivityManager.NetworkCallback() {
        override fun onAvailable(network: Network) { isConnected = true }
        override fun onLost(network: Network) { isConnected = false }
    }
    
    init {
        connectivityManager.registerDefaultNetworkCallback(networkCallback)
    }
}
```

```swift
// iOS — NWPathMonitor
class NetworkMonitor: Sendable {
    private let monitor = NWPathMonitor()
    var isConnected: Bool = false
    
    init() {
        monitor.pathUpdateHandler = { path in
            self.isConnected = path.usesInterfaceType(.wifi) || path.usesInterfaceType(.cellular)
        }
        monitor.start(queue: .global())
    }
}
```

**Root Cause:** TD-26

### 9.6 Room Migration Strategy

**Change:**
```kotlin
// BEFORE (INCORRECT — TD-37):
val db = Room.databaseBuilder(context, AppDatabase::class.java, "autokulibin")
    .fallbackToDestructiveMigration()  // WIPES ALL DATA on schema change!
    .build()

// AFTER (CORRECT):
val db = Room.databaseBuilder(context, AppDatabase::class.java, "autokulibin")
    .addMigrations(
        MIGRATION_1_2,  // defined migration from version 1 to 2
        MIGRATION_2_3,  // etc.
    )
    .build()

// Example migration:
private val MIGRATION_1_2 = object : Migration(1, 2) {
    override fun migrate(database: SupportSQLiteDatabase) {
        database.execSQL("ALTER TABLE cached_parts ADD COLUMN priceMax REAL DEFAULT 0")
    }
}
```

**Root Cause:** TD-37
```

**Root Causes:** TD-06, TD-07, TD-17, TD-18, TD-26, TD-37
**Severity:** P0-P3

#### Изменение 10: Caching Layer Architecture

**Обновлённый паттерн Redis KB Cache:**

**Было (stub):**
```python
class RedisKBCache:
    def _get_redis(self) -> Optional[redis.Redis]:
        raise RuntimeError("Redis not connected")  # Always fails!
    
    async def get_cached_search(self, key: str, redis_conn=None):
        redis_conn = self._get_redis()  # Always raises!
        if redis_conn is None:
            return None  # Always returns None
```

**Стало (correct):**
```python
class RedisKBCache:
    def __init__(self, redis_manager: RedisManager):  # DI-injected
        self._redis = redis_manager
    
    async def get_cached_search(self, key: str):
        try:
            cached = await self._redis.client.get(f"kb_search:{key}")
            if cached:
                return json.loads(cached)
        except redis.RedisError:
            pass  # Graceful degradation — no cache
        return None
    
    async def cache_search(self, key: str, result: list):
        try:
            await self._redis.client.setex(
                f"kb_search:{key}",
                1800,  # 30 min TTL
                json.dumps(result)
            )
        except redis.RedisError:
            pass  # Graceful degradation
```

**Root Cause:** TD-21
**Severity:** P1

### 3.5 05-System-Architecture.md

#### Изменение 11: Mobile Architecture Section

**Новая полная секция "10. Mobile Architecture" добавлена в конец документа:**

```markdown
## 10. Mobile Architecture

> **v14.2 Update:** Comprehensive mobile architecture specification.
> iOS and Android platforms have different architecture patterns
> but must maintain cross-platform parity (see DEVELOPMENT-PROTOCOL.md §1.4).

### 10.1 iOS Architecture

#### Tech Stack
| Layer | Technology | Notes |
|-------|-----------|-------|
| Language | Swift 5.9+ | Strict concurrency (Sendable, @MainActor) |
| UI | SwiftUI + NavigationStack | 5 tabs, deep link support |
| DI | Manual (Singleton + @StateObject) | No third-party DI framework |
| Persistence | Core Data | 5 entities with TTL-based caching |
| Networking | URLSession + Async/Await | TokenRefresher for 401 handling |
| Offline | BGAppRefreshTask + Reachability | NetworkExtension for real monitoring |

#### CoreData Architecture
- **mainContext** = `container.viewContext` (bound to .mainQueueConfinement)
- **backgroundContext** = `container.newBackgroundContext()` (for sync operations)
- **automaticallyMergesChangesFromParent** = `true` on mainContext (sees backgroundContext changes)
- **5 entities**: CachedCar (persistent), CachedDiagnosis (24h TTL), CachedPart (30min TTL), CachedTechCard (24h TTL), CachedCollection (1h TTL)
- **OfflineSync**: BGAppRefreshTask for periodic sync, connectivity-based triggering

#### Token Management
- **KeychainTokenStore**: Secure storage for access/refresh tokens
- **TokenRefresher**: `actor` with `NSLock` for race-condition-safe refresh
- **401 Handling**: Full token refresh → retry → clear tokens if revoked

#### JSON Serialization
- `JSONEncoder()` with `keyDecodingStrategy = .convertFromSnakeCase`
- All models: `Codable`, `Sendable`, `Hashable`

### 10.2 Android Architecture

#### Tech Stack
| Layer | Technology | Notes |
|-------|-----------|-------|
| Language | Kotlin 1.9+ | Coroutines + Flow |
| UI | Jetpack Compose | Material 3, design tokens |
| DI | Hilt (Dagger 2) | @HiltAndroidApp + modules |
| Persistence | Room DB | 5 entities with TTL |
| Networking | OkHttp (no Retrofit) | Moshi for JSON |
| Offline | WorkManager | Periodic sync every 15 min |

#### Architecture Layers
```
┌─────────────────────┐
│   Screens (Compose) │  — UI layer, StateFlow consumers
├─────────────────────┤
│   ViewModels        │  — @HiltViewModel, StateFlow state
├─────────────────────┤
│   Repository         │  — OfflineRepository (Room + API)
├─────────────────────┤
│   API Client         │  — OkHttp + Moshi + TokenRefresher
├─────────────────────┤
│   Database (Room)    │  — AppDatabase, 5 entities, DAOs
└─────────────────────┘
```

#### Room Architecture
- **AppDatabase**: version 2+, explicit migrations (NOT fallbackToDestructive)
- **5 entities**: CachedCar (persistent), CachedDiagnosis (24h TTL), CachedPart (30min TTL), CachedTechCard (24h TTL), CachedCollection (1h TTL)
- **DAOs**: 5 DAOs with insert, fetch, delete, purgeByTTL operations
- **OfflineRepository**: Unified CRUD wrapper with TTL-aware queries

#### Token Management
- **TokenStore**: Dependency-injected (Hilt module)
- **TokenRefresher**: `suspend fun` with Mutex synchronization
- **401 Handling**: Retry once with refreshed token → TokenRefreshError.TokenRevoked

#### JSON Serialization
- **Moshi**: `moshi.adapter(T::class.java).toJson(data)`
- **All models**: `@Serializable` + `@SerialName` annotations
- **Forbidden**: `toString()` on data classes

#### Network Monitoring
- **ConnectivityManager** + **NetworkCallback** — real network state
- **WorkManager**: Periodic sync every 15 min, network-dependent

### 10.3 Cross-Platform Parity Requirements

#### Must Match (per DEVELOPMENT-PROTOCOL.md §1.4)
| Aspect | iOS | Android | Notes |
|--------|-----|---------|-------|
| Design Tokens | AKColors, AKSpacing, AKTypography | AKColors, AKSpacing, AKTypography | Identical values |
| API Endpoints | Same `/api/v1/...` paths | Same `/api/v1/...` paths | Snake_case → camelCase |
| Pagination | Cursor-based | Cursor-based | Same cursor protocol |
| TTL Values | 30min parts, 24h diagnosis | 30min parts, 24h diagnosis | Identical |
| Token TTL | 2h access, 30d refresh | 2h access, 30d refresh | Identical |
| Deep Links | `autokulibin://` + Universal Links | `autokulibin://` + Intent | Same scheme |
| Error States | Skeleton/Error/Empty | Skeleton/Error/Empty | Same UX patterns |

#### Platform-Specific (Allowed Differences)
| Aspect | iOS | Android | Rationale |
|--------|-----|---------|-----------|
| DI Framework | Manual (Singleton + @StateObject) | Hilt | Platform conventions |
| Persistence | Core Data | Room | Platform conventions |
| Networking | URLSession | OkHttp | Platform conventions |
| Push Notifications | APNs (UserNotifications) | FCM (Firebase) | Platform conventions |
| Biometrics | LocalAuthentication (FaceID) | BiometricPrompt | Platform conventions |
| Deep Link URI | `autokulibin://path` | `autokulibin://path` + Intent filter | Platform conventions |

**Root Causes:** TD-06, TD-07, TD-17, TD-18, TD-26, TD-37
**Severity:** P0-P3

---

## 4. Миграционный план

### Phase 1: P0 Blockers (Sprint 5.0-01 through 5.0-08)

| # | Task | Architecture Doc Updated | Effort |
|---|------|-------------------------|--------|
| 1 | TD-03/TD-13: Fix HMAC raw body | 04-Integration-Specs.md §Payment | 1 day |
| 2 | TD-06: Initialize Hilt DI | 04-Integration-Specs.md §Mobile DI | 3 days |
| 3 | TD-07: Moshi JSON serialization | 04-Integration-Specs.md §Mobile | 2 days |
| 4 | TD-09: Switch to async Redis | 04-Integration-Specs.md §Redis | 1 day |

### Phase 2: P1 Issues (Sprint 5.0-09 through 5.2-06)

| # | Task | Architecture Doc Updated | Effort |
|---|------|-------------------------|--------|
| 5 | TD-14: In-memory → DB persistence | 02-Data-Model.md §Data Persistence | 5 days |
| 6 | TD-15: Single-session logout | 03-State-Machines.md, 02-Data-Model.md | 1 day |
| 7 | TD-11: DB connection pooling | 04-Integration-Specs.md §Connection Pooling | 2 days |
| 8 | TD-17/18: CoreData threading/merge | 05-System-Architecture.md §Mobile CoreData | 2 days |
| 9 | TD-21: Redis KB cache wiring | 04-Integration-Specs.md §Caching | 1 day |

### Phase 3: P2 Issues (Sprint 5.2-13 through 5.2-15)

| # | Task | Architecture Doc Updated | Effort |
|---|------|-------------------------|--------|
| 10 | TD-24/25: Mobile data flow wiring | 04-Integration-Specs.md §Mobile Data Flow | 3 days |
| 11 | TD-26: Real NetworkMonitor | 05-System-Architecture.md §Mobile Network | 2 days |

### Phase 4: P3 Issues (Sprint 5.2-17)

| # | Task | Architecture Doc Updated | Effort |
|---|------|-------------------------|--------|
| 12 | TD-37: Room migration paths | 05-System-Architecture.md §Mobile Room | 1 day |

**Total estimated effort for architectural changes:** ~24 days

---

## 5. Таблица трассировки находок → изменений

| Finding ID | Severity | Architecture Change | Affected Doc(s) |
|------------|----------|---------------------|-----------------|
| TD-03 | P0 | HMAC: Pydantic → raw body | 04-Integration-Specs.md |
| TD-06 | P0 | Android Hilt DI | 04-Integration-Specs.md, 05-System-Architecture.md |
| TD-07 | P0 | JSON: toString() → Moshi | 01-API-Contract.yaml, 04-Integration-Specs.md |
| TD-09 | P0 | Redis: sync → async | 04-Integration-Specs.md |
| TD-11 | P1 | DB: per-call → singleton pool | 04-Integration-Specs.md, 05-System-Architecture.md |
| TD-13 | P1 | HMAC: raw body (duplicate of TD-03) | 04-Integration-Specs.md |
| TD-14 | P1 | Persistence: in-memory → DB | 02-Data-Model.md |
| TD-15 | P1 | Session: revoke all → single | 03-State-Machines.md, 02-Data-Model.md |
| TD-17 | P1 | CoreData: backgroundContext → viewContext | 05-System-Architecture.md |
| TD-18 | P1 | Sync merge: add automaticallyMergesChangesFromParent | 05-System-Architecture.md |
| TD-21 | P1 | Cache: stub → wired via DI | 04-Integration-Specs.md |
| TD-24 | P2 | Mobile: mock → real API | 04-Integration-Specs.md |
| TD-25 | P2 | Mobile: local-only → API call | 04-Integration-Specs.md |
| TD-26 | P2 | Network: optimistic → real Monitor | 05-System-Architecture.md |
| TD-37 | P3 | Room: destructive → explicit migrations | 05-System-Architecture.md |

---

## Summary

| Metric | Value |
|--------|-------|
| **Total findings from CCR-01** | 64 |
| **Architectural changes required** | 15 |
| **Code fixes only** | 29 |
| **Duplicate/overlapping findings** | 10 (reduced to 15 unique architectural changes) |
| **Documents requiring updates** | 4 (01, 02, 03, 04, 05) + 1 new (07) |
| **New documents created** | 1 (this change log) |
| **Estimated effort** | ~24 days (across Sprint 5 + 5.2) |
| **Version** | v14.1 → v14.2 |

# Architecture Decision Records (ADR) — АвтоКулибин

**Дата создания:** 2026-09-29  
**Версия:** 1.0  
**Статус:** Active — обновляется по мере принятия решений  

---

## Как использовать ADR

Каждый ADR фиксирует:
1. **Контекст** — почему принято решение
2. **Решение** — что выбрано
3. **Последствия** — плюсы, минусы, риски

**Формат имени файла:** `ADR-NNN-short-title.md`

---

## Зафиксированные решения

### ADR-001: Mock-first AI Strategy

| Поле | Значение |
|------|----------|
| **ID** | ADR-001 |
| **Дата** | 2026-09-28 |
| **Статус** | ✅ Accepted |
| **Автор** | PM Agent |
| **Фаза** | Phase 0 |

**Контекст:** GigaChat production endpoint может быть недоступен до Sprint 6. Ожидание блокирует разработку.

**Решение:** Использовать mock-клиент для AI-запросов. Реальный GigaChat подключается только при blocking-триггерах.

**Триггеры подключения GigaChat:**
1. AI accuracy < порога (eval framework покажет)
2. Real latency > SLA (3s p95)
3. Real throughput не выдерживает
4. Пользователи жалуются на качество
5. Production readiness (Sprint 6)

**Экономия:** ~80% бюджета до Sprint 6 (~500K руб/мес)

**Файл:** [`04-Integration-Specs.md`](Fazy/1-Design/04-Integration-Specs.md) §7

---

### ADR-002: PostgreSQL + pgvector вместо отдельного Vector DB

| Поле | Значение |
|------|----------|
| **ID** | ADR-002 |
| **Дата** | 2026-09-28 |
| **Статус** | ✅ Accepted |
| **Автор** | Architect Agent |
| **Фаза** | Phase 1 |

**Контекст:** Выбор между отдельным vector DB (Pinecone, Weaviate) vs pgvector на PostgreSQL.

**Решение:** Использовать pgvector extension на PostgreSQL 15.

**Почему:**
- Упрощает инфраструктуру (один БД вместо двух)
-/pgvector mature (IVFFlat, HNSW индексы)
- Cost-effective (нет отдельного сервиса)
- RAG pipeline проще (один connection pool)

**Риски:**
-/pgvector не так масштабируем как специализированные решения
- При > 1M записей может потребоваться миграция

**Файл:** [`02-Data-Model.md`](Fazy/1-Design/02-Data-Model.md) §2.9

---

### ADR-003: pgcrypto для шифрования PII

| Поле | Значение |
|------|----------|
| **ID** | ADR-003 |
| **Дата** | 2026-09-28 |
| **Статус** | ✅ Accepted |
| **Автор** | Security Agent |
| **Фаза** | Phase 1 |

**Контекст:** 152-ФЗ требует шифрования персональных данных (телефон, VIN).

**Решение:** Использовать pgcrypto extension (AES-256) для шифрования phone и VIN на уровне БД.

**Реализация:**
- `users.phone_encrypted` — pgp_sym_encrypt(phone, key)
- `cars.vin_encrypted` — pgp_sym_encrypt(vin, key)
- Ключ хранится в K8s Secret (эфемерно), Vault migration Sprint 6+

**Почему pgcrypto:**
- OSS PG 15 extension
- Не требует отдельного сервиса шифрования
- Ключ passed as function parameter (работает с PgBouncer transaction pooling)

**Риски:**
-/pgcrypto производительность при высокой нагрузке
- Key management (Vault migration план)

**Файл:** [`02-Data-Model.md`](Fazy/1-Design/02-Data-Model.md) §2.1

---

### ADR-004: PgBouncer transaction pooling

| Поле | Значение |
|------|----------|
| **ID** | ADR-004 |
| **Дата** | 2026-09-28 |
| **Статус** | ✅ Accepted |
| **Автор** | Architect Agent |
| **Фаза** | Phase 1 |

**Контекст:** Backend pods (2+) × PG max_connections (100 default) → connection exhaustion.

**Решение:** PgBouncer в transaction pooling mode, 2 replicas, max 500 client connections.

**Конфигурация:**
- `pool_mode = transaction`
- `max_client_conn = 500`
- `default_pool_size = 25` per backend
- `reserve_pool_size = 5`

**Почему transaction mode:**
- Поддерживает Pgcrypto encrypt_pii(data, key) с параметром ключа
- session mode не работает с PgBouncer (session-level не сохраняется)

**Файл:** [`05-System-Architecture.md`](Fazy/1-Design/05-System-Architecture.md) §2.4

---

### ADR-005: Factory Pattern для AI клиентов

| Поле | Значение |
|------|----------|
| **ID** | ADR-005 |
| **Дата** | 2026-09-28 |
| **Статус** | ✅ Accepted |
| **Автор** | Backend Agent |
| **Фаза** | Phase 1 |

**Контекст:** Необходимость seamless переключения между mock и production AI клиентами.

**Решение:** Factory pattern с абстрактным интерфейсом `AIModel`.

```python
class AIModel(ABC):
    async def chat(self, system_prompt, user_query, **kwargs) -> ChatResponse
    async def embed(self, text) -> EmbeddingResponse
    async def chat_streaming(self, system_prompt, user_query) -> AsyncIterator[ChatChunk]

class GatewayFactory:
    @staticmethod
    def get_ai_model() -> AIModel:
        if settings.GATEWAY_MODE == "mock":
            return MockGigaChatClient()
        return GigaChatClient(endpoint=..., circuit_breaker=...)
```

**Плюсы:**
- Тестируемо (mock без API calls)
- Seamless switch (только settings менять)
- Типобезопасно (ABC интерфейс)

**Файл:** [`04-Integration-Specs.md`](Fazy/1-Design/04-Integration-Specs.md) §7.2

---

### ADR-006: State Machine DB Enforcement

| Поле | Значение |
|------|----------|
| **ID** | ADR-006 |
| **Дата** | 2026-09-29 |
| **Статус** | ✅ Accepted |
| **Автор** | Architect Agent |
| **Фаза** | Phase 1.4 |

**Контекст:** Consensus Fix List CF-13: application-level state transitions уязвимы к race conditions и direct DB manipulation.

**Решение:** DB-level CHECK constraints + triggers для валидации переходов.

**Реализация:**
- `trg_diagnosis_transition` — BEFORE UPDATE trigger с full state validation
- `techcard_status` ENUM type (не TEXT CHECK)
- `trg_techcard_on_diagnosis_confirmed` — auto-creation trigger

**Миграция:** M011 (diagnosis), M012 (techcard)

**Файл:** [`02-Data-Model.md`](Fazy/1-Design/02-Data-Model.md) §2.4, [`03-State-Machines.md`](Fazy/1-Design/03-State-Machines.md)

---

### ADR-007: TechCard Separate Lifecycle

| Поле | Значение |
|------|----------|
| **ID** | ADR-007 |
| **Дата** | 2026-09-29 |
| **Статус** | ✅ Accepted |
| **Автор** | Architect Agent |
| **Фаза** | Phase 1.4 |

**Контекст:** Consensus Fix List CF-15: Diagnosis confirmed conflated с TechCard creation. Нет явного trigger'а.

**Решение:** TechCard lifecycle полностью separate. Auto-creation trigger при `diagnosis.status = 'confirmed'`.

**Состояния TechCard:**
```
pending → generating → ready → downloaded/expired → archived
```

**Trigger:** `trg_techcard_on_diagnosis_confirmed` создаёт techcard со статусом `pending`.

**Файл:** [`02-Data-Model.md`](Fazy/1-Design/02-Data-Model.md) §2.5, [`03-State-Machines.md`](Fazy/1-Design/03-State-Machines.md)

---

### ADR-008: Redis Single Instance (MVP) → Sentinel (prod)

| Поле | Значение |
|------|----------|
| **ID** | ADR-008 |
| **Дата** | 2026-09-29 |
| **Статус** | ✅ Accepted |
| **Автор** | DevOps Agent |
| **Фаза** | Phase 1.4 |

**Контекст:** Consensus Fix List CF-21: Redis SPOF в MVP, нет failover strategy.

**Решение:** Поэтапная миграция.

**Фаза 1 (MVP):** Single Redis instance (StatefulSet, 1 replica). Graceful degradation (in-memory fallback).

**Фаза 2 (Phase 1):** Redis Sentinel (3 nodes, auto-failover ~30s).

**Фаза 3 (Production):** Redis Cluster (6 nodes, 3 shards × 2 replicas).

**Миграция план:** [`04-Integration-Specs.md`](Fazy/1-Design/04-Integration-Specs.md) §7.10

**Файл:** [`05-System-Architecture.md`](Fazy/1-Design/05-System-Architecture.md) §2.3.3

> **Редакция ADR-025 (2026-12-17, L3-17):** MVP-контур — **managed Redis cloud.ru** вместо самостоятельного StatefulSet; фазы Sentinel (3 узла) и Cluster (6 узлов) применяются **только в ветке VKS**, которую ADR-025 оставляет опцией роста. Деградация in-memory остаётся.

---

### ADR-009: Ingress TLS + cert-manager

| Поле | Значение |
|------|----------|
| **ID** | ADR-009 |
| **Дата** | 2026-09-29 |
| **Статус** | ✅ Accepted |
| **Автор** | DevOps Agent |
| **Фаза** | Phase 1.4 |

**Контекст:** Consensus Fix List CF-23: Ingress без TLS, без rate limiting, без security headers.

**Решение:** Навсегда TLS 1.2+ через cert-manager (Let's Encrypt / Sber CA).

**Конфигурация:**
- `ssl-protocols: "TLSv1.2 TLSv1.3"`
- `HSTS: true` (31536000s, includeSubDomains)
- `proxy-read-timeout: 300` (для SSE streaming)
- `limit-rps: 5` (rate limiting)

**Файл:** [`05-System-Architecture.md`](Fazy/1-Design/05-System-Architecture.md) §4.3

> **Редакция ADR-025 (2026-12-17, L3-17):** TLS 1.2+ и HSTS остаются обязательными, но носителем становится **сертификат платформы (Container Apps) / CDN для S3-статики**; `cert-manager` и Ingress-аннотации (`proxy-read-timeout`, `limit-rps`) применяются только в ветке VKS. Таймауты SSE (ADR-013) и rate limiting для PaaS-контура проверяются и настраиваются средствами платформы — обязательная проверка до первого деплоя (см. `infrastructure/DEPLOYMENT-ARCHITECTURE.md`, приложение 2).

---

### ADR-010: PG Provider per Environment

| Поле | Значение |
|------|----------|
| **ID** | ADR-010 |
| **Дата** | 2026-09-29 |
| **Статус** | ✅ Accepted |
| **Автор** | DevOps Agent |
| **Фаза** | Phase 1.4 |

**Контекст:** Consensus Fix List CF-22: PG Provider ambiguity. Нельзя использовать managed в dev.

**Решение:** Разные PG для разных сред.

| Environment | Provider | Reason |
|-------------|----------|--------|
| **dev** | Self-hosted (Helm chart) | Full control, pgvector/pgcrypto extensions, local testing |
| **ift** | YC Managed PostgreSQL | Closest to prod, automated backups |
| **prod** | YC Managed PostgreSQL + pgvector | High availability, auto-failover |

**Файл:** [`05-System-Architecture.md`](Fazy/1-Design/05-System-Architecture.md) §4.1

---

### ADR-011: Argon2id Flexible CHECK

| Поле | Значение |
|------|----------|
| **ID** | ADR-011 |
| **Дата** | 2026-09-29 |
| **Статус** | ✅ Accepted |
| **Автор** | Security Agent |
| **Фаза** | Phase 1.4 |

**Контекст:** Consensus Fix List CF-25: жёсткий CHECK constraint `LIKE '$argon2id$v=19$m=65536,t=3,p=1$%'` ломается при смене параметров.

**Решение:** Flexible prefix match.

```sql
CHECK (password_hash IS NULL OR password_hash LIKE '$argon2id$%')
```

**Почему:** Позволяет менять параметры (m, t, p) без DDL. Фактические параметры хранятся в metadata.

**Файл:** [`02-Data-Model.md`](Fazy/1-Design/02-Data-Model.md) §2.1

---

### ADR-012: Payment amount_snapshot

| Поле | Значение |
|------|----------|
| **ID** | ADR-012 |
| **Дата** | 2026-09-29 |
| **Статус** | ✅ Accepted |
| **Автор** | Backend Agent |
| **Фаза** | Phase 1.4 |

**Контекст:** Consensus Fix List CF-28: нет historical record payment amount. Нельзя восстановить сумму при reconciliation.

**Решение:** Добавить `amount_snapshot` column в payments.

```sql
amount_snapshot FLOAT8 NOT NULL CHECK (amount_snapshot > 0)
```

**Почему:** `amount` может измениться (после processing), `amount_snapshot` — immutable historical record.

**Файл:** [`02-Data-Model.md`](Fazy/1-Design/02-Data-Model.md) §2.11

---

### ADR-013: SSE Streaming Protocol

| Поле | Значение |
|------|----------|
| **ID** | ADR-013 |
| **Дата** | 2026-09-29 |
| **Статус** | ✅ Accepted |
| **Автор** | Backend Agent |
| **Фаза** | Phase 1.4 |

**Контекст:** Consensus Fix List CF-06: `/api/v1/diagnose/stream` endpoint без client spec, heartbeat, retry.

**Решение:** Полный SSE protocol spec.

**Спецификация:**
- Chunk types: `analyzing`, `clarifying`, `answer`, `complete`, `heartbeat`
- Heartbeat interval: 15s
- Client retry: exponential backoff 1-30s
- Backend timeout: 120s
- Ingress timeout: 300s (nginx)

**Мобильная маппинг:**
| SSE Type | UI State |
|----------|----------|
| `analyzing` (30%) | LD-05 Step 1: "Расшифровка проблемы" |
| `analyzing` (60%) | LD-05 Step 2: "Поиск по базе знаний" |
| `clarifying` | Screen-07: Clarifying questions |
| `complete` | Screen-08: Diagnosis result |

**Файл:** [`01-API-Contract.yaml`](Fazy/1-Design/01-API-Contract.yaml) SSEChunk, [`18-Architecture-v14-Consensus-Fixes.md`](Fazy/1-Design/18-Architecture-v14-Consensus-Fixes.md) §2

---

### ADR-014: React Native + Expo (Managed + EAS) вместо нативных стеков

| Поле | Значение |
|------|----------|
| **ID** | ADR-014 |
| **Дата** | 2026-12-12 |
| **Статус** | ✅ Accepted |
| **Автор** | Architect Agent + Human PO |
| **Фаза** | Phase 2 (Implementation) / Sprint 24 |

**Контекст:** команда работает на Windows; релизный контур iOS требует macOS/Xcode — блокеры сборки и публикации. Две нативные кодовые базы (Swift/SwiftUI + Kotlin/Compose) удваивают стоимость поддержки: налог конгруэнтности DEVELOPMENT-PROTOCOL §1.4.1 и двойной кросс-платформенный баг-тестинг §1.4.2, рост токенов на согласование изменений между платформами.

**Решение (PO 2026-12-12, L3-6/L3-7 в `80-escalation.md`):**
- Единая мобильная кодовая база: **React Native 0.7x + TypeScript**, **Expo Managed workflow**, навигация `expo-router`.
- **EAS Build** (облачные iOS-сборки — Mac не требуется), **EAS Submit** в App Store/Google Play; Android-сборка локально на Windows (эмулятор/устройство).
- Состояние/логика: хуки + ViewModel-паттерн из спецификаций; транспорт: существующий REST + SSE-парсер поверх `fetch` (**протокол ADR-013 не меняется**); API-контракт бэкенда не меняется.
- Секьюрити: токены в expo-secure-store; deep link — те же URI-schemes, реализация expo-linking.
- `src/mobile` (be0e0b7) → архив с тегом `mobile-native-final`; RN — трек-ветка `src/mobile-rn` (Sprint 24).
- Спецификации экранов: структура RULE-6 (4 файла) сохраняется; `ios/`, `android/` — **платформенные оверрайды RN** (safe area, жесты, push APNs/FCM, биометрия, keyboard, мин. версии ОС, EAS-настройки) — L3-8.
- Тестирование: Jest + @testing-library/react-native (coverage ≥80%, порог прежний), E2E Maestro (опция Detox).
- Роли (RULE-14): AGENT-IOs-006 / AGENT-ANDROID-007 → Retired; новая P0-роль RN-Frontend / **AGENT-RN-018**.

**Последствия:**
- (+) ёмкость мобильного трека −30–40%; конгруэнтность §1.4.1 автоматизирована (одна реализация); релизный контур iOS без Mac.
- (−) переписывание существующего нативного кода (`src/mobile` архив); vendor-lock Expo/EAS (детерминируется ADR-015); риск нативных модулей вне реестра Expo → политика: только expo-modules/реестр, кастом — через dev-client.
- (−) Rules/design артефакты синхронизируются волной плана Session 84 (зоны 2–8).

**Файлы:** `docs/why/react-native-mobile-stack.md`, `docs/why/spec-platform-files-rn.md`, `.gigacode/rules/00-project.md §Границы`, `.gigacode/rules/50-testing.md`, `DEVELOPMENT-PROTOCOL.md §1.4`

---

### ADR-015: Гибридная инфраструктура — cloud.ru (dev/stage/prod) + EAS (mobile CI) + GitVerse CI

| Поле | Значение |
|------|----------|
| **ID** | ADR-015 |
| **Дата** | 2026-12-12 |
| **Статус** | ✅ **Accepted условно** (решение Human PO 2026-12-17 по итогам проекта `G-39`): носитель конфигурации — `infrastructure/DEPLOYMENT-ARCHITECTURE.md` (§2–3, §7.1: один проект cloud.ru с логическим разделением, Container Apps + managed PG16/pgvector + managed Redis + S3/CDN, монорепо с CI по путям, облачные раннеры, S3 для артефактов). **Условие:** если машинная проверка не подтвердит приватный доступ Container Apps к подсети управляемых БД, включается фолбэк §7.2 (peer/шлюз или ВМ; временный публичный адрес — дефект P2 до prod) и решение пересматривается как новый L3-2. Прежние пометки: гейт 0.8; PO 2026-12-15 — стоимость аренды фиксирует только PO, вне задач агента |
| **Автор** | Architect Agent + SRE-Engineer (45) |
| **Фаза** | Phase 2 (Procurement P10) / Sprint 23–25 |

**Контекст:** GigaChat API остановлен 2026-11-30 (риск чекпоинта) — LLM нужен на cloud.ru; 152-ФЗ требует локализации ПДн в РФ; локальная Windows-машина не содержит тулчейнов и не может быть носителем стендов; мобильные сборки iOS требуют macOS (резолв ADR-014 → EAS). Ресурсы разнородны по целям: разработка, тестирование, прод.

**Решение (проектное, до утверждения PO):**
- **cloud.ru**: три среды backend/web — dev (PG16+pgvector, Redis, S3), stage/test (зеркало prod, анонимизированные данные, e2e-контур Playwright/Maestro/k6), prod (HA ADR-006/008, TLS ADR-009, мониторинг, бэкапы/DR); LLM-сервисы cloud.ru вместо GigaChat (ADR-005 factory позволяет подмену провайдера).
- **Expo EAS cloud**: единственная сборочно-публикационная среда мобильных артефактов (iOS/Android), секретов ПДн не содержит.
- **GitVerse**: git-hosting + CI backend/web (сборка → registry → deploy на cloud.ru).
- **Локальная Windows**: только dev-инструменты (Node, RN, Android emulator) + доступ к стендам по защищённому каналу.
- Единые реестры: `infrastructure/ENVIRONMENTS.md` (ресурсы × среды × владельцы × доступы), `infrastructure/INTEGRATIONS.md` (матрица стыков и секретов).

**Последствия:**
- Финансовые обязательства (аренда cloud.ru, EAS-тариф, аккаунты сторов) — только через L3-9/P10 Procurement; **учёт и фиксация бюджета — зона ответственности Human PO, агент сумм не записывает (решение 2026-12-15)**. Техническая часть перенесена в проект архитектуры `G-39`: топология сред, требования к self-hosted раннеру, сетевой контур, порядок запуска и откат.
- Vendor lock (cloud.ru, EAS) — риск в `05-Risk-Register.md`; сетевые стыки разнородных ресурсов — задачи G-30…G-34 (`20-scope.md`), трек в `30-planning.md`.
- CI backend/web не покрывает мобильные артефакты — канал мобильных артефактов замыкается на EAS.

**Файлы:** `ADR-014`, `docs/why/react-native-mobile-stack.md`, `infrastructure/ENVIRONMENTS.md`, `infrastructure/INTEGRATIONS.md`, `ENVIRONMENT-GUIDE.md`, `05-Risk-Register.md`, `docs/agent-queue/claimed/PLAN-G39-infra-arch.md`

> **Редакция L3-17 (2026-12-17):** топология детализирована проектом G-39 и утверждена в носителе `infrastructure/DEPLOYMENT-ARCHITECTURE.md` (APPROVED): Container Apps как контур исполнения (ADR-025), монорепо с CI-фильтрами по путям (ADR-024), артефакты CI в S3 (G-41), три проекта облака dev/stage/prod. Статус Proposed сохраняется до решения PO по зоне D (D1).

---

### ADR-016: IDE-независимый учёт токенов — слой адаптеров `logs/sources/`

| Поле | Значение |
|------|----------|
| **ID** | ADR-016 |
| **Дата** | 2026-12-12 |
| **Статус** | 🟢 Accepted (решение Human PO 2026-12-12: «нет кабинета, только клиенты»; реализация — TD-16, Sprint 23) |
| **Автор** | Process-Owner (90) + SRE-Engineer (45) |
| **Фаза** | Sprint 23 |

**Контекст:** инцидент B-BUG-55: единственный источник токенов `~/.gigacode/usage_record.jsonl` пишется только CLI-версией GigaCode; с 2026-12-04 работа ведётся в клиенте GIGAIDE, который потребление токенов не сохраняет нигде (проверено: agent-chats — только контекст последнего запроса; ai-change-events, OpenTelemetry meters, options/*.xml — LLM-полей нет). Личного кабинета/вендорского экспорта биллинга нет (решение PO 2026-12-12); браузер не участвует в работе с GigaCode → расширения неприменимы. Зависимость метрик от конкретного клиента/окна (RULE-13) недопустима.

**Решение:** учёт строится как **слой адаптеров**, независимый от IDE:
1. `logs/sources/` — каталог выходных файлов источников; каждый источник пишется своим механизмом, формат — JSON/CSV с обязательными полями `date, session_id, input_tokens, output_tokens, total_tokens, cached_tokens, method`.
2. `scripts/collect-usage.ps1` (вместо прямого чтения одного jsonl) — мержит все источники в `logs/token-consumption.csv`, колонка `method`:
   - `exact` — CLI `usage_record.jsonl` (адаптер уже существует);
   - `approx` — адаптер GIGAIDE: оценка по транскриптам `agent-chats/*.json` (объём сообщений + `lastTokenUsage.usedTokens` контекста; коэффициент калибруется по исторической паре CLI-сессия↔транскрипт 2026-12-02/04);
   - `billing` — ручной ввод сверки (если кабинет/выгрузка появятся позже — без смены архитектуры).
3. Метрики считаются раздельно: `M1-exact` и `M1-approx` (в отчётах approx помечается явно; RULE-9 — никаких выдуманных точных чисел); `C1` считается только по exact/billing.
4. RULE-13: инициализация сессии проверяет живость КАЖДОГО источника (коллектор выводит `SOURCE FROZEN` по каждому) — заморозка B-BUG-55-класса детектируется в тот же день.
5. Данные 2026-12-04…12-12 невосстановимы — в истории помечены N/A (data loss), фиксировано в `docs/why/metrics-pipeline-2026-12.md`.

**Отклонённые альтернативы:**
- **MITM-прокси** (перехват HTTPS API с exact-точностью, IDE-независимо) — отклонено PO: root-сертификат на рабочей машине, риск pinning, операционная сложность; может вернуться отдельным ADR при смене решения.
- **Браузерное расширение/userscript** — неприменимо: работа идёт через десктопный GIGAIDE, веб-кабинета потребления нет.
- **Запрос фичи вендору** (лог usage в GIGAIDE-плагине) — фоновая переписка, не план проекта.

**Последствия:** реализация — TD-16 (`70-techdebt.md`, 3 SP, Sprint 23): коллектор + адаптеры + тесты + раздельные M1-exact/approx в `TOKEN-METRICS.md`; калибровка approx требует пары «CLI-сессия ↔ её транскрипт» — первая возможна после включения CLI-лога ( repaired settings.json, 12.12); до калибровки approx — порядок величины, не биллинг.

---

### ADR-017: Единый trunk — спецификации в `main`

| Поле | Значение |
|------|----------|
| **ID** | ADR-017 |
| **Дата** | 2026-12-14 |
| **Статус** | 🟡 Accepted (решение Human PO от 2026-12-14; исполнение — этап E4 плана SDD v2) |
| **Автор** | Architect (00) + Process-Owner (90) |
| **Фаза** | Sprint 23–24 |

**Контекст:** RULE-6 объявляет `specs/` источником истины, но 46 файлов живут в отдельной трек-ветке `specs`: их правка требует отдельной команды PO (L3-8) и работы через `git worktree` (Session 87). При переходе к headless-агентам в CI и к режиму «локальная машина = зеркало» (ADR-020) две ветки с нормой означают двойную синхронизацию и плодят расхождения указателей: README (main) говорит «13 specs», `specs/INDEX.md` — «36 + 4 шаблона», Приложение D РЕГЛАМЕНТА — «37 specs».

**Решение:** содержимое `specs/` переносится в `main` одним коммитом (этап E4); ветка `specs` сохраняется как снапшот с тегами (`specs-pre-rn` и финальный снимок), но перестаёт быть носителем нормы; для спецификаций отменяется действие RULE-1 «правка чужой трек-ветки только по команде» (фиксируется записью L3-13); `open-spec.json` повышается до v1.2.0; правка спеков идёт общим PR-контуром с ревью Architect/Designer и гейтом `spec-validate`.

**Последствия:** упрощение CI и работы агентов (один чек-аут вместо двух); обязательный аудит висячих указателей (TD-19); откат — revert коммита E4 либо возврат к снапшоту ветки `specs`; исторические ссылки на `specs`-ветку в `docs/why/spec-platform-files-rn.md` и чекпоинте остаются корректными как описание факта.

---

### ADR-018: Рантайм агентов — IDE + headless CI на self-hosted раннерах cloud.ru

| Поле | Значение |
|------|----------|
| **ID** | ADR-018 |
| **Дата** | 2026-12-14 |
| **Статус** | 🟡 Accepted (решение PO: гибрид «IDE + headless»; реализация — этапы E2/E5) |
| **Автор** | SRE-Engineer (45) + Process-Owner (90) |
| **Фаза** | Sprint 23–25 |

**Контекст:** целевая модель PO — разработка и сопровождение максимально ИИ-агентами, человек только владелец продукта. Действующий контур не даёт этого: IDE-клиент не пишет учёт токенов (B-BUG-55, ADR-016), подтверждения правок и команд живут в настройках клиента (RULE-15.3, проверено 2026-12-14), а локальная Windows-машина по плану становится зеркалом (ADR-020). Альтернативы: реанимация python/LangGraph-прототипа (требует сервис + checkpointer + LLM-адаптер; GigaChat остановлен 2026-11-30; python локально отсутствует) и готовые агентские фреймворки (CrewAI/AutoGen/OpenHands — свой сервисный контур).

**Решение:** гибрид — интерактивные и ответственные решения остаются в IDE-агенте (планирование, ревью, правки правил, L3-точки, финализация), объёмная работа исполняется headless-джобами GitVerse Actions на self-hosted раннере в cloud.ru; регламент исполнения — `.gigacode/rules/13-runtime.md`, взаимодействия — `14-reglament.md`. Готовые агентские фреймворки отложены; возврат возможен отдельным ADR при ветвлении графа > 2 узлов.

**Последствия:** нужны G-36 (bootstrap раннера), TD-20 (секреты/доступы), `docs/agent-runs/` (отчётность), exact-учёт токенов из джоб (усиливает TD-16); риски: раннер как единая точка отказа (L2 при недоступности) и prompt-injection из внешних артефактов (митигации — §13.8).

> **Редакция ADR-025 / L3-17 (2026-12-17):** носителем headless-исполнения на старте становятся **облачные раннеры GitVerse** (`ubuntu-latest`: линт, тесты, Kaniko-сборка, EAS-оркестрация), поэтому **E5 и Z7 больше не блокированы G-36**. Self-hosted раннер в cloud.ru сохраняется как второй контур — для доступа внутрь VPC (приватные БД при интеграционных прогонах) и для `mirror-backup` (ADR-020); G-36 переквалифицирован из блокера в оптимизацию (`20-scope.md`).

---

### ADR-019: Реестр задач агентов в репозитории (`docs/agent-queue/`)

| Поле | Значение |
|------|----------|
| **ID** | ADR-019 |
| **Дата** | 2026-12-14 |
| **Статус** | 🟡 Accepted (реализация — G-35, этап E5) |
| **Автор** | Planner (30) + SRE-Engineer (45) |
| **Фаза** | Sprint 24 |

**Контекст:** GitVerse SaaS не даёт агенту создавать задачи: `issues_create` отвечает 403, Tasks 2.0 доступны только on-premise (`docs/why/mcp-gitverse.md`). Очередь задач при этом обязана быть трассируемой, версионируемой и проверяемой без внешнего трекера.

**Решение:** очередь живёт в git — `docs/agent-queue/{backlog,claimed,blocked,done}/{ID}.md` с frontmatter (`id`, `role`, `sp`, `priority`, `depends_on`, `spec`, `status`, `attempt`); захват задачи — коммит-лок через `scripts/queue-claim.ps1`; закрытие — перемещение в `done/` со ссылкой на коммит. Заполняет очередь только Planner; headless-агент задач не создаёт.

**Последствия:** конфликты параллельных claim разрешаются git-слиянием (вторая джоба отступает); метрика M12 (доля автономно закрытых задач) считается по `done/`; при смене платформы (план B — GitLab в cloud.ru) реестр мигрирует в issues без изменения правил.

---

### ADR-020: Локальная машина = зеркало; снапшоты вне git

| Поле | Значение |
|------|----------|
| **ID** | ADR-020 |
| **Дата** | 2026-12-14 |
| **Статус** | 🟡 Accepted (исполнение — этап E6, требует команды PO L3-12) |
| **Автор** | SRE-Engineer (45) + Process-Owner (90) |
| **Фаза** | Sprint 24–25 |

**Контекст:** RULE-5 требует резервных копий, и они коммитятся: в `backups/` 19 снапшот-каталогов с сотнями файлов, включая `.tmp_demo/*.png`, `__pycache__/*.pyc` и снапшоты `settings.json` (B-BUG-57). Это раздуывает клон для каждого агента и смешивает архив с нормой. По модели PO локальная машина остаётся только зеркалом, а разработка идёт на внешних ресурсах.

**Решение:** репозиторий на машине поддерживается как `git clone --mirror` + периодические `git bundle`; снапшоты чекпоинтов и архив — в S3 cloud.ru; `backups/` выводится из индекса (`git rm --cached`, история не переписывается), `.gitignore += backups/`; защита protected-файлов переносится с локального pre-commit хука (TD-17) на CI-гейт; финализация RULE-3 §3.1 выполняется через CI push с обязательным зеркалированием.

**Последствия:** исчезает привычка «рабочее дерево под рукой» — локальная правка возможна только как аварийный режим; нужна процедура восстановления из зеркала (`scripts/mirror-sync.ps1 -Restore`) и проверочные гейты (fsck, bundle verify, rev-list); старые коммиты с `backups/` остаются в истории, размер репозитория не уменьшается (осознанно, без force-операций).

---

### ADR-021: Статус легаси-мультиагентной команды 2026-09…11

| Поле | Значение |
|------|----------|
| **ID** | ADR-021 |
| **Дата** | 2026-12-14 |
| **Статус** | 🟢 Исполнено 2026-12-14 (перенос E1 `c06f5c2`; E7-подготовка и DaT в Session 88: archive-копии + `MANIFEST.csv`, гейт `verify-legacy-archive.ps1` 80/80, live-копии удалены) |
| **Автор** | Process-Owner (90) + Architect (00) |
| **Фаза** | Sprint 23–24 |

**Контекст:** `Multiagentnaya-komanda/` смешивает две сущности: исполняемый python-прототип продуктовой команды (12 агентов, LangGraph, Mock GigaChat) и нормативные документы (`REGLAMENT-RABOTY-KOMANDY.md` v2.0.0 со статусом «НОРМАТИВНЫЙ ДОКУМЕНТ», `PROFILI-AGENTOV-KOMANDY.md` v1.0.0). Документы описывают 12 агентов, фазы 0–4 и аппрув человека на каждом гейте, то есть конкурируют с действующими `.gigacode/rules/` (14 ролей v2.1, 6-шаговый цикл, RULE-15.1) и нарушают RULE-7; их указатели устарели (архивированный `GIGACODE.md`, Open-Spec v1.0.0, несуществующий `changes/CR-TEMPLATE.md`). Аналогично `ROLE-INSTRUCTIONS-v1.0.md`/`WORK-PROCESSES-v1.0.md` описывают найманную команду с FTE, а не модель «человек = только PO».

**Решение:** каталог получает статус reference-only. Содержательное: профили 001–012 и продуктовые агенты перенесены в `docs/agent-profiles/` (E1), механика статусов/Grade/SLA — в `13-runtime.md`, протокол конфликтов и регламент взаимодействия — в `14-reglament.md` и `80-escalation.md`, критерии фаз — в `30-planning.md` (E3); python-код — в `docs/archive/legacy/multiagentnaya-komanda/`. После сверки полноты по `docs/archive/reorg-2026-12/scope.md` live-копии удаляются (DaT), git-история и зеркало сохраняют содержимое.

**Последствия:** один центр нормы (RULE-7); GigaChat-специфика (`clients/gigachat*.py`, `GIGACHAT-API-STATUS.md`) остаётся как историческая справка для миграции LLM (ADR-015); риск «потеря деталей» митигируется архивом, тегом `pre-sdd-v2` и проверкой счётчиков перед удалением.

---

### ADR-022: Единый хаб навигации и машинный контроль указателей

| Поле | Значение |
|------|----------|
| **ID** | ADR-022 |
| **Дата** | 2026-12-15 |
| **Статус** | 🟢 Принято (решение Human PO 2026-12-15, трек SDD v2.1.0; зоны Z1–Z5 исполнены, Z6–Z8 в очереди) |
| **Автор** | Process-Owner (90) + Architect (00) |
| **Фаза** | Sprint 26–27 |

**Контекст:** ревизия 2026-12-15 (`docs/sessions/session-89.md`) показала, что навигация по информации размыта по шести носителям: RULE-7 (`.gigacode/rules/00-project.md`), `.gigacode/framework.md`, `README.md` и три корневых навигатора — `PROJECT-INDEX.md` (v1.1, 2026-11-13), `PROJECT-CONTEXT-HUB.md` (v1.2, 2026-10-22), `CROSS-REFERENCE.md` (v1.0, 2026-09-29). В них сосуществуют живые матрицы и десятки переехавших путей (`GIGACODE.md`, `DEV-CHECKPOINT.md`, ссылочный корневой чекпоинт вместо `PROJECT-CHECKPOINT.md`, `Мультиагентная-команда/`, каталоги исходных требований), ссылки на несуществующую ветку `track/development`, устаревшие счётчики («13 specs» против 36 + 4 шаблона), а `HUB` предписывал править файл, которого нет (конфликт с RULE-11). В самой норме RULE-7 содержала висячий указатель на невводимый месячный roadmap. Машинного контроля не было: `framework.md` §Проверка п.2 и `14-reglament.md` §14.5 ссылались на несуществующий скрипт. Нарушение RULE-7 (один источник нормы) было одновременно причиной и следствием расхождения.

**Решение:** (1) единственный хаб навигации — `NAVIGACIYA.md` в корне, отвечающий на «мне нужно X — куда смотреть» (9 разделов: старт/ярусы/частотность и роли/тематические матрицы/каталог/ветки/реестр переносов/чем проверяется/что не читать как норму); (2) карту «где живёт информация» продолжает давать **RULE-7** — хаб не источник нормы и обязан с ней сверяться; (3) целостность проверяется машиной: `scripts/audit-rules-pointers.ps1` (категории ok/planned/track/moved/shortref/external/dangling, флаги `-Hub`, `-Dup`, `-Baseline`, `-FailOnLiveDangling`) со снимком-журналом `docs/archive/reorg-2026-12/pointers-baseline-2026-12.md`; (4) блокирующий гейт `nav-audit` включается в `spec-validate` зоной Z7 после появления раннера (G-36); (5) уникальная ценность трёх навигаторов перенесена в хаб, после чего они выводятся из live в `docs/archive/legacy/navigators-2026-11/` зоной Z6 по отдельной команде PO (RULE-15.2) с гейтом полноты; (6) исторические live-документы не переписываются — они в allowlist валидатора как аудиторский след.

**Последствия:** ярус `autokulibin-sdd/process` → **2.1.0**; в `50-testing.md` добавлен гейт `nav-audit` (пороги покрытия и DoD не менялись); `dangling` в live-носителях сведён к 0 при `carrier-maps=1` (GATE exit 0, 2026-12-15); новые правки правил обязаны проходить проверку указателей, иначе регресс валит CI; `README.md` перестаёт дублировать состояние (оно только в `PROJECT-CHECKPOINT.md`, RULE-11); риск «хаб станет четвёртым дублем» митигируется гейтом `-Dup` и разделом «что не читать как норму». Откат — revert коммитов зон Z3/Z4 (`449b97c`, `b9505cc`); хаб и валидатор обратимы, перемещение файлов (Z6) — отдельный коммит с собственным откатом.

**Файлы:** `NAVIGACIYA.md`, `scripts/audit-rules-pointers.ps1`, `docs/archive/reorg-2026-12/pointers-baseline-2026-12.md`, `docs/why/unified-navigation-hub.md`, `.gigacode/rules/00-project.md` (RULE-7), `.gigacode/rules/50-testing.md`, `docs/agent-queue/done/PLAN-Z1…Z4`, план `.gigacode/plans/1797319661290-swift-lagoon.plan.md`

---

### ADR-023: Удалённое рабочее место в cloud.ru (JetBrains Gateway / Remote Development по SSH)

| Поле | Значение |
|------|----------|
| **ID** | ADR-023 |
| **Дата** | 2026-12-17 |
| **Статус** | ✅ Accepted (решение Human PO 2026-12-17, L3-18) · 🔴 **реализация заблокирована 18.12:** квоты проекта на ВМ равны нулю (диски — 0 ГБ, vCPU/RAM «исчерпаны» при пустом проекте), переключение Dedicated→Shared/Balanced закрыто **уровнем подписки**, заявка на увеличение отклонена support-ом → пересмотр носителя рабочего места по решению PO (`infrastructure/CLOUDRU-INVENTORY.md` §4) |
| **Автор** | Human PO + Architect (00) + SRE-Engineer (45) |
| **Фаза** | Sprint 25 (развёртывание — gap G-43) |

**Контекст:** локальная Windows-машина слабее по CPU и уже переведена в режим зеркала (ADR-020), но интерактивный агент GigaCode (плагин GIGAIDE) исполняется на ней: файлы, `git`, тулчейны, индексация и тесты едут локально, а между машиной, репозиторием GitVerse и агентом гоняется трафик. PO сформулировал цель 2026-12-17: разместить агента на сервере (cloud.ru или GitVerse — где представлены агентские исполнения), общаться с ним удалённо и использовать мощность удалённого стенда. Факт: GitVerse даёт только CI-джобы (headless), интерактивной рабочей среды там нет → единственный доступный вариант — ВМ в cloud.ru. Отклонённые альтернативы: (б) GigaCode CLI на ВМ — CLI отсутствует в PATH (проверено в L3-15), вариант снимается PO вместе с пробным стендом; (в) временная ВМ «только потестить без изменений в реестрах» — отклонено PO, чтобы не плодить незадокументированный контур.

**Решение:** IDE-бэкенд (и плагин GigaCode вместе с ним) исполняется на **постоянной dev-ВМ в cloud.ru**, ноутбук — тонкий клиент по SSH (JetBrains Gateway / Remote Development). На ВМ переезжают: рабочее дерево репозитория, `git`-операции, тулчейны по пинам `13-runtime.md` §13.9 (git, pwsh 7, Node LTS, Python 3.12), сборка/тесты, индексы и кэши, локальные секреты клиента. Схема имён хостов — `dev-ak-<что-то>.<домен>` (см. следствие по DNS: gap G-44), доступ — SSH-ключ + приватная подсеть с bastion или allowlist IP PO.

**Последствия:** (1) ADR-020 уточняется: локальная машина перестаёт быть даже носителем рабочего дерева — остаётся терминалом подключения и зеркалом резерва; (2) секреты (evo, `fm-api.key`, конфиг GigaCode, SSH-ключи) живут на ВМ — добавляются строки 14–15 в `infrastructure/SECRETS-REGISTRY.md`, `13-runtime.md` §13.8 п.2 сильнее; (3) ПДн — только РФ-контур cloud.ru (152-ФЗ), на ВМ ПДн не копируются из prod; (4) обязательный резерв состояния ВМ (иначе рабочая среда — единственная копия): `mirror-backup` (G-37) становится важнее, а не меньше; (5) неподтверждённые риски: работоспособность плагина GigaCode в remote-бэкенде и ведение учёта токенов (иначе B-BUG-55 повторяется в новом контуре) — снимаются первыми шагами G-43; (6) единый образ/пины совпадают с самохостed-раннером (G-36), поэтому следующий шаг после G-43 — раннер на той же сетевой границе; (7) стоимость и класс ВМ — зона PO (L3-9); (8) связанные разрывы: G-43 (рабочее место), G-44 (DNS и TLS для купленных, но неподключённых доменов `antropych.ru`, `antropych.online`).

**Файлы:** `infrastructure/DEPLOYMENT-ARCHITECTURE.md` (§2.1, §3 шаг 0), `infrastructure/ENVIRONMENTS.md`, `infrastructure/SECRETS-REGISTRY.md`, `.gigacode/rules/13-runtime.md` §13.9, `20-scope.md` (G-43, G-44), `80-escalation.md` (L3-18)

---

### ADR-024: Монорепо в `main` с CI-фильтрами по путям вместо трек-веток

| Поле | Значение |
|------|----------|
| **ID** | ADR-024 |
| **Дата** | 2026-12-17 |
| **Статус** | ✅ Accepted (решение Human PO L3-17) |
| **Автор** | Human PO + Architect (00) + SRE-Engineer (45) |
| **Фаза** | Sprint 25 (миграция — gap G-40) |

**Контекст:** норма RULE-1 держит код в трек-ветках (`src/backend`, `src/web`, будущая `src/mobile-rn`), норму спецификаций с E4 — в `main` (ADR-017). Практика показала цену схемы: worktree-контур породил B-BUG-58 (дефолтный путь скрипта указывал на удалённый worktree) и остановочную точку L3-14 (удаление worktree), RULE-1 требует отдельной команды PO на правку «чужой» ветки (L3-8), а мультиагентной команде нужен общий контекст: изменение API-контракта бэкенда должно быть видно RN- и Web-агенту в том же коммите. В `main` из кода фактически лежит только `src/backend/.env`, ветки не обновлялись с 2026-11-26.

**Решение:** единая рабочая ветка `main` со структурой `src/backend/`, `src/web/`, `src/mobile-rn/`, `deploy/`; пайплайны GitVerse фильтруются по `paths:` (конвейеры не мешают друг другу); ветвление `develop` → stage, `main` → prod с ручным одобрением прод-деплоя; трек-ветки после G-40 становятся снапшотами с тегами (тот же порядок, что применён к `specs` в ADR-017). Именование каталогов сохранено с префиксом `src/`, чтобы не переписывать protected-список RULE-5 и карту RULE-7.

**Последствия:** RULE-1 получает редакцию «scope по путям» (правка внесена, L3-17); отпадает необходимость в worktree-ритуалах и двойной синхронизации нормы; CI-конфиги `.gitverse/workflows/**` и `deploy/**` добавлены в protected; `.env` не индексируется, легаси `src/backend/.env` выводится из индекса задачей G-40 + гейт `secret-scan` (`50-testing.md`). Риск: большие дифы при переносе митигируется отдельным коммитом миграции и тегами-снапшотами веток; история веток не переписывается. Откат — revert коммита миграции, ветки остаются доступными.

**Файлы:** `infrastructure/DEPLOYMENT-ARCHITECTURE.md` §2.1–2.2, `.gigacode/rules/00-project.md` (RULE-1, RULE-5, RULE-7), `20-scope.md` (G-40), `50-testing.md` (§CI-гейты), `80-escalation.md` (L3-17)

---

### ADR-025: Container Apps как основной вычислительный контур MVP

| Поле | Значение |
|------|----------|
| **ID** | ADR-025 |
| **Дата** | 2026-12-17 |
| **Статус** | ✅ Accepted (решение Human PO L3-17) · ⚠️ 18.12: **опция роста VKS недоступна** на текущем уровне подписки (узлы VKS — это ВМ, квоты = 0); работоспособность PaaS-контура (Container Apps + managed PG/Redis) подтверждается тестовым созданием по команде PO |
| **Автор** | Human PO + SRE-Engineer (45) |
| **Фаза** | Sprint 25–26 (dev/stage), далее prod (G-33) |

**Контекст:** ADR-006/ADR-008/ADR-009 (2026-09-29) описывали развёртывание в терминах Kubernetes: StatefulSet и Sentinel/Cluster для Redis, Ingress + cert-manager для TLS. Проект архитектуры (G-39) показал, что в cloud.ru развёрнуто ничего (инвентарь 2026-12-16: ни ВМ, ни кластеров, ни БД), биллинг расходуется на serverless и БЯМ, а MVP-нагрузка не требует кластерной оркестрации. Плюс видение PO от 2026-12-17 прямо предполагает Container Apps, Artifact Registry и деплой-экшен облака, то есть управляемый PaaS-контур.

**Решение:** dev/stage/prod — три проекта cloud.ru; backend публикуется контейнером в **Container Apps** (порт из разрешённого платформой списка, образ из Artifact Registry, сборка Kaniko на CI-раннере); web — статика в **S3 + CDN**; **managed PostgreSQL 16 + pgvector** и **managed Redis** вместо самостоятельных StatefulSet/Sentinel; TLS — сертификат платформы/CDN. **VKS остаётся опцией роста** (Redis Cluster, сетевые политики, GPU) и не является путём MVP. Обязательные проверки до первого продакшн-деплоя: поведение длинных **SSE**-соединений (ADR-013) за лимитами платформы и идемпотентность платёжных вебхуков (SberPay sandbox на stage).

**Последствия:** ADR-008 и ADR-009 читаются с редакциями: фазы Sentinel/Cluster применяются только в ветке VKS, TLS-манифесты cert-manager заменяются сертификатором платформы (домены и DNS — по-прежнему отдельный шаг); HA (ADR-006 не затронут: это про state machine в БД) достигается репликами Container Apps и managed-БД с репликацией; `ENVIRONMENTS.md` обновляется на закрытии G-30/G-32/G-33; риск vendor lock на PaaS принимается осознанно, миграция на VKS описуема через те же образы в AR. Откат решения — возврат к формулировкам ADR-008/ADR-009 без правок кода, пока инфраструктура не создана.

**Файлы:** `infrastructure/DEPLOYMENT-ARCHITECTURE.md` §2.3–2.4, `infrastructure/ENVIRONMENTS.md`, ADR-005/ADR-008/ADR-009/ADR-013/ADR-015, `20-scope.md` (G-30…G-33, G-41)

---

## Как добавить новый ADR

1. Файл `ADR-NNN-short-title.md` создавать **не нужно** (конвенция зафиксирована в §Слои управления): запись ведётся секцией `### ADR-NNN: заголовок` в этом файле
2. Заполнить поля: ID, Дата, Статус, Автор, Фаза
3. Описать Context, Decision, Consequences (+ «Файлы»)
4. Добавить ссылку на relevant spec files
5. Обновить счётчик **Total ADRs** ниже и `docs/archive/checkpoint-history.md`
6. Rationale по гейту 90.2 — в `docs/why/` (правило и ADR не заменяют друг друга)

**Шаблоны:** скопировать секцию существующего ADR (например ADR-022) и изменить; отдельного файла шаблона в репозитории нет.

---

**Document version:** 1.6  
**Last updated:** 2026-12-17 (Session 91 продолжение — ADR-023 Accepted (удалённое рабочее место, решение PO L3-18); ранее в тот же день — ADR-024, ADR-025)  
**Total ADRs:** 25 записей (ADR-001…ADR-025)  
**Next review:** на закрытии G-39 (зона D) и на ретро трека SDD v2.1.0 (зона Z8)

# РЕЕСТР ОШИБОК И КОДОВ НЕИСПРАВНОСТЕЙ · АвтоКулибин

**Статус:** 🟡 ЖИВЫЙ ДОКУМЕНТ (обновляется после каждой рабочей сессии и по запросу чекпоинта)  
**Версия:** 1.0.0 | **Дата создания:** 2026-09-28  
**Ответственный за ведение:** Multi-Agent Team (Orchestrator + PM + QA)  
**Область применения:** Внутренняя команда разработки, CI/CD, DevOps, QA

---

## 1. Классификация типов ошибок

| Код | Тип | Описание |
|-----|-----|----------|
| `NET` | Сетевые / Связь | Таймауты, DNS, TLS, rate-limit, недоступность сервисов |
| `SYS` | Системные / Инфраструктура | OOM, healthcheck, pod crashes, ресурсные лимиты, K8s-события |
| `SYN` | Синтаксис / Код | Ошибки парсинга, коллизии в f-string, типизация, циклические импорты |
| `BLD` | Сборка / Деплой | Docker-билд, Helm-рендер, CI/CD pipeline, image pull |
| `AGT` | Агенты / Оркестрация | LangGraph state, edge missing, interrupt timeout, dependency cycle |
| `LLM` | LLM / Интеграция | Mock/prod client, token limit, 429, JSON parse error, empty response |
| `SEC` | Безопасность / Комплаенс | Hardcoded secrets, OWASP alert, 152-ФЗ violation, missing auth |
| `DB` | База данных / Хранилище | Alembic conflict, FK violation, connection pool, index build timeout |
| `QA` | Тестирование / Валидация | Coverage drop, OpenAPI mismatch, E2E timeout, assertion failure |

---

## 2. Реестр ошибок (таблица)

| Код | Тип | Название | Краткое описание | Статус | Связанные агенты/компоненты |
|-----|-----|----------|------------------|--------|---------------------------|
| `AK-ERR-SYN-001` | SYN | F-string brace collision | `{}` в f-string интерпретируется как пустое выражение | ✅ Выявлен | Все агенты с промптами в f-string |
| `AK-ERR-SYN-002` | SYN | Nested triple-quote break | `'''` внутри f-string ломает парсинг | ✅ Выявлен | PM, DB, Designer агенты |
| `AK-ERR-SYN-003` | SYN | LangGraph state type mismatch | Поле в TypedDict отсутствует или не соответствует `dict` возврату ноды | 🟡 Актуален | Все LangGraph агенты |
| `AK-ERR-LLM-001` | LLM | Mock client `is_error: True` | Эмулятор возвращает error вместо content | 🟡 Актуален | Любой агент, использующий `MockGigaChatClient` |
| `AK-ERR-LLM-002` | LLM | JSON decode failure | LLM вернул невалидный JSON для парсинга | 🟡 Актуален | PM, Architect, DB, QA |
| `AK-ERR-LLM-003` | LLM | Token limit / `max_tokens` exceeded | Response обрезан, нарушена структура JSON | 🟡 Актуален | Architect, Backend, DevOps |
| `AK-ERR-AGT-001` | AGT | Missing state edge | Узел не зарегистрирован в `graph.add_edge()` | ✅ Выявлен | Все агенты при настройке графа |
| `AK-ERR-AGT-002` | AGT | Dependency cycle in backlog | PM создал циклические зависимости задач | ✅ Выявлен | PM Orchestrator |
| `AK-ERR-NET-001` | NET | GigaChat API timeout/rate-limit | 429 Too Many Requests или 504 Gateway Timeout | 🟡 Ожидает prod | Backend, AI, Orchestrator |
| `AK-ERR-SYS-001` | SYS | K8s Pod CrashLoopBackOff | Liveness/Readiness probe не проходит | 🟡 Актуален | DevOps, Backend |
| `AK-ERR-SYS-002` | SYS | OOMKilled в под-е | Container превысил `memory limit` | 🟡 Актуален | Backend, AI |
| `AK-ERR-BLD-001` | BLD | Helm template render fail | Некорректный `_helpers.tpl` или missing value | 🟡 Актуален | DevOps |
| `AK-ERR-BLD-002` | BLD | GitHub Actions runner timeout | Job > 6h или нехватка RAM/CPU | 🟡 Актуален | CI/CD Pipeline |
| `AK-ERR-DB-001` | DB | Alembic downgrade conflict | Миграция не реверсируется, блокирует deploy | 🟡 Актуален | DB Agent, Backend |
| `AK-ERR-DB-002` | DB | pgvector index build timeout | `CREATE INDEX` > 300s на staging data | 🟡 Актуален | DB Agent |
| `AK-ERR-SEC-001` | SEC | Hardcoded secret in code | Пасспорт/ключ в коде или env | 🟡 Актуален | Security, Backend |
| `AK-ERR-SEC-002` | SEC | OWASP Critical/High alert | Найденная уязвимость блокирует merge | 🟡 Актуален | Security Agent |
| `AK-ERR-QA-001` | QA | OpenAPI spec validation fail | Контракт не проходит `openapi-spec-validator` | 🟡 Актуален | Architect, QA |
| `AK-ERR-QA-002` | QA | Coverage < 80% threshold | Pytest-cov падает ниже порога в CI | 🟡 Актуален | Backend, QA |

---

## 3. Детальные описания по категориям

### 3.1. Синтаксис / Код (`SYN`)

#### `AK-ERR-SYN-001` — F-string brace collision
- **Симптомы:** `SyntaxError: f-string: expecting a valid expression after '{'`
- **Причина:** `{}` или `{value}` в тексте промпта интерпретируется Python как часть f-string
- **Решение:** Экранировать: `{{}}` или вынести текст в константу вне f-string
- **Профилактика:** В промптах не использовать сырые `{}` без проверки на f-string контекст

#### `AK-ERR-SYN-002` — Nested triple-quote break
- **Симптомы:** `SyntaxError: invalid decimal literal` или `EOF in multi-line string`
- **Причина:** `'''` внутри `f"""..."""` разрывает строку
- **Решение:** Заменить на одинарные строки или использовать `str.format()` / f-string без вложенных `'''`
- **Профилактика:** Не вкладывать тройные кавычки в тройные

#### `AK-ERR-SYN-003` — LangGraph state type mismatch
- **Симптомы:** `KeyError` или `TypeError` при чтении поля из state в ноде
- **Причина:** Нода возвращает ключ, который не объявлен в `TypedDict State`
- **Решение:** Добавить поле в State или изменить возврат ноды на существующий ключ
- **Профилактика:** Все ключи из `node() -> dict` должны быть в `TypedDict`

---

### 3.2. LLM / Интеграция с GigaChat (`LLM`)

#### `AK-ERR-LLM-001` — Mock client `is_error: True`
- **Симптомы:** Агент завершает workflow с `quality_grade: FAILED` без содержательного output
- **Причина:** Mock эмулирует сбой (случайная задержка, превышение лимитов в тесте)
- **Решение:** Проверить логи mock, увеличить `mock_delay` или отключить случайные фэйлы в dev
- **Профилактика:** В production переключить `mock=False`, добавить graceful retry

#### `AK-ERR-LLM-002` — JSON decode failure
- **Симптомы:** `json.JSONDecodeError` при парсинге ответа LLM
- **Причина:** LLM вернул markdown-кодировку или текст вместо JSON
- **Решение:** Использовать `try/except JSONDecodeError`, добавлять fallback на `re.search(r'\{.*\}', content)`
- **Профилактика:** В промпте явно указывать `"Верни строго JSON без markdown-обёртки"`

#### `AK-ERR-LLM-003` — Token limit / `max_tokens` exceeded
- **Симптомы:** Response обрезан, нарушена структура (например, JSON не закрыт)
- **Причина:** `max_tokens` слишком мал для сложного запроса
- **Решение:** Увеличить `max_tokens` (4096→8192/16384), разбить промпт на этапы
- **Профилактика:** Оценивать объём output перед вызовом, использовать streaming для больших ответов

---

### 3.3. Агенты / Оркестрация (`AGT`)

#### `AK-ERR-AGT-001` — Missing state edge
- **Симптомы:** `GraphValidationError: Node X is not connected to any edge`
- **Причина:** Нода зарегистрирована через `add_node()`, но не соединена через `add_edge()`
- **Решение:** Добавить edge в `define_workflow()`, проверить последовательность
- **Профилактика:** После каждого изменения графа запускать `graph.get_graph_string()` или `app.compile()`

#### `AK-ERR-AGT-002` — Dependency cycle in backlog
- **Симптомы:** Топологическая сортировка падает, pipeline зависает
- **Причина:** PM назначил задачи, образующие цикл зависимостей
- **Решение:** Пересмотреть dependencies в backlog, убрать цикл, добавить `topological sort` в PM QG
- **Профилактика:** PM QG должен включать проверку циклов (DFS/BFS)

---

### 3.4. Сетевые / Связь (`NET`)

#### `AK-ERR-NET-001` — GigaChat API timeout/rate-limit
- **Симптомы:** `aiohttp.ClientConnectorError`, `TimeoutError`, `HTTP 429`
- **Причина:** Превышен RPM или сеть недоступна
- **Решение:** Настроить exponential backoff (`retry_base_delay`), увеличить `request_timeout`, кэшировать ответы
- **Профилактика:** Добавить circuit-breaker в `GigaChatClient`, мониторить rate-limit в Grafana

---

### 3.5. Системные / Инфраструктура (`SYS`)

#### `AK-ERR-SYS-001` — K8s Pod CrashLoopBackOff
- **Симптомы:** Под перезапускается каждые 10-30с, статус `CrashLoopBackOff`
- **Причина:** App падает при старте (не хватает env, port busy, init script fail)
- **Решение:** `kubectl logs`, проверить liveness/readiness probes, добавить `initialDelaySeconds`
- **Профилактика:** Стресс-тест контейнера локально перед push

#### `AK-ERR-SYS-002` — OOMKilled
- **Симптомы:** Pod killed с reason `OOMKilled`, events `killed by OOM`
- **Причина:** `resources.limits.memory` слишком мал для workload
- **Решение:** Увеличить limit (256Mi→512Mi/1Gi), добавить memory leak мониторинг
- **Профилактика:** Профилировать потребление в dev, добавить HPA + PDB

---

### 3.6. Сборка / Деплой (`BLD`)

#### `AK-ERR-BLD-001` — Helm template render fail
- **Симптомы:** `helm upgrade` падает с `template: ... undefined variable`
- **Причина:** Отсутствует значение в `values.yaml` или ошибка в `_helpers.tpl`
- **Решение:** `helm template . --debug`, проверить required values, добавить defaults
- **Профилактика:** `helm lint` в CI перед deploy

#### `AK-ERR-BLD-002` — GitHub Actions runner timeout
- **Симптомы:** Job killed после 6h, статус `timed-out`
- **Причина:** Тяжёлые тесты, сборка, отсутствие кэша
- **Решение:** Добавить `actions/cache`, разбить jobs, оптимизировать pip install
- **Профилактика:** Мониторить duration в workflow runs, алерт при > 2h

---

### 3.7. Безопасность / Комплаенс (`SEC`)

#### `AK-ERR-SEC-001` — Hardcoded secret in code
- **Симптомы:** `bandit` или `trivy` находит ключ/пароль в коде
- **Причина:** Секрет захардкожен или лежит в `.env` без `.gitignore`
- **Решение:** Вынести в Vault/KMS, добавить `pre-commit` hook `detect-secrets`
- **Профилактика:** CI-скан секретов, автоблокировка merge при critical

#### `AK-ERR-SEC-002` — OWASP Critical/High alert
- **Симптомы:** Security-отчёт блокирует pipeline, `quality_grade: FAILED`
- **Причина:** Уязвимость в коде (инъекция, broken auth, XSS)
- **Решение:** Apply remediation from Security agent, re-run scan
- **Профилактика:** Security review на Phase 1, SAST в CI

---

### 3.8. База данных / Хранилище (`DB`)

#### `AK-ERR-DB-001` — Alembic downgrade conflict
- **Симптомы:** `alembic downgrade` падает с `OperationalError` или `InvalidRequestError`
- **Причина:** Миграция не реверсируется (созданы данные, зависящие от структуры)
- **Решение:** Добавить safe downgrade, использовать `batch_alter_table` для PostgreSQL
- **Профилактика:** Тестировать миграции на staging data, делать reversible by design

#### `AK-ERR-DB-002` — pgvector index build timeout
- **Симптомы:** `CREATE INDEX ... USING ivfflat` > 300s, блокирует таблицу
- **Причина:** Большой объём данных, нехватка CPU/RAM
- **Решение:** Build index concurrently, увеличить `work_mem`, использовать staging data
- **Профилактика:** Offline index build в maintenance window, monitoring в Grafana

---

### 3.9. Тестирование / Валидация (`QA`)

#### `AK-ERR-QA-001` — OpenAPI spec validation fail
- **Симптомы:** `openapi-spec-validator` ругается на невалидный YAML/JSON
- **Причина:** Ломаящаяся структура контракта, missing required fields
- **Решение:** Исправить контракт, проверить в Swagger Editor
- **Профилактика:** `openapi-spec-validator` в CI на каждый PR

#### `AK-ERR-QA-002` — Coverage < 80% threshold
- **Симптомы:** `pytest-cov` падает с `ERROR: Coverage failure: total of X is below Y`
- **Причина:** Новые функции не покрыты тестами
- **Решение:** Добавить тесты, временно поднять threshold (не рекомендуется)
- **Профилактика:** `--cov-fail-under=80` в CI, code review требований к coverage

---

## 4. Протокол ведения реестра (Living Document Policy)

### 4.1. Правила добавления ошибок
1. **Источник:** Любой агент, разработчик, CI/CD, DevOps, QA при столкновении с непредвиденным состоянием
2. **Формат заявки:** 
   - `Код` (по генерации или согласованию)
   - `Тип` (из классификации)
   - `Название` (короткое, техническое)
   - `Описание` + `Симптомы` + `Root Cause` + `Resolution`
   - `Статус`: 🟡 Актуален / ✅ Выявлен и устранён / 🔴 Критический / ⏳ Ожидает решения
   - `Связанные компоненты` (агенты, сервисы, файлы)
3. **Проверка:** PM или Architekt валидирует дубликаты и приоритет
4. **Внесение:** Обновляется в этом документе, версия увеличивается при ≥3 изменениях или еженедельно

### 4.2. Обновление
- **После каждой сессии:** Новый выявленный error → добавляется
- **По запросу чекпоинта:** АктУализируются статусы, закрываются решённые, открываются новые
- **Версионирование:** `MAJOR.MINOR.PATCH` (MAJOR = классификация/структура, MINOR = новые ошибки, PATCH = статусы/решения)

### 4.3. Использование в workflow агентов
- Каждый агент при `Quality Grade: FAILED` должен проверять реестр на совпадение с известными кодами
- При совпадении → agent логирует `AK-ERR-{CODE}` и применяет pre-defined resolution
- При новом error → agent создаёт `conflict_escalation` с рекомендацией добавить в реестр
- DevOps/QA ежемесячно проводит `Error Review` → закрывает стабильные, повышает приоритет частых

---

## 5. История версий

| Версия | Дата | Изменения | Автор |
|--------|------|-----------|-------|
| 1.0.0 | 2026-09-28 | Первоначальный выпуск: 22 типовых ошибки, классификация по 9 типам, living doc policy | System / Multi-Agent Team |
| — | — | — | — |

---

**Этот документ является живым. Обновляется автоматически по итогам рабочих сессий и по запросу чекпоинта. Все изменения версионируются.**

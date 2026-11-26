# CHECKPOINT · АвтоКулибин · Мультиагентная система

**Дата обновления:** 2026-09-28  
**Версия:** 3.0.0  
**Статус:** ✅ Фундамент завершен, 12 агентов реализованы, инфраструктура настроена

---

## 1. Архитектура продукта

| Параметр | Значение |
|---|---|
| **Тип** | Мобильное AI-приложение (iOS + Android) для автосервиса |
| **Две команды агентов** | Внутренняя (разработка): 12 агентов · Продуктовая (пользовательская): 5 агентов |
| **Пирамида** | Фаза → Спринт → Задача |
| **Оркестратор** | LangGraph (StateGraph) |
| **Модель** | GigaChat (production SDK готов, сейчас Mock-клиент) |
| **Хранение** | PostgreSQL (база) + pgvector (знание) |
| **Инфраструктура** | Kubernetes (Helm), CI/CD (GitHub Actions) |

---

## 2. Внутренняя команда разработки (12 агентов)

### Реализованные агенты (✅ Код готов)

| # | Агент | Файл | Фаза | Граф | Статус |
|---|-------|------|------|------|--------|
| 1 | **PM** | `agents/pm_agent.py` | 0 (Analysis) | START → decompose_epic → quality_gate → {end/retry/fail} | ✅ |
| 2 | **Architect** | `agents/architect_agent.py` | 1 (Design) | START → design_api → design_data_model → quality_gate → {end/retry} | ✅ |
| 3 | **Security** | `agents/security_agent.py` | 1 (Design) | START → security_requirements → threat_model → vulnerability_scan → compliance_check → quality_gate → {end/retry} | ✅ |
| 4 | **Designer** | `agents/designer_agent.py` | 1 (Design) | START → user_flows → screen_specs → design_tokens → quality_gate → {end/retry} | ✅ |
| 5 | **Backend** | `agents/backend_agent.py` | 2 (Implementation) | START → implement_api → unit_tests → integration_tests → quality_gate → {end/retry} | ✅ |
| 6 | **DB** | `agents/db_agent.py` | 2 (Implementation) | START → design_schema → write_migrations → index_design → vector_schema → quality_gate → {end/retry} | ✅ |
| 7 | **iOS** | `agents/ios_agent.py` | 2 (Implementation) | START → implement_ui → networking → offline_support → quality_gate → {end/retry} | ✅ |
| 8 | **Android** | `agents/android_agent.py` | 2 (Implementation) | START → implement_ui → networking → offline_support → quality_gate → {end/retry} | ✅ |
| 9 | **DevOps** | `agents/devops_agent.py` | 2 (Implementation) | START → generate_helm_charts → generate_ci_cd → monitoring_setup → quality_gate → {end/retry} | ✅ |
| 10 | **AI** | `agents/ai_agent.py` | 3 (AI Integration) | START → design_diagnostic_prompt → design_knowledge_base → quality_gate → {end/retry} | ✅ |
| 11 | **QA** | `agents/qa_agent.py` | 4 (Validation) | START → generate_test_plan → generate_test_cases → write_api_tests → quality_gate → {end/retry} | ✅ |
| 12 | **BusTester** | `agents/bustester_agent.py` | 4 (Validation) | START → validate_requirements → generate_gherkin → acceptance_test → gap_analysis → quality_gate → {end/retry} | ✅ |

**Всего файлов агентов:** 14 `.py` (12 агентов + base_langgraph_agent.py + base_agent.py)

---

## 3. Типовой граф-паттерн (стандарт для всех агентов)

Все агенты следуют единой архитектуре:

```
START
  │
  ▼
[Node 1: Шаг 1 — основное действие]
  │  ──── Вход: данные из state ────
  │  ──── Действие: вызов LLM или логика ────
  │  ──── Выход: ключи в state (response.content, quality_grade, ...)
  │
  ▼
[Node 2: Шаг 2 — следующее действие]
  │  ──── Вход: данные из Node 1 + state ────
  │  ──── Действие: вызов LLM или логика ────
  │  ──── Выход: новые ключи в state ────
  │
  ▼
[... продолжение последовательных узлов ...]
  │
  ▼
[Node N: Quality Gate]
  │  ──── Вход: все предыдущие результаты из state ────
  │  ──── Проверки: критерии качества (не пустой, ≥ N элементов, ...) ────
  │
  ├── PASS → quality_grade: EXCELLENT/GOOD → END ✅
  ├── NEEDS_REVISION → quality_grade: NEEDS_REVISION → END (retry через orchestrator)
  └── FAIL → quality_grade: FAILED → END ❌
```

**Правила графа:**
1. Каждая нода — маленькая понятная `async def node_name(state: AgentState) -> dict`
2. Каждая нода возвращает `dict` с полями, которые LangGraph добавит в state
3. Quality Gate — синхронная функция `def quality_gate_node(state) -> dict`
4. Conditional router после QG: `route_after_quality_gate(state) -> str`
5. Каждый агент расширяет `BaseLangGraphAgent` и создаёт свой `TypedDict State`

---

## 4. Полный пайплайн-граф (Orchestrator)

Файл: `orchestrator/graph_builder.py`

```
START
  │
  ▼
[PM] Фаза 0: Analysis
  │  ─── decompose_epic → quality_gate
  │
  ▼
[Архитектор, Security, Designer] Фаза 1: Design (последовательно)
  │  architect → security → designer
  │
  ▼
[Backend, DB, iOS, Android, DevOps] Фаза 2: Implementation (последовательно)
  │  backend → db → ios → android → devops
  │
  ▼
[AI] Фаза 3: AI Integration
  │  design_diagnostic_prompt → design_knowledge_base → quality_gate
  │
  ▼
[QA, BusTester] Фаза 4: Validation (последовательно)
  │  qa → bustester
  │
  ▼
[Final Quality Gate] Проверяет все 11 фаз + все outputs
  │
  └── END ✅
```

**Зависимости между фазами:**
- Фаза 1 ждёт PM Quality Gate pass
- Фаза 2 ждёт Architect + Security + Designer Quality Gate pass
- Фаза 3 ждёт Backend + DB + iOS + Android + DevOps Quality Gate pass
- Фаза 4 ждёт AI Quality Gate pass

---

## 5. Инфраструктура

### Helm Chart
Путь: `infrastructure/helm/autokulibin/`

```
infrastructure/helm/autokulibin/
├── Chart.yaml                    # Зависимости: PostgreSQL, Redis
├── values.yaml                   # Default values
├── values-dev.yaml               # Dev environment
├── values-ift.yaml               # Integration Testing
├── values-prod.yaml              # Production (HPA, PDB, TLS)
└── templates/
    ├── _helpers.tpl              # Shared templates
    ├── deployment.yaml           # Deployment + health checks
    ├── service.yaml              # ClusterIP Service
    ├── ingress.yaml              # Ingress (nginx, TLS)
    ├── hpa.yaml                  # Horizontal Pod Autoscaler
    ├── pdb.yaml                  # Pod Disruption Budget
    ├── configmap.yaml            # Environment variables
    ├── serviceaccount.yaml       # Service Account
    └── networkpolicy.yaml        # NetworkPolicy (prod)
```

### CI/CD
Путь: `.github/workflows/ci-cd.yml`

```
Stage 1: CI (pull request)
  ├── lint (ruff, mypy)
  ├── test (pytest --cov≥80%)
  ├── security (bandit + trivy)
  └── openapi-spec-validator

Stage 2: Build & Push (main branch)
  ├── Docker build (multi-stage)
  └── Push to GHCR

Stage 3: CD — Deploy (workflow_dispatch / push to main)
  ├── deploy → dev (auto)
  ├── deploy → ift (manual)
  └── deploy → prod (manual + canary)
```

### Dockerfile
Путь: `Dockerfile` (multi-stage: builder → runtime, non-root user)

---

## 6. Клиенты LLM

### Mock (текущий — по умолчанию)
Файл: `clients/gigachat_mock.py`
- Эмулятор GigaChat API с детерминированными ответами
- Подсчёт токенов и стоимости
- Задержка сети (mock_delay + random)

### Production (готов, но не подключён)
Файл: `clients/gigachat_client.py`
- Retry, rate-limit, billing
- Требуется внутренний endpoint для подключения
- Переключатель: `mock=True` → `mock=False`

---

## 7. Нормативные документы

| Документ | Путь | Описание |
|----------|------|----------|
| **Профили агентов** | `PROFILI-AGENTOV-KOMANDY.md` | Детальные контракты 12 агентов (входы/выходы, QG, метрики) |
| **Регламент команды** | `REGLAMENT-RABOTY-KOMANDY.md` | Сценарии взаимодействия, должностные инструкции, протокол конфликтов |
| **Кодовые шаблоны** | `KODOVYE-SHABLONY.md` | LangGraph implementation patterns |
| **Архитектура команды** | `ARKHITEKTURA-KOMANDY.md` | Система мультиагентной команды |

---

## 8. Open Questions

| # | Вопрос | Статус | Решение |
|---|--------|--------|---------|
| 1 | GigaChat API — production endpoint | ⏳ Ожидает | Запросить внутренний endpoint |
| 2 | Модель: один GigaChat на всех / разные модели? | ✅ Решено | default_model, precision_model, fast_model |
| 3 | Хранение: PostgreSQL + Vector DB / один PostgreSQL? | ✅ Решено | PostgreSQL + pgvector |
| 4 | Когда добавлять агентов Community/Video/Voice? | ⏳ Ожидает | После стабильной работы MVP |

---

## 9. Следующие шаги

1. ✅ Состав команды (12 + 5 агентов)
2. ✅ Профили (P0/P1, QG, метрики)
3. ✅ Фреймворк — LangGraph
4. ✅ GigaChat API — mock реализован
5. ✅ LangGraph-шаблоны — BaseAgent, P0-агенты, pipeline, checkpointer
6. ✅ Полный пайплайн — 12 агентов + orchestrator
7. ✅ Инфраструктура — Helm charts + CI/CD + Dockerfile
8. ⬜ Подключить реальный GigaChat (запросить endpoint)
9. ⬜ Протестировать pipeline на «Диагностике» (mock)
10. ⬜ Продуктовая команда — 5 агентов (Diagnostician, PartsExpert, TechCard, LibsManager, Billing)

---

## 10. История изменений

| Дата | Версия | Изменения |
|------|--------|-----------|
| 2026-09-25 | 1.0.0 | Профили 12 агентов согласованы |
| 2026-09-28 | 2.0.0 | LangGraph-шаблоны: base_agent, pm_agent, architect_agent, ai_agent, pipeline, checkpointer |
| 2026-09-28 | 2.1.0 | Полный пайплайн — 12 агентов реализованы (PM, Architect, Security, Designer, Backend, DB, iOS, Android, DevOps, AI, QA, BusTester) |
| 2026-09-28 | 3.0.0 | Инфраструктура: Helm charts (dev/ift/prod), CI/CD (GitHub Actions), Dockerfile, .dockerignore |
| 2026-09-28 | 3.1.0 | Регламент работы команды: сценарии взаимодействия, должностные инструкции, протокол конфликтов, граф-паттерн |
| 2026-09-28 | 3.2.0 | Реестр кодов ошибок: 35 кодов, 9 типов, роли валидации подтверждены (Разработчик: 3, Тестировщик: 8, Системный администратор: 23) |
| — | — | — |

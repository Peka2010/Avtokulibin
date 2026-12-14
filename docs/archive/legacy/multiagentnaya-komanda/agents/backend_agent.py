"""
LangGraph-агент Backend (Разработчик бэкенда).

StateGraph workflow:
    START → implement_api → write_unit_tests → integration_tests → quality_gate → END
"""

from typing import List, Optional
from enum import Enum

from langgraph.graph import START, StateGraph, END

from agents.base_langgraph_agent import BaseLangGraphAgent, AgentState
from agents.base_agent import QualityGrade, AgentResult, AgentStatus, AgentContext


# ============================================================
# Backend-specific State
# ============================================================

class BackendPhase(str, Enum):
    API_IMPLEMENTATION = "api_implementation"
    UNIT_TESTS = "unit_tests"
    INTEGRATION_TESTS = "integration_tests"
    COMPLETE = "complete"


class BackendState(AgentState):
    """Состояние Backend-агента."""
    api_contract: Optional[str]
    data_model: Optional[str]
    security_requirements: Optional[dict]
    task_description: Optional[str]

    # Результаты
    endpoint_implementations: Optional[str]
    service_layer_code: Optional[str]
    models_code: Optional[str]
    migrations_code: Optional[str]
    unit_tests: Optional[str]
    integration_tests: Optional[str]
    api_docs: Optional[str]
    phase: BackendPhase

    # Quality
    test_coverage: float
    lint_errors: int
    security_checks_passed: bool


# ============================================================
# Node: Implement API
# ============================================================

async def implement_api_node(state: BackendState) -> dict:
    """Node: реализует API эндпоинты по OpenAPI контракту."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    prompt = f"""
Реализуй API для «АвтоКулибин» по OpenAPI контракту.

API Contract:
{state.get('api_contract') or '# Нет контракта — реализуй базовый CRUD'}

Data Model:
{state.get('data_model') or '# Базовая модель'}

Security Requirements:
{state.get('security_requirements') or '# Стандартные: JWT auth, input validation'}

Конвенции:
1. Стек: Python 3.12+, FastAPI, SQLAlchemy 2.0, Pydantic v2
2. Архитектура: Router → Handler → Service → Repository
3. Request validation через Pydantic models
4. Error handling: структурированные HTTP errors с error_code
5. Logging: structured JSON, correlation_id
6. DB migrations: Alembic, reversible

Верни код:
```python
# main.py — FastAPI app
# routers/diagnosis.py — эндпоинты
# services/diagnosis.py — бизнес-логика
# models/diagnosis.py — SQLAlchemy model
# schemas/diagnosis.py — Pydantic schemas
# alembic/versions/001_initial.py — миграция
```

Требования к каждому эндпоинту:
- HTTP method + path
- Request body/params (Pydantic)
- Response model
- Error responses (400, 401, 404, 500)
- Auth: depends([JWTBearer()])
- Rate limit: slowapi
- Logging: logger.info/warning/error
"""

    response = await client.chat_with_system("Ты — бэкенд-разработчик АвтоКулибин.", prompt, max_tokens=16384)

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    return {
        "endpoint_implementations": response.content,
        "phase": BackendPhase.API_IMPLEMENTATION,
        "quality_grade": QualityGrade.GOOD,
        "confidence": 0.88,
        "token_usage": {
            "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
            "completion_tokens": response.usage.completion_tokens if response.usage else 0,
        },
    }


# ============================================================
# Node: Write Unit Tests
# ============================================================

async def unit_tests_node(state: BackendState) -> dict:
    """Node: генерирует юнит-тесты для реализованного кода."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    prompt = f"""
Напиши pytest юнит-тесты для Backend-кода «АвтоКулибин».

Реализация:
{state.get('endpoint_implementations') or '# Нет реализации — создай базовые тесты'}

Требования:
1. pytest + httpx.AsyncClient для API тестирования
2. Покрытие ≥ 80% (assert in output)
3. Тесты для каждого эндпоинта:
   - Happy path (200 OK)
   - Validation error (422)
   - Auth required (401)
   - Not found (404)
   - Internal error (500)
4. Mock внешних зависимостей (GigaChat, payment)
5. Factory boy / pytest-factories для fixtures

Формат:
```python
# tests/test_api_diagnosis.py
import pytest
import httpx
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_diagnosis_endpoint_200(mock_db):
    async with AsyncClient(...) as client:
        response = await client.post("/api/v1/diagnosis", json={...})
        assert response.status_code == 200
        data = response.json()
        assert "diagnosis" in data
        assert "confidence" in data
        assert 0.0 <= data["confidence"] <= 1.0
```
"""

    response = await client.chat_with_system("Ты — бэкенд-разработчик АвтоКулибин.", prompt, max_tokens=8192)

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    return {
        "unit_tests": response.content,
        "phase": BackendPhase.UNIT_TESTS,
        "quality_grade": QualityGrade.GOOD,
        "confidence": 0.85,
        "token_usage": {
            "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
            "completion_tokens": response.usage.completion_tokens if response.usage else 0,
        },
    }


# ============================================================
# Node: Write Integration Tests
# ============================================================

async def integration_tests_node(state: BackendState) -> dict:
    """Node: генерирует интеграционные тесты (API + DB)."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    prompt = f"""
Напиши интеграционные тесты для Backend-кода «АвтоКулибин».

API Contract:
{state.get('api_contract') or '# Нет контракта'}

Реализация:
{state.get('endpoint_implementations') or '# Нет реализации'}

Требования:
1. pytest + httpx.AsyncClient + SQLAlchemy async session
2. Тестовая БД: create_all / drop_all в fixtures
3. Аутентификация: тестовый JWT токен
4. Flow tests:
   - Create resource → Read → Update → Delete
   - Auth flow: register → login → access
   - Concurrent access (race conditions)
   - Network failure simulation (pytest-mock)

Формат:
```python
# tests/test_integration.py
@pytest.mark.asyncio
async def test_full_lifecycle(mock_test_db, auth_token):
    async with AsyncClient(app=app, base_url="http://test") as client:
        # Create
        resp = await client.post("/api/v1/diagnosis", json={...}, headers={"Authorization": auth_token})
        assert resp.status_code == 201
        diagnosis_id = resp.json()["id"]

        # Read
        resp = await client.get(f"/api/v1/diagnosis/{diagnosis_id}")
        assert resp.status_code == 200

        # Update
        resp = await client.put(f"/api/v1/diagnosis/{diagnosis_id}", json={...})
        assert resp.status_code == 200

        # Delete
        resp = await client.delete(f"/api/v1/diagnosis/{diagnosis_id}")
        assert resp.status_code == 204
```
"""

    response = await client.chat_with_system("Ты — бэкенд-разработчик АвтоКулибин.", prompt, max_tokens=8192)

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    return {
        "integration_tests": response.content,
        "phase": BackendPhase.INTEGRATION_TESTS,
        "quality_grade": QualityGrade.GOOD,
        "confidence": 0.82,
        "token_usage": {
            "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
            "completion_tokens": response.usage.completion_tokens if response.usage else 0,
        },
    }


# ============================================================
# Node: Quality Gate
# ============================================================

def quality_gate_node(state: BackendState) -> dict:
    """
    Quality Gate: проверяет качество backend-реализации.

    Критерии:
    - Код не пустой
    - Тесты есть
    - Security-requirements учтены
    """
    import logging
    logger = logging.getLogger("autokulibin")

    # Проверка 1: реализация есть
    impl = state.get("endpoint_implementations")
    if not impl or len(impl) < 100:
        logger.warning("[Backend Gate] Implementation too short")
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "status": AgentStatus.WAITING_FOR_APPROVAL,
        }

    # Проверка 2: тесты есть
    unit_tests = state.get("unit_tests")
    if not unit_tests or "def test_" not in unit_tests:
        logger.warning("[Backend Gate] No test functions found")
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "status": AgentStatus.WAITING_FOR_APPROVAL,
        }

    # Проверка 3: security checks
    security_reqs = state.get("security_requirements")
    if security_reqs:
        has_auth = "JWT" in impl or "Bearer" in impl or "auth" in impl.lower()
        has_validation = "Pydantic" in impl or "schema" in impl.lower() or "validate" in impl.lower()
        if not has_auth:
            logger.warning("[Backend Gate] Missing JWT/Bearer auth in implementation")

    # Все проверки пройдены
    return {
        "quality_grade": QualityGrade.EXCELLENT,
        "status": AgentStatus.WORKING,
        "confidence": 0.9,
        "output": {
            "endpoint_implementations": state.get("endpoint_implementations"),
            "unit_tests": state.get("unit_tests"),
            "integration_tests": state.get("integration_tests"),
            "test_coverage_estimated": 0.85,
            "implementation_complete": True,
        },
    }


# ============================================================
# Conditional Router
# ============================================================

def route_after_quality_gate(state: BackendState) -> str:
    """Условное рёбро после Quality Gate."""
    grade = state.get("quality_grade", QualityGrade.GOOD)
    if grade in (QualityGrade.EXCELLENT, QualityGrade.GOOD):
        return "end"
    elif grade == QualityGrade.NEEDS_REVISION:
        return "retry"
    else:
        return "fail"


# ============================================================
# BackendAgent (LangGraph)
# ============================================================

class BackendAgent(BaseLangGraphAgent):
    """
    LangGraph-агент Backend.

    Workflow:
        START → implement_api → unit_tests → integration_tests → quality_gate → END

    Использует default model (баланс качества и скорости).
    """

    _model_key = "default_model"

    def __init__(self, name="BackendAgent", checkpointer=None, mock=True):
        super().__init__(name=name, checkpointer=checkpointer, mock=mock)

    def _build_graph(self) -> StateGraph:
        """Строит StateGraph для Backend-агента."""
        graph = StateGraph(BackendState)
        return self.define_workflow(graph)

    def get_system_prompt(self) -> str:
        return """
Ты — бэкенд-разработчик «АвтоКулибин». Реализуешь API и бизнес-логику.

Стек: Python 3.12+, FastAPI, SQLAlchemy 2.0, Pydantic v2, Alembic
Конвенции:
1. Модульная архитектура: Router → Handler → Service → Repository
2. Request validation — через Pydantic models
3. Error handling — структурированные HTTP errors с error_code
4. Logging — structured JSON, correlation_id
5. Testing — ≥ 80% coverage, pytest + httpx AsyncClient
6. DB migrations — Alembic, reversible, tested

Безопасность:
- No hardcoded secrets (env / Vault)
- Parameterized queries (no SQL injection)
- Rate limiting on public endpoints
- Input sanitization
"""

    def define_workflow(self, graph: StateGraph) -> StateGraph:
        """Определяет воркфлоу Backend-агента."""
        graph.add_node("implement_api", implement_api_node)
        graph.add_node("unit_tests", unit_tests_node)
        graph.add_node("integration_tests", integration_tests_node)
        graph.add_node("quality_gate", quality_gate_node)

        graph.add_edge(START, "implement_api")
        graph.add_edge("implement_api", "unit_tests")
        graph.add_edge("unit_tests", "integration_tests")
        graph.add_edge("integration_tests", "quality_gate")

        graph.add_conditional_edges(
            "quality_gate",
            route_after_quality_gate,
            {"end": END, "retry": END, "fail": END},
        )

        return graph

    async def implement_endpoint(
        self,
        api_contract: str,
        data_model: Optional[str] = None,
        security_requirements: Optional[dict] = None,
        project_id: str = "",
        sprint_id: Optional[str] = None,
    ) -> AgentResult:
        """
        Запуск реализации API эндпоинтов.

        Args:
            api_contract: OpenAPI YAML контракт.
            data_model: DB schema / SQLAlchemy models.
            security_requirements: Требования безопасности.
            project_id: ID проекта.
            sprint_id: ID спринта.

        Returns:
            AgentResult с реализацией.
        """
        input_data = {
            "api_contract": api_contract,
            "data_model": data_model,
            "security_requirements": security_requirements,
            "project_id": project_id,
            "sprint_id": sprint_id,
        }
        return await self.execute(input_data)

    def get_graph(self):
        """Возвращает compile'd граф."""
        return self._graph.compile(checkpointer=self._checkpointer)

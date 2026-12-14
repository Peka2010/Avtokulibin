"""
LangGraph-агент Architect (Архитектор).

StateGraph workflow:
    START → design_api → design_data_model → quality_gate → END

Human-in-the-loop на quality_gate для проверки API-контракта.
"""

from typing import List, Optional
from enum import Enum

from langgraph.graph import START, StateGraph, END

from agents.base_langgraph_agent import BaseLangGraphAgent, AgentState
from agents.base_agent import QualityGrade, AgentResult, AgentStatus, AgentContext


# ============================================================
# Architect-specific State
# ============================================================

class DesignPhase(str, Enum):
    API_DESIGN = "api_design"
    DATA_MODEL = "data_model"
    INTEGRATION = "integration"
    COMPLETE = "complete"


class ArchitectState(AgentState):
    """Состояние Architect-агента."""
    feature_description: str
    existing_api: Optional[List[str]]
    nfr_latency_ms: int
    nfr_availability: float

    # Результаты
    api_contract: Optional[str]
    data_model: Optional[str]
    integration_specs: Optional[List[dict]]
    design_phase: DesignPhase

    # Quality Gate
    openapi_valid: bool
    erd_coverage: float


# ============================================================
# Node: Design API
# ============================================================

async def design_api_node(state: ArchitectState) -> dict:
    """Node: проектирует API-контракт (OpenAPI 3.0 YAML)."""
    from clients.gigachat_mock import MockGigaChatClient
    
    client = MockGigaChatClient()
    
    prompt = f"""
Спроектируй API-контракт для фичи.

Feature: {state['feature_description']}
Existing endpoints: {state.get('existing_api') or 'Нет'}
Target latency p95: {state.get('nfr_latency_ms', 200)}ms
Target availability: {state.get('nfr_availability', 99.9)}%

Требования к контракту:
1. Определи все эндпоинты (GET, POST, PUT, DELETE)
2. Для каждого: request schema, response schema, error codes
3. Определи permissions (какая роль может вызывать)
4. Добавь idempotency для write-операций
5. Верни результат в формате OpenAPI 3.0 YAML fragment

Каждый эндпоинт должен иметь:
- path + method
- request body schema (JSON Schema)
- response schema (200, 400, 401, 404, 500)
- permissions (role-based)
- validation rules
"""

    response = await client.chat_with_system("Ты — архитектор АвтоКулибин.", prompt, max_tokens=8192)

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
            "output": None,
        }

    return {
        "api_contract": response.content,
        "design_phase": DesignPhase.API_DESIGN,
        "quality_grade": QualityGrade.GOOD,
        "confidence": 0.9,
        "token_usage": {
            "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
            "completion_tokens": response.usage.completion_tokens if response.usage else 0,
        },
    }


# ============================================================
# Node: Design Data Model
# ============================================================

async def design_data_model_node(state: ArchitectState) -> dict:
    """Node: проектирует модель данных (ERD + JSON Schema)."""
    from clients.gigachat_mock import MockGigaChatClient
    
    client = MockGigaChatClient()
    
    prompt = """
Спроектируй модель данных для системы «АвтоКулибин».

На основе API-контракта, определи:
1. Сущности: user, diagnosis, tech_card, parts_order, payment
2. Поля каждой сущности (тип, nullable, unique)
3. Индексы для часто используемых queries
4. Внешние ключи и cascade behavior
5. JSONB поля для гибких структур (например, diagnosis details)

Верни:
- Mermaid ER diagram
- JSON Schema для каждой сущности
"""

    response = await client.chat_with_system("Ты — архитектор АвтоКулибин.", prompt, max_tokens=4096)

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    return {
        "data_model": response.content,
        "design_phase": DesignPhase.DATA_MODEL,
        "quality_grade": QualityGrade.GOOD,
        "confidence": 0.88,
        "token_usage": {
            "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
            "completion_tokens": response.usage.completion_tokens if response.usage else 0,
        },
    }


# ============================================================
# Node: Quality Gate
# ============================================================

def quality_gate_node(state: ArchitectState) -> dict:
    """Quality Gate: проверяет качество дизайна."""
    # Проверка: API-контракт есть и не пустой
    api_contract = state.get("api_contract", "")
    if not api_contract or len(api_contract) < 50:
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "status": AgentStatus.WAITING_FOR_APPROVAL,
        }

    # Проверка: data_model есть
    data_model = state.get("data_model", "")
    if not data_model or len(data_model) < 50:
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "status": AgentStatus.WAITING_FOR_APPROVAL,
        }

    # Human-in-the-loop: аппрув архитектуры
    approval = {"approved": True, "comment": "Mock approval"}

    if not approval.get("approved", False):
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "status": AgentStatus.WAITING_FOR_APPROVAL,
        }

    return {
        "quality_grade": QualityGrade.EXCELLENT,
        "status": AgentStatus.WORKING,
        "confidence": 0.95,
        "output": {
            "api_contract": api_contract,
            "data_model": data_model,
        },
    }


# ============================================================
# Conditional Router
# ============================================================

def route_after_quality_gate(state: ArchitectState) -> str:
    """Условное рёбро после Quality Gate."""
    grade = state.get("quality_grade", QualityGrade.GOOD)
    if grade in (QualityGrade.EXCELLENT, QualityGrade.GOOD):
        return "end"
    else:
        return "retry"


# ============================================================
# ArchitectAgent (LangGraph)
# ============================================================

# Mock agent instance reference (not used in node functions)


class ArchitectAgent(BaseLangGraphAgent):
    """
    LangGraph-агент Architect.

    Workflow:
        START → design_api → design_data_model → quality_gate → END

    Использует precision модель (Architect требует высокой точности).
    """

    _model_key = "precision_model"  # Architect использует precision model

    def __init__(self, name="ArchitectAgent", checkpointer=None, mock=True):
        super().__init__(name=name, checkpointer=checkpointer, mock=mock)

    def _build_graph(self) -> StateGraph:
        """Строит StateGraph для Architect-агента."""
        graph = StateGraph(ArchitectState)
        return self.define_workflow(graph)

    def get_system_prompt(self) -> str:
        return """
Ты — архитектор «АвтоКулибин». Проектируешь стабильную систему.

Принципы:
1. API-first: каждый эндпоинт — через OpenAPI 3.0
2. Idempotency для write-операций
3. Retry/timeout/circuit-breaker для внешних интеграций
4. Single source of truth для каждой сущности
5. Используй Platform V DataSpace для data modeling
6. Документируй why, не только what

Запрещено:
- Не проектировать эндпоинт без схемы ошибок
- Не создавать связи без cascade behavior
- Не игнорировать security requirements
"""

    def define_workflow(self, graph: StateGraph) -> StateGraph:
        """Определяет воркфлоу Architect-агента."""
        graph.add_node("design_api", design_api_node)
        graph.add_node("design_data_model", design_data_model_node)
        graph.add_node("quality_gate", quality_gate_node)

        # Sequential: design → design → gate
        graph.add_edge(START, "design_api")
        graph.add_edge("design_api", "design_data_model")
        graph.add_edge("design_data_model", "quality_gate")

        # Conditional from quality_gate
        graph.add_conditional_edges(
            "quality_gate",
            route_after_quality_gate,
            {"end": END, "retry": END},  # retry → END (fallback)
        )

        return graph

    async def design_api(
        self,
        feature_description: str,
        existing_api: Optional[List[str]] = None,
        project_id: str = "",
        sprint_id: Optional[str] = None,
    ) -> AgentResult:
        """Запуск проектирования API и data-модели."""
        input_data = {
            "feature_description": feature_description,
            "existing_api": existing_api,
            "nfr_latency_ms": 200,
            "nfr_availability": 99.9,
            "project_id": project_id,
            "sprint_id": sprint_id,
        }
        return await self.execute(input_data)

"""
LangGraph-агент iOS (Разработчик iOS).

StateGraph workflow:
    START -> implement_ui -> implement_networking -> offline_support -> quality_gate -> END
"""

from typing import List, Optional
from enum import Enum

from langgraph.graph import START, StateGraph, END

from agents.base_langgraph_agent import BaseLangGraphAgent, AgentState
from agents.base_agent import QualityGrade, AgentResult, AgentStatus, AgentContext


# ============================================================
# iOS-specific State
# ============================================================

class iOSPhase(str, Enum):
    UI_IMPLEMENTATION = "ui_implementation"
    NETWORKING = "networking"
    OFFLINE_SUPPORT = "offline_support"
    COMPLETE = "complete"


class iOSState(AgentState):
    """Состояние iOS-агента."""
    design_specs: Optional[str]
    api_contract: Optional[str]

    # Результаты
    swift_code: Optional[str]
    ui_tests: Optional[str]
    asset_catalog: Optional[str]
    phase: iOSPhase

    # Quality
    ui_parity: bool
    api_integration_complete: bool
    app_store_compliant: bool


# ============================================================
# Node: Implement UI
# ============================================================

async def implement_ui_node(state: iOSState) -> dict:
    """Node: реализует UI экраны на SwiftUI."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    feature = state.get("feature_description", "AI-диагностика")
    segments = ", ".join(state.get("user_segments", ["с ЛК", "без ЛК"]))
    platforms = ", ".join(state.get("platforms", ["iOS", "Android"]))

    prompt = (
        "Спроектируй UI для AutoKulibin на SwiftUI.\n\n"
        f"Feature: {feature}\n"
        f"Segments: {segments}\n"
        f"Platforms: {platforms}\n\n"
        "Требования:\n"
        "1. Swift 5.9+, SwiftUI, async/await\n"
        "2. Min iOS 16+\n"
        "3. Architecture: View -> ViewModel -> Service\n"
        "4. AI-chat UI: streaming, typing indicator, error retry\n\n"
        "Экраны MVP:\n"
        "1. WelcomeScreen — выбор сегмента\n"
        "2. ChatScreen — AI-chat\n"
        "3. DiagnosisScreen — результат\n"
        "4. TechCardScreen — техкарта\n"
        "5. BillingScreen — оплата\n"
        "6. ProfileScreen — профиль\n\n"
        "Верни код каждого экрана с struct, body, и основные компоненты."
    )

    response = await client.chat_with_system(
        "Ты — iOS-разработчик AutoKulibin.", prompt, max_tokens=16384
    )

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    return {
        "swift_code": response.content,
        "phase": iOSPhase.UI_IMPLEMENTATION,
        "quality_grade": QualityGrade.GOOD,
        "confidence": 0.88,
        "token_usage": {
            "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
            "completion_tokens": response.usage.completion_tokens if response.usage else 0,
        },
    }


# ============================================================
# Node: Implement Networking
# ============================================================

async def networking_node(state: iOSState) -> dict:
    """Node: реализует network layer (URLSession + Codable)."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    prompt = (
        "Реализуй network layer для AutoKulibin на Swift.\n\n"
        "Требования:\n"
        "1. URLSession + Codable\n"
        "2. Retry with exponential backoff\n"
        "3. JWT auth token management\n"
        "4. SSE streaming for AI-chat\n"
        "5. Error handling: API errors to Swift enums\n"
        "6. Caching: in-memory + disk\n\n"
        "Верни код: APIClient, endpoints, streaming handler."
    )

    response = await client.chat_with_system(
        "Ты — iOS-разработчик AutoKulibin.", prompt, max_tokens=8192
    )

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    existing = state.get("swift_code", "")
    return {
        "swift_code": existing + "\n\n// === Network Layer ===\n\n" + response.content,
        "phase": iOSPhase.NETWORKING,
        "quality_grade": QualityGrade.GOOD,
        "confidence": 0.85,
        "api_integration_complete": True,
        "token_usage": {
            "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
            "completion_tokens": response.usage.completion_tokens if response.usage else 0,
        },
    }


# ============================================================
# Node: Offline Support
# ============================================================

async def offline_support_node(state: iOSState) -> dict:
    """Node: реализует offline support (Core Data)."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    prompt = (
        "Реализуй offline support для AutoKulibin на Swift.\n\n"
        "Требования:\n"
        "1. Core Data for caching: diagnoses, tech_cards, parts\n"
        "2. Background sync: pending queue when offline\n"
        "3. Conflict resolution: last-write-wins\n"
        "4. Cache eviction: LRU, max 50MB\n\n"
        "Верни код: CoreData models, OfflineCache service, sync manager."
    )

    response = await client.chat_with_system(
        "Ты — iOS-разработчик AutoKulibin.", prompt, max_tokens=8192
    )

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    existing = state.get("swift_code", "")
    return {
        "swift_code": existing + "\n\n// === Offline Support ===\n\n" + response.content,
        "phase": iOSPhase.OFFLINE_SUPPORT,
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

def quality_gate_node(state: iOSState) -> dict:
    """Quality Gate: проверяет качество iOS-реализации."""
    import logging
    logger = logging.getLogger("autokulibin")

    swift_code = state.get("swift_code") or ""

    if not swift_code or len(swift_code) < 100:
        logger.warning("[iOS Gate] Swift code too short")
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "status": AgentStatus.WAITING_FOR_APPROVAL,
        }

    if "View" not in swift_code or "body" not in swift_code:
        logger.warning("[iOS Gate] Missing SwiftUI View")
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "status": AgentStatus.WAITING_FOR_APPROVAL,
        }

    return {
        "quality_grade": QualityGrade.EXCELLENT,
        "status": AgentStatus.WORKING,
        "confidence": 0.9,
        "output": {
            "swift_code": state.get("swift_code"),
            "ui_tests": state.get("ui_tests"),
            "platform": "iOS 16+",
            "implementation_complete": True,
        },
    }


# ============================================================
# Conditional Router
# ============================================================

def route_after_quality_gate(state: iOSState) -> str:
    grade = state.get("quality_grade", QualityGrade.GOOD)
    if grade in (QualityGrade.EXCELLENT, QualityGrade.GOOD):
        return "end"
    elif grade == QualityGrade.NEEDS_REVISION:
        return "retry"
    else:
        return "fail"


# ============================================================
# iOSAgent (LangGraph)
# ============================================================

class iOSAgent(BaseLangGraphAgent):
    """
    LangGraph-агент iOS.

    Workflow:
        START -> implement_ui -> networking -> offline_support -> quality_gate -> END
    """

    _model_key = "default_model"

    def __init__(self, name="iOSAgent", checkpointer=None, mock=True):
        super().__init__(name=name, checkpointer=checkpointer, mock=mock)

    def _build_graph(self) -> StateGraph:
        graph = StateGraph(iOSState)
        return self.define_workflow(graph)

    def get_system_prompt(self) -> str:
        return (
            "Ты — iOS-разработчик AutoKulibin. Реализуешь нативное приложение на SwiftUI.\n\n"
            "Стек: Swift 5.9+, SwiftUI, Combine, async/await\n"
            "Конвенции:\n"
            "1. View -> ViewModel -> Service -> Network\n"
            "2. Network: URLSession + Codable, retry with exponential backoff\n"
            "3. Offline: Core Data for caching\n"
            "4. AI-chat: streaming with SSE, typing indicator\n"
            "5. Testing: SwiftUI previews + unit tests\n"
            "6. Min iOS 16+"
        )

    def define_workflow(self, graph: StateGraph) -> StateGraph:
        graph.add_node("implement_ui", implement_ui_node)
        graph.add_node("networking", networking_node)
        graph.add_node("offline_support", offline_support_node)
        graph.add_node("quality_gate", quality_gate_node)

        graph.add_edge(START, "implement_ui")
        graph.add_edge("implement_ui", "networking")
        graph.add_edge("networking", "offline_support")
        graph.add_edge("offline_support", "quality_gate")

        graph.add_conditional_edges(
            "quality_gate",
            route_after_quality_gate,
            {"end": END, "retry": END, "fail": END},
        )

        return graph

    async def implement(
        self,
        design_specs: Optional[str] = None,
        api_contract: Optional[str] = None,
        project_id: str = "",
        sprint_id: Optional[str] = None,
    ) -> AgentResult:
        input_data = {
            "design_specs": design_specs,
            "api_contract": api_contract,
            "project_id": project_id,
            "sprint_id": sprint_id,
        }
        return await self.execute(input_data)

    def get_graph(self):
        return self._graph.compile(checkpointer=self._checkpointer)

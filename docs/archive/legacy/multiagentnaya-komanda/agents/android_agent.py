"""
LangGraph-агент Android (Разработчик Android).

StateGraph workflow:
    START -> implement_ui -> implement_networking -> offline_support -> quality_gate -> END
"""

from typing import List, Optional
from enum import Enum

from langgraph.graph import START, StateGraph, END

from agents.base_langgraph_agent import BaseLangGraphAgent, AgentState
from agents.base_agent import QualityGrade, AgentResult, AgentStatus, AgentContext


# ============================================================
# Android-specific State
# ============================================================

class AndroidPhase(str, Enum):
    UI_IMPLEMENTATION = "ui_implementation"
    NETWORKING = "networking"
    OFFLINE_SUPPORT = "offline_support"
    COMPLETE = "complete"


class AndroidState(AgentState):
    """Состояние Android-агента."""
    design_specs: Optional[str]
    api_contract: Optional[str]

    # Результаты
    kotlin_code: Optional[str]
    ui_tests: Optional[str]
    phase: AndroidPhase

    # Quality
    ui_parity: bool
    api_integration_complete: bool
    google_play_compliant: bool


# ============================================================
# Node: Implement UI
# ============================================================

async def implement_ui_node(state: AndroidState) -> dict:
    """Node: реализует UI экраны на Jetpack Compose."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    feature = state.get("feature_description", "AI-диагностика")
    segments = ", ".join(state.get("user_segments", ["с ЛК", "без ЛК"]))

    prompt = (
        "Реализуй UI для AutoKulibin на Jetpack Compose.\n\n"
        f"Feature: {feature}\n"
        f"Segments: {segments}\n\n"
        "Требования:\n"
        "1. Kotlin 1.9+, Jetpack Compose, Coroutines, Flow, Hilt\n"
        "2. Architecture: MVI + Unidirectional Data Flow\n"
        "3. MinSdk: 26 (Android 8.0+)\n"
        "4. Material Design 3\n"
        "5. AI-chat UI: streaming, typing indicator, error retry\n\n"
        "Экраны MVP:\n"
        "1. WelcomeScreen — выбор сегмента\n"
        "2. ChatScreen — AI-chat\n"
        "3. DiagnosisScreen — результат\n"
        "4. TechCardScreen — техкарта\n"
        "5. BillingScreen — оплата\n"
        "6. ProfileScreen — профиль\n\n"
        "Верни код каждого экрана с @Composable function, Scaffold, и компоненты."
    )

    response = await client.chat_with_system(
        "Ты — Android-разработчик AutoKulibin.", prompt, max_tokens=16384
    )

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    return {
        "kotlin_code": response.content,
        "phase": AndroidPhase.UI_IMPLEMENTATION,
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

async def networking_node(state: AndroidState) -> dict:
    """Node: реализует network layer (Retrofit + OkHttp)."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    prompt = (
        "Реализуй network layer для AutoKulibin на Kotlin.\n\n"
        "Требования:\n"
        "1. Retrofit + OkHttp\n"
        "2. Coroutines + Flow для async\n"
        "3. Retry с exponential backoff (OkHttp interceptor)\n"
        "4. JWT auth через OkHttp interceptor\n"
        "5. SSE streaming для AI-chat\n"
        "6. MVI architecture: State, Intent, Action\n\n"
        "Верни код: APIClient, API interface, SSE stream handler."
    )

    response = await client.chat_with_system(
        "Ты — Android-разработчик AutoKulibin.", prompt, max_tokens=8192
    )

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    existing = state.get("kotlin_code", "")
    return {
        "kotlin_code": existing + "\n\n// === Network Layer ===\n\n" + response.content,
        "phase": AndroidPhase.NETWORKING,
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

async def offline_support_node(state: AndroidState) -> dict:
    """Node: реализует offline support (Room DB)."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    prompt = (
        "Реализуй offline support для AutoKulibin на Kotlin.\n\n"
        "Требования:\n"
        "1. Room DB for caching: diagnoses, tech_cards, parts\n"
        "2. Repository pattern: Room + Network source of truth\n"
        "3. Offline-first: read from Room, write via sync\n"
        "4. WorkManager для background sync\n\n"
        "Верни код: Room entities, DAO, Repository, Sync worker."
    )

    response = await client.chat_with_system(
        "Ты — Android-разработчик AutoKulibin.", prompt, max_tokens=8192
    )

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    existing = state.get("kotlin_code", "")
    return {
        "kotlin_code": existing + "\n\n// === Offline Support ===\n\n" + response.content,
        "phase": AndroidPhase.OFFLINE_SUPPORT,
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

def quality_gate_node(state: AndroidState) -> dict:
    """Quality Gate: проверяет качество Android-реализации."""
    import logging
    logger = logging.getLogger("autokulibin")

    kotlin_code = state.get("kotlin_code") or ""

    if not kotlin_code or len(kotlin_code) < 100:
        logger.warning("[Android Gate] Kotlin code too short")
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "status": AgentStatus.WAITING_FOR_APPROVAL,
        }

    if "@Composable" not in kotlin_code:
        logger.warning("[Android Gate] Missing Composable")
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "status": AgentStatus.WAITING_FOR_APPROVAL,
        }

    return {
        "quality_grade": QualityGrade.EXCELLENT,
        "status": AgentStatus.WORKING,
        "confidence": 0.9,
        "output": {
            "kotlin_code": state.get("kotlin_code"),
            "ui_tests": state.get("ui_tests"),
            "platform": "Android 8.0+ (minSdk 26)",
            "implementation_complete": True,
        },
    }


# ============================================================
# Conditional Router
# ============================================================

def route_after_quality_gate(state: AndroidState) -> str:
    grade = state.get("quality_grade", QualityGrade.GOOD)
    if grade in (QualityGrade.EXCELLENT, QualityGrade.GOOD):
        return "end"
    elif grade == QualityGrade.NEEDS_REVISION:
        return "retry"
    else:
        return "fail"


# ============================================================
# AndroidAgent (LangGraph)
# ============================================================

class AndroidAgent(BaseLangGraphAgent):
    """
    LangGraph-агент Android.

    Workflow:
        START -> implement_ui -> networking -> offline_support -> quality_gate -> END
    """

    _model_key = "default_model"

    def __init__(self, name="AndroidAgent", checkpointer=None, mock=True):
        super().__init__(name=name, checkpointer=checkpointer, mock=mock)

    def _build_graph(self) -> StateGraph:
        graph = StateGraph(AndroidState)
        return self.define_workflow(graph)

    def get_system_prompt(self) -> str:
        return (
            "Ты — Android-разработчик AutoKulibin. Реализуешь нативное приложение на Jetpack Compose.\n\n"
            "Стек: Kotlin 1.9+, Jetpack Compose, Coroutines, Flow, Hilt\n"
            "Конвенции:\n"
            "1. MVI + Unidirectional Data Flow\n"
            "2. Network: Retrofit + OkHttp, retry with exponential backoff\n"
            "3. Offline: Room DB for caching\n"
            "4. AI-chat: streaming with SSE, typing indicator\n"
            "5. Testing: Compose UI tests + unit tests\n"
            "6. minSdk: 26 (Android 8.0+)"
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

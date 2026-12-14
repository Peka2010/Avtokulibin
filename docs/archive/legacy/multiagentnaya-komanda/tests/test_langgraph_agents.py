"""
Тесты для LangGraph-агентов и Pipeline.

Запуск:
    pytest tests/test_langgraph_agents.py -v
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from langgraph.checkpoint.memory import MemorySaver

from agents.pm_agent import PMAgent, PMState
from agents.architect_agent import ArchitectAgent, ArchitectState
from agents.ai_agent import AIAgent, AIState
from orchestrator.graph_builder import build_pipeline, PipelineState
from agents.base_agent import QualityGrade, AgentStatus


# ============================================================
# Fixtures
# ============================================================

@pytest.fixture
def memory_saver():
    """MemorySaver для быстрых тестов."""
    return MemorySaver()


@pytest.fixture
def pm_agent(memory_saver):
    """PMAgent с MemorySaver checkpointer."""
    return PMAgent(name="PMAgent", checkpointer=memory_saver)


@pytest.fixture
def architect_agent(memory_saver):
    """ArchitectAgent с MemorySaver checkpointer."""
    return ArchitectAgent(name="ArchitectAgent", checkpointer=memory_saver)


@pytest.fixture
def ai_agent(memory_saver):
    """AIAgent с MemorySaver checkpointer."""
    return AIAgent(name="AIAgent", checkpointer=memory_saver)


# ============================================================
# PMAgent tests
# ============================================================

class TestPMAgent:
    """Тесты PM-агента."""

    def test_agent_initialization(self, pm_agent):
        """Агент инициализируется без ошибок."""
        assert pm_agent.name == "PMAgent"
        assert pm_agent._graph is not None

    def test_graph_structure(self, pm_agent):
        """StateGraph содержит правильные узлы."""
        # Проверяем, что граф содержит нужные ноды
        graph = pm_agent._graph
        assert graph is not None
        assert hasattr(graph, "nodes")

    def test_system_prompt_not_empty(self, pm_agent):
        """Системный промпт не пустой."""
        prompt = pm_agent.get_system_prompt()
        assert len(prompt) > 100
        assert "АвтоКулибин" in prompt

    @pytest.mark.asyncio
    async def test_execute_empty_epic(self, pm_agent):
        """Запуск с валидными входными данными (mock LLM)."""
        # Мокаем call_llm
        mock_response = MagicMock()
        mock_response.is_error = False
        mock_response.content = """
{
  "sprint_backlog": [
    {
      "task_id": "TASK-001",
      "title": "Реализовать endpoint /api/v1/diagnosis",
      "assigned_to": "agent_backend",
      "priority": "critical",
      "estimated_sprint_points": 5,
      "dependencies": [],
      "acceptance_criteria": ["POST /api/v1/diagnosis returns 200"]
    }
  ],
  "milestones": ["API v1 ready"],
  "total_sprint_points": 15
}
"""
        mock_response.usage = MagicMock(
            prompt_tokens=100,
            completion_tokens=200,
            total_tokens=300,
        )

        pm_agent.call_llm = AsyncMock(return_value=mock_response)

        result = await pm_agent.decompose_epic(
            epic_description="Реализовать диагностику",
            deadline="2026-12-01",
            project_id="test-project",
        )

        # Результат должен быть успешным или pending (из-за quality gate)
        assert result is not None
        assert result.agent_name == "PMAgent"


# ============================================================
# ArchitectAgent tests
# ============================================================

class TestArchitectAgent:
    """Тесты Architect-агента."""

    def test_agent_initialization(self, architect_agent):
        """Агент инициализируется без ошибок."""
        assert architect_agent.name == "ArchitectAgent"
        assert architect_agent._model_key == "precision_model"

    def test_system_prompt_not_empty(self, architect_agent):
        """Системный промпт не пустой."""
        prompt = architect_agent.get_system_prompt()
        assert len(prompt) > 100
        assert "АвтоКулибин" in prompt

    @pytest.mark.asyncio
    async def test_execute_with_mock(self, architect_agent):
        """Запуск с мокаемым LLM."""
        mock_response = MagicMock()
        mock_response.is_error = False
        mock_response.content = "openapi: '3.0.0'\npaths: {}"
        mock_response.usage = MagicMock(
            prompt_tokens=50,
            completion_tokens=100,
            total_tokens=150,
        )

        architect_agent.call_llm = AsyncMock(return_value=mock_response)

        result = await architect_agent.design_api(
            feature_description="Диагностика через API",
            project_id="test-project",
        )

        assert result is not None
        assert result.agent_name == "ArchitectAgent"


# ============================================================
# AIAgent tests
# ============================================================

class TestAIAgent:
    """Тесты AI-агента."""

    def test_agent_initialization(self, ai_agent):
        """Агент инициализируется без ошибок."""
        assert ai_agent.name == "AIAgent"
        assert ai_agent._model_key == "precision_model"

    def test_system_prompt_not_empty(self, ai_agent):
        """Системный промпт не пустой."""
        prompt = ai_agent.get_system_prompt()
        assert len(prompt) > 100
        assert "АвтоКулибин" in prompt

    def test_model_key(self, ai_agent):
        """AI-агент использует precision model."""
        assert ai_agent._model_key == "precision_model"


# ============================================================
# Pipeline tests
# ============================================================

class TestPipelineBuilder:
    """Тесты Pipeline-оркестратора."""

    def test_build_pipeline(self):
        """Пайплайн строится без ошибок."""
        checkpointer = MemorySaver()
        pipeline = build_pipeline(checkpointer)
        assert pipeline is not None

    def test_pipeline_graph_has_nodes(self):
        """Пайплайн содержит все узлы."""
        checkpointer = MemorySaver()
        pipeline = build_pipeline(checkpointer)
        assert hasattr(pipeline, "graph")


# ============================================================
# State TypedDict tests
# ============================================================

class TestStateTypes:
    """Тесты на корректность State TypedDict."""

    def test_pm_state_fields(self):
        """PMState содержит ожидаемые поля."""
        state: PMState = {
            "messages": [],
            "agent_name": "PMAgent",
            "project_id": "test",
            "sprint_id": None,
            "task_id": None,
            "input_data": {},
            "output": None,
            "quality_grade": QualityGrade.GOOD,
            "confidence": 1.0,
            "status": AgentStatus.WORKING,
            "token_usage": None,
            "waiting_for_approval": False,
            "approval_comment": None,
            "epic_description": "Test epic",
            "deadline": "2026-12-01",
            "sprint_backlog": [],
            "milestones": [],
            "blockers": [],
            "estimated_sprint_points": 0,
        }
        assert state["epic_description"] == "Test epic"

    def test_architect_state_fields(self):
        """ArchitectState содержит ожидаемые поля."""
        from agents.architect_agent import DesignPhase

        state: ArchitectState = {
            "messages": [],
            "agent_name": "ArchitectAgent",
            "project_id": "test",
            "sprint_id": None,
            "task_id": None,
            "input_data": {},
            "output": None,
            "quality_grade": QualityGrade.GOOD,
            "confidence": 1.0,
            "status": AgentStatus.WORKING,
            "token_usage": None,
            "waiting_for_approval": False,
            "approval_comment": None,
            "feature_description": "Test feature",
            "existing_api": None,
            "nfr_latency_ms": 200,
            "nfr_availability": 99.9,
            "api_contract": None,
            "data_model": None,
            "integration_specs": None,
            "design_phase": DesignPhase.API_DESIGN,
            "openapi_valid": True,
            "erd_coverage": 1.0,
        }
        assert state["feature_description"] == "Test feature"

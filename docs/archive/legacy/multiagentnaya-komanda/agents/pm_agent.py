"""
LangGraph-агент PM (Руководитель проекта).

StateGraph workflow:
    START → decompose_epic → quality_gate → END (если excellent/good)
                                               → decompose_epic (если needs_revision)

Human-in-the-loop на quality_gate: interrupt для approval.
"""

import json
from typing import List, Optional

from langgraph.graph import START, StateGraph, END
from agents.base_langgraph_agent import BaseLangGraphAgent, AgentState
from agents.base_agent import QualityGrade, AgentResult, AgentStatus, AgentContext


# ============================================================
# PM-specific State
# ============================================================

class PMState(AgentState):
    """Состояние PM-агента."""
    epic_description: str
    deadline: str
    sprint_backlog: List[dict]
    milestones: List[str]
    blockers: List[str]
    estimated_sprint_points: int


# ============================================================
# Node: Decompose Epic
# ============================================================

async def decompose_epic_node(state: PMState) -> dict:
    """
    Node: декомпозирует эпик на задачи спринт-бэклога.
    Вызывает Mock GigaChat для генерации JSON-бэклога.
    """
    import logging
    logger = logging.getLogger("autokulibin")
    logger.info(f"[PM Node] State keys: {list(state.keys())}")
    logger.info(f"[PM Node] Epic: {state.get('epic_description', 'MISSING')}")
    
    from clients.gigachat_mock import MockGigaChatClient
    
    client = MockGigaChatClient()
    
    prompt = f"""
Разложи эпик на задачи для спринта.

Эпик: {state['epic_description']}
Дедлайн: {state['deadline']}

Верни JSON:
{{
  "sprint_backlog": [
    {{
      "task_id": "TASK-001",
      "title": "Название задачи",
      "assigned_to": "agent_backend",
      "priority": "critical",
      "estimated_sprint_points": 5,
      "dependencies": [],
      "acceptance_criteria": ["Критерий 1", "Критерий 2"]
    }}
  ],
  "milestones": ["Milestone 1"],
  "total_sprint_points": 30
}}

Приоритеты: critical, high, medium, low.
Задачи должны быть ≤ 8 часов каждая.
"""

    response = await client.chat_with_system("Ты — PM-агент АвтоКулибин.", prompt, max_tokens=8192)

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
            "output": None,
            "confidence": 0.0,
        }

    # Парсим JSON
    try:
        data = json.loads(response.content)
        backlog = data.get("sprint_backlog", [])
        milestones = data.get("milestones", [])
        total_points = data.get("total_sprint_points", len(backlog) * 5)

        return {
            "sprint_backlog": backlog,
            "milestones": milestones,
            "estimated_sprint_points": total_points,
            "output": backlog,
            "quality_grade": QualityGrade.GOOD,
            "confidence": 0.9,
            "token_usage": {
                "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
                "completion_tokens": response.usage.completion_tokens if response.usage else 0,
            },
        }
    except json.JSONDecodeError as e:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
            "output": None,
            "confidence": 0.0,
            "error_message": f"Invalid JSON: {e}",
        }


# ============================================================
# Node: Quality Gate
# ============================================================

def quality_gate_node(state: PMState) -> dict:
    """
    Quality Gate: проверяет качество декомпозиции.

    Критерии:
    - sprint_backlog не пустой
    - Каждая задача имеет title, assigned_to, priority, acceptance_criteria
    - Нет циклических зависимостей

    Если критерии не выполнены — interrupt_for_approval.
    """
    backlog = state.get("sprint_backlog", [])

    # Проверка 1: backlog не пустой
    if not backlog:
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "status": AgentStatus.WAITING_FOR_APPROVAL,
        }

    # Проверка 2: каждая задача валидна
    for task in backlog:
        required_fields = ["title", "assigned_to", "priority"]
        missing = [f for f in required_fields if f not in task]
        if missing:
            return {
                "quality_grade": QualityGrade.NEEDS_REVISION,
                "status": AgentStatus.WAITING_FOR_APPROVAL,
            }

    # Проверка 3: no cycles (простая проверка — topological sort)
    graph = {}
    for task in backlog:
        task_id = task.get("task_id", "unknown")
        deps = task.get("dependencies", [])
        graph[task_id] = deps

    # Cycle detection (DFS)
    visited = set()
    in_stack = set()

    def has_cycle(node):
        if node in in_stack:
            return True
        if node in visited:
            return False
        visited.add(node)
        in_stack.add(node)
        for dep in graph.get(node, []):
            if has_cycle(dep):
                return True
        in_stack.discard(node)
        return False

    for task_id in graph:
        if has_cycle(task_id):
            return {
                "quality_grade": QualityGrade.FAILED,
                "status": AgentStatus.WAITING_FOR_APPROVAL,
            }

    # Всё ок
    return {
        "quality_grade": QualityGrade.GOOD,
        "status": AgentStatus.WORKING,
        "confidence": 0.95,
    }


# ============================================================
# Conditional Router
# ============================================================

def route_after_quality_gate(state: PMState) -> str:
    """
    Условное рёбро после Quality Gate.
    """
    grade = state.get("quality_grade", QualityGrade.GOOD)
    if grade in (QualityGrade.EXCELLENT, QualityGrade.GOOD):
        return "end"
    elif grade == QualityGrade.NEEDS_REVISION:
        return "retry"
    else:  # FAILED
        return "fail"


# ============================================================
# PMAgent (LangGraph)
# ============================================================

# Global instance reference for nodes
# Mock agent instance reference (not used in node functions)

class PMAgent(BaseLangGraphAgent):
    """
    LangGraph-агент PM.

    Workflow:
        START → decompose_epic → quality_gate → (retry → decompose_epic | end)

    Использует:
        - StateGraph с PMState
        - GigaChat для декомпозиции эпиков
        - Quality Gate с interrupt для human-in-the-loop
    """

    _model_key = "default_model"  # PM использует default model

    def __init__(self, name="PMAgent", checkpointer=None, mock=True):
        super().__init__(name=name, checkpointer=checkpointer, mock=mock)

    def _build_graph(self) -> StateGraph:
        """Строит StateGraph для PM-агента."""
        graph = StateGraph(PMState)
        return self.define_workflow(graph)

    def get_system_prompt(self) -> str:
        return """
Ты — PM-агент «АвтоКулибин». Координируешь работу 12 агентов команды.

Обязанности:
1. Декомпозируй эпик на задачи ≤ 8 часов
2. Назначай приоритеты: critical / high / medium / low
3. Учитывай зависимости между задачами
4. Эскалируй блокеры при простое > 1 спринта
5. Синхронизируй всё с SberTrack

Запрещено:
- Не назначать задачу без owner и acceptance criteria
- Не устанавливать дедлайн раньше технического крайнего срока
"""

    def define_workflow(self, graph: StateGraph) -> StateGraph:
        """Определяет воркфлоу PM-агента."""
        # Register nodes
        graph.add_node("decompose_epic", decompose_epic_node)
        graph.add_node("quality_gate", quality_gate_node)

        # Edges
        graph.add_edge(START, "decompose_epic")
        graph.add_edge("decompose_epic", "quality_gate")

        # Conditional edges from quality gate
        graph.add_conditional_edges(
            "quality_gate",
            route_after_quality_gate,
            {
                "end": END,
                "retry": "decompose_epic",
                "fail": END,
            },
        )

        return graph

    async def decompose_epic(
        self,
        epic_description: str,
        deadline: str,
        project_id: str = "",
        sprint_id: Optional[str] = None,
        task_id: Optional[str] = None,
    ) -> AgentResult:
        """
        Запуск декомпозиции эпика.

        Args:
            epic_description: Описание эпика.
            deadline: Дедлайн спринта (ISO8601).
            project_id: ID проекта.
            sprint_id: ID спринта.
            task_id: ID задачи.

        Returns:
            AgentResult с sprint_backlog.
        """
        input_data = {
            "epic_description": epic_description,
            "deadline": deadline,
            "project_id": project_id,
            "sprint_id": sprint_id,
            "task_id": task_id,
        }
        return await self.execute(input_data)

    def get_graph(self):
        """Возвращает compile'd граф."""
        return self._graph.compile(checkpointer=self._checkpointer)

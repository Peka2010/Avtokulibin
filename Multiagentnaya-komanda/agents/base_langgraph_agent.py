"""
BaseLangGraphAgent — базовый класс для агентов на LangGraph StateGraph.

Этот класс:
- Определяет StateTyped TypedDict для всех агентов
- Создаёт StateGraph с узлами и рёбрами
- Поддерживает interrupt для human-in-the-loop на Quality Gate
- Интегрирует GigaChatClient для LLM-вызовов
- Отслеживает token usage для биллинга
- Предоставляет factory method для создания графа агента
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, TypedDict

from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.types import interrupt

from config.settings import settings
from clients.gigachat_client import (
    ChatMessage,
    ChatResponse,
    GigaChatClient,
)
from agents.base_agent import (
    BaseAgent,
    AgentStatus,
    QualityGrade,
    AgentContext,
    AgentResult,
)


# ============================================================
# State TypedDict — базовое состояние для всех агентов
# ============================================================

class AgentState(TypedDict):
    """
    Базовое состояние LangGraph для всех агентов.
    Подтипы расширять через update_with() или в наследниках.
    """
    # Сообщения чата (акумулируются через add_messages)
    messages: Any

    # Метаданные
    agent_name: str
    project_id: str
    sprint_id: Optional[str]
    task_id: Optional[str]

    # Входные данные
    input_data: dict

    # Результаты
    output: Any
    quality_grade: QualityGrade
    confidence: float
    status: AgentStatus

    # Биллинг
    token_usage: Optional[dict]

    # Human-in-the-loop
    waiting_for_approval: bool
    approval_comment: Optional[str]


# ============================================================
# BaseLangGraphAgent
# ============================================================

class BaseLangGraphAgent(ABC):
    """
    Базовый класс для LangGraph-агентов «АвтоКулибин».
    """

    # Модель по умолчанию
    _model_key: str = "default_model"

    def __init__(self, name: str, checkpointer=None, mock: bool = False):
        """
        Args:
            name: Имя агента.
            checkpointer: LangGraph checkpointer.
            mock: Использовать Mock GigaChat API (True по умолчанию).
        """
        self.name = name
        self._checkpointer = checkpointer
        self._mock = mock
        self._client = None
        self._graph = type(self)._build_graph(self)

    def _get_client(self):
        """Lazy-init GigaChatClient или Mock."""
        if self._mock:
            from clients.gigachat_mock import MockGigaChatClient
            return MockGigaChatClient()

        from clients.gigachat_client import GigaChatClient
        from config.settings import settings

        return GigaChatClient(
            model=getattr(settings, f"{self._model_key}_model"),
            credentials=settings.gigachat_credentials,
            max_rpm=settings.gigachat_max_rpm,
            request_timeout=settings.gigachat_request_timeout,
            max_retries=settings.gigachat_max_retries,
            retry_base_delay=settings.gigachat_retry_base_delay,
        )

    async def call_llm(
        self,
        prompt: str,
        context: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> ChatResponse:
        """Вызов GigaChat через клиент агента."""
        client = self._get_client()
        system_prompt = self.get_system_prompt()
        full_context = f"{system_prompt}\n\n{context}" if context else system_prompt

        return await client.chat_with_system(
            system_prompt=full_context,
            user_prompt=prompt,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    @abstractmethod
    def get_system_prompt(self) -> str:
        """Возвращает системный промпт агента."""
        ...

    @abstractmethod
    def define_workflow(self, graph: StateGraph) -> StateGraph:
        """
        Определяет воркфлоу агента: узлы, рёбра, условные переходы.

        Args:
            graph: StateGraph для заполнения.

        Returns:
            Заполненный StateGraph.
        """
        ...

    async def execute(self, input_data: dict) -> AgentResult:
        """
        Запускает LangGraph граф с входными данными.

        Args:
            input_data: Входные параметры для агента.

        Returns:
            AgentResult с результатом работы.
        """
        initial_state: AgentState = {
            "messages": [],
            "agent_name": self.name,
            "project_id": input_data.get("project_id", ""),
            "sprint_id": input_data.get("sprint_id"),
            "task_id": input_data.get("task_id"),
            "input_data": input_data,
            "output": None,
            "quality_grade": QualityGrade.GOOD,
            "confidence": 1.0,
            "status": AgentStatus.WORKING,
            "token_usage": None,
            "waiting_for_approval": False,
            "approval_comment": None,
        }
        # Включаем входные данные напрямую в состояние для доступности в узлах
        for key, value in input_data.items():
            initial_state[key] = value

        try:
            # Compile с checkpointer
            app = self._graph.compile(checkpointer=self._checkpointer)

            # Ainvoke с начальным состоянием (граф содержит async nodes)
            final_state = await app.ainvoke(initial_state)

            # Извлекаем результат
            result = AgentResult(
                agent_name=self.name,
                status=AgentStatus.WORKING,
                output=final_state.get("output"),
                quality_grade=final_state.get("quality_grade", QualityGrade.GOOD),
                confidence=final_state.get("confidence", 1.0),
                error_message=final_state.get("status"),
                context=AgentContext(
                    project_id=final_state.get("project_id", ""),
                    sprint_id=final_state.get("sprint_id"),
                    task_id=final_state.get("task_id"),
                ),
            )
            return result

        except Exception as e:
            return AgentResult(
                agent_name=self.name,
                status=AgentStatus.ERROR,
                output=None,
                quality_grade=QualityGrade.FAILED,
                error_message=str(e),
                context=AgentContext(
                    project_id=input_data.get("project_id", ""),
                    sprint_id=input_data.get("sprint_id"),
                    task_id=input_data.get("task_id"),
                ),
            )

    async def execute_with_history(
        self,
        input_data: dict,
        thread_id: Optional[str] = None,
    ) -> AgentResult:
        """
        Запуск с сохранением истории в checkpointer.

        Позволяет продолжить выполнение позже (resume) после interrupt.

        Args:
            input_data: Входные данные.
            thread_id: Идентификатор потока (для сохранения истории).

        Returns:
            AgentResult.
        """
        initial_state: AgentState = {
            "messages": [],
            "agent_name": self.name,
            "project_id": input_data.get("project_id", ""),
            "sprint_id": input_data.get("sprint_id"),
            "task_id": input_data.get("task_id"),
            "input_data": input_data,
            "output": None,
            "quality_grade": QualityGrade.GOOD,
            "confidence": 1.0,
            "status": AgentStatus.WORKING,
            "token_usage": None,
            "waiting_for_approval": False,
            "approval_comment": None,
        }

        compile_kwargs = {}
        if thread_id:
            compile_kwargs["config"] = {"configurable": {"thread_id": thread_id}}

        try:
            app = self._graph.compile(checkpointer=self._checkpointer)
            final_state = app.invoke(initial_state, **compile_kwargs)

            return AgentResult(
                agent_name=self.name,
                status=AgentStatus.WORKING,
                output=final_state.get("output"),
                quality_grade=final_state.get("quality_grade", QualityGrade.GOOD),
                confidence=final_state.get("confidence", 1.0),
                context=AgentContext(
                    project_id=final_state.get("project_id", ""),
                    sprint_id=final_state.get("sprint_id"),
                    task_id=final_state.get("task_id"),
                ),
            )

        except Exception as e:
            return AgentResult(
                agent_name=self.name,
                status=AgentStatus.ERROR,
                output=None,
                quality_grade=QualityGrade.FAILED,
                error_message=str(e),
                context=AgentContext(
                    project_id=input_data.get("project_id", ""),
                    sprint_id=input_data.get("sprint_id"),
                    task_id=input_data.get("task_id"),
                ),
            )

    def interrupt_for_approval(
        self,
        output: Any,
        quality_grade: QualityGrade,
        approval_request: Optional[str] = None,
    ) -> dict:
        """
        Прерывает выполнение и запрашивает аппрув у человека.

        Использует LangGraph interrupt для human-in-the-loop.

        Args:
            output: Результат для аппрува.
            quality_grade: Оценка качества.
            approval_request: Текст запроса на аппрув.

        Returns:
            dict с полем 'approved' (bool) и 'comment' (str).
        """
        approval_message = approval_request or (
            f"Агент {self.name} запрашивает аппрув. "
            f"Качество: {quality_grade.value}"
        )

        approval_response = interrupt({
            "type": "agent_approval",
            "agent_name": self.name,
            "quality_grade": quality_grade.value,
            "output": output,
            "request": approval_message,
        })

        # interrupt возвращает dict от человека
        return approval_response

    async def close(self):
        """Закрывает GigaChat client."""
        if self._client is not None:
            await self._client.close()
            self._client = None

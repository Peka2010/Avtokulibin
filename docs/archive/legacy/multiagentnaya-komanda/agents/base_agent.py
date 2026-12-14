"""
Базовые классы и типы данных для мультиагентной системы «АвтоКулибин».
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional
from pydantic import BaseModel, Field
import uuid
from datetime import datetime


class AgentStatus(Enum):
    IDLE = "idle"
    WORKING = "working"
    ERROR = "error"
    WAITING_FOR_APPROVAL = "waiting_for_approval"


class QualityGrade(Enum):
    EXCELLENT = "excellent"
    GOOD = "good"
    NEEDS_REVISION = "needs_revision"
    FAILED = "failed"


@dataclass
class AgentContext:
    """Контекст, передаваемый между агентами."""
    project_id: str = Field(default_factory=lambda: uuid.uuid4().hex[:8])
    sprint_id: Optional[str] = None
    task_id: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    metadata: dict = field(default_factory=dict)


@dataclass
class AgentResult:
    """Результат работы агента."""
    agent_name: str
    status: AgentStatus
    output: Any
    quality_grade: QualityGrade = QualityGrade.GOOD
    confidence: float = 1.0
    error_message: Optional[str] = None
    context: AgentContext = field(default_factory=AgentContext)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    dependencies_met: list = field(default_factory=list)
    blocking_dependencies: list = field(default_factory=list)

    def is_successful(self) -> bool:
        return self.status == AgentStatus.WORKING and self.quality_grade != QualityGrade.FAILED


class BaseAgent(ABC):
    """Базовый класс для всех агентов команды (legacy Pydantic version)."""

    def __init__(self, name: str, model: str = "gigachat:latest", api_key: Optional[str] = None):
        self.name = name
        self.model = model
        self.api_key = api_key
        self.context = AgentContext()
        self._history: list[AgentResult] = []

    @abstractmethod
    def get_system_prompt(self) -> str:
        """Возвращает системный промпт для агента."""
        pass

    @abstractmethod
    async def execute(self, input_data: dict) -> AgentResult:
        """Выполняет задачу агента."""
        pass

    async def call_llm(self, prompt: str, context: Optional[str] = None) -> str:
        """Базовый метод вызова LLM."""
        full_prompt = f"{self.get_system_prompt()}\n\n{context}\n\n{prompt}" if context else f"{self.get_system_prompt()}\n\n{prompt}"
        return f"[MOCK] Ответ от агента {self.name} на запрос: {prompt[:50]}..."

    def add_to_history(self, result: AgentResult):
        """Добавляет результат в историю."""
        self._history.append(result)

    def get_history(self) -> list[AgentResult]:
        """Возвращает историю работы агента."""
        return self._history.copy()

    def validate_output(self, output: Any, quality_threshold: float = 0.75) -> QualityGrade:
        """Базовая валидация выхода агента."""
        if output is None:
            return QualityGrade.FAILED
        if isinstance(output, str) and len(output) < 10:
            return QualityGrade.NEEDS_REVISION
        return QualityGrade.GOOD

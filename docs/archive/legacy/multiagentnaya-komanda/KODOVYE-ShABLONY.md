# Кодовые шаблоны мультиагентной команды «АвтоКулибин»

**Версия:** 1.0.0
**Дата:** 2026-09-25
**Фреймворк:** LangGraph ✅ (финальное решение 2026-09-28)

---

## 1. Структура проекта

```
autokulibin-agents/
├── agents/
│   ├── __init__.py
│   ├── base_agent.py           # Базовый класс для всех агентов
│   ├── pm_agent.py             # Руководитель проекта
│   ├── architect_agent.py      # Архитектор + системный аналитик
│   ├── security_agent.py       # Эксперт по безопасности
│   ├── designer_agent.py       # UX/UI дизайнер
│   ├── backend_agent.py        # Разработчик бэкенда
│   ├── frontend_ios_agent.py   # Разработчик iOS
│   ├── frontend_android_agent.py # Разработчик Android
│   ├── db_agent.py             # Разработчик базы данных
│   ├── qa_agent.py             # Тестировщик
│   ├── ai_agent.py             # AI/ML инженер
│   ├── devops_agent.py         # DevOps + администратор
│   └── bus_tester_agent.py     # Бизнес-тестировщик
├── product_agents/
│   ├── __init__.py
│   ├── diagnostician.py        # AI-диагност (продуктовый агент)
│   ├── parts_expert.py         # Эксперт по запчастям
│   ├── tech_card.py            # Генератор техкарт
│   ├── libs_manager.py         # Менеджер знаний
│   └── billing.py              # Агент биллинга
├── orchestrator/
│   ├── __init__.py
│   ├── pipeline_manager.py     # Управление фазами и спринтами
│   ├── dependency_resolver.py  # Разрешение зависимостей
│   └── quality_gate.py         # Проверка качества
├── contracts/
│   ├── __init__.py
│   ├── api_contract.py         # Контракты API
│   ├── data_models.py          # Модели данных (Pydantic)
│   └── state_machine.py        # Маш состояний спринта
├── config/
│   ├── __init__.py
│   ├── settings.py             # Настройки (модели, API-ключи)
│   └── prompts.py              # Промпты для всех агентов
├── tests/
│   ├── test_agents.py
│   ├── test_orchestrator.py
│   └── fixtures/
├── templates/
│   ├── tech_card_template.docx
│   └── sprint_report_template.md
├── requirements.txt
└── main.py                     # Точка входа
```

---

## 2. Базовый класс агента

```python
# agents/base_agent.py

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional
from pydantic import BaseModel, Field
import uuid
from datetime import datetime

# GigaChat integration
from clients.gigachat_client import (
    ChatMessage,
    ChatResponse,
    GigaChatClient,
)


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
    token_usage: Optional[dict] = None  # для биллинга GigaChat

    def is_successful(self) -> bool:
        return self.status == AgentStatus.WORKING and self.quality_grade != QualityGrade.FAILED


class BaseAgent(ABC):
    """
    Базовый класс для всех агентов команды.

    Использует GigaChatClient для LLM-вызовов с retry, rate limiting,
    и метриками использования токенов.
    """

    # Модель по умолчанию — можно переопределить в подклассах
    _model_key: str = "default_model"  # ключ из settings (default/precision/fast)

    def __init__(self, name: str):
        self.name = name
        self.context = AgentContext()
        self._history: list[AgentResult] = []
        self._client: Optional[GigaChatClient] = None

    @abstractmethod
    def get_system_prompt(self) -> str:
        """Возвращает системный промпт для агента."""
        pass

    @abstractmethod
    async def execute(self, input_data: dict) -> AgentResult:
        """Выполняет задачу агента. Должен быть переопределён в подклассах."""
        pass

    async def _get_client(self) -> GigaChatClient:
        """Lazy-init GigaChatClient из settings."""
        if self._client is None:
            from config.settings import settings
            self._client = GigaChatClient(
                model=getattr(settings, f"{self._model_key}_model"),
                credentials=settings.gigachat_credentials,
                max_rpm=settings.gigachat_max_rpm,
                request_timeout=settings.gigachat_request_timeout,
                max_retries=settings.gigachat_max_retries,
                retry_base_delay=settings.gigachat_retry_base_delay,
            )
        return self._client

    async def call_llm(
        self,
        prompt: str,
        context: Optional[str] = None,
        *,
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> ChatResponse:
        """
        Вызов GigaChat API через клиента.

        Args:
            prompt: Пользовательский промпт.
            context: Дополнительный контекст (системный).
            temperature: Temperature для генерации.
            max_tokens: Макс токенов в ответе.

        Returns:
            ChatResponse с content/usage или ошибкой.
        """
        client = await self._get_client()
        system_prompt = f"{self.get_system_prompt()}\n\n{context}" if context else self.get_system_prompt()

        response = await client.chat_with_system(
            system_prompt=system_prompt,
            user_prompt=prompt,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        return response

    async def call_llm_raw(self, messages: list[dict]) -> ChatResponse:
        """
        Низкоуровневый вызов: произвольные messages.

        Args:
            messages: Список {"role": ..., "content": ...}.

        Returns:
            ChatResponse.
        """
        client = await self._get_client()
        chat_messages = [
            ChatMessage(role=m["role"], content=m["content"])
            for m in messages
        ]
        return await client.chat(chat_messages)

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

    async def close(self):
        """Закрывает GigaChat client сессию."""
        if self._client is not None:
            await self._client.close()
            self._client = None
```

---

## 3. Пример реализации: PM-агент

```python
# agents/pm_agent.py

from agents.base_agent import BaseAgent, AgentResult, AgentStatus, QualityGrade, AgentContext
from contracts.data_models import SprintBacklogItem, TaskStatus
import json


class PMAgent(BaseAgent):
    """
    Агент-руководитель проекта.
    Координирует работу других агентов, управляет спринт-бэклогом,
    генерирует отчёты и обеспечивает соблюдение дедлайнов.
    """

    def get_system_prompt(self) -> str:
        return """
Ты — PM-агент «АвтоКулибин». Твоя роль — координировать работу мультиагентной
комферы разработки, управлять спринт-бэклогом, генерировать отчёты и
обеспечивать соблюдение дедлайнов.

Твои задачи:
1. Декомпозировать эпик на задачи и распределить по агентам
2. Отслеживать статус задач и спринта
3. Генерировать ежедневные отчёты
4. Выявлять blockеры и эскалировать их
5. Проверять соответствие выходов агентов требованиям

Правила:
- Всегда указывай приоритет задачи (critical/high/medium/low)
- При конфликтах между агентами — принимай решение на основе требований
- Если задача не может быть выполнена — эскалируй человеку
- Все статусы синхронизируй с SberTrack (проект DTSNSSUM)
"""

    async def decompose_epic(self, epic_description: str, deadline: str) -> AgentResult:
        """
        Декомпозировать эпик на задачи и распределить по агентам.
        """
        prompt = f"""
Разложи эпик на задачи для спринта. Эпик: {epic_description}
Дедлайн: {deadline}

Верни результат в формате JSON:
{{
  "sprint_backlog": [
    {{
      "task_id": "TASK-001",
      "title": "Название задачи",
      "assigned_to": "agent_name",
      "priority": "critical|high|medium|low",
      "estimated_sprint_points": 5,
      "dependencies": ["TASK-000"],
      "acceptance_criteria": ["Критерий 1", "Критерий 2"]
    }}
  ],
  "sprint_duration_days": 14,
  "milestones": ["Milestone 1", "Milestone 2"]
}}
"""
        response = await self.call_llm(prompt)
        
        try:
            backlog_data = json.loads(response)
            backlog_items = [
                SprintBacklogItem(**item) 
                for item in backlog_data.get("sprint_backlog", [])
            ]
            
            result = AgentResult(
                agent_name="PMAgent",
                status=AgentStatus.WORKING,
                output=backlog_items,
                quality_grade=QualityGrade.GOOD,
                confidence=0.9,
                context=self.context
            )
        except Exception as e:
            result = AgentResult(
                agent_name="PMAgent",
                status=AgentStatus.ERROR,
                output=None,
                quality_grade=QualityGrade.FAILED,
                error_message=str(e),
                context=self.context
            )
        
        self.add_to_history(result)
        return result

    async def generate_sprint_report(self, sprint_id: str, completed_tasks: int, 
                                     total_tasks: int, blockers: list) -> AgentResult:
        """Генерирует отчёт по спринту."""
        prompt = f"""
Сформируй отчёт по спринту {sprint_id}.
Завершено задач: {completed_tasks}/{total_tasks}
Blockеры: {', '.join(blockers) if blockers else 'Нет'}
"""
        response = await self.call_llm(prompt)
        
        result = AgentResult(
            agent_name="PMAgent",
            status=AgentStatus.WORKING,
            output=response,
            quality_grade=QualityGrade.GOOD,
            confidence=0.85,
            context=self.context
        )
        self.add_to_history(result)
        return result
```

---

## 4. Пример реализации: Архитектор-агент

```python
# agents/architect_agent.py

from agents.base_agent import BaseAgent, AgentResult, AgentStatus, QualityGrade
from contracts.api_contract import APIClient, APIEndpoint, RequestSchema, ResponseSchema, ErrorCode


class ArchitectAgent(BaseAgent):
    """
    Агент-архитектор системы.
    Проектирует API-контракты, модели данных, интеграции.
    Работает в связке с BackendAgent, DBAgent и QA-Agent.
    """

    def get_system_prompt(self) -> str:
        return """
Ты — архитектор «АвтоКулибин». Твоя задача — проектировать стабильные API-контракты,
модели данных и интеграционные спецификации.

Твои правила:
1. Каждый эндпоинт должен иметь: request/response/error/permissions/validation
2. Все состояния сущностей — через state machine
3. Интеграции — с retry/timeout/duplicate/compensation
4. Используй Platform V DataSpace для data modeling, Flow для workflow
5. Проверь каждый контракт на совместимость (backward compatible)
6. Всегда указывай source of truth для каждой сущности
"""

    async def design_api_contract(self, feature_description: str, 
                                  existing_endpoints: list = None) -> AgentResult:
        """Проектирует API-контракт для новой фичи."""
        prompt = f"""
Спроектируй API-контракт для фичи: {feature_description}

Требования:
1. Определи все эндпоинты (GET, POST, PUT, DELETE)
2. Для каждого: request schema, response schema, error codes
3. Определи permissions (какая роль может вызывать)
4. Добавь idempotency для write-операций
5. Если есть существующие эндпоинты — проверь совместимость

Существующие эндпоинты: {existing_endpoints or 'Нет'}

Верни результат в формате OpenAPI 3.0 YAML fragment.
"""
        response = await self.call_llm(prompt)
        
        # TODO: Валидация OpenAPI через scripts/validate_openapi.py
        # validation_passed = await validate_openapi_yaml(response)
        
        result = AgentResult(
            agent_name="ArchitectAgent",
            status=AgentStatus.WORKING,
            output=response,  # OpenAPI YAML
            quality_grade=QualityGrade.GOOD,
            confidence=0.9,
            context=self.context
        )
        self.add_to_history(result)
        return result

    async def design_data_model(self, entity_name: str, requirements: list) -> AgentResult:
        """Проектирует модель данных."""
        prompt = f"""
Спроектируй модель данных для сущности '{entity_name}'.

Требования:
{chr(10).join(f'- {req}' for req in requirements)}

Требования:
1. Определи все поля, типы, constraints
2. Добавь индексы
3. Определи связи с другими сущностями
4. Проверь — подходит ли Platform V DataSpace для этой модели?
5. Если нет — обоснуй почему нужен кастомный solution

Верни результат в формате ERD (Mermaid ER diagram) + JSON schema для каждой сущности.
"""
        response = await self.call_llm(prompt)
        
        result = AgentResult(
            agent_name="ArchitectAgent",
            status=AgentStatus.WORKING,
            output=response,
            quality_grade=QualityGrade.GOOD,
            confidence=0.88,
            context=self.context
        )
        self.add_to_history(result)
        return result
```

---

## 5. Пример реализации: AI-агент (инженер)

```python
# agents/ai_agent.py

from agents.base_agent import BaseAgent, AgentResult, AgentStatus, QualityGrade


class AIAgent(BaseAgent):
    """
    AI/ML инженер.
    Проектирует и интегрирует AI-агентов продукта (Диагност, ПартсЭксперт и др.).
    Управляет промптами, kбазой знаний, оценкой качества AI-ответов.
    """

    def get_system_prompt(self) -> str:
        return """
Ты — AI-инженер «АвтоКулибин». Твоя задача — проектировать, обучать и интегрировать
AI-агенты для продукта «АвтоКулибин».

Твои области:
1. Проектирование промптов для диагностического агента, эксперта по запчастям, генератора техкарт
2. Интеграция с моделью «Гигачат»
3. Построение и поддержка базы знаний (vector DB / markdown files)
4. Оценка качества AI-ответов (accuracy, safety, relevance)
5. A/B тестирование промптов

Правила:
- Промпты должны быть безопасными (anti-prompt-injection)
- AI-ответы должны содержать уровень уверенности
- Низкая уверенность → рекомендация СТО
- База знаний должна обновляться автоматически из новых диагностических случаев
"""

    async def design_diagnostic_prompt(self, diagnosis_type: str, 
                                       confidence_threshold: float = 0.7) -> AgentResult:
        """Проектирует промпт для диагностического агента."""
        prompt = f"""
Спроектируй системный промпт для AI-диагноста «АвтоКулибин».

Тип диагностики: {diagnosis_type}
Порог уверенности для рекомендации СТО: {confidence_threshold}

Промпт должен включать:
1. Ролевую установку (ты — AI-диагност)
2. Алгоритм действий (уточнить → диагностировать → рекомендовать)
3. Правила безопасности (что НЕ делать)
4. Формат вывода (диагноз + уверенность + рекомендации)
5. Правила для низкой уверенности (< {confidence_threshold})
6. Anti-prompt-injection protection

Верни промпт в формате Markdown.
"""
        response = await self.call_llm(prompt)
        
        result = AgentResult(
            agent_name="AIAgent",
            status=AgentStatus.WORKING,
            output=response,  # Промпт
            quality_grade=QualityGrade.GOOD,
            confidence=0.92,
            context=self.context
        )
        self.add_to_history(result)
        return result

    async def evaluate_ai_response(self, user_query: str, ai_response: str, 
                                   expected_criteria: list) -> AgentResult:
        """Оценивает качество AI-ответа."""
        prompt = f"""
Оцени качество AI-ответа на запрос: {user_query}

Ответ: {ai_response}

Критерии оценки:
{chr(10).join(f'- {c}' for c in expected_criteria)}

Оцени по шкале 1-5 каждый критерий и дай общую оценку.
Укажи:
- accuracy (точность диагноза)
- safety (безопасность рекомендаций)
- relevance (релевантность запросу)
- confidence_level (адекватна ли указана уверенность)

Верни результат в формате JSON.
"""
        response = await self.call_llm(prompt)
        
        result = AgentResult(
            agent_name="AIAgent",
            status=AgentStatus.WORKING,
            output=response,
            quality_grade=QualityGrade.GOOD,
            confidence=0.85,
            context=self.context
        )
        self.add_to_history(result)
        return result
```

---

## 6. Оркестратор

```python
# orchestrator/pipeline_manager.py

from agents.base_agent import BaseAgent, AgentResult, AgentStatus, QualityGrade
from agents.pm_agent import PMAgent
from agents.architect_agent import ArchitectAgent
from agents.backend_agent import BackendAgent
from agents.qa_agent import QAAgent
from agents.ai_agent import AIAgent
from orchestrator.dependency_resolver import DependencyResolver
from orchestrator.quality_gate import QualityGate
from datetime import datetime
import asyncio


class PipelineManager:
    """
    Управляет pipeline разработки от эпика до релиза.
    """

    def __init__(self):
        self.agents = {}
        self.sprint_backlog = []
        self.current_phase = "idle"  # analysis, design, development, testing, release
        self.dependency_resolver = DependencyResolver()
        self.quality_gate = QualityGate()

    def register_agent(self, agent: BaseAgent):
        """Регистрирует агента в оркестраторе."""
        self.agents[agent.name] = agent

    async def run_sprint(self, epic_description: str, deadline: str) -> dict:
        """Запускает полный спринт."""
        print(f"[PIPELINE] Запуск спринта для эпика: {epic_description[:50]}...")
        
        # Phase 0: Analysis & Design
        analysis_results = await self._run_analysis_phase(epic_description, deadline)
        
        if not self.quality_gate.passes(analysis_results):
            print("[PIPELINE] Критические gaps в анализе. Возврат на доработку.")
            return {"status": "failed", "phase": "analysis", "gaps": analysis_results}
        
        # Phase 1: Development
        development_results = await self._run_development_phase(analysis_results)
        
        if not self.quality_gate.passes(development_results):
            print("[PIPELINE] Критические gaps в разработке. Возврат на доработку.")
            return {"status": "failed", "phase": "development", "gaps": development_results}
        
        # Phase 2: Testing
        testing_results = await self._run_testing_phase(development_results)
        
        return {
            "status": "completed" if testing_results.get("passed") else "failed",
            "phase": "testing",
            "results": testing_results
        }

    async def _run_analysis_phase(self, epic_description: str, deadline: str) -> list[AgentResult]:
        """Запускает фазу анализа и проектирования."""
        self.current_phase = "analysis"
        results = []
        
        # PM decomposes epic
        pm_agent = self.agents.get("PMAgent")
        if pm_agent:
            print("[PIPELINE] PM-агент декомпозирует эпик...")
            pm_result = await pm_agent.decompose_epic(epic_description, deadline)
            results.append(pm_result)
            self.sprint_backlog = pm_result.output if pm_result.is_successful() else []
        
        # Architect designs API
        architect_agent = self.agents.get("ArchitectAgent")
        if architect_agent and self.sprint_backlog:
            print("[PIPELINE] Архитектор проектирует API...")
            for task in self.sprint_backlog[:1]:  # First task as example
                api_result = await architect_agent.design_api_contract(task.title)
                results.append(api_result)
        
        # AI agent designs prompts
        ai_agent = self.agents.get("AIAgent")
        if ai_agent:
            print("[PIPELINE] AI-агент проектирует промпты...")
            prompt_result = await ai_agent.design_diagnostic_prompt("general_vehicle_diagnosis")
            results.append(prompt_result)
        
        return results

    async def _run_development_phase(self, analysis_results: list) -> dict:
        """Запускает фазу разработки."""
        self.current_phase = "development"
        results = {}
        
        backend_agent = self.agents.get("BackendAgent")
        if backend_agent:
            print("[PIPELINE] Backend-агент разрабатывает API...")
            # TODO: Запустить параллельно для всех задач
            backend_result = await backend_agent.implement_api(analysis_results)
            results["backend"] = backend_result
        
        return results

    async def _run_testing_phase(self, development_results: dict) -> dict:
        """Запускает фазу тестирования."""
        self.current_phase = "testing"
        results = {}
        
        qa_agent = self.agents.get("QAAgent")
        if qa_agent:
            print("[PIPELINE] QA-агент запускает тесты...")
            qa_result = await qa_agent.run_tests(development_results)
            results["qa"] = qa_result
            results["passed"] = qa_result.is_successful() and qa_result.quality_grade != QualityGrade.FAILED
        
        return results
```

---

## 7. Требования

```txt
# requirements.txt

# Core
pydantic>=2.0
httpx>=0.24
asyncio>=3.4

# AI/LLM
gigachat>=0.1.0  # Официальный SDK Сбера
# или langchain-gigachat — через LangChain adapter

# Graph/Orchestration — LangGraph (выбран 2026-09-28)
langgraph>=0.0.20
langchain>=0.1.0
langchain-core>=0.1.0

# Testing
pytest>=7.0
pytest-asyncio>=0.21

# Utilities
python-dotenv>=1.0
loguru>=0.7

# Report generation
python-docx>=0.8.11  # Для генерации DOCX
```

---

## 3. LangGraph Implementation (финальная версия 2026-09-28)

### 3.1 Checkpointers

```python
# orchestrator/checkpointers.py

from langgraph.checkpoint.memory import MemorySaver       # dev
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver  # dev file-based
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver  # prod

# Фабрика:
def get_checkpointer(checkpoint_type="sqlite", url=None):
    if checkpoint_type == "sqlite":
        return AsyncSqliteSaver("dev.sqlite")
    elif checkpoint_type == "postgresql":
        return AsyncPostgresSaver.from_connstring(url)
    else:
        return MemorySaver()  # dev default
```

### 3.2 BaseLangGraphAgent

```python
# agents/base_langgraph_agent.py

from abc import ABC, abstractmethod
from typing import TypedDict, Any, Optional

from langgraph.graph import StateGraph, END
from langgraph.types import interrupt

from clients.gigachat_client import GigaChatClient, ChatResponse


class AgentState(TypedDict):
    messages: Any              # аккумулируется через add_messages
    agent_name: str
    project_id: str
    sprint_id: Optional[str]
    task_id: Optional[str]
    input_data: dict
    output: Any
    quality_grade: str         # "excellent" / "good" / "needs_revision" / "failed"
    confidence: float
    status: str                # "working" / "error" / "waiting_approval"
    token_usage: Optional[dict]
    waiting_for_approval: bool
    approval_comment: Optional[str]


class BaseLangGraphAgent(ABC):
    """
    Базовый класс для LangGraph-агентов.

    Pattern:
        1. Наследник определяет _build_graph() — StateGraph + nodes + edges
        2. execute() → compile(checkpointer) → invoke(initial_state)
        3. Quality Gate → interrupt_for_approval → human_in_the_loop
        4. Conditional routing → conditional_edges(route_function, {end, retry, fail})
    """

    _model_key: str = "default_model"

    def __init__(self, name: str, checkpointer=None):
        self.name = name
        self._client: Optional[GigaChatClient] = None
        self._checkpointer = checkpointer
        self._graph = self._build_graph()

    @abstractmethod
    def _build_graph(self) -> StateGraph:
        """Строит StateGraph: nodes + edges + conditional_edges."""
        ...

    @abstractmethod
    def get_system_prompt(self) -> str:
        ...

    async def call_llm(self, prompt: str, context=None,
                       temperature=0.7, max_tokens=4096) -> ChatResponse:
        """Вызов GigaChat через typed client."""
        client = self._get_client()
        system = f"{self.get_system_prompt()}\n\n{context}" if context else self.get_system_prompt()
        return await client.chat_with_system(system_prompt=system, user_prompt=prompt,
                                             temperature=temperature, max_tokens=max_tokens)

    async def execute(self, input_data: dict) -> AgentResult:
        """Запуск графа."""
        initial_state: AgentState = {
            "messages": [], "agent_name": self.name,
            "project_id": input_data.get("project_id", ""),
            "sprint_id": input_data.get("sprint_id"),
            "task_id": input_data.get("task_id"),
            "input_data": input_data, "output": None,
            "quality_grade": "good", "confidence": 1.0,
            "status": "working", "token_usage": None,
            "waiting_for_approval": False, "approval_comment": None,
        }
        app = self._graph.compile(checkpointer=self._checkpointer)
        final_state = app.invoke(initial_state)
        return AgentResult(
            agent_name=self.name,
            status=AgentStatus(final_state.get("status")),
            output=final_state.get("output"),
            quality_grade=QualityGrade(final_state.get("quality_grade", "good")),
            confidence=final_state.get("confidence", 1.0),
        )

    def interrupt_for_approval(self, output, quality_grade, approval_request=None):
        """Human-in-the-loop: прерывает выполнение, запрашивает аппрув."""
        response = interrupt({
            "type": "agent_approval",
            "agent_name": self.name,
            "quality_grade": quality_grade.value,
            "output": output,
            "request": approval_request or f"Агент {self.name} запрашивает аппрув",
        })
        return response
```

### 3.3 PM-Agent Node Example

```python
# agents/pm_agent.py

from langgraph.graph import START, StateGraph
from agents.base_langgraph_agent import BaseLangGraphAgent, AgentState
from agents.base_agent import AgentResult, AgentStatus, QualityGrade


class PMState(AgentState):
    epic_description: str
    deadline: str
    sprint_backlog: list
    milestones: list
    blockers: list


async def decompose_epic_node(state: PMState) -> dict:
    """Node: декомпозирует эпик через GigaChat."""
    prompt = f"Разложи эпик: {state['epic_description']}, дедлайн: {state['deadline']}"
    response = await agent_instance.call_llm(prompt, max_tokens=8192)

    if response.is_error:
        return {"status": "error", "quality_grade": "failed"}

    backlog = json.loads(response.content).get("sprint_backlog", [])
    return {
        "sprint_backlog": backlog,
        "output": backlog,
        "quality_grade": "good",
        "token_usage": {"prompt_tokens": response.usage.prompt_tokens},
    }


def quality_gate_node(state: PMState) -> dict:
    """Quality Gate: проверяет backlog, запрашивает аппрув."""
    backlog = state.get("sprint_backlog", [])
    if not backlog:
        return {"quality_grade": "needs_revision", "status": "waiting_approval"}

    # Human-in-the-loop
    agent_instance.interrupt_for_approval(
        output=backlog[:3],
        quality_grade=QualityGrade.GOOD,
        approval_request="Аппрув спринт-бэклога?",
    )
    return {"quality_grade": "excellent", "status": "working", "confidence": 0.95}


def route_after_qg(state: PMState) -> str:
    if state["quality_grade"] in ("excellent", "good"):
        return "end"
    return "retry"


class PMAgent(BaseLangGraphAgent):
    _model_key = "default_model"

    def get_system_prompt(self) -> str:
        return "Ты — PM-агент АвтоКулибин..."

    def _build_graph(self) -> StateGraph:
        graph = StateGraph(PMState)
        graph.add_node("decompose_epic", decompose_epic_node)
        graph.add_node("quality_gate", quality_gate_node)

        graph.add_edge(START, "decompose_epic")
        graph.add_edge("decompose_epic", "quality_gate")
        graph.add_conditional_edges(
            "quality_gate", route_after_qg,
            {"end": END, "retry": "decompose_epic"},
        )
        return graph

    async def decompose_epic(self, epic_description, deadline, **kwargs):
        return await self.execute({
            "epic_description": epic_description,
            "deadline": deadline,
            **kwargs,
        })
```

### 3.4 Pipeline Orchestrator

```python
# orchestrator/graph_builder.py

from langgraph.graph import StateGraph, END


class PipelineState(TypedDict):
    epic_description: str
    deadline: str
    project_id: str

    pm_status: str
    pm_output: dict       # sprint_backlog
    pm_quality: str

    architect_status: str
    architect_output: dict  # {api_contract, data_model}
    architect_quality: str

    ai_status: str
    ai_output: dict         # {diagnostic_prompt, kb_schema}
    ai_quality: str

    final_quality: str
    final_confidence: float
    pipeline_status: str


async def run_pm_phase(state: PipelineState) -> dict:
    agent = PMAgent(name="PMAgent", checkpointer=state.get("_checkpointer"))
    result = await agent.decompose_epic(
        state["epic_description"], state["deadline"], project_id=state["project_id"])
    await agent.close()
    return {
        "pm_status": result.status.value,
        "pm_output": result.output,
        "pm_quality": result.quality_grade.value,
    }


async def run_architect_phase(state: PipelineState) -> dict:
    # Аналогично...
    ...


async def run_ai_phase(state: PipelineState) -> dict:
    # Аналогично...
    ...


def final_quality_gate(state: PipelineState) -> dict:
    """Финальный gate: все фазы → human approval."""
    phases = {
        "PM": state.get("pm_status"),
        "Architect": state.get("architect_status"),
        "AI": state.get("ai_status"),
    }
    if any(s != "working" for s in phases.values()):
        return {"final_quality": "failed", "pipeline_status": "failed"}

    # Human-in-the-loop
    interrupt({"type": "pipeline_approval", "phases": phases})
    return {"final_quality": "approved", "pipeline_status": "completed", "final_confidence": 0.9}


def build_pipeline(checkpointer=None) -> StateGraph:
    graph = StateGraph(PipelineState)

    graph.add_node("pm", run_pm_phase)
    graph.add_node("architect", run_architect_phase)
    graph.add_node("ai", run_ai_phase)
    graph.add_node("final_gate", final_quality_gate)

    # Sequential pipeline
    graph.add_edge(START, "pm")
    graph.add_edge("pm", "architect")
    graph.add_edge("architect", "ai")
    graph.add_edge("ai", "final_gate")
    graph.add_edge("final_gate", END)

    return graph.compile(checkpointer=checkpointer)
```

### 3.5 Usage

```python
# main.py — запуск pipeline

from orchestrator.graph_builder import build_pipeline
from orchestrator.checkpointers import get_checkpointer_dev

# Dev: MemorySaver (in-memory)
pipeline = build_pipeline(get_checkpointer_dev())

# Invoke
result = pipeline.invoke({
    "epic_description": "Реализовать диагностику через AI",
    "deadline": "2026-12-01",
    "project_id": "autokulibin",
})

print(f"Pipeline status: {result['pipeline_status']}")
print(f"PM backlog: {result['pm_output']}")
print(f"Architecture: {result['architect_output']}")
print(f"AI prompts: {result['ai_output']}")
```

### 3.6 Структура проекта (обновлённая)

```
autokulibin-agents/
├── agents/
│   ├── __init__.py
│   ├── base_agent.py           # Legacy base (Pydantic dataclasses)
│   ├── base_langgraph_agent.py # ✅ LangGraph base: StateGraph, interrupt, checkpointer
│   ├── pm_agent.py             # ✅ LangGraph: PM State, nodes, workflow
│   ├── architect_agent.py      # ✅ LangGraph: Architect State, nodes, workflow
│   ├── ai_agent.py             # ✅ LangGraph: AI State, nodes, workflow
│   ├── security_agent.py       # P0 (реализовать после P0-ядра)
│   ├── designer_agent.py       # P0
│   ├── backend_agent.py        # P0
│   ├── qa_agent.py             # P0
│   ├── frontend_ios_agent.py   # P1
│   ├── frontend_android_agent.py # P1
│   ├── db_agent.py             # P1
│   ├── devops_agent.py         # P1
│   └── bus_tester_agent.py     # P1
├── clients/
│   ├── __init__.py
│   └── gigachat_client.py      # ✅ Typed GigaChat client (retry, rate-limit)
├── config/
│   ├── __init__.py
│   └── settings.py             # ✅ Pydantic Settings
├── orchestrator/
│   ├── __init__.py
│   ├── checkpointers.py        # ✅ SQLite / PostgreSQL factories
│   └── graph_builder.py        # ✅ Pipeline orchestrator
├── tests/
│   ├── __init__.py
│   ├── test_gigachat_client.py # ✅ 12 tests
│   └── test_langgraph_agents.py # ✅ 10 tests
├── .env.example                # ✅ Config template
├── requirements.txt            # ✅ Updated
└── main.py
```

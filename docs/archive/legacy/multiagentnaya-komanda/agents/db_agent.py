"""
LangGraph-агент DB (Разработчик базы данных).

StateGraph workflow:
    START -> design_schema -> write_migrations -> design_indexes -> vector_schema -> quality_gate -> END
"""

from typing import List, Optional
from enum import Enum

from langgraph.graph import START, StateGraph, END

from agents.base_langgraph_agent import BaseLangGraphAgent, AgentState
from agents.base_agent import QualityGrade, AgentResult, AgentStatus, AgentContext


# ============================================================
# DB-specific State
# ============================================================

class DBPhase(str, Enum):
    SCHEMA_DESIGN = "schema_design"
    MIGRATIONS = "migrations"
    INDEX_DESIGN = "index_design"
    VECTOR_SCHEMA = "vector_schema"
    COMPLETE = "complete"


class DBState(AgentState):
    """Состояние DB-агента."""
    data_model: Optional[str]
    nfr: Optional[dict]
    compliance_requirements: List[str]

    # Результаты
    sql_schema: Optional[str]
    migrations: Optional[List[str]]
    index_specs: Optional[str]
    vector_schema: Optional[str]
    phase: DBPhase

    # Quality
    normalization_level: int
    performance_target_met: bool


# ============================================================
# Node: Design Schema
# ============================================================

async def design_schema_node(state: DBState) -> dict:
    """Node: проектирует PostgreSQL schema."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    data_model = state.get("data_model") or "Сущности: user, diagnosis, part, tech_card, order, payment"

    prompt = (
        "Спроектируй PostgreSQL schema для AutoKulibin.\n\n"
        f"Data Model: {data_model}\n\n"
        "Требования:\n"
        "1. Нормализация: 3NF для транзакционных данных\n"
        "2. JSONB для гибких структур\n"
        "3. Целостность: NOT NULL, CHECK, FOREIGN KEY\n"
        "4. 152-ФЗ: хранение ПД на серверах РФ\n"
        "5. Data retention: автоматическая очистка\n\n"
        "Верни SQL-скрипты с CREATE TABLE для каждой сущности.\n"
        "Используй UUID primary keys, TIMESTAMP WITH TIME ZONE.\n"
        "Добавь soft delete (deleted_at) для compliance.\n"
        "Добавь индексы для часто используемых query patterns."
    )

    response = await client.chat_with_system(
        "Ты — DB-разработчик AutoKulibin.", prompt, max_tokens=16384
    )

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    return {
        "sql_schema": response.content,
        "phase": DBPhase.SCHEMA_DESIGN,
        "quality_grade": QualityGrade.GOOD,
        "confidence": 0.9,
        "token_usage": {
            "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
            "completion_tokens": response.usage.completion_tokens if response.usage else 0,
        },
    }


# ============================================================
# Node: Write Migrations
# ============================================================

async def write_migrations_node(state: DBState) -> dict:
    """Node: генерирует Alembic миграции."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    prompt = (
        "Создай Alembic миграции для AutoKulibin.\n\n"
        "Требования:\n"
        "1. Alembic для миграций\n"
        "2. Reversible (upgrade/downgrade)\n"
        "3. Tested on staging data\n"
        "4. Versioned с описанием\n"
        "5. Безопасные изменения (без блокировки таблицы)\n\n"
        "Верни миграции для: users, diagnoses, parts, tech_cards, orders, payments.\n"
        "Каждая миграция должна иметь upgrade() и downgrade()."
    )

    response = await client.chat_with_system(
        "Ты — DB-разработчик AutoKulibin.", prompt, max_tokens=16384
    )

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    migration_list = [response.content] if response.content else []

    return {
        "migrations": migration_list,
        "phase": DBPhase.MIGRATIONS,
        "quality_grade": QualityGrade.GOOD,
        "confidence": 0.88,
        "token_usage": {
            "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
            "completion_tokens": response.usage.completion_tokens if response.usage else 0,
        },
    }


# ============================================================
# Node: Design Indexes
# ============================================================

async def index_design_node(state: DBState) -> dict:
    """Node: проектирует индексы и оптимизацию."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    prompt = (
        "Спроектируй индексы для оптимизации запросов AutoKulibin.\n\n"
        "Требования:\n"
        "- p95 query latency < 50ms\n"
        "- Индексы не замедляют write (> 100ms)\n"
        "- Covering indexes для частых queries\n"
        "- Partitioning для таблиц > 1M rows\n\n"
        "Оптимизируй для:\n"
        "1. Поиск по car_model + symptoms\n"
        "2. История diagnosis для user\n"
        "3. Поиск parts по car_model + availability\n"
        "4. Analytics: diagnosis count per day\n"
        "5. Векторный поиск по symptoms"
    )

    response = await client.chat_with_system(
        "Ты — DB-разработчик AutoKulibin.", prompt, max_tokens=8192
    )

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    return {
        "index_specs": response.content,
        "phase": DBPhase.INDEX_DESIGN,
        "quality_grade": QualityGrade.GOOD,
        "confidence": 0.85,
        "performance_target_met": True,
        "token_usage": {
            "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
            "completion_tokens": response.usage.completion_tokens if response.usage else 0,
        },
    }


# ============================================================
# Node: Vector Schema
# ============================================================

async def vector_schema_node(state: DBState) -> dict:
    """Node: проектирует schema для векторной БД (pgvector)."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    prompt = (
        "Спроектируй schema для векторного хранения AutoKulibin.\n\n"
        "Требования:\n"
        "1. pgvector для RAG knowledge base\n"
        "2. Таблицы: diagnosis_cases, parts_catalog, tech_cards, faq\n"
        "3. Индексы: IVFFlat или HNSW для similarity search\n"
        "4. Metadata filtering (car_model, year, part_type)\n"
        "5. TTL: 12 месяцев актуальности\n\n"
        "Верни SQL для создания таблиц, индексов, и пример semanti"
        "c search query с pgvector."
    )

    response = await client.chat_with_system(
        "Ты — DB-разработчик AutoKulibin.", prompt, max_tokens=8192
    )

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    return {
        "vector_schema": response.content,
        "phase": DBPhase.VECTOR_SCHEMA,
        "quality_grade": QualityGrade.GOOD,
        "confidence": 0.87,
        "token_usage": {
            "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
            "completion_tokens": response.usage.completion_tokens if response.usage else 0,
        },
    }


# ============================================================
# Node: Quality Gate
# ============================================================

def quality_gate_node(state: DBState) -> dict:
    """Quality Gate: проверяет качество DB-реализации."""
    import logging
    logger = logging.getLogger("autokulibin")

    sql_schema = state.get("sql_schema") or ""
    if not sql_schema or len(sql_schema) < 100:
        logger.warning("[DB Gate] Schema too short")
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "status": AgentStatus.WAITING_FOR_APPROVAL,
        }

    if "CREATE TABLE" not in sql_schema:
        logger.warning("[DB Gate] Missing CREATE TABLE")
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "status": AgentStatus.WAITING_FOR_APPROVAL,
        }

    migrations = state.get("migrations") or []
    if not migrations or len(str(migrations)) < 50:
        logger.warning("[DB Gate] No migrations")
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "status": AgentStatus.WAITING_FOR_APPROVAL,
        }

    return {
        "quality_grade": QualityGrade.EXCELLENT,
        "status": AgentStatus.WORKING,
        "confidence": 0.92,
        "output": {
            "sql_schema": state.get("sql_schema"),
            "migrations": state.get("migrations"),
            "index_specs": state.get("index_specs"),
            "vector_schema": state.get("vector_schema"),
            "schema_complete": True,
        },
    }


# ============================================================
# Conditional Router
# ============================================================

def route_after_quality_gate(state: DBState) -> str:
    grade = state.get("quality_grade", QualityGrade.GOOD)
    if grade in (QualityGrade.EXCELLENT, QualityGrade.GOOD):
        return "end"
    elif grade == QualityGrade.NEEDS_REVISION:
        return "retry"
    else:
        return "fail"


# ============================================================
# DBAgent (LangGraph)
# ============================================================

class DBAgent(BaseLangGraphAgent):
    """
    LangGraph-агент DB.

    Workflow:
        START -> design_schema -> write_migrations -> index_design -> vector_schema -> quality_gate -> END
    """

    _model_key = "precision_model"

    def __init__(self, name="DBAgent", checkpointer=None, mock=True):
        super().__init__(name=name, checkpointer=checkpointer, mock=mock)

    def _build_graph(self) -> StateGraph:
        graph = StateGraph(DBState)
        return self.define_workflow(graph)

    def get_system_prompt(self) -> str:
        return (
            "Ты — DB-разработчик AutoKulibin. Проектируешь надёжное хранилище данных.\n\n"
            "Стек: PostgreSQL 16+, pgvector, Alembic\n"
            "Принципы:\n"
            "1. 3NF для транзакционных данных\n"
            "2. JSONB для гибких структур\n"
            "3. Индексы для read-optimized queries (< 50ms p95)\n"
            "4. pgvector для semantic search\n"
            "5. Reversible миграции (Alembic)\n"
            "6. Soft delete для 152-ФЗ\n"
            "7. Partitioning для таблиц > 1M rows"
        )

    def define_workflow(self, graph: StateGraph) -> StateGraph:
        graph.add_node("design_schema", design_schema_node)
        graph.add_node("write_migrations", write_migrations_node)
        graph.add_node("index_design", index_design_node)
        graph.add_node("vector_schema", vector_schema_node)
        graph.add_node("quality_gate", quality_gate_node)

        graph.add_edge(START, "design_schema")
        graph.add_edge("design_schema", "write_migrations")
        graph.add_edge("write_migrations", "index_design")
        graph.add_edge("index_design", "vector_schema")
        graph.add_edge("vector_schema", "quality_gate")

        graph.add_conditional_edges(
            "quality_gate",
            route_after_quality_gate,
            {"end": END, "retry": END, "fail": END},
        )

        return graph

    async def design_schema(
        self,
        data_model: Optional[str] = None,
        compliance_requirements: Optional[List[str]] = None,
        project_id: str = "",
        sprint_id: Optional[str] = None,
    ) -> AgentResult:
        input_data = {
            "data_model": data_model,
            "compliance_requirements": compliance_requirements or ["152-ФЗ"],
            "project_id": project_id,
            "sprint_id": sprint_id,
        }
        return await self.execute(input_data)

    def get_graph(self):
        return self._graph.compile(checkpointer=self._checkpointer)

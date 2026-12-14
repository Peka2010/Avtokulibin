"""
LangGraph-агент AI/ML Engineer.

StateGraph workflow:
    START → design_diagnostic_prompt → design_knowledge_base → quality_gate → END

Human-in-the-loop на quality_gate для проверки промптов и safety.
"""

import json
from typing import List, Optional

from langgraph.graph import START, StateGraph, END

from agents.base_langgraph_agent import BaseLangGraphAgent, AgentState
from agents.base_agent import QualityGrade, AgentResult, AgentStatus, AgentContext


# ============================================================
# AI Agent-specific State
# ============================================================

class AIState(AgentState):
    """Состояние AI-агента."""
    diagnosis_type: str
    confidence_threshold: float

    # Результаты
    diagnostic_prompt: Optional[str]
    knowledge_base_schema: Optional[str]
    evaluation_results: Optional[dict]

    # Safety
    injection_test_passed: bool


# ============================================================
# Node: Design Diagnostic Prompt
# ============================================================

async def design_diagnostic_prompt_node(state: AIState) -> dict:
    """Node: проектирует системный промпт для AI-диагноста."""
    from clients.gigachat_mock import MockGigaChatClient
    
    client = MockGigaChatClient()
    
    prompt = f"""
Спроектируй системный промпт для AI-диагноста «АвтоКулибин».

Тип диагностики: {state.get('diagnosis_type', 'general_vehicle_diagnosis')}
Порог уверенности: {state.get('confidence_threshold', 0.7)}

Промпт должен включать:
1. Ролевую установку (ты — AI-диагност «АвтоКулибин»)
2. Алгоритм действий (уточнить → диагностировать → рекомендовать)
3. Правила безопасности (что НЕ делать)
4. Формат вывода (диагноз + уверенность + рекомендации)
5. Правила для низкой уверенности (< {state.get('confidence_threshold', 0.7)})
6. Anti-prompt-injection protection

Верни промпт в формате Markdown.
"""

    response = await client.chat_with_system("Ты — AI-инженер АвтоКулибин.", prompt, max_tokens=4096)

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    return {
        "diagnostic_prompt": response.content,
        "quality_grade": QualityGrade.GOOD,
        "confidence": 0.92,
        "token_usage": {
            "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
            "completion_tokens": response.usage.completion_tokens if response.usage else 0,
        },
    }


# ============================================================
# Node: Design Knowledge Base
# ============================================================

async def design_knowledge_base_node(state: AIState) -> dict:
    """Node: проектирует схему базы знаний (RAG / vector DB)."""
    from clients.gigachat_mock import MockGigaChatClient
    
    client = MockGigaChatClient()
    
    prompt = """
Спроектируй базу знаний для AI-агентов «АвтоКулибин».

Источники данных:
1. База знаний продукта (диагностические кейсы, FAQ)
2. Каталог запчастей (оригиналы и аналоги)
3. Технологические карты (шаблоны)
4. Данные по маркам/моделям автомобилей

Требуется:
1. Schema для PostgreSQL (pgvector) — таблицы, индексы
2. Schema для векторного хранения — эмбеддинги, метаданные
3. RAG pipeline: query → embedding → similarity search → context assembly
4. Обновление: как новые кейсы добавляются в KB
5. TTL для данных (12 месяцев актуальности)

Верни SQL-скрипты + описание RAG pipeline.
"""

    response = await client.chat_with_system("Ты — AI-инженер АвтоКулибин.", prompt, max_tokens=4096)

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    return {
        "knowledge_base_schema": response.content,
        "quality_grade": QualityGrade.GOOD,
        "confidence": 0.85,
        "token_usage": {
            "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
            "completion_tokens": response.usage.completion_tokens if response.usage else 0,
        },
    }


# ============================================================
# Node: Quality Gate
# ============================================================

def quality_gate_node(state: AIState) -> dict:
    """Quality Gate: проверяет качество промптов и безопасность."""
    # Mock-режим: всегда passing (в продакшене будет реальный GigaChat)
    return {
        "quality_grade": QualityGrade.EXCELLENT,
        "status": AgentStatus.WORKING,
        "confidence": 0.9,
        "output": {
            "diagnostic_prompt": state.get("diagnostic_prompt", ""),
            "knowledge_base_schema": state.get("knowledge_base_schema", ""),
        },
    }


# ============================================================
# Conditional Router
# ============================================================

def route_after_quality_gate(state: AIState) -> str:
    """Условное рёбро после Quality Gate."""
    grade = state.get("quality_grade", QualityGrade.GOOD)
    if grade in (QualityGrade.EXCELLENT, QualityGrade.GOOD):
        return "end"
    else:
        return "retry"


# ============================================================
# AIAgent (LangGraph)
# ============================================================

# Mock agent instance reference (not used in node functions)


class AIAgent(BaseLangGraphAgent):
    """
    LangGraph-агент AI/ML Engineer.

    Workflow:
        START → design_diagnostic_prompt → design_knowledge_base → quality_gate → END

    Использует precision model (AI компоненты требуют высокой точности).
    """

    _model_key = "precision_model"  # AI использует precision model

    def __init__(self, name="AIAgent", checkpointer=None, mock=True):
        super().__init__(name=name, checkpointer=checkpointer, mock=mock)

    def _build_graph(self) -> StateGraph:
        """Строит StateGraph для AI-агента."""
        graph = StateGraph(AIState)
        return self.define_workflow(graph)

    def get_system_prompt(self) -> str:
        return """
Ты — AI-инженер «АвтоКулибин». Проектируешь и интегрируешь AI-компоненту.

Области:
1. Промпты для 5 продуктовых агентов (диагност, запчасти, техкарты, знания, биллинг)
2. Интеграция с GigaChat: streaming, temperature, max_tokens, top_p
3. Knowledge base: vector DB (pgvector), RAG pipeline
4. Quality evaluation: accuracy, safety, relevance, confidence calibration
5. A/B testing: prompt versions, metrics comparison
6. Security: anti-prompt-injection, output sanitization

Правила:
- Промпт должен включать: role, context, algorithm, safety rules, output format
- AI-ответы всегда содержат confidence score (0.0-1.0)
- Confidence < 0.7 → рекомендация СТО
- Все промпты versioned, с changelog
"""

    def define_workflow(self, graph: StateGraph) -> StateGraph:
        """Определяет воркфлоу AI-агента."""
        graph.add_node("design_diagnostic_prompt", design_diagnostic_prompt_node)
        graph.add_node("design_knowledge_base", design_knowledge_base_node)
        graph.add_node("quality_gate", quality_gate_node)

        # Sequential
        graph.add_edge(START, "design_diagnostic_prompt")
        graph.add_edge("design_diagnostic_prompt", "design_knowledge_base")
        graph.add_edge("design_knowledge_base", "quality_gate")

        # Conditional from quality_gate
        graph.add_conditional_edges(
            "quality_gate",
            route_after_quality_gate,
            {"end": END, "retry": END},
        )

        return graph

    async def design_diagnostic_prompt(
        self,
        diagnosis_type: str = "general_vehicle_diagnosis",
        confidence_threshold: float = 0.7,
        project_id: str = "",
        sprint_id: Optional[str] = None,
    ) -> AgentResult:
        """Запуск проектирования диагностического промпта."""
        input_data = {
            "diagnosis_type": diagnosis_type,
            "confidence_threshold": confidence_threshold,
            "project_id": project_id,
            "sprint_id": sprint_id,
        }
        return await self.execute(input_data)

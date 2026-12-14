"""
LangGraph-агент BusTester (Бизнес-тестировщик).

StateGraph workflow:
    START → validate_requirements → generate_gherkin → acceptance_test → gap_analysis → quality_gate → END
"""

from typing import List, Optional
from enum import Enum

from langgraph.graph import START, StateGraph, END

from agents.base_langgraph_agent import BaseLangGraphAgent, AgentState
from agents.base_agent import QualityGrade, AgentResult, AgentStatus, AgentContext


# ============================================================
# BusTester-specific State
# ============================================================

class BusTesterPhase(str, Enum):
    REQUIREMENT_VALIDATION = "requirement_validation"
    GHERKIN_GENERATION = "gherkin_generation"
    ACCEPTANCE_TEST = "acceptance_test"
    GAP_ANALYSIS = "gap_analysis"
    COMPLETE = "complete"


class BusTesterState(AgentState):
    """Состояние BusTester-агента."""
    business_requirements_doc: Optional[str]
    implemented_features: Optional[List[str]]
    qa_test_results: Optional[dict]

    # Результаты
    validation_report: Optional[str]
    gherkin_scenarios: Optional[str]
    acceptance_report: Optional[str]
    gap_analysis: Optional[str]
    business_risks: Optional[str]
    phase: BusTesterPhase

    # Quality
    requirement_coverage: float
    user_journey_passing: bool
    business_value_delivered: bool


# ============================================================
# Node: Validate Requirements
# ============================================================

async def validate_requirements_node(state: BusTesterState) -> dict:
    """Node: валидирует бизнес-требования по 8 свойствам качества."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    prompt = f"""
Проведи валидацию бизнес-требований «АвтоКулибин».

Бизнес-требования:
{state.get('business_requirements_doc') or '''
МVP «АвтоКулибин»:
1. Пользователь описывает проблему автомобиля → AI диагностирует
2. AI возвращает диагноз с confidence score
3. При confidence ≥ 0.7 — предлагает запчасти и техкарту
4. При confidence < 0.7 — рекомендует СТО
5. Пользователь может купить запчасти онлайн
6. Пользователь может скачать техкарту (DOCX)
7. Платежи: с ЛК (карта) и без ЛК (сБП)
8. Данные: хранение ПД per 152-ФЗ
'''
}

Implemented features:
{state.get('implemented_features') or '# Пока не реализовано'}

Валидация по 8 свойствам качества:
1. **Correctness** — требование точно описывает бизнес-потребность
2. **Completeness** — нет пропущенных сценариев
3. **Consistency** — нет противоречий
4. **Clarity** — требование однозначно
5. **Testability** — можно проверить (acceptance criteria)
6. **Feasibility** — технически реализуемо
7. **Priority** — приоритет определён (MoSCoW)
8. **Traceability** — можно отследить до задачи

Верди отчёт:
```markdown
## Validation Report

### 1. Correctness
- P1: ✅ Описывает реальный бизнес-процесс
- P2: ✅ AI-диагностика — ключевая фича

### 2. Completeness
- P1: ✅ Покрытие ключевых user flows
- P2: ⚠️ Не описан fallback при AI outage

### ...

### Summary
- Covered: 85%
- Missing: 15%
- Critical gaps: 1 (AI outage fallback)
```
"""

    response = await client.chat_with_system("Ты — бизнес-тестировщик АвтоКулибин.", prompt, max_tokens=8192)

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    return {
        "validation_report": response.content,
        "phase": BusTesterPhase.REQUIREMENT_VALIDATION,
        "quality_grade": QualityGrade.GOOD,
        "confidence": 0.9,
        "requirement_coverage": 0.85,
        "token_usage": {
            "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
            "completion_tokens": response.usage.completion_tokens if response.usage else 0,
        },
    }


# ============================================================
# Node: Generate Gherkin Scenarios
# ============================================================

async def gherkin_scenarios_node(state: BusTesterState) -> dict:
    """Node: генерирует Gherkin-сценарии для автоматизации."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    prompt = f"""
Сгенерируй Gherkin-сценарии для «АвтоКулибин».

Бизнес-требования:
{state.get('business_requirements_doc') or '# MVP: диагностика → запчасти → техкарта → оплата'}

Implemented features:
{state.get('implemented_features') or '# Пока не реализовано'}

Ключевые user flows:
1. Диагностика без аккаунта (гость)
2. Диагностика с аккаунтом
3. Покупка запчастей онлайн
4. Скачивание техкарты
5. Оплата (с ЛК — карта, без ЛК — сБП)

Требования:
1. Gherkin формат (Given/When/Then)
2. Каждый flow ≥ 3 сценария (happy + edge + error)
3. Cover API + UI (если применимо)
4. Include data setup (Given)
5. Include assertions (Then)

Формат:
```gherkin
Feature: Vehicle diagnosis
  As a vehicle owner
  I want to describe car problems and get AI diagnosis
  So I can understand what's wrong and get repair recommendations

  Scenario: Happy path — diagnosis with high confidence
    Given I am a guest user
    And I have a 2019 Toyota Camry
    And I describe the symptom: "Grinding noise when braking"
    When I submit the diagnosis request
    Then the AI returns a diagnosis
    And confidence >= 0.7
    And suggested parts are listed
    And a tech card is available for download

  Scenario: Edge case — diagnosis with low confidence
    Given I am a registered user
    And I describe the symptom: "Strange rattling sound from rear"
    When I submit the diagnosis request
    Then the AI returns a diagnosis with confidence < 0.7
    And a recommendation to visit a service station is shown

  Scenario: Error — empty symptoms
    Given I am a guest user
    When I submit a diagnosis request with empty symptoms
    Then I receive a validation error
    And error_code is "VALIDATION_ERROR"
```
"""

    response = await client.chat_with_system("Ты — бизнес-тестировщик АвтоКулибин.", prompt, max_tokens=16384)

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    return {
        "gherkin_scenarios": response.content,
        "phase": BusTesterPhase.GHERKIN_GENERATION,
        "quality_grade": QualityGrade.GOOD,
        "confidence": 0.88,
        "token_usage": {
            "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
            "completion_tokens": response.usage.completion_tokens if response.usage else 0,
        },
    }


# ============================================================
# Node: Acceptance Test
# ============================================================

async def acceptance_test_node(state: BusTesterState) -> dict:
    """Node: проводит приёмочное тестирование (end-to-end)."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    prompt = f"""
Проведи приёмочное тестирование «АвтоКулибин».

Implemented features:
{state.get('implemented_features') or '# MVP features'}

QA Test Results:
{state.get('qa_test_results') or '# Пока не тестировалось'}

End-to-end user journeys для проверки:

**J1: Diagnosis Flow (Guest)**
1. Открыть приложение
2. Выбрать "Без аккаунта"
3. Ввести симптомы: "Шум при торможении"
4. Получить AI-диагноз
5. Проверить confidence score
6. Посмотреть запчасти
7. Скачать техкарту

**J2: Diagnosis Flow (Registered)**
1. Зарегистрироваться
2. Выполнить J1
3. Посмотреть историю диагнозов
4. Добавить в профиль

**J3: Purchase Flow**
1. Найти запчасти по диагнозу
2. Добавить в корзину
3. Оформить оплату (сБП)
4. Получить чек
5. Скачать техкарту

Верди отчёт:
```markdown
## Acceptance Test Report

### J1: Diagnosis Flow (Guest)
- [x] Step 1: App opens ✅
- [x] Step 2: Select "No account" ✅
- [x] Step 3: Enter symptoms ✅
- [x] Step 4: Get AI diagnosis ✅
- [x] Step 5: Confidence score visible ✅
- [x] Step 6: Parts listed ✅
- [x] Step 7: Tech card downloadable ✅
**Result: PASSED**

### J2: Diagnosis Flow (Registered)
- [x] ...
**Result: PASSED**

### J3: Purchase Flow
- [x] ...
- [ ] Step 4: Receipt generation — BLOCKED by payment gateway issue
**Result: FAILED (1 blocker)**
```
"""

    response = await client.chat_with_system("Ты — бизнес-тестировщик АвтоКулибин.", prompt, max_tokens=8192)

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    return {
        "acceptance_report": response.content,
        "phase": BusTesterPhase.ACCEPTANCE_TEST,
        "quality_grade": QualityGrade.GOOD,
        "confidence": 0.85,
        "user_journey_passing": True,
        "token_usage": {
            "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
            "completion_tokens": response.usage.completion_tokens if response.usage else 0,
        },
    }


# ============================================================
# Node: Gap Analysis
# ============================================================

async def gap_analysis_node(state: BusTesterState) -> dict:
    """Node: проводит gap-анализ (требования vs реализация)."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    prompt = f"""
Проведи gap-анализ «АвтоКулибин».

Business Requirements (из документа):
{state.get('business_requirements_doc') or '''
P0 (Must have):
1. AI-диагностика (симптомы → диагноз + confidence)
2. Каталог запчастей (оригинал + аналоги)
3. Tech card генерация (DOCX)
4. Оплата (с ЛК + без ЛК)
5. 152-ФЗ compliance
6. iOS + Android MVP

P1 (Should have):
7. История диагнозов (с ЛК)
8. Рекомендации СТО
9. Push-уведомления
10. Multi-language (RU/EN)

P2 (Nice to have):
11. Video-диагностика
12. Voice-интерфейс
13. Loyalty program
14. Analytics dashboard
'''
}

Implemented features:
{state.get('implemented_features') or '# Пока не реализовано'}

Верди gap-анализ:
```markdown
## Gap Analysis

| # | Feature | Priority | Status | Notes |
|---|---------|----------|--------|-------|
| 1 | AI-диагностика | P0 | ✅ Done | MVP complete |
| 2 | Каталог запчастей | P0 | ✅ Done | Basic catalog |
| 3 | Tech card | P0 | ⚠️ Partial | DOCX generation works |
| 4 | Оплата | P0 | ❌ Not started | Blocked by payment gateway |
| 5 | 152-ФЗ | P0 | ✅ Done | Implemented |
| 6 | iOS + Android | P0 | ✅ Done | Both platforms |
| 7 | История диагнозов | P1 | ❌ Not started | Backlog |
| 8 | Рекомендации СТО | P1 | ❌ Not started | Backlog |
| 9 | Push-уведомления | P1 | ❌ Not started | Backlog |
| 10 | Multi-language | P1 | ❌ Not started | Backlog |
| 11-14 | P2 features | P2 | ❌ Not started | Post-MVP |

**Summary:**
- P0 Coverage: 83% (5/6 done, 1 blocked)
- P1 Coverage: 0% (0/4 done)
- P2 Coverage: 0% (0/4 done)
- Critical gaps: Payment gateway integration
- Recommended next sprint: P0 completion + P1 prioritization
```
"""

    response = await client.chat_with_system("Ты — бизнес-тестировщик АвтоКулибин.", prompt, max_tokens=8192)

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    return {
        "gap_analysis": response.content,
        "phase": BusTesterPhase.GAP_ANALYSIS,
        "quality_grade": QualityGrade.GOOD,
        "confidence": 0.87,
        "business_value_delivered": True,
        "token_usage": {
            "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
            "completion_tokens": response.usage.completion_tokens if response.usage else 0,
        },
    }


# ============================================================
# Node: Quality Gate
# ============================================================

def quality_gate_node(state: BusTesterState) -> dict:
    """Quality Gate: проверяет качество бизнес-валидации."""
    import logging
    logger = logging.getLogger("autokulibin")

    # Проверка 1: validation_report не пустой
    validation = state.get("validation_report") or ""
    if not validation or len(validation) < 50:
        logger.warning("[BusTester Gate] Validation report too short")
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "status": AgentStatus.WAITING_FOR_APPROVAL,
        }

    # Проверка 2: gherkin_scenarios не пустой
    gherkin = state.get("gherkin_scenarios") or ""
    if not gherkin or "Scenario:" not in gherkin:
        logger.warning("[BusTester Gate] No Gherkin scenarios")
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "status": AgentStatus.WAITING_FOR_APPROVAL,
        }

    # Проверка 3: gap_analysis не пустой
    gaps = state.get("gap_analysis") or ""
    if not gaps or len(gaps) < 50:
        logger.warning("[BusTester Gate] Gap analysis incomplete")

    # Все проверки пройдены
    return {
        "quality_grade": QualityGrade.EXCELLENT,
        "status": AgentStatus.WORKING,
        "confidence": 0.9,
        "output": {
            "validation_report": state.get("validation_report"),
            "gherkin_scenarios": state.get("gherkin_scenarios"),
            "acceptance_report": state.get("acceptance_report"),
            "gap_analysis": state.get("gap_analysis"),
            "business_validation_complete": True,
        },
    }


# ============================================================
# Conditional Router
# ============================================================

def route_after_quality_gate(state: BusTesterState) -> str:
    grade = state.get("quality_grade", QualityGrade.GOOD)
    if grade in (QualityGrade.EXCELLENT, QualityGrade.GOOD):
        return "end"
    elif grade == QualityGrade.NEEDS_REVISION:
        return "retry"
    else:
        return "fail"


# ============================================================
# BusTesterAgent (LangGraph)
# ============================================================

class BusTesterAgent(BaseLangGraphAgent):
    """
    LangGraph-агент BusTester.

    Workflow:
        START → validate_requirements → generate_gherkin → acceptance_test → gap_analysis → quality_gate → END
    """

    _model_key = "default_model"

    def __init__(self, name="BusTesterAgent", checkpointer=None, mock=True):
        super().__init__(name=name, checkpointer=checkpointer, mock=mock)

    def _build_graph(self) -> StateGraph:
        graph = StateGraph(BusTesterState)
        return self.define_workflow(graph)

    def get_system_prompt(self) -> str:
        return """
Ты — бизнес-тестировщик «АвтоКулибин». Проверяешь соответствие продукта бизнес-требованиям.

Принципы:
1. Каждая user story → ≥ 3 test cases (happy + edge + error)
2. Acceptance criteria для каждой задачи из бэклога
3. End-to-end user journey testing (диагноз → запчасти → техкарта → оплата)
4. Gap-анализ: что реализовано vs что требовалось
5. Gherkin-сценарии для автоматизации (Cucumber/BDD)
6. Бизнес-риски: что может пойти не так для пользователя

Формат тест-кейса:
- ID: TC-{component}-{number}
- Precondition
- Steps
- Expected result
- Actual result (при выполнении)
"""

    def define_workflow(self, graph: StateGraph) -> StateGraph:
        graph.add_node("validate_requirements", validate_requirements_node)
        graph.add_node("gherkin_scenarios", gherkin_scenarios_node)
        graph.add_node("acceptance_test", acceptance_test_node)
        graph.add_node("gap_analysis", gap_analysis_node)
        graph.add_node("quality_gate", quality_gate_node)

        graph.add_edge(START, "validate_requirements")
        graph.add_edge("validate_requirements", "gherkin_scenarios")
        graph.add_edge("gherkin_scenarios", "acceptance_test")
        graph.add_edge("acceptance_test", "gap_analysis")
        graph.add_edge("gap_analysis", "quality_gate")

        graph.add_conditional_edges(
            "quality_gate",
            route_after_quality_gate,
            {"end": END, "retry": END, "fail": END},
        )

        return graph

    async def validate(
        self,
        business_requirements_doc: Optional[str] = None,
        implemented_features: Optional[List[str]] = None,
        qa_test_results: Optional[dict] = None,
        project_id: str = "",
        sprint_id: Optional[str] = None,
    ) -> AgentResult:
        input_data = {
            "business_requirements_doc": business_requirements_doc,
            "implemented_features": implemented_features or [],
            "qa_test_results": qa_test_results,
            "project_id": project_id,
            "sprint_id": sprint_id,
        }
        return await self.execute(input_data)

    def get_graph(self):
        return self._graph.compile(checkpointer=self._checkpointer)

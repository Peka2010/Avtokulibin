"""
LangGraph-агент Designer (UX/UI дизайнер).

StateGraph workflow:
    START → design_user_flows → design_screen_specs → define_design_tokens → quality_gate → END
"""

from typing import List, Optional
from enum import Enum

from langgraph.graph import START, StateGraph, END

from agents.base_langgraph_agent import BaseLangGraphAgent, AgentState
from agents.base_agent import QualityGrade, AgentResult, AgentStatus, AgentContext


# ============================================================
# Designer-specific State
# ============================================================

class DesignerPhase(str, Enum):
    USER_FLOWS = "user_flows"
    SCREEN_SPECS = "screen_specs"
    DESIGN_TOKENS = "design_tokens"
    COMPLETE = "complete"


class Platform(str, Enum):
    IOS = "iOS"
    ANDROID = "Android"


class DesignerState(AgentState):
    """Состояние Designer-агента."""
    feature_description: str
    user_segments: List[str]
    brand_guidelines: Optional[str]
    platforms: List[str]

    # Результаты
    user_flows: Optional[str]
    screen_specs: Optional[str]
    design_tokens: Optional[str]
    prototype_notes: Optional[str]
    phase: DesignerPhase

    # Quality
    wcag_compliance: bool
    mobile_first: bool
    platform_consistency: bool


# ============================================================
# Node: Design User Flows
# ============================================================

async def user_flows_node(state: DesignerState) -> dict:
    """Node: проектирует пользовательские сценарии (Mermaid)."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    prompt = f"""
Спроектируй user flows для «АвтоКулибин».

Фича: {state['feature_description']}
Пользователи: {', '.join(state.get('user_segments', ['с ЛК', 'без ЛК']))}
Платформы: {', '.join(state.get('platforms', ['iOS', 'Android']))}

Экраны MVP:
1. Приветствие + выбор сегмента (с ЛК / без ЛК)
2. AI-чат (диагностика)
3. Результат диагностики (диагноз + запчасти + цена)
4. Техкарта (просмотр / скачивание)
5. Оплата (для без ЛК)
6. Профиль / история (для с ЛК)

Требования:
1. Mobile-first (375×812)
2. Progressive disclosure: простота по умолчанию
3. Offline-first: базовый контент без сети
4. Accessibility: WCAG 2.1 AA

Верни Mermaid flowchart для каждого user flow:
```mermaid
graph TD
    A[Открытие приложения] --> B{{Есть аккаунт?}}
    B -->|Да| C[Главный экран — AI-чат]
    B -->|Нет| D[Выбор сегмента]
    D --> E[Ввод симптомов]
    E --> F[AI-диагностика]
    F --> G{{Уверенность >= 0.7?}}
    G -->|Да| H[Показать диагноз + запчасти]
    G -->|Нет| I[Рекомендация СТО]
```

Опиши каждый flow пошагово.
"""

    response = await client.chat_with_system("Ты — UX/UI дизайнер АвтоКулибин.", prompt, max_tokens=8192)

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    return {
        "user_flows": response.content,
        "phase": DesignerPhase.USER_FLOWS,
        "quality_grade": QualityGrade.GOOD,
        "confidence": 0.9,
        "mobile_first": True,
        "token_usage": {
            "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
            "completion_tokens": response.usage.completion_tokens if response.usage else 0,
        },
    }


# ============================================================
# Node: Design Screen Specs
# ============================================================

async def screen_specs_node(state: DesignerState) -> dict:
    """Node: создаёт спецификации экранов."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    prompt = f"""
Создай спецификации экранов для «АвтоКулибин».

Фича: {state['feature_description']}
User flows: {state.get('user_flows', 'Не указано')}
Сегменты: {', '.join(state.get('user_segments', ['с ЛК', 'без ЛК']))}

Для каждого экрана MVP определи:
1. **Screen name** (например: DiagnosisChat)
2. **Layout** (header, content, bottom bar)
3. **Components** (ChatInput, DiagnosisResult, PartsList)
4. **States** (default, loading, error, empty)
5. **Interactions** (tap, swipe, long-press)
6. **Responsive** (375px, 414px, iPad)

Формат для каждого экрана:
```
## Screen: DiagnosisChat
### Layout
- Header: Logo + Profile icon
- Content: Chat messages area (scrollable)
- Bottom: Input bar (text + photo + voice)

### Components
- ChatBubble (user/assistant variant)
- TypingIndicator (3 dots animation)
- ChatInput (TextField + CameraButton + MicButton)
- DiagnosisCard (hidden until diagnosis ready)

### States
- Empty: "Опишите проблему автомобиля"
- Loading: TypingIndicator в чате
- Error: Retry button
- Diagnosis: DiagnosisCard shows

### Interactions
- Send: tap или Enter
- Photo: CameraButton → gallery picker
- Voice: long-press MicButton → recording UI
- DiagnosisCard: tap to expand details
```
"""

    response = await client.chat_with_system("Ты — UX/UI дизайнер АвтоКулибин.", prompt, max_tokens=16384)

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    return {
        "screen_specs": response.content,
        "phase": DesignerPhase.SCREEN_SPECS,
        "quality_grade": QualityGrade.GOOD,
        "confidence": 0.88,
        "token_usage": {
            "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
            "completion_tokens": response.usage.completion_tokens if response.usage else 0,
        },
    }


# ============================================================
# Node: Define Design Tokens
# ============================================================

async def design_tokens_node(state: DesignerState) -> dict:
    """Node: определяет design tokens (colors, typography, spacing)."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    prompt = f"""
Определи design tokens для «АвтоКулибин».

Бренд: технический, доверительный, дружелюбный тон.
Платформы: iOS (SwiftUI) + Android (Jetpack Compose).

Определи:
1. **Colors** (primary, secondary, accent, status, backgrounds)
2. **Typography** (font families, sizes, weights)
3. **Spacing** (4pt grid: 4, 8, 12, 16, 24, 32)
4. **Border radius** (8, 12, 16, 24)
5. **Shadows** (elevation 1-4)
6. **Breakpoints** (mobile, tablet)

Верни JSON для SwiftUI + Kotlin Compose:
```json
{
  "colors": {
    "primary": {"default": "#1A73E8", "onPrimary": "#FFFFFF"},
    "secondary": {"default": "#5F6368", "onSecondary": "#FFFFFF"},
    "accent": {"default": "#34A853", "onAccent": "#FFFFFF"},
    "status": {"success": "#34A853", "error": "#EA4335", "warning": "#FBBC04"},
    "background": {"default": "#FFFFFF", "surface": "#F8F9FA"},
    "text": {"primary": "#202124", "secondary": "#5F6368", "disabled": "#BDC1C6"}
  },
  "typography": {
    "display": {"font": "SF Pro Display / Roboto", "size": 34, "weight": "Bold"},
    "headline": {"font": "SF Pro Display / Roboto", "size": 24, "weight": "SemiBold"},
    "body": {"font": "SF Pro Text / Roboto", "size": 16, "weight": "Regular"},
    "caption": {"font": "SF Pro Text / Roboto", "size": 12, "weight": "Regular"}
  },
  "spacing": {
    "xs": 4, "sm": 8, "md": 12, "lg": 16, "xl": 24, "xxl": 32
  },
  "radius": {
    "sm": 8, "md": 12, "lg": 16, "xl": 24, "full": 9999
  }
}
```
"""

    response = await client.chat_with_system("Ты — UX/UI дизайнер АвтоКулибин.", prompt, max_tokens=4096)

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    return {
        "design_tokens": response.content,
        "phase": DesignerPhase.DESIGN_TOKENS,
        "quality_grade": QualityGrade.GOOD,
        "confidence": 0.92,
        "wcag_compliance": True,
        "token_usage": {
            "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
            "completion_tokens": response.usage.completion_tokens if response.usage else 0,
        },
    }


# ============================================================
# Node: Quality Gate
# ============================================================

def quality_gate_node(state: DesignerState) -> dict:
    """Quality Gate: проверяет полноту дизайн-спецификаций."""
    import logging
    logger = logging.getLogger("autokulibin")

    # Проверка 1: user_flows не пустой
    user_flows = state.get("user_flows")
    if not user_flows or len(user_flows) < 50:
        logger.warning("[Designer Gate] User flows too short")
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "status": AgentStatus.WAITING_FOR_APPROVAL,
        }

    # Проверка 2: screen_specs не пустой
    screen_specs = state.get("screen_specs")
    if not screen_specs or len(screen_specs) < 50:
        logger.warning("[Designer Gate] Screen specs too short")
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "status": AgentStatus.WAITING_FOR_APPROVAL,
        }

    # Проверка 3: design_tokens не пустой
    design_tokens = state.get("design_tokens")
    if not design_tokens or len(design_tokens) < 20:
        logger.warning("[Designer Gate] Design tokens too short")
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "status": AgentStatus.WAITING_FOR_APPROVAL,
        }

    # Проверка 4: mobile_first
    if not state.get("mobile_first", False):
        logger.warning("[Designer Gate] Mobile-first not confirmed")

    # Все проверки пройдены
    return {
        "quality_grade": QualityGrade.EXCELLENT,
        "status": AgentStatus.WORKING,
        "confidence": 0.93,
        "output": {
            "user_flows": state.get("user_flows"),
            "screen_specs": state.get("screen_specs"),
            "design_tokens": state.get("design_tokens"),
            "design_complete": True,
        },
    }


# ============================================================
# Conditional Router
# ============================================================

def route_after_quality_gate(state: DesignerState) -> str:
    """Условное рёбро после Quality Gate."""
    grade = state.get("quality_grade", QualityGrade.GOOD)
    if grade in (QualityGrade.EXCELLENT, QualityGrade.GOOD):
        return "end"
    elif grade == QualityGrade.NEEDS_REVISION:
        return "retry"
    else:
        return "fail"


# ============================================================
# DesignerAgent (LangGraph)
# ============================================================

class DesignerAgent(BaseLangGraphAgent):
    """
    LangGraph-агент Designer.

    Workflow:
        START → user_flows → screen_specs → design_tokens → quality_gate → END

    Использует default model (баланс креативности и консистентности).
    """

    _model_key = "default_model"

    def __init__(self, name="DesignerAgent", checkpointer=None, mock=True):
        super().__init__(name=name, checkpointer=checkpointer, mock=mock)

    def _build_graph(self) -> StateGraph:
        """Строит StateGraph для Designer-агента."""
        graph = StateGraph(DesignerState)
        return self.define_workflow(graph)

    def get_system_prompt(self) -> str:
        return """
Ты — UX/UI дизайнер «АвтоКулибин». Проектируешь интуитивные мобильные интерфейсы.

Принципы:
1. Mobile-first (375×812 min), 375px base
2. АвтоКулибин — доверительный, технический, дружелюбный
3. AI-чат — первичный интерфейс; минимум меню
4. Progressive disclosure: просто по умолчанию, сложно — по запросу
5. Accessibility: WCAG 2.1 AA contrast, voiceover
6. Offline-first: ключевой контент без сети

Экраны MVP:
- Приветствие + выбор сегмента
- AI-чат (диагностика)
- Результат (диагноз + запчасти + цена)
- Техкарта (просмотр/скачивание)
- Оплата (без ЛК)
- Профиль (с ЛК)
"""

    def define_workflow(self, graph: StateGraph) -> StateGraph:
        """Определяет воркфлоу Designer-агента."""
        graph.add_node("user_flows", user_flows_node)
        graph.add_node("screen_specs", screen_specs_node)
        graph.add_node("design_tokens", design_tokens_node)
        graph.add_node("quality_gate", quality_gate_node)

        graph.add_edge(START, "user_flows")
        graph.add_edge("user_flows", "screen_specs")
        graph.add_edge("screen_specs", "design_tokens")
        graph.add_edge("design_tokens", "quality_gate")

        graph.add_conditional_edges(
            "quality_gate",
            route_after_quality_gate,
            {"end": END, "retry": END, "fail": END},
        )

        return graph

    async def design(
        self,
        feature_description: str,
        user_segments: Optional[List[str]] = None,
        platforms: Optional[List[str]] = None,
        project_id: str = "",
        sprint_id: Optional[str] = None,
    ) -> AgentResult:
        """
        Запуск UX/UI дизайна.

        Args:
            feature_description: Описание фичи.
            user_segments: Сегменты пользователей.
            platforms: Целевые платформы.
            project_id: ID проекта.
            sprint_id: ID спринта.

        Returns:
            AgentResult с дизайн-артефактами.
        """
        input_data = {
            "feature_description": feature_description,
            "user_segments": user_segments or ["с ЛК", "без ЛК"],
            "platforms": platforms or ["iOS", "Android"],
            "project_id": project_id,
            "sprint_id": sprint_id,
        }
        return await self.execute(input_data)

    def get_graph(self):
        """Возвращает compile'd граф."""
        return self._graph.compile(checkpointer=self._checkpointer)

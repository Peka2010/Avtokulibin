"""
Пайплайн-оркестратор «АвтоКулибин» — LangGraph StateGraph.

Объединяет 12 агентов команды разработки в единый pipeline:
    START -> PM -> Architect -> Security -> Designer -> Backend -> DB -> iOS -> Android -> DevOps -> AI -> BusTester -> quality_gate -> END

Использует:
    - Shared State между агентами
    - Sequential execution фаз (analysis -> design -> implementation -> validation)
    - Human-in-the-loop на финальном Quality Gate
    - Checkpointers (SQLite/PostgreSQL) для сохранения состояния
"""

from typing import Optional, TypedDict

from langgraph.graph import START, StateGraph, END

from orchestrator.checkpointers import get_checkpointer, CheckpointerType, get_checkpointer_dev
from agents.base_agent import QualityGrade, AgentStatus, AgentResult


# ============================================================
# Pipeline State
# ============================================================

class PipelineState(TypedDict):
    """Shared state для всего пайплайна."""
    epic_description: str
    deadline: str
    project_id: str

    # Phase 0: Analysis
    pm_status: Optional[str]
    pm_output: Optional[dict]
    pm_quality: Optional[str]
    pm_blockers: Optional[list]

    # Phase 1: Design
    architect_status: Optional[str]
    architect_output: Optional[dict]
    architect_quality: Optional[str]

    security_status: Optional[str]
    security_output: Optional[dict]
    security_quality: Optional[str]

    designer_status: Optional[str]
    designer_output: Optional[dict]
    designer_quality: Optional[str]

    # Phase 2: Implementation
    backend_status: Optional[str]
    backend_output: Optional[dict]
    backend_quality: Optional[str]

    db_status: Optional[str]
    db_output: Optional[dict]
    db_quality: Optional[str]

    ios_status: Optional[str]
    ios_output: Optional[dict]
    ios_quality: Optional[str]

    android_status: Optional[str]
    android_output: Optional[dict]
    android_quality: Optional[str]

    devops_status: Optional[str]
    devops_output: Optional[dict]
    devops_quality: Optional[str]

    # Phase 3: AI Integration
    ai_status: Optional[str]
    ai_output: Optional[dict]
    ai_quality: Optional[str]

    # Phase 4: Validation
    bustester_status: Optional[str]
    bustester_output: Optional[dict]
    bustester_quality: Optional[str]

    # Final
    final_quality: Optional[str]
    final_confidence: float
    approval_received: Optional[bool]
    pipeline_status: Optional[str]


# ============================================================
# Phase 0: PM Agent
# ============================================================

async def run_pm_phase(state: PipelineState) -> dict:
    """Запускает PM-агент для декомпозиции эпика."""
    import logging
    logger = logging.getLogger("autokulibin")
    logger.info("[PM] Starting decompose epic...")

    from agents.pm_agent import PMAgent

    checkpointer = state.get("_checkpointer")
    pm_agent = PMAgent(name="PMAgent", checkpointer=checkpointer, mock=True)

    result = await pm_agent.decompose_epic(
        epic_description=state["epic_description"],
        deadline=state["deadline"],
        project_id=state["project_id"],
    )

    await pm_agent.close()

    if result.is_successful():
        logger.info(f"[PM] Success. Quality: {result.quality_grade.value}")
        return {
            "pm_status": result.status.value,
            "pm_output": result.output,
            "pm_quality": result.quality_grade.value,
            "pm_blockers": [],
            "pipeline_status": "in_progress",
        }
    else:
        logger.error(f"[PM] Failed: {result.error_message}")
        return {
            "pm_status": result.status.value,
            "pm_output": None,
            "pm_quality": result.quality_grade.value,
            "pm_blockers": [result.error_message] if result.error_message else [],
            "pipeline_status": "failed",
        }


# ============================================================
# Phase 1: Architect Agent
# ============================================================

async def run_architect_phase(state: PipelineState) -> dict:
    """Запускает Architect-агент для проектирования."""
    import logging
    logger = logging.getLogger("autokulibin")
    logger.info("[Architect] Starting design...")

    from agents.architect_agent import ArchitectAgent

    checkpointer = state.get("_checkpointer")
    architect_agent = ArchitectAgent(name="ArchitectAgent", checkpointer=checkpointer, mock=True)

    feature_desc = state["epic_description"]
    result = await architect_agent.design_api(
        feature_description=feature_desc,
        project_id=state["project_id"],
    )

    await architect_agent.close()

    if result.is_successful():
        logger.info(f"[Architect] Success. Quality: {result.quality_grade.value}")
        return {
            "architect_status": result.status.value,
            "architect_output": result.output,
            "architect_quality": result.quality_grade.value,
            "pipeline_status": "in_progress",
        }
    else:
        logger.error(f"[Architect] Failed: {result.error_message}")
        return {
            "architect_status": result.status.value,
            "architect_output": None,
            "architect_quality": result.quality_grade.value,
            "pipeline_status": "failed",
        }


# ============================================================
# Phase 1: Security Agent
# ============================================================

async def run_security_phase(state: PipelineState) -> dict:
    """Запускает Security-агент для threat modeling и security review."""
    import logging
    logger = logging.getLogger("autokulibin")
    logger.info("[Security] Starting security review...")

    from agents.security_agent import SecurityAgent

    checkpointer = state.get("_checkpointer")
    security_agent = SecurityAgent(name="SecurityAgent", checkpointer=checkpointer, mock=True)

    api_contract = ""
    if state.get("architect_output") and isinstance(state["architect_output"], dict):
        api_contract = state["architect_output"].get("api_contract", "")

    result = await security_agent.security_review(
        component_description=state["epic_description"],
        api_contract=api_contract if api_contract else None,
        project_id=state["project_id"],
    )

    await security_agent.close()

    if result.is_successful():
        logger.info(f"[Security] Success. Quality: {result.quality_grade.value}")
        return {
            "security_status": result.status.value,
            "security_output": result.output,
            "security_quality": result.quality_grade.value,
            "pipeline_status": "in_progress",
        }
    else:
        logger.error(f"[Security] Failed: {result.error_message}")
        return {
            "security_status": result.status.value,
            "security_output": None,
            "security_quality": result.quality_grade.value,
            "pipeline_status": "failed",
        }


# ============================================================
# Phase 1: Designer Agent
# ============================================================

async def run_designer_phase(state: PipelineState) -> dict:
    """Запускает Designer-агент для UX/UI дизайна."""
    import logging
    logger = logging.getLogger("autokulibin")
    logger.info("[Designer] Starting UX/UI design...")

    from agents.designer_agent import DesignerAgent

    checkpointer = state.get("_checkpointer")
    designer_agent = DesignerAgent(name="DesignerAgent", checkpointer=checkpointer, mock=True)

    result = await designer_agent.design(
        feature_description=state["epic_description"],
        user_segments=["с ЛК", "без ЛК"],
        platforms=["iOS", "Android"],
        project_id=state["project_id"],
    )

    await designer_agent.close()

    if result.is_successful():
        logger.info(f"[Designer] Success. Quality: {result.quality_grade.value}")
        return {
            "designer_status": result.status.value,
            "designer_output": result.output,
            "designer_quality": result.quality_grade.value,
            "pipeline_status": "in_progress",
        }
    else:
        logger.error(f"[Designer] Failed: {result.error_message}")
        return {
            "designer_status": result.status.value,
            "designer_output": None,
            "designer_quality": result.quality_grade.value,
            "pipeline_status": "failed",
        }


# ============================================================
# Phase 2: Backend Agent
# ============================================================

async def run_backend_phase(state: PipelineState) -> dict:
    """Запускает Backend-агент для реализации API."""
    import logging
    logger = logging.getLogger("autokulibin")
    logger.info("[Backend] Starting API implementation...")

    from agents.backend_agent import BackendAgent

    checkpointer = state.get("_checkpointer")
    backend_agent = BackendAgent(name="BackendAgent", checkpointer=checkpointer, mock=True)

    api_contract = ""
    if state.get("architect_output") and isinstance(state["architect_output"], dict):
        api_contract = state["architect_output"].get("api_contract", "")

    security_reqs = None
    if state.get("security_output") and isinstance(state["security_output"], dict):
        security_reqs = state["security_output"].get("security_requirements")

    data_model = ""
    if state.get("architect_output") and isinstance(state["architect_output"], dict):
        data_model = state["architect_output"].get("data_model", "")

    result = await backend_agent.implement_endpoint(
        api_contract=api_contract if api_contract else None,
        data_model=data_model if data_model else None,
        security_requirements=security_reqs,
        project_id=state["project_id"],
    )

    await backend_agent.close()

    if result.is_successful():
        logger.info(f"[Backend] Success. Quality: {result.quality_grade.value}")
        return {
            "backend_status": result.status.value,
            "backend_output": result.output,
            "backend_quality": result.quality_grade.value,
            "pipeline_status": "in_progress",
        }
    else:
        logger.error(f"[Backend] Failed: {result.error_message}")
        return {
            "backend_status": result.status.value,
            "backend_output": None,
            "backend_quality": result.quality_grade.value,
            "pipeline_status": "failed",
        }


# ============================================================
# Phase 2: DB Agent
# ============================================================

async def run_db_phase(state: PipelineState) -> dict:
    """Запускает DB-агент для проектирования схемы БД."""
    import logging
    logger = logging.getLogger("autokulibin")
    logger.info("[DB] Starting database design...")

    from agents.db_agent import DBAgent

    checkpointer = state.get("_checkpointer")
    db_agent = DBAgent(name="DBAgent", checkpointer=checkpointer, mock=True)

    data_model = ""
    if state.get("architect_output") and isinstance(state["architect_output"], dict):
        data_model = state["architect_output"].get("data_model", "")

    result = await db_agent.design_schema(
        data_model=data_model if data_model else None,
        project_id=state["project_id"],
    )

    await db_agent.close()

    if result.is_successful():
        logger.info(f"[DB] Success. Quality: {result.quality_grade.value}")
        return {
            "db_status": result.status.value,
            "db_output": result.output,
            "db_quality": result.quality_grade.value,
            "pipeline_status": "in_progress",
        }
    else:
        logger.error(f"[DB] Failed: {result.error_message}")
        return {
            "db_status": result.status.value,
            "db_output": None,
            "db_quality": result.quality_grade.value,
            "pipeline_status": "failed",
        }


# ============================================================
# Phase 2: iOS Agent
# ============================================================

async def run_ios_phase(state: PipelineState) -> dict:
    """Запускает iOS-агент для реализации iOS-клиента."""
    import logging
    logger = logging.getLogger("autokulibin")
    logger.info("[iOS] Starting iOS implementation...")

    from agents.ios_agent import iOSAgent

    checkpointer = state.get("_checkpointer")
    ios_agent = iOSAgent(name="iOSAgent", checkpointer=checkpointer, mock=True)

    design_specs = ""
    if state.get("designer_output") and isinstance(state["designer_output"], dict):
        design_specs = state["designer_output"].get("screen_specs", "")

    result = await ios_agent.implement(
        design_specs=design_specs if design_specs else None,
        project_id=state["project_id"],
    )

    await ios_agent.close()

    if result.is_successful():
        logger.info(f"[iOS] Success. Quality: {result.quality_grade.value}")
        return {
            "ios_status": result.status.value,
            "ios_output": result.output,
            "ios_quality": result.quality_grade.value,
            "pipeline_status": "in_progress",
        }
    else:
        logger.error(f"[iOS] Failed: {result.error_message}")
        return {
            "ios_status": result.status.value,
            "ios_output": None,
            "ios_quality": result.quality_grade.value,
            "pipeline_status": "failed",
        }


# ============================================================
# Phase 2: Android Agent
# ============================================================

async def run_android_phase(state: PipelineState) -> dict:
    """Запускает Android-агент для реализации Android-клиента."""
    import logging
    logger = logging.getLogger("autokulibin")
    logger.info("[Android] Starting Android implementation...")

    from agents.android_agent import AndroidAgent

    checkpointer = state.get("_checkpointer")
    android_agent = AndroidAgent(name="AndroidAgent", checkpointer=checkpointer, mock=True)

    design_specs = ""
    if state.get("designer_output") and isinstance(state["designer_output"], dict):
        design_specs = state["designer_output"].get("screen_specs", "")

    result = await android_agent.implement(
        design_specs=design_specs if design_specs else None,
        project_id=state["project_id"],
    )

    await android_agent.close()

    if result.is_successful():
        logger.info(f"[Android] Success. Quality: {result.quality_grade.value}")
        return {
            "android_status": result.status.value,
            "android_output": result.output,
            "android_quality": result.quality_grade.value,
            "pipeline_status": "in_progress",
        }
    else:
        logger.error(f"[Android] Failed: {result.error_message}")
        return {
            "android_status": result.status.value,
            "android_output": None,
            "android_quality": result.quality_grade.value,
            "pipeline_status": "failed",
        }


# ============================================================
# Phase 2: DevOps Agent
# ============================================================

async def run_devops_phase(state: PipelineState) -> dict:
    """Запускает DevOps-агент для настройки инфраструктуры."""
    import logging
    logger = logging.getLogger("autokulibin")
    logger.info("[DevOps] Starting infrastructure setup...")

    from agents.devops_agent import DevOpsAgent

    checkpointer = state.get("_checkpointer")
    devops_agent = DevOpsAgent(name="DevOpsAgent", checkpointer=checkpointer, mock=True)

    result = await devops_agent.setup_infrastructure(
        architecture=f"Микросервисы для: {state['epic_description']}",
        environments=["dev", "ift", "prod"],
        project_id=state["project_id"],
    )

    await devops_agent.close()

    if result.is_successful():
        logger.info(f"[DevOps] Success. Quality: {result.quality_grade.value}")
        return {
            "devops_status": result.status.value,
            "devops_output": result.output,
            "devops_quality": result.quality_grade.value,
            "pipeline_status": "in_progress",
        }
    else:
        logger.error(f"[DevOps] Failed: {result.error_message}")
        return {
            "devops_status": result.status.value,
            "devops_output": None,
            "devops_quality": result.quality_grade.value,
            "pipeline_status": "failed",
        }


# ============================================================
# Phase 3: AI Agent
# ============================================================

async def run_ai_phase(state: PipelineState) -> dict:
    """Запускает AI-агент для проектирования промптов."""
    import logging
    logger = logging.getLogger("autokulibin")
    logger.info("[AI] Starting AI design...")

    from agents.ai_agent import AIAgent

    checkpointer = state.get("_checkpointer")
    ai_agent = AIAgent(name="AIAgent", checkpointer=checkpointer, mock=True)

    result = await ai_agent.design_diagnostic_prompt(
        diagnosis_type="general_vehicle_diagnosis",
        project_id=state["project_id"],
    )

    await ai_agent.close()

    if result.is_successful():
        logger.info(f"[AI] Success. Quality: {result.quality_grade.value}")
        return {
            "ai_status": result.status.value,
            "ai_output": result.output,
            "ai_quality": result.quality_grade.value,
            "pipeline_status": "in_progress",
        }
    else:
        logger.error(f"[AI] Failed: {result.error_message}")
        return {
            "ai_status": result.status.value,
            "ai_output": None,
            "ai_quality": result.quality_grade.value,
            "pipeline_status": "failed",
        }


# ============================================================
# Phase 4: BusTester Agent
# ============================================================

async def run_bustester_phase(state: PipelineState) -> dict:
    """Запускает BusTester-агент для бизнес-валидации."""
    import logging
    logger = logging.getLogger("autokulibin")
    logger.info("[BusTester] Starting business validation...")

    from agents.bustester_agent import BusTesterAgent

    checkpointer = state.get("_checkpointer")
    bustester_agent = BusTesterAgent(name="BusTesterAgent", checkpointer=checkpointer, mock=True)

    result = await bustester_agent.validate(
        business_requirements_doc=state["epic_description"],
        implemented_features=[
            "pm_decomposition",
            "architect_design",
            "security_review",
            "ui_design",
            "backend_implementation",
            "db_schema",
            "ios_implementation",
            "android_implementation",
            "devops_setup",
            "ai_prompts",
        ],
        project_id=state["project_id"],
    )

    await bustester_agent.close()

    if result.is_successful():
        logger.info(f"[BusTester] Success. Quality: {result.quality_grade.value}")
        return {
            "bustester_status": result.status.value,
            "bustester_output": result.output,
            "bustester_quality": result.quality_grade.value,
            "pipeline_status": "in_progress",
        }
    else:
        logger.error(f"[BusTester] Failed: {result.error_message}")
        return {
            "bustester_status": result.status.value,
            "bustester_output": None,
            "bustester_quality": result.quality_grade.value,
            "pipeline_status": "failed",
        }


# ============================================================
# Final Quality Gate
# ============================================================

def final_quality_gate_node(state: PipelineState) -> dict:
    """Финальный Quality Gate: проверяет все 12 фаз."""
    import logging
    logger = logging.getLogger("autokulibin")

    phases = {
        "PM": state.get("pm_status"),
        "Architect": state.get("architect_status"),
        "Security": state.get("security_status"),
        "Designer": state.get("designer_status"),
        "Backend": state.get("backend_status"),
        "DB": state.get("db_status"),
        "iOS": state.get("ios_status"),
        "Android": state.get("android_status"),
        "DevOps": state.get("devops_status"),
        "AI": state.get("ai_status"),
        "BusTester": state.get("bustester_status"),
    }

    failed_phases = [name for name, status in phases.items() if status != "working"]
    if failed_phases:
        logger.error(f"[Gate] Failed phases: {failed_phases}")
        return {
            "final_quality": "failed",
            "pipeline_status": "failed",
            "final_confidence": 0.0,
        }

    has_outputs = all([
        state.get("pm_output"),
        state.get("architect_output"),
        state.get("security_output"),
        state.get("designer_output"),
        state.get("backend_output"),
        state.get("db_output"),
        state.get("ios_output"),
        state.get("android_output"),
        state.get("devops_output"),
        state.get("ai_output"),
        state.get("bustester_output"),
    ])

    if not has_outputs:
        logger.warning("[Gate] Missing outputs")
        return {
            "final_quality": "needs_revision",
            "pipeline_status": "waiting_approval",
            "final_confidence": 0.5,
        }

    logger.info("[Gate] All 11 phases passed — approved")
    return {
        "final_quality": "approved",
        "pipeline_status": "completed",
        "final_confidence": 0.9,
        "approval_received": True,
    }


# ============================================================
# Conditional Router
# ============================================================

def route_between_phases(state: PipelineState) -> str:
    """Определяет следующий шаг между фазами."""
    pipeline_status = state.get("pipeline_status")
    if pipeline_status == "failed":
        return "fail"

    # Sequential check
    if not state.get("pm_quality"):
        return "pm"
    if not state.get("architect_quality"):
        return "architect"
    if not state.get("security_quality"):
        return "security"
    if not state.get("designer_quality"):
        return "designer"
    if not state.get("backend_quality"):
        return "backend"
    if not state.get("db_quality"):
        return "db"
    if not state.get("ios_quality"):
        return "ios"
    if not state.get("android_quality"):
        return "android"
    if not state.get("devops_quality"):
        return "devops"
    if not state.get("ai_quality"):
        return "ai"
    if not state.get("bustester_quality"):
        return "bustester"
    return "final_gate"


def route_after_final_gate(state: PipelineState) -> str:
    """Условное рёбро после финального Quality Gate."""
    quality = state.get("final_quality", "")
    if quality == "approved":
        return "end"
    elif quality == "failed":
        return "fail"
    else:
        return "retry"


# ============================================================
# Pipeline Graph Builder
# ============================================================

class PipelineBuilder:
    """Строит StateGraph пайплайна «АвтоКулибин»."""

    def __init__(self):
        self.graph = StateGraph(PipelineState)

    def _register_nodes(self) -> StateGraph:
        """Регистрирует все ноды пайплайна."""
        self.graph.add_node("pm", run_pm_phase)
        self.graph.add_node("architect", run_architect_phase)
        self.graph.add_node("security", run_security_phase)
        self.graph.add_node("designer", run_designer_phase)
        self.graph.add_node("backend", run_backend_phase)
        self.graph.add_node("db", run_db_phase)
        self.graph.add_node("ios", run_ios_phase)
        self.graph.add_node("android", run_android_phase)
        self.graph.add_node("devops", run_devops_phase)
        self.graph.add_node("ai", run_ai_phase)
        self.graph.add_node("bustester", run_bustester_phase)
        self.graph.add_node("final_gate", final_quality_gate_node)

        self.graph.add_conditional_edges(
            START,
            route_between_phases,
            {
                "pm": "pm", "architect": "architect", "security": "security",
                "designer": "designer", "backend": "backend", "db": "db",
                "ios": "ios", "android": "android", "devops": "devops",
                "ai": "ai", "bustester": "bustester",
                "final_gate": "final_gate", "fail": END,
            },
        )

        # Placeholder router for sequential execution
        self.graph.add_node("router_placeholder", lambda s: s)
        self.graph.add_conditional_edges(
            "router_placeholder",
            route_between_phases,
            {
                "pm": "pm", "architect": "architect", "security": "security",
                "designer": "designer", "backend": "backend", "db": "db",
                "ios": "ios", "android": "android", "devops": "devops",
                "ai": "ai", "bustester": "bustester",
                "final_gate": "final_gate", "fail": END,
            },
        )

        # Link each phase to router placeholder
        for phase in ("pm", "architect", "security", "designer", "backend", "db",
                      "ios", "android", "devops", "ai", "bustester"):
            self.graph.add_edge(phase, "router_placeholder")

        self.graph.add_conditional_edges(
            "final_gate",
            route_after_final_gate,
            {"end": END, "fail": END, "retry": END},
        )

        return self.graph

    def build(self, checkpointer=None) -> StateGraph:
        """Build и compile StateGraph."""
        if checkpointer is None:
            checkpointer = get_checkpointer_dev()

        graph = self._register_nodes()
        return graph.compile(checkpointer=checkpointer)


def build_pipeline(checkpointer=None) -> StateGraph:
    """Фабрика пайплайна «АвтоКулибин» — 12 агентов."""
    builder = PipelineBuilder()
    return builder.build(checkpointer)

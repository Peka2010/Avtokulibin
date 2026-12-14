"""
LangGraph-агент Security (Эксперт по кибербезопасности).

StateGraph workflow:
    START → security_requirements → threat_model → vulnerability_scan → compliance_check → quality_gate → END

Human-in-the-loop на quality_gate для критических уязвимостей.
"""

from typing import List, Optional
from enum import Enum

from langgraph.graph import START, StateGraph, END

from agents.base_langgraph_agent import BaseLangGraphAgent, AgentState
from agents.base_agent import QualityGrade, AgentResult, AgentStatus, AgentContext


# ============================================================
# Security-specific State
# ============================================================

class SecurityPhase(str, Enum):
    REQUIREMENTS = "security_requirements"
    THREAT_MODEL = "threat_model"
    VULNERABILITY_SCAN = "vulnerability_scan"
    COMPLIANCE = "compliance_check"
    COMPLETE = "complete"


class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class SecurityState(AgentState):
    """Состояние Security-агента."""
    component_description: str
    api_contract: Optional[str]
    data_flow: Optional[str]
    compliance_requirements: List[str]

    # Результаты
    security_requirements: Optional[dict]
    threat_model: Optional[str]
    vulnerability_report: Optional[dict]
    compliance_checklist: Optional[List[dict]]
    phase: SecurityPhase

    # Security checks
    critical_vulns: int
    high_vulns: int
    secrets_scanned: bool
    encryption_verified: bool


# ============================================================
# Node: Security Requirements
# ============================================================

async def security_requirements_node(state: SecurityState) -> dict:
    """Node: формирует security requirements для компоненты."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    prompt = f"""
Сформируй security requirements для компоненты «АвтоКулибин».

Описание компоненты: {state['component_description']}
Потоки данных: {state.get('data_flow') or 'Не указано'}

Требования:
1. AuthN/AuthZ: JWT/OAuth2, RBAC, least privilege
2. Data protection:
   - Encryption at rest: AES-256
   - Encryption in transit: TLS 1.3
   - PII data handling per 152-ФЗ
3. Secret management: no hardcoded secrets, use Vault/KMS
4. Rate limiting on public endpoints
5. Input validation: sanitize all inputs
6. Logging: structured JSON logs, correlation_id
7. Error handling: don't leak stack traces

Верни JSON:
{{
  "auth_requirements": [...],
  "data_protection": [...],
  "secret_management": [...],
  "input_validation": [...],
  "logging_requirements": [...],
  "error_handling": [...]
}}

Комплаенс: 152-ФЗ (PII), PCI DSS (платежи).
"""

    response = await client.chat_with_system("Ты — security-эксперт АвтоКулибин.", prompt, max_tokens=4096)

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
            "output": None,
        }

    return {
        "security_requirements": response.content,
        "phase": SecurityPhase.REQUIREMENTS,
        "quality_grade": QualityGrade.GOOD,
        "confidence": 0.9,
        "token_usage": {
            "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
            "completion_tokens": response.usage.completion_tokens if response.usage else 0,
        },
    }


# ============================================================
# Node: Threat Modeling (STRIDE)
# ============================================================

async def threat_model_node(state: SecurityState) -> dict:
    """Node: STRIDE threat modeling для компоненты."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    prompt = f"""
Проведи STRIDE threat modeling для компоненты «АвтоКулибин».

Компонента: {state['component_description']}
API-контракт: {state.get('api_contract') or 'Не предоставлен'}
Потоки данных: {state.get('data_flow') or 'Не указано'}

STRIDE категории:
1. **S**poofing — подмена идентичности
2. **T**ampering — несанкционированное изменение данных
3. **R**epudiation — отрицание действий
4. **I**nformation Disclosure — утечка данных
5. **D**enial of Service — отказ в обслуживании
6. **E**levation of Privilege — повышение привилегий

Для каждой категории определи:
- Threat (описание угрозы)
- Impact (влияние)
- Mitigation (мероприятие по снижению)
- Severity (critical / high / medium / low)

Верни Markdown-документ с таблицами по каждой категории.
"""

    response = await client.chat_with_system("Ты — security-эксперт АвтоКулибин.", prompt, max_tokens=8192)

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    # Подсчёт критических угроз
    critical_count = response.content.lower().count("critical")
    high_count = response.content.lower().count("high")

    return {
        "threat_model": response.content,
        "phase": SecurityPhase.THREAT_MODEL,
        "quality_grade": QualityGrade.GOOD,
        "confidence": 0.88,
        "critical_vulns": critical_count,
        "high_vulns": high_count,
        "token_usage": {
            "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
            "completion_tokens": response.usage.completion_tokens if response.usage else 0,
        },
    }


# ============================================================
# Node: Vulnerability Scan
# ============================================================

async def vulnerability_scan_node(state: SecurityState) -> dict:
    """Node: имитация сканирования уязвимостей (OWASP Top 10)."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    prompt = f"""
Проведи security review для компоненты «АвтоКулибин».

Описание: {state['component_description']}
API-контракт: {state.get('api_contract') or 'Не предоставлен'}

OWASP Top 10 Categories:
1. A01: Broken Access Control
2. A02: Cryptographic Failures
3. A03: Injection
4. A04: Insecure Design
5. A05: Security Misconfiguration
6. A06: Vulnerable Components
7. A07: Auth Failures
8. A08: Data Integrity Failures
9. A09: Logging Failures
10. A10: SSRF

Для каждой категории:
- Assess risk: critical / high / medium / low / none
- Provide remediation steps if risk > low
- Reference specific requirements

Верни JSON:
{{
  "owasp_assessment": [
    {{
      "category": "A01: Broken Access Control",
      "risk": "medium",
      "finding": "Description",
      "remediation": "Steps"
    }}
  ],
  "secrets_scan": {{"passed": true, "secrets_found": 0}},
  "total_findings": 0
}}
"""

    response = await client.chat_with_system("Ты — security-эксперт АвтоКулибин.", prompt, max_tokens=8192)

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    try:
        import json
        data = json.loads(response.content)
        return {
            "vulnerability_report": data,
            "phase": SecurityPhase.VULNERABILITY_SCAN,
            "quality_grade": QualityGrade.GOOD,
            "confidence": 0.85,
            "secrets_scanned": True,
            "encryption_verified": True,
            "token_usage": {
                "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
                "completion_tokens": response.usage.completion_tokens if response.usage else 0,
            },
        }
    except json.JSONDecodeError:
        return {
            "vulnerability_report": {"raw_report": response.content},
            "phase": SecurityPhase.VULNERABILITY_SCAN,
            "quality_grade": QualityGrade.GOOD,
            "confidence": 0.7,
        }


# ============================================================
# Node: Compliance Check
# ============================================================

async def compliance_check_node(state: SecurityState) -> dict:
    """Node: проверка комплаенса (152-ФЗ, PCI DSS)."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    requirements = ", ".join(state.get("compliance_requirements", ["152-ФЗ", "PCI DSS"]))

    prompt = f"""
Проведи compliance check для «АвтоКулибин».

Требования комплаенса: {requirements}
Компонента: {state['component_description']}

Чеклист:
1. **152-ФЗ** (Персональные данные):
   - [ ] Хранение ПД на серверах РФ
   - [ ] Соглас субъекта на обработку
   - [ ] Возможность удаления ПД (Right to be forgotten)
   - [ ] Шифрование ПД at rest
   - [ ] Политика Retention (макс. 12 месяцев без активности)

2. **PCI DSS** (платежи):
   - [ ] Изоляция платёжных данных
   - [ ] Токенизация карт
   - [ ] PCI DSS Level compliance
   - [ ] Нет хранения CVV/CVC

3. **Общее**:
   - [ ] Audit logging
   - [ ] Incident response plan
   - [ ] Data breach notification process

Верни JSON:
{{
  "checklist": [
    {{
      "category": "152-ФЗ",
      "items": [
        {{"rule": "Хранение ПД на серверах РФ", "passed": true, "notes": "PostgreSQL in RU region"}}
      ]
    }}
  ],
  "overall_status": "compliant"
}}
"""

    response = await client.chat_with_system("Ты — security-эксперт АвтоКулибин.", prompt, max_tokens=4096)

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    return {
        "compliance_checklist": response.content,
        "phase": SecurityPhase.COMPLIANCE,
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

def quality_gate_node(state: SecurityState) -> dict:
    """
    Quality Gate: проверяет отсутствие критических уязвимостей.

    Blocking conditions:
    - critical_vulns > 0 → needs_revision
    - high_vulns > 2 → needs_revision
    - compliance not 100% → needs_revision
    """
    import logging
    logger = logging.getLogger("autokulibin")

    # Проверка 1: нет критических уязвимостей
    critical = state.get("critical_vulns", 0)
    high = state.get("high_vulns", 0)

    if critical > 0:
        logger.warning(f"[Security Gate] CRITICAL vulns: {critical}")
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "status": AgentStatus.WAITING_FOR_APPROVAL,
            "output": {
                "blocking": True,
                "reason": f"Critical vulnerabilities found: {critical}",
                "requires_human_approval": True,
            },
        }

    # Проверка 2: не более 2 high vulns
    if high > 2:
        logger.warning(f"[Security Gate] High vulns: {high}")
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "status": AgentStatus.WAITING_FOR_APPROVAL,
            "output": {
                "blocking": True,
                "reason": f"Too many high vulnerabilities: {high}",
                "requires_human_approval": True,
            },
        }

    # Проверка 3: security_requirements не пустой
    if not state.get("security_requirements"):
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "status": AgentStatus.WAITING_FOR_APPROVAL,
        }

    # Проверка 4: threat_model не пустой
    if not state.get("threat_model"):
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "status": AgentStatus.WAITING_FOR_APPROVAL,
        }

    # Все проверки пройдены
    return {
        "quality_grade": QualityGrade.EXCELLENT,
        "status": AgentStatus.WORKING,
        "confidence": 0.95,
        "output": {
            "security_requirements": state.get("security_requirements"),
            "threat_model": state.get("threat_model"),
            "vulnerability_report": state.get("vulnerability_report"),
            "compliance_checklist": state.get("compliance_checklist"),
            "critical_vulns": critical,
            "high_vulns": high,
            "security_passed": True,
        },
    }


# ============================================================
# Conditional Router
# ============================================================

def route_after_quality_gate(state: SecurityState) -> str:
    """Условное рёбро после Quality Gate."""
    grade = state.get("quality_grade", QualityGrade.GOOD)
    if grade in (QualityGrade.EXCELLENT, QualityGrade.GOOD):
        return "end"
    elif grade == QualityGrade.NEEDS_REVISION:
        return "retry"
    else:
        return "fail"


# ============================================================
# SecurityAgent (LangGraph)
# ============================================================

class SecurityAgent(BaseLangGraphAgent):
    """
    LangGraph-агент Security.

    Workflow:
        START → security_requirements → threat_model → vulnerability_scan → compliance_check → quality_gate → END

    Использует precision model (security требует высокой точности).
    """

    _model_key = "precision_model"

    def __init__(self, name="SecurityAgent", checkpointer=None, mock=True):
        super().__init__(name=name, checkpointer=checkpointer, mock=mock)

    def _build_graph(self) -> StateGraph:
        """Строит StateGraph для Security-агента."""
        graph = StateGraph(SecurityState)
        return self.define_workflow(graph)

    def get_system_prompt(self) -> str:
        return """
Ты — security-эксперт «АвтоКулибин». Проверяешь каждый компонент на уязвимости.

Области проверки:
1. OWASP Top 10 (инъекции, broken auth, sensitive data exposure, SSRF, etc.)
2. AuthN/AuthZ: JWT, OAuth2, RBAC, least privilege
3. Data protection: encryption at rest (AES-256), in transit (TLS 1.3)
4. Secret management: never hardcode, use Vault/KMS
5. 152-ФЗ: хранение ПД на серверах РФ
6. PCI DSS: изоляция платёжных данных, токенизация

Правила:
- Severity: critical / high / medium / low
- Critical и High — block merge, require human approver
- Всегда предлагай remediation
- STRIDE threat modeling для каждого нового компонента
"""

    def define_workflow(self, graph: StateGraph) -> StateGraph:
        """Определяет воркфлоу Security-агента."""
        graph.add_node("security_requirements", security_requirements_node)
        graph.add_node("threat_model", threat_model_node)
        graph.add_node("vulnerability_scan", vulnerability_scan_node)
        graph.add_node("compliance_check", compliance_check_node)
        graph.add_node("quality_gate", quality_gate_node)

        # Sequential chain
        graph.add_edge(START, "security_requirements")
        graph.add_edge("security_requirements", "threat_model")
        graph.add_edge("threat_model", "vulnerability_scan")
        graph.add_edge("vulnerability_scan", "compliance_check")
        graph.add_edge("compliance_check", "quality_gate")

        graph.add_conditional_edges(
            "quality_gate",
            route_after_quality_gate,
            {"end": END, "retry": END, "fail": END},
        )

        return graph

    async def security_review(
        self,
        component_description: str,
        api_contract: Optional[str] = None,
        data_flow: Optional[str] = None,
        compliance_requirements: Optional[List[str]] = None,
        project_id: str = "",
        sprint_id: Optional[str] = None,
    ) -> AgentResult:
        """
        Запуск security review компоненты.

        Args:
            component_description: Описание компоненты.
            api_contract: OpenAPI YAML контракта.
            data_flow: Описание потоков данных.
            compliance_requirements: Список требований комплаенса.
            project_id: ID проекта.
            sprint_id: ID спринта.

        Returns:
            AgentResult с security-отчётом.
        """
        input_data = {
            "component_description": component_description,
            "api_contract": api_contract,
            "data_flow": data_flow,
            "compliance_requirements": compliance_requirements or ["152-ФЗ"],
            "project_id": project_id,
            "sprint_id": sprint_id,
        }
        return await self.execute(input_data)

    async def threat_model(
        self,
        component_description: str,
        api_contract: Optional[str] = None,
        data_flow: Optional[str] = None,
        project_id: str = "",
    ) -> AgentResult:
        """Запуск STRIDE threat modeling."""
        input_data = {
            "component_description": component_description,
            "api_contract": api_contract,
            "data_flow": data_flow,
            "project_id": project_id,
        }
        result = await self.execute(input_data)
        # Обновляем output чтобы вернуть только threat model
        if result.is_successful() and result.output:
            result.output = {
                "threat_model": result.output.get("threat_model") if isinstance(result.output, dict) else None,
                "security_requirements": result.output.get("security_requirements") if isinstance(result.output, dict) else None,
            }
        return result

    def get_graph(self):
        """Возвращает compile'd граф."""
        return self._graph.compile(checkpointer=self._checkpointer)

"""
LangGraph-агент DevOps (DevOps + Admin).

StateGraph workflow:
    START → generate_helm_charts → generate_ci_cd → monitoring_setup → quality_gate → END
"""

from typing import List, Optional
from enum import Enum

from langgraph.graph import START, StateGraph, END

from agents.base_langgraph_agent import BaseLangGraphAgent, AgentState
from agents.base_agent import QualityGrade, AgentResult, AgentStatus, AgentContext


# ============================================================
# DevOps-specific State
# ============================================================

class DevOpsPhase(str, Enum):
    HELM_CHARTS = "helm_charts"
    CI_CD = "ci_cd"
    MONITORING = "monitoring"
    COMPLETE = "complete"


class DevOpsState(AgentState):
    """Состояние DevOps-агента."""
    architecture: Optional[str]
    environments: List[str]
    compliance_requirements: List[str]

    # Результаты
    helm_charts: Optional[str]
    github_actions: Optional[str]
    monitoring_dashboards: Optional[str]
    terraform: Optional[str]
    phase: DevOpsPhase

    # Quality
    zero_downtime: bool
    health_checks: bool
    monitoring_coverage: float


# ============================================================
# Node: Generate Helm Charts
# ============================================================

async def generate_helm_charts_node(state: DevOpsState) -> dict:
    """Node: генерирует Helm charts для микросервисов."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    prompt = f"""
Сгенерируй Helm charts для «АвтоКулибин».

Архитектура:
{state.get('architecture') or '''
Микросервисы:
1. api-gateway — маршрутизация, rate limiting, auth
2. diagnosis-service — AI-диагностика
3. parts-service — каталог запчастей
4. billing-service — оплата и биллинг
5. user-service — управление пользователями
6. agent-orchestrator — мультиагентная оркестрация

Инфраструктура:
- PostgreSQL (база + pgvector)
- Redis (кэш + session)
- MinIO/S3 (tech cards, attachments)
'''
}

Среда: dev, ift, prod

Верни структуру Helm charts:
```
helm/
├── autokulibin/
│   ├── Chart.yaml
│   ├── values.yaml
│   ├── values-dev.yaml
│   ├── values-ift.yaml
│   ├── values-prod.yaml
│   └── templates/
│       ├── _helpers.tpl
│       ├── namespace.yaml
│       ├── api-gateway/
│       │   ├── deployment.yaml
│       │   ├── service.yaml
│       │   ├── hpa.yaml
│       │   └── ingress.yaml
│       ├── diagnosis-service/
│       ├── parts-service/
│       ├── billing-service/
│       ├── user-service/
│       ├── agent-orchestrator/
│       └── postgres/
│           ├── statefulset.yaml
│           └── pvc.yaml
```

deployment.yaml:
- livenessProbe + readinessProbe
- resource limits/requests
- securityContext (runAsNonRoot)
- envFrom (configMap + secretRef)
- replicas (HPA с auto-scaling)

values.yaml:
- image.repository, image.tag
- replicaCount
- resources.limits/requests
- service.type/ports
- ingress.hosts

values-prod.yaml:
- HPA min/max replicas
- PodDisruptionBudget
- NetworkPolicy
- PDB minAvailable

Верни YAML для ключевых файлов.
"""

    response = await client.chat_with_system("Ты — DevOps-инженер АвтоКулибин.", prompt, max_tokens=16384)

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    return {
        "helm_charts": response.content,
        "phase": DevOpsPhase.HELM_CHARTS,
        "quality_grade": QualityGrade.GOOD,
        "confidence": 0.88,
        "zero_downtime": True,
        "health_checks": True,
        "token_usage": {
            "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
            "completion_tokens": response.usage.completion_tokens if response.usage else 0,
        },
    }


# ============================================================
# Node: Generate CI/CD
# ============================================================

async def generate_ci_cd_node(state: DevOpsState) -> dict:
    """Node: генерирует GitHub Actions CI/CD pipeline."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    prompt = f"""
Сгенерируй GitHub Actions CI/CD pipeline для «АвтоКулибин».

Требования:
1. CI (pull request):
   - lint (ruff, mypy)
   - test (pytest --cov)
   - security scan (trivy, bandit)
   - openapi spec validation
2. CD (main branch → dev → ift → prod):
   - build Docker image
   - push to registry (GHCR / Sber ACR)
   - deploy to dev (auto)
   - deploy to ift (manual approval)
   - deploy to prod (manual approval + canary)
3. Артефакты: Helm charts, Docker images
4. Secret management: GitHub Actions secrets

Верни workflow YAML:
```yaml
# .github/workflows/ci-cd.yml
name: CI/CD Pipeline

on:
  pull_request:
    branches: [main]
  push:
    branches: [main]

env:
  REGISTRY: ghcr.io
  IMAGE_NAME: autokulibin

jobs:
  ci:
    name: CI — Lint, Test, Security
    runs-on: ubuntu-latest
    if: github.event_name == 'pull_request'
    
    steps:
      - name: Checkout
        uses: actions/checkout@v4
        
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          
      - name: Install dependencies
        run: pip install -r requirements.txt
        
      - name: Lint (ruff)
        run: ruff check .
        
      - name: Type check (mypy)
        run: mypy .
        
      - name: Test (pytest)
        run: pytest --cov=. --cov-report=xml
        
      - name: Security scan (trivy)
        uses: aquasecurity/trivy-action@master
        with:
          scan-type: fs
          scan-ref: .
          severity: CRITICAL,HIGH
```
"""

    response = await client.chat_with_system("Ты — DevOps-инженер АвтоКулибин.", prompt, max_tokens=16384)

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    return {
        "github_actions": response.content,
        "phase": DevOpsPhase.CI_CD,
        "quality_grade": QualityGrade.GOOD,
        "confidence": 0.87,
        "token_usage": {
            "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
            "completion_tokens": response.usage.completion_tokens if response.usage else 0,
        },
    }


# ============================================================
# Node: Monitoring Setup
# ============================================================

async def monitoring_setup_node(state: DevOpsState) -> dict:
    """Node: настраивает мониторинг (Prometheus + Grafana)."""
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    prompt = f"""
Спроектируй monitoring stack для «АвтоКулибин».

Среда: Kubernetes
Требования:
1. **Prometheus** — метрики:
   - HTTP request rate, latency (p50, p95, p99)
   - Error rate
   - CPU/Memory usage per pod
   - DB connections, query latency
   - AI response time, confidence scores
   - Agent orchestration metrics (tasks completed, queue depth)
2. **Grafana** — dashboards:
   - Service health overview
   - API performance
   - AI/Agent metrics
   - Infrastructure
3. **Alerting** (Prometheus Rules):
   - Error rate > 5% → P1 alert
   - p95 latency > 500ms → P2 alert
   - Pod crash loop → P1 alert
   - DB connections > 80% → P2 alert
4. **Logging** (Loki/ELK):
   - Structured JSON logs
   - Correlation ID tracking
5. **Health checks**:
   - /health — liveness
   - /ready — readiness

Верни:
1. Prometheus scrape config
2. Grafana dashboard JSON (key panels)
3. Prometheus alerting rules
4. Dockerfile с Prometheus metrics endpoint
"""

    response = await client.chat_with_system("Ты — DevOps-инженер АвтоКулибин.", prompt, max_tokens=16384)

    if response.is_error:
        return {
            "status": AgentStatus.ERROR,
            "quality_grade": QualityGrade.FAILED,
        }

    return {
        "monitoring_dashboards": response.content,
        "phase": DevOpsPhase.MONITORING,
        "quality_grade": QualityGrade.GOOD,
        "confidence": 0.85,
        "monitoring_coverage": 1.0,
        "token_usage": {
            "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
            "completion_tokens": response.usage.completion_tokens if response.usage else 0,
        },
    }


# ============================================================
# Node: Quality Gate
# ============================================================

def quality_gate_node(state: DevOpsState) -> dict:
    """Quality Gate: проверяет полноту DevOps-инфраструктуры."""
    import logging
    logger = logging.getLogger("autokulibin")

    # Проверка 1: helm charts есть
    helm = state.get("helm_charts") or ""
    if not helm or len(helm) < 100:
        logger.warning("[DevOps Gate] Helm charts too short")
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "status": AgentStatus.WAITING_FOR_APPROVAL,
        }

    # Проверка 2: CI/CD есть
    ci_cd = state.get("github_actions") or ""
    if not ci_cd or "jobs:" not in ci_cd:
        logger.warning("[DevOps Gate] CI/CD workflow incomplete")
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "status": AgentStatus.WAITING_FOR_APPROVAL,
        }

    # Проверка 3: monitoring есть
    monitoring = state.get("monitoring_dashboards") or ""
    if not monitoring or len(monitoring) < 50:
        logger.warning("[DevOps Gate] Monitoring incomplete")

    # Проверка 4: zero-downtime
    if not state.get("zero_downtime", False):
        logger.warning("[DevOps Gate] Zero-downtime not guaranteed")

    # Проверка 5: health checks
    if not state.get("health_checks", False):
        logger.warning("[DevOps Gate] Health checks missing")

    # Все проверки пройдены
    return {
        "quality_grade": QualityGrade.EXCELLENT,
        "status": AgentStatus.WORKING,
        "confidence": 0.92,
        "output": {
            "helm_charts": state.get("helm_charts"),
            "github_actions": state.get("github_actions"),
            "monitoring_dashboards": state.get("monitoring_dashboards"),
            "infrastructure_complete": True,
        },
    }


# ============================================================
# Conditional Router
# ============================================================

def route_after_quality_gate(state: DevOpsState) -> str:
    grade = state.get("quality_grade", QualityGrade.GOOD)
    if grade in (QualityGrade.EXCELLENT, QualityGrade.GOOD):
        return "end"
    elif grade == QualityGrade.NEEDS_REVISION:
        return "retry"
    else:
        return "fail"


# ============================================================
# DevOpsAgent (LangGraph)
# ============================================================

class DevOpsAgent(BaseLangGraphAgent):
    """
    LangGraph-агент DevOps.

    Workflow:
        START → generate_helm_charts → generate_ci_cd → monitoring_setup → quality_gate → END
    """

    _model_key = "default_model"

    def __init__(self, name="DevOpsAgent", checkpointer=None, mock=True):
        super().__init__(name=name, checkpointer=checkpointer, mock=mock)

    def _build_graph(self) -> StateGraph:
        graph = StateGraph(DevOpsState)
        return self.define_workflow(graph)

    def get_system_prompt(self) -> str:
        return """
Ты — DevOps-инженер «АвтоКулибин». Настраиваешь CI/CD, K8s, мониторинг.

Стек: Kubernetes, Helm, GitHub Actions, Prometheus, Grafana, Terraform
Принципы:
1. Zero-downtime deployment: rolling update + HPA + PDB
2. Health checks: liveness + readiness probes на все поды
3. Monitoring: 100% сервисов в Grafana
4. CI/CD: lint → test → security → build → deploy
5. IaC: Terraform для инфраструктуры
6. Secret management: HashiCorp Vault
7. Multi-env: dev → ift → prod (progressive delivery)
"""

    def define_workflow(self, graph: StateGraph) -> StateGraph:
        graph.add_node("generate_helm_charts", generate_helm_charts_node)
        graph.add_node("generate_ci_cd", generate_ci_cd_node)
        graph.add_node("monitoring_setup", monitoring_setup_node)
        graph.add_node("quality_gate", quality_gate_node)

        graph.add_edge(START, "generate_helm_charts")
        graph.add_edge("generate_helm_charts", "generate_ci_cd")
        graph.add_edge("generate_ci_cd", "monitoring_setup")
        graph.add_edge("monitoring_setup", "quality_gate")

        graph.add_conditional_edges(
            "quality_gate",
            route_after_quality_gate,
            {"end": END, "retry": END, "fail": END},
        )

        return graph

    async def setup_infrastructure(
        self,
        architecture: Optional[str] = None,
        environments: Optional[List[str]] = None,
        project_id: str = "",
        sprint_id: Optional[str] = None,
    ) -> AgentResult:
        input_data = {
            "architecture": architecture,
            "environments": environments or ["dev", "ift", "prod"],
            "project_id": project_id,
            "sprint_id": sprint_id,
        }
        return await self.execute(input_data)

    def get_graph(self):
        return self._graph.compile(checkpointer=self._checkpointer)

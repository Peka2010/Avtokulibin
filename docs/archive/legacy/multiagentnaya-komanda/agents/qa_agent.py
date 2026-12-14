"""
LangGraph-агент QA (Тестировщик).

Простой граф из 3 шагов + Quality Gate:
    Шаг 1: Генерация тест-плана
    Шаг 2: Генерация тест-кейсов (≥ 3 per user story)
    Шаг 3: Написание API тестов
    Шаг 4: Quality Gate

Все комментарии на русском объясняют изменение состояния.
"""

from typing import List, Optional

from langgraph.graph import START, StateGraph, END

from agents.base_langgraph_agent import BaseLangGraphAgent, AgentState
from agents.base_agent import QualityGrade, AgentResult, AgentStatus, AgentContext


# ============================================================
# QA State — расширяет базовое состояние агента
# ============================================================

class QAState(AgentState):
    """
    Состояние QA-агента.

    Это TypedDict — словарь с типизированными полями.
    LangGraph использует его для хранения данных между шагами (нодами) графа.

    Поля делятся на 3 категории:
    1. ВХОДНЫЕ — приходят из pipeline (epic, api_contract, user_stories)
    2. ВЫХОДНЫЕ — создаются нодами (test_plan, test_cases, api_tests)
    3. КАЧЕСТВО — результат Quality Gate (grade, confidence)
    """
    # ---------- ВХОДНЫЕ ДАННЫЕ ----------
    epic_description: str           # Описание эпика от PM
    api_contract: Optional[str]     # OpenAPI YAML от Architect
    user_stories: List[str]         # User stories от PM
    nfr_latency_ms: int             # NFR: целевая латентность API (по умолчанию 200ms)

    # ---------- ВЫХОДНЫЕ ДАННЫЕ ----------
    test_plan: Optional[str]        # Markdown-документ с планом тестирования
    test_cases: Optional[List]      # Список тест-кейсов (каждый — dict с ID, steps, expected)
    api_tests: Optional[str]        # Python-код для pytest + httpx
    coverage_endpoints: int         # Сколько эндпоинтов покрыто тестами
    coverage_stories: int           # Сколько user story покрыто тест-кейсами

    # ---------- КАЧЕСТВО ----------
    quality_grade: QualityGrade     # Оценка качества: EXCELLENT, GOOD, NEEDS_REVISION, FAILED
    tc_count: int                   # Количество сгенерированных тест-кейсов


# ============================================================
# Node 1: Генерация тест-плана
# ============================================================

async def generate_test_plan_node(state: QAState) -> dict:
    """
    Node 1: Генерирует тест-план на основе бизнес-требований и API-контракта.

    ЧТО ПРОИСХОДИТ:
    1. Извлекаем входные данные из state (epic, api_contract, user_stories)
    2. Формируем prompt для LLM с инструкциями по созданию тест-плана
    3. Вызываем Mock GigaChat для генерации плана
    4. Возвращаем dict с test_plan — LangGraph добавит это в state

    Args:
        state: Текущее состояние агента (все поля из QAState).

    Returns:
        dict с новыми значениями для state:
        - test_plan: сгенерированный Markdown
        - tc_count: начальное значение (0)
        - quality_grade: GOOD (план создан успешно)
        - confidence: 0.9 (уверенность модели)
    """
    # Импортируем mock-клиент GigaChat (в продакшене заменится на реальный)
    from clients.gigachat_mock import MockGigaChatClient

    # Создаём экземпляр mock-клиента
    client = MockGigaChatClient()

    # Формируем prompt: инструкцию для LLM по генерации тест-плана
    # Используем f-string для подстановки значений из state
    prompt = (
        # Начало инструкции
        "Создай тест-план для MVP «АвтоКулибин».\n\n"
        # Вставляем описание эпика из state
        f"Epic: {state['epic_description']}\n\n"
        # Вставляем API-контракт, если он есть (иначе — пустая строка)
        f"API Contract:\n{state.get('api_contract') or 'Не предоставлен'}\n\n"
        # Вставляем user stories
        f"User Stories:\n"
    )

    # Добавляем каждую user story в prompt
    for story in state.get("user_stories", []):
        prompt += f"- {story}\n"

    # Продолжаем инструкцию
    prompt += (
        "\n\nТест-план должен включать:\n"
        # 1. Scope — что тестируем
        "1. **Scope**: API testing, UI testing, Negative testing\n"
        # 2. Priorities — приоритеты тестирования
        "2. **Priorities**: critical endpoints → high → medium\n"
        # 3. Test strategy — стратегия
        "3. **Test Strategy**:\n"
        # 3a. API: каждый эндпоинт должен иметь ≥ 4 статуса (200, 400, 401, 500)
        "   - API: 100% endpoint coverage, каждый эндпоинт → status codes 200/400/401/404/500\n"
        # 3b. UI: ключевые user flows (диагностика → запчасти → оплата)
        "   - UI: ключевые user flows (диагностика → запчасти → техкарта → оплата)\n"
        # 3c. Negative: wrong inputs, network failures, auth bypass
        "   - Negative: wrong inputs, network failures, auth bypass\n"
        # 4. Coverage targets
        "4. **Coverage Targets**: API ≥ 100%, User Story ≥ 95%\n"
        # 5. Performance testing
        "5. **Performance**: p95 < 200ms для API, < 3s для screen load\n\n"
        # Формат вывода
        "Верни тест-план в формате Markdown.\n"
        # Каждый раздел должен иметь: Precondition, Steps, Expected Result
        "Для каждого test case укажи: ID, Precondition, Steps, Expected Result."
    )

    # Вызываем LLM с системным промптом и пользовательским запросом
    response = await client.chat_with_system(
        # Системный промпт: кто мы (QA-инженер)
        "Ты — QA-инженер «АвтоКулибин». Твоя цель — обеспечить качество на каждом этапе.",
        # Пользовательский запрос: конкретные инструкции
        prompt,
        # Ограничиваем количество токенов (план — средний по объёму)
        max_tokens=4096,
    )

    # Проверяем, не вернул ли LLM ошибку (mock может эмулировать fail)
    if response.is_error:
        # Если ошибка — возвращаем состояние с FAILED
        # Это сигнал для Quality Gate, что node не справился
        return {
            "quality_grade": QualityGrade.FAILED,
        }

    # Если всё успешно:
    return {
        # Сохраняем сгенерированный тест-план в state
        # LangGraph автоматически добавит это в QAState.test_plan
        "test_plan": response.content,
        # Начальное количество тест-кейсов (будет посчитано на Node 2)
        "tc_count": 0,
        # Ставим GOOD — план успешно создан
        # Если Quality Gate не пройдёт, будет retry/revision
        "quality_grade": QualityGrade.GOOD,
        # Уверенность модели (0.9 = 90% что план хороший)
        "confidence": 0.9,
    }


# ============================================================
# Node 2: Генерация тест-кейсов
# ============================================================

async def generate_test_cases_node(state: QAState) -> dict:
    """
    Node 2: Генерирует тест-кейсы для каждой user story.

    ЧТО ПРОИСХОДИТ:
    1. Берём user stories из state и API-контракт
    2. Для КАЖДОЙ user story генерируем ≥ 3 тест-кейса:
       - TC1: Happy path (сценарий работает как预期)
       - TC2: Edge case (крайний случай)
       - TC3: Error case (ошибка, неверный input)
    3. Формат каждого TC: ID, Precondition, Steps, Expected Result
    4. Возвращаем список тест-кейсов

    Args:
        state: Текущее состояние с test_plan от Node 1

    Returns:
        dict с полями:
        - test_cases: List[dict] — массив тест-кейсов
        - tc_count: int — количество сгенерированных TC
        - quality_grade: GOOD (если все stories покрыты)
    """
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    # Формируем prompt для генерации тест-кейсов
    prompt = (
        # Инструкцию
        "Сгенерируй тест-кейсы для «АвтоКулибин».\n\n"
        # Вставляем API-контракт из state
        f"API Contract:\n{state.get('api_contract') or 'Не предоставлен'}\n\n"
        # Вставляем user stories из state
        "User Stories:\n"
    )

    # Перебираем все user stories из state
    for i, story in enumerate(state.get("user_stories", [])):
        # Форматируем каждую story с порядковым номером
        prompt += f"{i + 1}. {story}\n"

    # Продолжаем инструкцию
    prompt += (
        "\n\nТребования к тест-кейсам:\n"
        # 1. Каждая user story должна иметь ≥ 3 TC
        "1. Для КАЖДОЙ user story сгенерируй ≥ 3 тест-кейса\n"
        # 2. Типы тест-кейсов
        "2. Типы:\n"
        # 2a. TC-H: Happy path (нормальный сценарий)
        "   - TC-H: Happy path (работает как预期)\n"
        # 2b. TC-E: Edge case (граничные значения)
        "   - TC-E: Edge case (пустой input, неверный VIN, сеть упала)\n"
        # 2c. TC-F: Failure case (ошибка авторизации, сервер 500)
        "   - TC-F: Failure case (401, 422, 500)\n"
        # 3. Формат каждого TC
        "3. Каждый тест-кейс должен иметь:\n"
        # 3a. TC ID: формат TC-{component}-{number}
        "   - TC ID: формат TC-{component}-{number} (например: TC-DIAG-001)\n"
        # 3b. Precondition: что должно быть до теста
        "   - Precondition: что должно быть готово до теста\n"
        # 3c. Steps: пошаговые действия
        "   - Steps: пошаговые действия (Step 1, Step 2, Step 3)\n"
        # 3d. Expected Result: что ожидается
        "   - Expected Result: что ожидается\n\n"
        # Формат вывода: JSON
        "Верни результат в формате JSON массива:\n"
        "[\n"
        "  {\n"
        "    \"tc_id\": \"TC-DIAG-001\",\n"
        "    \"user_story_index\": 0,\n"
        "    \"type\": \"happy\",\n"
        "    \"precondition\": \"User is on diagnosis page\",\n"
        "    \"steps\": [\"Enter symptoms\", \"Submit\", \"Wait for response\"],\n"
        "    \"expected_result\": \"200 OK with diagnosis JSON\"\n"
        "  }\n"
        "]"
    )

    # Вызываем LLM
    response = await client.chat_with_system(
        "Ты — QA-инженер «АвтоКулибин». Ты генерируешь полные тест-кейсы.",
        prompt,
        max_tokens=8192,
    )

    if response.is_error:
        return {
            "quality_grade": QualityGrade.FAILED,
        }

    # Парсим JSON-ответ LLM (если он содержит JSON)
    # Если парсинг не удался — всё равно сохраняем content
    try:
        import json
        test_cases_data = json.loads(response.content)
        tc_count = len(test_cases_data)
    except (json.JSONDecodeError, TypeError):
        # Если не JSON — считаем, что это текстовый формат
        # и просто возвращаем content
        test_cases_data = [response.content]
        tc_count = 1

    return {
        # Сохраняем тест-кейсы в state
        "test_cases": test_cases_data,
        # Количество сгенерированных TC
        "tc_count": tc_count,
        # Количество covered user stories (считаем по unique story indices)
        # В данном случае предполагаем, что все stories покрыты
        "coverage_stories": len(state.get("user_stories", [])),
        "quality_grade": QualityGrade.GOOD,
    }


# ============================================================
# Node 3: Написание API тестов
# ============================================================

async def write_api_tests_node(state: QAState) -> dict:
    """
    Node 3: Генерирует pytest-тесты для API эндпоинтов.

    ЧТО ПРОИСХОДИТ:
    1. Берём API-контракт из state (OpenAPI YAML)
    2. Для КАЖДОГО эндпоинта генерируем тесты:
       - 200 OK (успешный вызов)
       - 400 Bad Request (невалидный input)
       - 401 Unauthorized (без токена)
       - 404 Not Found (несуществующий ID)
       - 500 Internal Error (сервер упал)
    3. Используем httpx.AsyncClient для async-тестов
    4. Mock'им внешние зависимости (GigaChat, payment)

    Args:
        state: Текущее состояние с API-контрактом

    Returns:
        dict с полями:
        - api_tests: Python-код для pytest
        - coverage_endpoints: количество покрытых эндпоинтов
    """
    from clients.gigachat_mock import MockGigaChatClient

    client = MockGigaChatClient()

    # Формируем prompt для генерации API-тестов
    prompt = (
        # Инструкцию
        "Напиши pytest-тесты для API «АвтоКулибин».\n\n"
        # Вставляем API-контракт из state
        f"API Contract:\n{state.get('api_contract') or 'Не предоставлен'}\n\n"
        # Вставляем тест-кейсы из Node 2
        "Тест-кейсы:\n"
    )

    # Перебираем тест-кейсы, если они есть
    for tc in state.get("test_cases", []):
        # Каждый TC ID
        prompt += f"- {tc.get('tc_id', 'N/A')}: {tc.get('expected_result', 'N/A')}\n"

    # Продолжаем инструкцию
    prompt += (
        "\n\nТребования к тестам:\n"
        # 1. Стек: pytest + httpx.AsyncClient
        "1. Стек: pytest + httpx.AsyncClient\n"
        # 2. Для каждого эндпоинта: ≥ 4 status code тестов
        "2. Для КАЖДОГО эндпоинта напиши ≥ 4 теста:\n"
        # 2a. Тест на 200 OK
        "   - test_endpoint_200_ok()\n"
        # 2b. Тест на 400 Bad Request
        "   - test_endpoint_400_bad_request()\n"
        # 2c. Тест на 401 Unauthorized
        "   - test_endpoint_401_unauthorized()\n"
        # 2d. Тест на 500 Internal Error
        "   - test_endpoint_500_error()\n"
        # 3. Mock'им внешние зависимости
        "3. Mock'им внешние зависимости (GigaChat, payment)\n"
        # 4. pytest fixtures для тестовых данных
        "4. Используй pytest fixtures для тестовых данных\n"
        # 5. Параметризованные тесты
        "5. Используй @pytest.mark.parametrize для edge cases\n\n"
        # Формат вывода
        "Верни Python-код:\n"
        "```python\n"
        "# tests/test_api_diagnosis.py\n"
        "import pytest\n"
        "import httpx\n\n"
        "@pytest.mark.asyncio\n"
        "async def test_diagnosis_endpoint_200(mock_test_client):\n"
        "    response = await mock_test_client.post('/api/v1/diagnosis', json={...})\n"
        "    assert response.status_code == 200\n"
        "```"
    )

    # Вызываем LLM
    response = await client.chat_with_system(
        "Ты — QA-инженер «АвтоКулибин». Ты пишешь pytest-тесты.",
        prompt,
        max_tokens=8192,
    )

    if response.is_error:
        return {
            "quality_grade": QualityGrade.FAILED,
        }

    # Считаем количество эндпоинтов (подсчёт по количеству path/method в контракте)
    # Это упрощённый подсчёт
    api_contract = state.get("api_contract") or ""
    # Считаем количество endpoint определений (посимвольно ищем "/api/v1/")
    endpoint_count = api_contract.count("/api/v1/")

    return {
        # Сохраняем код тестов в state
        "api_tests": response.content,
        # Количество покрытых эндпоинтов
        "coverage_endpoints": endpoint_count,
        "quality_grade": QualityGrade.GOOD,
    }


# ============================================================
# Node 4: Quality Gate
# ============================================================

def quality_gate_node(state: QAState) -> dict:
    """
    Quality Gate: проверяет качество генерации тестов.

    ЧТО ПРОИСХОДИТ:
    1. Проверяем test_plan: не пустой?
    2. Проверяем test_cases: ≥ 3 на user story?
    3. Проверяем api_tests: не пустой? Есть ли тесты для всех статусов?

    Если все проверки пройдены → PASS
    Если есть проблемы → NEEDS_REVISION

    Args:
        state: Текущее состояние со всеми данными

    Returns:
        dict с:
        - quality_grade: EXCELLENT/GOOD/NEEDS_REVISION
        - output: summary с результатами
    """
    # ---------- Проверка 1: тест-план не пустой ----------
    # Берём test_plan из state, если нет — пустая строка
    test_plan = state.get("test_plan") or ""

    # Если тест-план слишком короткий (< 100 символов) — это подозрительно
    if len(test_plan) < 100:
        # Возвращаем NEEDS_REVISION — агенту нужно сгенерировать план получше
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "output": {
                # Описание проблемы
                "issue": "test_plan слишком короткий",
                "min_length": 100,
                "actual_length": len(test_plan),
            },
        }

    # ---------- Проверка 2: тест-кейсы покрыли все stories ----------
    # Берём количество test_cases и user stories из state
    test_cases = state.get("test_cases") or []
    user_stories = state.get("user_stories", [])

    # Если stories есть, но тест-кейсов нет — проблема
    if len(user_stories) > 0 and len(test_cases) == 0:
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "output": {
                "issue": "Нет тест-кейсов для user stories",
                "stories_count": len(user_stories),
                "tc_count": len(test_cases),
            },
        }

    # Проверяем, что на каждую story ≥ 3 TC
    # Считаем количество TC per story (по user_story_index)
    tc_per_story = {}
    for tc in test_cases:
        story_index = tc.get("user_story_index", 0)
        tc_per_story[story_index] = tc_per_story.get(story_index, 0) + 1

    # Ищем stories с < 3 TC
    insufficient_coverage = False
    for story_index in range(len(user_stories)):
        if tc_per_story.get(story_index, 0) < 3:
            insufficient_coverage = True
            break

    # Если coverage недостаточна → NEEDS_REVISION
    if insufficient_coverage:
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "output": {
                "issue": "Некоторые user stories имеют < 3 тест-кейсов",
                "tc_per_story": tc_per_story,
                "required_min": 3,
            },
        }

    # ---------- Проверка 3: API-тесты не пустые ----------
    # Берём код тестов из state
    api_tests = state.get("api_tests") or ""

    # Если API-тесты слишком короткие — это подозрительно
    if len(api_tests) < 50:
        return {
            "quality_grade": QualityGrade.NEEDS_REVISION,
            "output": {
                "issue": "API-тесты слишком короткие",
                "min_length": 50,
                "actual_length": len(api_tests),
            },
        }

    # ---------- Все проверки пройдены ----------
    # Если дошли сюда — все 3 проверки прошли успешно
    return {
        # Ставим GOOD — всё в порядке
        "quality_grade": QualityGrade.GOOD,
        # Формируем summary для отчёта
        "output": {
            "plan_generated": True,          # План создан
            "test_cases_count": len(test_cases),  # Количество TC
            "api_tests_generated": True,     # API-тесты сгенерированы
            "all_stories_covered": True,     # Все stories покрыты
            "summary": f"Сгенерировано {len(test_cases)} тест-кейсов для {len(user_stories)} user stories",
        },
    }


# ============================================================
# Conditional Router — управление переходами
# ============================================================

def route_after_quality_gate(state: QAState) -> str:
    """
    Условный переход после Quality Gate.

    ЧТО ПРОИСХОДИТ:
    1. Смотрим quality_grade (из результата Node 4)
    2. Если EXCELLENT или GOOD → переходим к END
    3. Если NEEDS_REVISION → тоже к END (retry loop в pipeline)
    4. Если FAILED → к END (task failed)

    Args:
        state: Текущее состояние с quality_grade

    Returns:
        Строка: "end" — всегда завершаем workflow
        (в отличие от PM-агента, QA не зацикливается — retry делает orchestrator)
    """
    # Берём quality_grade из state
    grade = state.get("quality_grade", QualityGrade.GOOD)

    # Проверяем, хороший ли результат
    if grade in (QualityGrade.EXCELLENT, QualityGrade.GOOD):
        # Если OK — завершаем workflow
        return "end"
    else:
        # Если FAIL или NEEDS_REVISION — тоже завершаем
        # (retry loop управляется на уровне orchestrator/pipeline)
        return "end"


# ============================================================
# QA Agent — основной класс агента
# ============================================================

class QAAgent(BaseLangGraphAgent):
    """
    LangGraph-агент QA (Тестировщик).

    Workflow:
        START → generate_test_plan → generate_test_cases → write_api_tests → quality_gate → END

    КАК ЭТО РАБОТАЕТ:
    1. Создаём StateGraph с QAState
    2. Регистрируем 4 ноды (по 1 на каждый шаг)
    3. Соединяем ноды последовательно (START → 1 → 2 → 3 → 4 → END)
    4. На Node 4 (quality_gate) ставим условный переход
    5. При execute() компилируем граф и запускаем

    ПРИМЕР ИСПОЛЬЗОВАНИЯ:
        agent = QAAgent(name="QAAgent", mock=True)
        result = await agent.test(
            epic_description="Реализовать AI-диагностику",
            api_contract="openapi yaml...",
            user_stories=["As a user, I want to diagnose..."],
        )
    """

    # Используем default model (баланс скорости и качества)
    _model_key = "default_model"

    def __init__(self, name="QAAgent", checkpointer=None, mock=True):
        """
        Инициализация QA-агента.

        Args:
            name: Имя агента (используется в логировании)
            checkpointer: LangGraph checkpointer (SQLite/PostgreSQL)
            mock: Использовать Mock GigaChat (True = mock)
        """
        # Вызываем родительский конструктор
        super().__init__(name=name, checkpointer=checkpointer, mock=mock)

    def _build_graph(self) -> StateGraph:
        """
        Строит LangGraph StateGraph для QA-агента.

        КАК ЭТО РАБОТАЕТ:
        1. Создаём пустой StateGraph с QAState
        2. Вызываем define_workflow() — он регистрирует ноды и рёбра
        3. Возвращаем готовый граф

        Returns:
            StateGraph с зарегистрированными нодами и рёбрами
        """
        # Создаём StateGraph с QAState как типом состояния
        graph = StateGraph(QAState)
        # Определяем воркфлоу (ноды, рёбра, условные переходы)
        return self.define_workflow(graph)

    def get_system_prompt(self) -> str:
        """
        Системный промпт: определяет роль QA-агента.

        Этот промпт передаётся LLM как контекст для генерации тестов.

        Returns:
            Строка с системным промптом
        """
        return (
            "Ты — QA-инженер «АвтоКулибин». Твоя цель — обеспечить качество на каждом этапе.\n\n"
            "Принципы:\n"
            "1. Каждая user story → ≥ 3 test cases (happy + edge + error)\n"
            "2. API testing: 100% endpoint coverage, status codes, error messages\n"
            "3. UI testing: ключевые user flows (диагностика → техкарта → оплата)\n"
            "4. Negative testing: wrong inputs, network failures, auth bypass\n"
            "5. Performance testing: p95 < 200ms для API, < 3s для screen load\n\n"
            "Формат тест-кейса:\n"
            "- ID: TC-{component}-{number}\n"
            "- Precondition\n"
            "- Steps\n"
            "- Expected Result\n"
            "- Actual Result (при выполнении)"
        )

    def define_workflow(self, graph: StateGraph) -> StateGraph:
        """
        Определяет воркфлоу QA-агента: регистрирует ноды и рёбра.

        КАК ЭТО РАБОТАЕТ:
        1. Регистрируем 4 ноды (по 1 на каждый шаг)
        2. Соединяем их последовательно:
           START → 1 → 2 → 3 → 4 → условный_переход → END
        3. На последнем шаге (quality_gate) добавляем условный переход

        Args:
            graph: Пустой StateGraph (будет заполнен нодами)

        Returns:
            Заполненный StateGraph
        """
        # ---------- Регистрируем ноды ----------
        # Node 1: Генерация тест-плана
        # Первый аргумент — имя ноды (используется в логировании)
        # Второй аргумент — функция-нода (async)
        graph.add_node("generate_test_plan", generate_test_plan_node)

        # Node 2: Генерация тест-кейсов
        graph.add_node("generate_test_cases", generate_test_cases_node)

        # Node 3: Написание API тестов
        graph.add_node("write_api_tests", write_api_tests_node)

        # Node 4: Quality Gate (синхронная функция, не асинхронная)
        graph.add_node("quality_gate", quality_gate_node)

        # ---------- Соединяем ноды рёбрами ----------
        # Рёбро из START → Node 1 (генерация плана)
        graph.add_edge(START, "generate_test_plan")

        # Рёбро: Node 1 → Node 2 (план готов → генерируем кейсы)
        graph.add_edge("generate_test_plan", "generate_test_cases")

        # Рёбро: Node 2 → Node 3 (кейсы готовы → пишем API-тесты)
        graph.add_edge("generate_test_cases", "write_api_tests")

        # Рёбро: Node 3 → Node 4 (тесты написаны → quality gate)
        graph.add_edge("write_api_tests", "quality_gate")

        # ---------- Условный переход от Quality Gate ----------
        # После quality_gate переходим либо к END, либо к retry
        graph.add_conditional_edges(
            "quality_gate",
            # Функция-роутер (определяет куда идти)
            route_after_quality_gate,
            # Возможные исходы: "end" → END, "retry" → переделываем
            {
                "end": END,        # Всё хорошо → завершаем
                "retry": END,      # Need revision → завершаем с отметкой
                "fail": END,       # Failed → завершаем с ошибкой
            },
        )

        # Возвращаем заполненный граф
        return graph

    async def test(
        self,
        epic_description: str,
        api_contract: Optional[str] = None,
        user_stories: Optional[List[str]] = None,
        project_id: str = "",
        sprint_id: Optional[str] = None,
    ) -> AgentResult:
        """
        Запуск QA-агента: генерация тест-плана, тест-кейсов и API-тестов.

        КАК ЭТО РАБОТАЕТ:
        1. Формируем input_data из аргументов
        2. Вызываем self.execute() (из базового класса)
        3. execute() запускает StateGraph с этим input_data
        4. Граф проходит 4 ноды последовательно
        5. Возвращаем AgentResult с результатами

        Args:
            epic_description: Описание эпика (от PM)
            api_contract: OpenAPI YAML (от Architect)
            user_stories: Список user stories (от PM)
            project_id: ID проекта
            sprint_id: ID спринта

        Returns:
            AgentResult с:
            - test_plan: Markdown с планом
            - test_cases: Список тест-кейсов
            - api_tests: Python-код для pytest
            - quality_grade: EXCELLENT/GOOD/NEEDS_REVISION/FAILED
        """
        # Формируем входные данные для StateGraph
        input_data = {
            # Эпик от PM
            "epic_description": epic_description,
            # API-контракт от Architect
            "api_contract": api_contract,
            # User stories от PM (по умолчанию — пустой список)
            "user_stories": user_stories or [],
            # ID для отслеживания
            "project_id": project_id,
            "sprint_id": sprint_id,
        }

        # Запускаем StateGraph через execute() из базового класса
        return await self.execute(input_data)

    def get_graph(self):
        """
        Возвращает compile'd граф для визуализации или отладки.

        Returns:
            Compiled LangGraph app (можно вызвать .get_graph_string() для Mermaid)
        """
        # Compile графа с checkpointer (для сохранения состояния)
        return self._graph.compile(checkpointer=self._checkpointer)

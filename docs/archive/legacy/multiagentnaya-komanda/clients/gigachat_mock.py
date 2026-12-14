"""
Mock GigaChat Client — эмулятор GigaChat API для разработки.

Возвращает детерминированные ответы в том же формате, что и реальный GigaChat:
- content: строка ответа
- usage: TokenUsage (prompt_tokens, completion_tokens, total_tokens, cost)
- is_error: False
- error_type, error_message: None

Использование:
    # Переключить в mock-режим (заменит реальный клиент)
    from clients.gigachat_mock import setup_mock_gigachat
    setup_mock_gigachat()
    
    # Или использовать напрямую
    from clients.gigachat_mock import MockGigaChatClient
    client = MockGigaChatClient()
    response = await client.chat_with_system("system", "user")

Для production переключиться обратно:
    from clients.gigachat_client import GigaChatClient
    client = GigaChatClient(credentials=..., model=...)
"""

import asyncio
import logging
import random
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Sequence

logger = logging.getLogger(__name__)


class ChatErrorType(Enum):
    """Классификация ошибок GigaChat API."""
    UNKNOWN = "unknown"


@dataclass
class ChatMessage:
    """Сообщение для чата."""
    role: str  # "system" | "user" | "assistant"
    content: str


@dataclass
class TokenUsage:
    """Использование токенов для биллинга."""
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    model: str = ""

    @property
    def estimated_cost_rub(self) -> float:
        input_cost = self.prompt_tokens / 1000 * 3.60
        output_cost = self.completion_tokens / 1000 * 7.20
        return round(input_cost + output_cost, 4)


@dataclass
class ChatResponse:
    """Ответ от GigaChat API."""
    content: str
    usage: Optional[TokenUsage] = None
    error_type: Optional[ChatErrorType] = None
    error_message: Optional[str] = None
    is_error: bool = False

    def __bool__(self) -> bool:
        return not self.is_error


class MockGigaChatClient:
    """
    Эмулятор GigaChat API для разработки и тестирования.

    Возвращает предопределённые ответы в зависимости от входных данных.
    Все метрики (токены, стоимость) рассчитываются реалистично.
    """

    # Ответы по ключевым словам в запросе
    RESPONSES: Dict[str, str] = {
        "эпик": (
            '{\n'
            '  "sprint_backlog": [\n'
            '    {\n'
            '      "task_id": "TASK-001",\n'
            '      "title": "Реализовать endpoint /api/v1/diagnosis",\n'
            '      "assigned_to": "agent_backend",\n'
            '      "priority": "critical",\n'
            '      "estimated_sprint_points": 5,\n'
            '      "dependencies": [],\n'
            '      "acceptance_criteria": [\n'
            '        "POST /api/v1/diagnosis returns 200 with diagnosis JSON",\n'
            '        "Request validation rejects empty body",\n'
            '        "Auth middleware validates JWT token"\n'
            '      ]\n'
            '    },\n'
            '    {\n'
            '      "task_id": "TASK-002",\n'
            '      "title": "Спроектировать модель Diagnosis",\n'
            '      "assigned_to": "agent_architect",\n'
            '      "priority": "high",\n'
            '      "estimated_sprint_points": 3,\n'
            '      "dependencies": ["TASK-001"],\n'
            '      "acceptance_criteria": [\n'
            '        "Model has fields: car_model, symptoms, diagnosis, confidence",\n'
            '        "Database migration created and reversible"\n'
            '      ]\n'
            '    }\n'
            '  ],\n'
            '  "milestones": ["API v1 ready", "Data model approved"],\n'
            '  "total_sprint_points": 15\n'
            '}'
        ),
        "api": (
            "# API Contract for Diagnosis Feature\n\n"
            "```yaml\n"
            "openapi: '3.0.0'\n"
            "info:\n"
            "  title: АвтоКулибин Diagnosis API\n"
            "  version: 1.0.0\n"
            "paths:\n"
            "  /api/v1/diagnosis:\n"
            "    post:\n"
            "      summary: Primary diagnosis endpoint\n"
            "      requestBody:\n"
            "        required: true\n"
            "        content:\n"
            "          application/json:\n"
            "            schema:\n"
            "              type: object\n"
            "              properties:\n"
            "                symptoms: {type: string, description: Описание симптомов}\n"
            "                car_model: {type: string, description: Марка/модель авто}\n"
            "                vin: {type: string, description: VIN (опционально)}\n"
            "              required: [symptoms, car_model]\n"
            "      responses:\n"
            "        '200':\n"
            "          description: Диагноз\n"
            "          content:\n"
            "            application/json:\n"
            "              schema:\n"
            "                type: object\n"
            "                properties:\n"
            "                  diagnosis: {type: string}\n"
            "                  confidence: {type: number}\n"
            "                  parts_suggested: {type: array}\n"
            "        '400':\n"
            "          description: Invalid request\n"
            "        '401':\n"
            "          description: Unauthorized\n"
            "        '500':\n"
            "          description: Internal error\n"
            "```\n"
        ),
        "data": (
            "# Data Model for Diagnosis Entity\n\n"
            "```mermaid\n"
            "erDiagram\n"
            "    USER ||--o{ DIAGNOSIS : makes\n"
            "    DIAGNOSIS ||--o{ PART_SUGGESTION : contains\n"
            "    DIAGNOSIS ||--o{ TECH_CARD : generates\n"
            "    USER {\n"
            "        uuid id PK\n"
            "        string email\n"
            "        boolean has_lk\n"
            "        datetime created_at\n"
            "    }\n"
            "    DIAGNOSIS {\n"
            "        uuid id PK\n"
            "        uuid user_id FK\n"
            "        string symptoms\n"
            "        string car_model\n"
            "        string diagnosis\n"
            "        float confidence\n"
            "        jsonb details\n"
            "        datetime created_at\n"
            "    }\n"
            "    PART_SUGGESTION {\n"
            "        uuid id PK\n"
            "        uuid diagnosis_id FK\n"
            "        string part_name\n"
            "        string article_number\n"
            "        float price\n"
            "        string supplier\n"
            "    }\n"
            "```\n"
        ),
        "prompt": (
            "# System Prompt for AI Diagnostician\n\n"
            "## Role\n"
            "Ты — AI-диагност «АвтоКулибин». Твоя задача — принять описание проблемы\n"
            "автомобиля от пользователя, провести первичную диагностику и\n"
            "сформировать рекомендации.\n\n"
            "## Algorithm\n"
            "1. Задай 1-3 уточняющих вопроса (марка, модель, год, VIN)\n"
            "2. Проанализируй симптомы относительно известных паттернов\n"
            "3. Сформируй диагноз с уверенностью (0.0-1.0)\n"
            "4. При уверенности ≥ 0.7 — предложи запчасти и техкарту\n"
            "5. При уверенности < 0.7 — порекомендуй СТО\n\n"
            "## Safety\n"
            "НЕ рекомендую опасные операции (смена тормозной жидкости,\n"
            "ремонт двигателя без диагностики)\n"
            "НЕ используй устаревшие методы\n"
            "Всегда указывай уровень уверенности\n\n"
            "## Output Format\n"
            "```json\n"
            "{\n"
            '  "diagnosis": "Износ тормозных колодок",\n'
            '  "confidence": 0.85,\n'
            '  "reasoning": "Шум при торможении + расстояние пробега > 40k км",\n'
            '  "recommendation": "Заменить колодки спереди"\n'
            "}\n"
            "```\n"
        ),
        "промпт": (
            "# System Prompt for AI Diagnostician\n\n"
            "## Role\n"
            "Ты — AI-диагност «АвтоКулибин». Твоя задача — принять описание проблемы\n"
            "автомобиля от пользователя, провести первичную диагностику и\n"
            "сформировать рекомендации.\n\n"
            "## Алгоритм\n"
            "1. Задай 1-3 уточняющих вопроса (марка, модель, год, VIN)\n"
            "2. Проанализируй симптомы относительно известных паттернов\n"
            "3. Сформируй диагноз с уверенностью (0.0-1.0)\n"
            "4. При уверенности >= 0.7 — предложи запчасти и техкарту\n"
            "5. При уверенности < 0.7 — порекомендуй СТО\n\n"
            "## Безопасность\n"
            "НЕ рекомендую опасные операции без диагностики\n"
            "Всегда указывай уровень уверенности\n\n"
            "## Формат вывода\n"
            "```json\n"
            "{\n"
            '  "diagnosis": "Износ тормозных колодок",\n'
            '  "confidence": 0.85,\n'
            '  "recommendation": "Заменить колодки спереди"\n'
            "}\n"
            "```\n"
        ),
        "kb": (
            "# Knowledge Base Schema (PostgreSQL + pgvector)\n\n"
            "```sql\n"
            "-- Таблица диагностических случаев\n"
            "CREATE TABLE diagnosis_cases (\n"
            "    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),\n"
            "    symptoms TEXT NOT NULL,\n"
            "    diagnosis TEXT NOT NULL,\n"
            "    car_model TEXT NOT NULL,\n"
            "    vin TEXT,\n"
            "    confidence FLOAT NOT NULL,\n"
            "    created_at TIMESTAMP DEFAULT NOW(),\n"
            "    updated_at TIMESTAMP DEFAULT NOW()\n"
            ");\n"
            "\n"
            "-- Векторное представление симптомов\n"
            "ALTER TABLE diagnosis_cases ADD COLUMN embedding VECTOR(1536);\n"
            "\n"
            "-- Индекс для семантического поиска\n"
            "CREATE INDEX idx_cases_embedding ON diagnosis_cases\n"
            "    USING ivfflat (embedding vector_cosine_ops)\n"
            "    WITH (lists = 100);\n"
            "\n"
            "-- Таблица запчастей\n"
            "CREATE TABLE parts_catalog (\n"
            "    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),\n"
            "    car_model TEXT NOT NULL,\n"
            "    original_article VARCHAR(100) NOT NULL,\n"
            "    alternative_articles TEXT[],\n"
            "    min_price DECIMAL,\n"
            "    max_price DECIMAL,\n"
            "    supplier VARCHAR(100),\n"
            "    in_stock BOOLEAN DEFAULT TRUE,\n"
            "    updated_at TIMESTAMP DEFAULT NOW()\n"
            ");\n"
            "```\n"
        ),
    }

    def __init__(self, model: str = "GPT-3.5-Chat", mock_delay: float = 0.5):
        self._model = model
        self._mock_delay = mock_delay  # Имитация задержки сети (сек)
        self._total_calls: int = 0
        self._total_tokens: int = 0
        self._total_cost_rub: float = 0.0

    def _count_tokens(self, text: str) -> int:
        """Оценка количества токенов ~4 символа = 1 токен (ru/en)."""
        return max(len(text) // 4, 10)

    def _generate_response(self, system_prompt: str, user_prompt: str) -> str:
        """Определяет ответ на основе ключевых слов в запросе."""
        combined = f"{system_prompt}\n\n{user_prompt}".lower()

        for keyword, response in self.RESPONSES.items():
            if keyword in combined:
                return response

        # Дефолтный ответ — генерируем контекстно-зависимый текст
        return (
            f"[Mock Response] Я — AI-агент «АвтоКулибин» (GigaChat-эмулятор).\n"
            f"Ваш запрос: {user_prompt[:100]}...\n\n"
            f"Это mock-ответ для разработки. После подключения реального GigaChat\n"
            f"API здесь будет содержательный ответ на ваш запрос.\n\n"
            f"Model: {self._model}"
        )

    async def chat_with_system(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> ChatResponse:
        """Эмуляция вызова GigaChat API."""
        # Имитация задержки сети
        await asyncio.sleep(self._mock_delay + random.uniform(0, 0.3))

        content = self._generate_response(system_prompt, user_prompt)

        # Расчёт токенов
        prompt_tokens = self._count_tokens(f"{system_prompt}\n{user_prompt}")
        completion_tokens = self._count_tokens(content)
        total_tokens = prompt_tokens + completion_tokens

        usage = TokenUsage(
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total_tokens,
            model=self._model,
        )

        self._total_calls += 1
        self._total_tokens += total_tokens
        self._total_cost_rub += usage.estimated_cost_rub

        logger.debug(
            f"[Mock GigaChat] Call #{self._total_calls}: "
            f"tokens={total_tokens}, cost=~{usage.estimated_cost_rub:.4f}₽"
        )

        return ChatResponse(
            content=content,
            usage=usage,
        )

    async def chat(
        self,
        messages: Sequence[ChatMessage],
        *,
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> ChatResponse:
        """Эмуляция chat с произвольным списком сообщений."""
        combined = "\n".join(f"{m.role}: {m.content}" for m in messages)
        system_prompt = next((m.content for m in messages if m.role == "system"), "")
        user_prompt = next((m.content for m in messages if m.role == "user"), combined)

        return await self.chat_with_system(
            system_prompt, user_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    @property
    def stats(self) -> Dict[str, Any]:
        """Метрики использования mock-клиента."""
        return {
            "total_calls": self._total_calls,
            "total_tokens": self._total_tokens,
            "estimated_cost_rub": round(self._total_cost_rub, 4),
            "model": self._model,
            "mode": "mock",
        }

    async def close(self) -> None:
        """Mock не требует закрытия."""
        logger.debug(f"[Mock GigaChat] Session stats: {self.stats}")


class ChatMessage:
    """Сообщение для чата."""
    def __init__(self, role: str, content: str):
        self.role = role  # "system" | "user" | "assistant"
        self.content = content

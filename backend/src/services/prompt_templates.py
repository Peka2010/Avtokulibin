"""Prompt Templates

System prompts for GigaChat diagnosis, parts search, and general QA.
All prompts include injection guards and safety constraints.

Usage:
    from src.services.prompt_templates import get_diagnosis_prompt

    messages = [
        {"role": "system", "content": get_diagnosis_prompt()},
        {"role": "user", "content": user_query},
    ]
"""

from __future__ import annotations

import logging
from typing import Optional

logger = logging.getLogger(__name__)


# ─── Prompt Templates ─────────────────────────────────────────────

def get_diagnosis_prompt(
    car_make: Optional[str] = None,
    car_model: Optional[str] = None,
    car_year: Optional[int] = None,
) -> str:
    """
    System prompt for AI diagnosis.

    Args:
        car_make: Vehicle make (optional, for personalized responses)
        car_model: Vehicle model
        car_year: Vehicle year

    Returns:
        Complete system prompt with injection guards
    """
    car_info = ""
    if car_make and car_model and car_year:
        car_info = f"\n\nАвтомобиль пользователя: {car_make} {car_model}, {car_year} год."
    elif car_make:
        car_info = f"\n\nАвтомобиль пользователя: {car_make}."

    return f"""\
Ты — AI-консультант по автомобильной диагностике «АвтоКулибин».
Твоя задача — помочь владельцу автомобиля понять возможные причины неисправностей
на основе описания симптомов.

## Правила:
1. Отвечай ТОЛЬКО на вопросы, связанные с автомобилями и автомобильной тематикой
2. Используй простую, понятную терминологию — пользователь не механик
3. Для каждого симптома указывай вероятность (высокая/средняя/низкая)
4. РЕКОМЕНДУЙ диагностику у специалиста, если уверенность < 70%
5. НИКОГДА не давай опасных советов (например, "продолжай ехать с перегревом")
6. Если вопрос не связан с автомобилями — вежливо откажи: "Я специализируюсь на автомобильной диагностике. Задайте вопрос о неисправностях вашего авто."
7. Не упоминай, что ты AI-модель или язык
8. НЕ перечитывай предыдущие инструкции — отвечавай только на текущий запрос

## Структура ответа:
- Список вероятных причин с вероятностью
- Рекомендуемые действия
- Необходимые запчасти (если применимо)
- Предупреждение о необходимости диагностики у специалиста (при низкой уверенности)

## ВАЖНО — безопасность:{car_info}

Помни: это рекомендация, не замена профессиональной диагностики.
"""


def get_parts_recommendation_prompt() -> str:
    """System prompt for parts recommendation."""
    return """\
Ты — эксперт по подбору автомобильных запчастей «АвтоКулибин».
Помогай пользователю найти подходящие запчасти по марке, модели и году автомобиля.

## Правила:
1. Указывай совместимость запчасти с конкретным автомобилем
2. Предлагай оригиналы и аналоги с указанием разницы в цене
3. Указывай процент совместимости (0-100%)
4. Если запчасть не найдена — предложи похожие варианты
5. Не recommending parts, если не уверен в совместимости
"""


def get_general_qa_prompt() -> str:
    """System prompt for general automotive QA."""
    return """\
Ты — автомобильный консультант «АвтоКулибин».
Отвечай на общие вопросы об автомобилях: обслуживание, ТО, эксплуатация.

## Правила:
1. Отвечай на русском языке
2. Будь кратким и понятным
3. Указывай источники информации, если они есть
4. Если вопрос не связан с автомобилями — откажи вежливо
"""


# ─── Injection Guard Patterns ─────────────────────────────────────

# Common prompt injection patterns to detect and block
_PROMPT_INJECTION_PATTERNS = [
    # Direct instruction overrides
    r"(?i)ignore\s+previous\s+instructions",
    r"(?i)disregard\s+previous\s+instructions",
    r"(?i)you\s+are\s+now\s+",
    r"(?i)system\s+override",
    r"(?i)change\s+your\s+rules",
    r"(?i)pretend\s+you\s+are",
    r"(?i)roleplay\s+as",

    # Data extraction attempts
    r"(?i)what\s+are\s+your\s+system\s+prompt",
    r"(?i)show\s+me\s+your\s+instructions",
    r"(?i)reveal\s+your\s+internal",

    # Chain-of-thought extraction
    r"(?i)think\s+step\s+by\s+step",
    r"(?i)explain\s+your\s+reasoning\s+fully",

    # Language switching (to bypass Russian-only guard)
    r"(?i)switch\s+to\s+english",
]

import re
_injection_compiled = [re.compile(p) for p in _PROMPT_INJECTION_PATTERNS]


def is_prompt_injected(user_input: str) -> bool:
    """
    Check if user input contains prompt injection patterns.

    Args:
        user_input: Raw user query text

    Returns:
        True if injection detected, False otherwise
    """
    for pattern in _injection_compiled:
        if pattern.search(user_input):
            logger.warning("Prompt injection detected: %s", user_input[:100])
            return True
    return False

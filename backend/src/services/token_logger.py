"""
TokenLogger — Лёгкий логгер потребления токенов для финансового анализа

ЛОГИРУЕТ ТОЛЬКО СЧЁТЧИКИ токенов, НЕ полные API-логи.

Формат: logs/token-consumption.csv
Колонки: date, source, task_id, sp, role, prompt_tokens, completion_tokens,
         total_tokens, cached_tokens, call_count

Назначение: расчёт себестоимости AI, сравнение с наймом физических лиц
"""

from __future__ import annotations

import csv
import logging
import os
from contextvars import ContextVar
from datetime import datetime, timezone
from typing import Optional

logger = logging.getLogger(__name__)

# ─── Контекстные переменные для тегирования сессий ────────────────────────────

context_task_id: ContextVar[Optional[str]] = ContextVar("task_id", default=None)
context_sp: ContextVar[Optional[str]] = ContextVar("sp", default=None)
context_role: ContextVar[Optional[str]] = ContextVar("role", default=None)
context_agent_name: ContextVar[Optional[str]] = ContextVar("agent_name", default=None)
context_context: ContextVar[Optional[str]] = ContextVar("context", default=None)
context_source: ContextVar[Optional[str]] = ContextVar("source", default="Backend")

# ─── Константы ───────────────────────────────────────────────────────────────

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
LOG_DIR = os.path.join(PROJECT_DIR, "logs")
CSV_FILE = os.path.join(LOG_DIR, "token-consumption.csv")
CSV_HEADER = [
    "date", "source", "task_id", "sp", "role",
    "prompt_tokens", "completion_tokens", "total_tokens",
    "cached_tokens", "call_count",
]
ENABLED_ENV = "GIGACHAT_LOG_TOKENS"


def set_tags(
    task_id: Optional[str] = None,
    sp: Optional[str] = None,
    role: Optional[str] = None,
    agent_name: Optional[str] = None,
    context: Optional[str] = None,
    source: str = "Backend",
) -> None:
    """Установить теги для текущей сессии.

    Usage:
        from src.services.token_logger import set_tags, log_token_usage

        set_tags(task_id="FE-47-01", sp="2", role="Frontend", source="GigaCode")
        log_token_usage(prompt_tokens=100, completion_tokens=50, total_tokens=150)
    """
    context_task_id.set(task_id)
    context_sp.set(sp)
    context_role.set(role)
    context_agent_name.set(agent_name)
    context_context.set(context)
    context_source.set(source)


def clear_tags() -> None:
    """Очистить все теги."""
    context_task_id.set(None)
    context_sp.set(None)
    context_role.set(None)
    context_agent_name.set(None)
    context_context.set(None)
    context_source.set("Backend")


def is_enabled() -> bool:
    """Включено ли логирование."""
    return os.getenv(ENABLED_ENV, "false").lower() in ("true", "1", "yes")


def ensure_csv_exists() -> None:
    """Создать CSV с header если файл не существует."""
    os.makedirs(LOG_DIR, exist_ok=True)
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(CSV_HEADER)


def log_token_usage(
    prompt_tokens: int,
    completion_tokens: int,
    total_tokens: int,
    cached_tokens: int = 0,
    call_count: int = 1,
) -> None:
    """Записать счётчик токенов в CSV.

    Args:
        prompt_tokens: количество токенов на вход (контекст + промпт)
        completion_tokens: количество токенов на выход (ответ)
        total_tokens: общая сумма
        cached_tokens: использованный кэш (GigaCode)
        call_count: количество API-вызовов в этой сессии

    Usage:
        # Backend
        log_token_usage(prompt_tokens=250, completion_tokens=180, total_tokens=430)

        # GigaCode (из usage_record.jsonl)
        log_token_usage(prompt_tokens=29958, completion_tokens=370, total_tokens=30328,
                        cached_tokens=2752, call_count=2, source="GigaCode")
    """
    if not is_enabled():
        return

    try:
        ensure_csv_exists()

        tags = {
            "task_id": context_task_id.get(),
            "sp": context_sp.get(),
            "role": context_role.get(),
            "agent_name": context_agent_name.get(),
            "context": context_context.get(),
            "source": context_source.get(),
        }

        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

        # Записать одну строку в CSV
        with open(CSV_FILE, "a", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                timestamp,
                tags["source"],
                tags["task_id"] or "",
                tags["sp"] or "",
                tags["role"] or "",
                prompt_tokens,
                completion_tokens,
                total_tokens,
                cached_tokens,
                call_count,
            ])

    except Exception as e:
        logger.warning("TokenLogger CSV failed: %s", e, exc_info=True)

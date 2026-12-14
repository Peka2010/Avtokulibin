"""
Фабрики Checkpointer для LangGraph StateGraph.

Поддержка:
- SQLite (dev, testing) — лёгкий, файловый
- PostgreSQL (production) — production-ready с WAL

Использование:
    from orchestrator.checkpointers import get_checkpointer

    # Dev
    checkpointer = get_checkpointer("sqlite", database="dev.sqlite")
    # Prod
    checkpointer = get_checkpointer("postgresql", url=postgres_url)
"""

from typing import Optional
from enum import Enum

from langgraph.checkpoint.base import BaseCheckpointSaver


class CheckpointerType(str, Enum):
    SQLITE = "sqlite"
    POSTGRESQL = "postgresql"


def get_checkpointer(
    checkpointer_type: CheckpointerType = CheckpointerType.SQLITE,
    database: str = "dev.sqlite",
    url: Optional[str] = None,
) -> BaseCheckpointSaver:
    """
    Фабрика checkpointer с auto-detection окружения.

    Args:
        checkpointer_type: Тип checkpointer.
        database: Путь к SQLite-файлу (для sqlite).
        url: PostgreSQL connection string (для postgresql).

    Returns:
        BaseCheckpointSaver: AsyncSQLiteSaver или AsyncPostgresSaver.

    Raises:
        ValueError: Если тип неизвестен или не хватает параметров.
    """
    if checkpointer_type == CheckpointerType.SQLITE:
        try:
            from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
        except ImportError:
            raise ImportError(
                "langgraph-checkpoint-sqlite не установлен. "
                "Установите: pip install langgraph-checkpoint-sqlite"
            )
        return AsyncSqliteSaver(database)

    elif checkpointer_type == CheckpointerType.POSTGRESQL:
        if not url:
            from config.settings import settings
            url = settings.postgres_url

        try:
            from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
        except ImportError:
            raise ImportError(
                "langgraph-checkpoint-postgres не установлен. "
                "Установите: pip install langgraph-checkpoint-postgres"
            )

        saver = AsyncPostgresSaver.from_connstring(url)
        # Инициализация таблиц (если не существуют)
        saver.setup()
        return saver

    else:
        raise ValueError(
            f"Unknown checkpointer type: {checkpointer_type}. "
            f"Use: {CheckpointerType.SQLITE.value} or {CheckpointerType.POSTGRESQL.value}"
        )


def get_checkpointer_dev() -> BaseCheckpointSaver:
    """Fast checkpointer для разработки — SQLite in-memory."""
    try:
        from langgraph.checkpoint.memory import MemorySaver
    except ImportError:
        raise ImportError(
            "langgraph не установлен. Установите: pip install langgraph"
        )
    return MemorySaver()


def get_checkpointer_prod() -> BaseCheckpointSaver:
    """Production checkpointer — PostgreSQL."""
    from config.settings import settings
    return get_checkpointer(
        CheckpointerType.POSTGRESQL,
        url=settings.postgres_url,
    )

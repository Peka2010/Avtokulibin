"""
Конфигурация приложения «АвтоКулибин» — Pydantic Settings.

Читает переменные из .env (через python-dotenv) и предоставляет
typed-доступ ко всем параметрам: GigaChat, PostgreSQL, логирование.
"""

from pathlib import Path
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Typed settings с валидацией полей.

    Переменные берутся из .env файла, если он существует,
    иначе используются default-значения.
    """

    model_config = SettingsConfigDict(
        env_file=(".env",),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ============================================================
    # GigaChat — Auth
    # ============================================================
    gigachat_credentials: str = Field(
        default="",
        description="CREDENTIALS для GigaChat (login:password)",
    )

    gigachat_model: str = Field(
        default="GPT-3.5-Chat",
        description="Модель GigaChat для API-вызовов",
    )

    # ============================================================
    # GigaChat — Runtime
    # ============================================================
    gigachat_max_rpm: int = Field(
        default=60,
        ge=1,
        le=1000,
        description="Max calls per minute (rate limiting)",
    )

    gigachat_request_timeout: int = Field(
        default=30,
        ge=5,
        le=300,
        description="Timeout в секундах для каждого запроса к GigaChat API",
    )

    gigachat_max_retries: int = Field(
        default=3,
        ge=0,
        le=10,
        description="Max retries с exponential backoff",
    )

    gigachat_retry_base_delay: float = Field(
        default=2.0,
        gt=0,
        description="Base delay (сек) между retry, экспоненциальный backoff",
    )

    # ============================================================
    # Models — выбор модели для разных типов задач
    # ============================================================
    default_model: str = Field(
        default="GPT-3.5-Chat",
        description="Модель по умолчанию для всех агентов",
    )

    precision_model: str = Field(
        default="GPT-3.5-Chat",
        description="Модель для агентов с высокой точностью (Architect, Security)",
    )

    fast_model: str = Field(
        default="GPT-3.5-Chat",
        description="Модель для быстрых задач (PM decompose, QA test generation)",
    )

    # ============================================================
    # Logging
    # ============================================================
    log_level: str = Field(
        default="INFO",
        description="Level логирования: DEBUG / INFO / WARNING / ERROR",
    )

    # ============================================================
    # PostgreSQL (для LangGraph checkpointing)
    # ============================================================
    postgres_host: str = Field(default="localhost")
    postgres_port: int = Field(default=5432)
    postgres_db: str = Field(default="autokulibin")
    postgres_user: str = Field(default="autokulibin")
    postgres_password: str = Field(default="changeme")

    @property
    def postgres_url(self) -> str:
        """Формирует SQLAlchemy URL для PostgreSQL."""
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    # ============================================================
    # Validation
    # ============================================================
    def validate_gigachat_config(self) -> bool:
        """Проверяет, что GigaChat конфигурация корректна."""
        if not self.gigachat_credentials:
            raise ValueError(
                "GIGACHAT_CREDENTIALS не установлен. "
                "Получите ключи на https://developers.sber.ru/portfolios/apps"
            )
        if ":" not in self.gigachat_credentials:
            raise ValueError(
                "GIGACHAT_CREDENTIALS должен иметь формат 'login:password' (двоеточие обязательно)"
            )
        return True

    def is_configured(self) -> bool:
        """Проверяет, что основная конфигурация заполнена."""
        try:
            return self.validate_gigachat_config()
        except (ValueError, AttributeError):
            return False


# Singleton instance — глобально доступно через `from config.settings import settings`
settings = Settings()


def get_settings() -> Settings:
    """Фабрика для тестирования (можно мокапить)."""
    return Settings()

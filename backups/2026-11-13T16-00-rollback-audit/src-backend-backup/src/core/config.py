# Autokulibin Backend Configuration
# Pydantic Settings

import os
from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Environment
    ENVIRONMENT: str = "dev"
    DEBUG: bool = False

    # API
    API_V1_PREFIX: str = "/api/v1"
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",    # Dev server
        "http://localhost:8080",    # Alternative dev
        "http://localhost:5500",    # VS Code Live Server
        "http://127.0.0.1:5500",   # VS Code Live Server (IP variant)
    ]

    # Database
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/autokulibin_dev"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # JWT
    JWT_SECRET: str = "dev-jwt-secret-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 120  # 2 hours
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    # PII Encryption
    PIE_CRYPTO_KEY: str = "dev-pie-crypto-key-change-in-production"

    # GigaChat (OAuth2 spec: Authorization = base64(client_id:client_secret))
    GIGACHAT_CLIENT_ID: str = ""
    GIGACHAT_CLIENT_SECRET: str = ""
    GIGACHAT_SCOPE: str = "GIGACHAT_API_PERS"
    GIGACHAT_ENDPOINT: str = "https://gigachat.devices.sberbank.ru"
    GIGACHAT_TIMEOUT: int = 30
    GIGACHAT_MAX_RPM: int = 60
    GIGACHAT_REQUEST_TIMEOUT: int = 30
    GIGACHAT_MAX_RETRIES: int = 3
    GIGACHAT_RETRY_BASE_DELAY: float = 2.0
    MOCK_GIGACHAT: bool = False  # FIX: M-05 — Default False; only override in dev
                                 # Budget kill-switch: set True to stop spending on GigaChat API

    # SMS Gateway
    SMS_GATEWAY_ENDPOINT: str = ""
    SMS_GATEWAY_API_KEY: str = ""
    MOCK_SMS: bool = False  # FIX: M-05 — Default False; only override in dev

    # Payment Gateway
    PAYMENT_GATEWAY_ENDPOINT: str = ""
    PAYMENT_GATEWAY_API_KEY: str = ""
    PAYMENT_GATEWAY_HMAC_SECRET: str = ""
    MOCK_PAYMENT: bool = False  # FIX: M-05 — Default False; only override in dev

    # MinIO
    MINIO_ENDPOINT: str = "http://localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_BUCKET: str = "techcards"

    # Rate Limiting
    SMS_RATE_LIMIT: int = 3  # requests per SMS_RATE_WINDOW
    SMS_RATE_WINDOW: int = 300  # seconds (5 minutes)

    # SSE
    SSE_HEARTBEAT_INTERVAL: int = 15  # seconds
    SSE_TIMEOUT: int = 120  # seconds
    SSE_MAX_RETRY_ATTEMPTS: int = 3

    # Logging
    LOG_LEVEL: str = "info"

    # Task 1.24: Internal health check token (for /health root endpoint)
    HEALTH_TOKEN: str = "dev-health-token-change-in-production"

    # Billing
    BILLING_WEBHOOK_SECRET: str = ""

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


def _validate_secrets(settings: Settings) -> None:
    """FIX: M-04 — Validate that production secrets are not dev defaults.

    Raises RuntimeError if production is using hardcoded dev secrets.
    This prevents accidental production deployment with insecure defaults.
    """
    if settings.ENVIRONMENT in ("prod", "ift"):
        dev_secrets = [
            ("JWT_SECRET", settings.JWT_SECRET),
            ("PIE_CRYPTO_KEY", settings.PIE_CRYPTO_KEY),
            ("HEALTH_TOKEN", settings.HEALTH_TOKEN),
            ("BILLING_WEBHOOK_SECRET", settings.BILLING_WEBHOOK_SECRET),
        ]
        for name, value in dev_secrets:
            if value.startswith("dev-") or value == "dev-" or value == "test-secret-change-in-production":
                raise RuntimeError(
                    f"Production {name} is using a dev default value. "
                    f"Set {name} via environment variable before starting the application."
                )


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance with secret validation."""
    s = Settings()
    try:
        _validate_secrets(s)
    except RuntimeError as e:
        # Log the error but still return settings — let the app fail on startup
        # with a clearer message. In tests, this validation should be skipped.
        import logging
        logging.getLogger(__name__).error("Secret validation failed: %s", e)
        raise
    return s


settings = get_settings()

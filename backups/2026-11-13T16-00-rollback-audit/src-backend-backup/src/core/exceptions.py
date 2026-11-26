"""
Custom exception handlers for FastAPI.
Task 1.22: Prevents FastAPI defaults from leaking internal details.

Provides:
- HTTPException handler with structured error response
- RequestValidationError handler (input validation errors)
- Business logic exceptions (NotFoundError, AuthenticationError, etc.)
- Catch-all handler for unexpected errors
"""

import logging
from typing import Any, Dict

from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError

logger = logging.getLogger(__name__)


# ============================================================
# Business Logic Exceptions
# ============================================================

class AppError(Exception):
    """Base application error with structured error info."""
    def __init__(
        self,
        message: str = "Application error",
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        code: str = "INTERNAL_ERROR",
        details: Dict[str, Any] | None = None,
    ):
        self.message = message
        self.status_code = status_code
        self.code = code
        self.details = details or {}


class NotFoundError(AppError):
    """Resource not found."""
    def __init__(self, resource: str = "Resource", id: str | None = None):
        super().__init__(
            message=f"{resource} not found" if not id else f"{resource} not found: {id}",
            status_code=status.HTTP_404_NOT_FOUND,
            code="NOT_FOUND",
            details={"resource": resource, "id": id},
        )


class AuthenticationError(AppError):
    """Invalid or missing authentication."""
    def __init__(self, message: str = "Authentication required"):
        super().__init__(
            message=message,
            status_code=status.HTTP_401_UNAUTHORIZED,
            code="UNAUTHORIZED",
        )


class PermissionDeniedError(AppError):
    """User lacks permission for the requested action."""
    def __init__(self, message: str = "Permission denied"):
        super().__init__(
            message=message,
            status_code=status.HTTP_403_FORBIDDEN,
            code="FORBIDDEN",
        )


class ConflictError(AppError):
    """Resource conflict (duplicate, etc.)."""
    def __init__(self, message: str = "Resource conflict"):
        super().__init__(
            message=message,
            status_code=status.HTTP_409_CONFLICT,
            code="CONFLICT",
        )


class RateLimitError(AppError):
    """Rate limit exceeded."""
    def __init__(self, retry_after: int = 60):
        super().__init__(
            message="Rate limit exceeded. Please try again later.",
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            code="RATE_LIMITED",
            details={"retry_after": retry_after},
        )


# ============================================================
# Exception Handlers
# ============================================================

async def http_exception_handler(request: Request, exc: AppError) -> JSONResponse:
    """Handle structured business logic exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.code,
                "message": exc.message,
                **(exc.details or {}),
            }
        },
    )


async def request_validation_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Handle FastAPI request validation errors with structured response."""
    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join(str(loc) for loc in error["loc"]) if error.get("loc") else "unknown",
            "message": error.get("msg", "Invalid value"),
            "type": error.get("type", ""),
        })

    logger.warning(
        "Request validation error: %s for %s %s",
        errors,
        request.method,
        request.url.path,
    )

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request validation failed",
                "details": {"errors": errors},
            }
        },
    )


async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Catch-all handler for unexpected errors.
    Does NOT leak stack traces, SQL details, or internal state.
    """
    # Log the full details server-side only
    logger.exception(
        "Unhandled exception for %s %s: %s",
        request.method,
        request.url.path,
        exc,
    )

    # Determine status code if it's a generic Exception subclass
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    code = "INTERNAL_ERROR"
    if hasattr(exc, "status_code"):
        status_code = exc.status_code
    if hasattr(exc, "code"):
        code = exc.code

    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": "An unexpected error occurred",
                "request_id": getattr(request.state, "request_id", None),
            }
        },
    )


def register_exception_handlers(app: Any) -> None:
    """Register all exception handlers on the FastAPI app."""
    app.add_exception_handler(AppError, http_exception_handler)
    app.add_exception_handler(RequestValidationError, request_validation_handler)
    app.add_exception_handler(ValidationError, request_validation_handler)
    app.add_exception_handler(Exception, general_exception_handler)

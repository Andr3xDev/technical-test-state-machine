import logging
import uuid
from datetime import UTC, datetime
from typing import Any, cast

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from starlette.types import ExceptionHandler

from src.domain.exceptions.order_exceptions import OrderException

logger = logging.getLogger(__name__)


def _build_error_response(
    status_code: int,
    code: str,
    message: str,
    request_id: str,
    details: list[dict[str, Any]] | None = None,
    error_type: str | None = None,
) -> JSONResponse:
    """
    Centralized response builder to ensure identical error structure across the API.

    Args:
        status_code: HTTP status code
        code: Application-specific error code
        message: Human-readable error message
        request_id: Unique identifier for request tracing
        details: Optional list of detailed error information
        error_type: Optional error type classification

    Returns:
        JSONResponse with standardized error structure
    """
    content: dict[str, Any] = {
        "error": {
            "code": code,
            "message": message,
            "request_id": request_id,
            "timestamp": datetime.now(UTC).isoformat(),
            "details": details,
            "type": error_type,
        }
    }
    # Remove None values for cleaner response
    content["error"] = {k: v for k,
                        v in content["error"].items() if v is not None}

    return JSONResponse(status_code=status_code, content=content)


async def order_exception_handler(
    request: Request, exc: OrderException
) -> JSONResponse:
    """
    Handle domain-specific exceptions.

    Args:
        request: The incoming request
        exc: OrderException instance

    Returns:
        JSONResponse with error details
    """
    request_id = str(uuid.uuid4())

    logger.warning(
        f"Domain Error: {exc.code} - {exc.message}",
        extra={
            "path": request.url.path,
            "code": exc.code,
            "request_id": request_id,
        },
    )

    return _build_error_response(
        status_code=exc.status_code,
        code=exc.code,
        message=exc.message,
        request_id=request_id,
        error_type="DOMAIN_ERROR",
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError | ValidationError,
) -> JSONResponse:
    """
    Handle both FastAPI request validation and Pydantic model validation.

    Args:
        request: The incoming request
        exc: Validation exception (RequestValidationError or ValidationError)

    Returns:
        JSONResponse with validation error details
    """
    request_id = str(uuid.uuid4())
    raw_errors = exc.errors()

    clean_errors: list[dict[str, Any]] = [
        {"loc": err.get("loc"), "msg": err.get("msg"), "type": err.get("type")}
        for err in raw_errors
    ]

    logger.info(
        f"Validation error on {request.url.path}: {clean_errors}",
        extra={"request_id": request_id},
    )

    return _build_error_response(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        code="VALIDATION_ERROR",
        message="Invalid request parameters",
        request_id=request_id,
        details=clean_errors,
    )


async def generic_exception_handler(
    request: Request, exc: Exception
) -> JSONResponse:
    """
    Handle unexpected exceptions (500).
    Captures everything else not handled by specific handlers.

    Args:
        request: The incoming request
        exc: Any unhandled exception

    Returns:
        JSONResponse with generic error message (no internal details exposed)
    """
    request_id = str(uuid.uuid4())

    logger.error(
        f"Unhandled Exception: {type(exc).__name__}: {str(exc)}",
        exc_info=True,
        extra={"path": request.url.path, "request_id": request_id},
    )

    return _build_error_response(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        code="INTERNAL_SERVER_ERROR",
        message="An unexpected error occurred. Please contact support.",
        request_id=request_id,
    )


def register_exception_handlers(app: FastAPI) -> None:
    """
    Register all exception handlers with the FastAPI app.

    Uses 'cast' to bridge strict typing with FastAPI's runtime guarantees.

    Args:
        app: FastAPI application instance
    """
    app.add_exception_handler(
        OrderException,
        cast(ExceptionHandler, order_exception_handler),
    )
    app.add_exception_handler(
        RequestValidationError,
        cast(ExceptionHandler, validation_exception_handler),
    )
    app.add_exception_handler(
        ValidationError,
        cast(ExceptionHandler, validation_exception_handler),
    )
    app.add_exception_handler(
        Exception,
        cast(ExceptionHandler, generic_exception_handler),
    )

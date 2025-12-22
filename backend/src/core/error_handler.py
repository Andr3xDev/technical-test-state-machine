"""
Global exception handler for FastAPI
Centralizes error handling and response formatting
"""
from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from backend.src.domain.exceptions.order_exceptions import (
    OrderCreationError,
    OrderException,
    OrderNotFoundError,
    OrderUpdateError,
    OrderValidationError,
    RepositoryError,
)


async def order_exception_handler(request: Request, exc: OrderException) -> JSONResponse:
    """Handle all custom order exceptions"""
    status_code = _get_status_code_for_exception(exc)

    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": exc.code,
                "message": exc.message,
                "type": exc.__class__.__name__
            }
        }
    )


async def validation_exception_handler(
    request: Request, exc: RequestValidationError | ValidationError
) -> JSONResponse:
    """Handle Pydantic validation errors"""
    errors = exc.errors() if hasattr(exc, "errors") else []

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request validation failed",
                "details": errors
            }
        }
    )


async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle unexpected exceptions"""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred",
                "type": exc.__class__.__name__
            }
        }
    )


def _get_status_code_for_exception(exc: OrderException) -> int:
    """Map exception types to HTTP status codes"""
    exception_status_map = {
        OrderNotFoundError: status.HTTP_404_NOT_FOUND,
        OrderValidationError: status.HTTP_422_UNPROCESSABLE_ENTITY,
        OrderCreationError: status.HTTP_500_INTERNAL_SERVER_ERROR,
        OrderUpdateError: status.HTTP_500_INTERNAL_SERVER_ERROR,
        RepositoryError: status.HTTP_500_INTERNAL_SERVER_ERROR,
    }

    return exception_status_map.get(type(exc), status.HTTP_500_INTERNAL_SERVER_ERROR)


def register_exception_handlers(app: object) -> None:
    """Register all exception handlers with the FastAPI app"""
    # Import here to avoid circular imports
    from fastapi import FastAPI

    if not isinstance(app, FastAPI):
        raise TypeError("app must be a FastAPI instance")

    # Custom domain exceptions
    app.add_exception_handler(OrderException, order_exception_handler)

    # Validation exceptions
    app.add_exception_handler(RequestValidationError,
                              validation_exception_handler)
    app.add_exception_handler(ValidationError, validation_exception_handler)

    # Generic exceptions
    app.add_exception_handler(Exception, generic_exception_handler)

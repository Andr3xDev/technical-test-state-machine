"""
Custom exceptions for Order domain.

Following domain-driven design principles and providing
rich context for debugging and error handling.
"""

from typing import Any


class OrderException(Exception):
    """
    Base exception for all order-related errors.

    Attributes:
        message: Human-readable error description
        code: Machine-readable error code for API responses
        status_code: HTTP status code to return
        context: Additional context data for debugging
    """

    def __init__(
        self,
        message: str,
        code: str | None = None,
        status_code: int = 400,
        context: dict[str, Any] | None = None,
    ) -> None:
        self.message = message
        self.code = code or self.__class__.__name__.replace(
            "Error", "").upper()
        self.status_code = status_code
        self.context = context or {}
        super().__init__(self.message)

    def __str__(self) -> str:
        """String representation including context if available."""
        if self.context:
            return f"{self.message} | Context: {self.context}"
        return self.message

    def __repr__(self) -> str:
        """Detailed representation for debugging."""
        return (
            f"{self.__class__.__name__}("
            f"message={self.message!r}, "
            f"code={self.code!r}, "
            f"status_code={self.status_code}, "
            f"context={self.context!r})"
        )


class OrderNotFoundError(OrderException):
    """Raised when an order cannot be found in the system."""

    def __init__(self, order_id: str) -> None:
        super().__init__(
            message=f"Order with id '{order_id}' not found",
            code="ORDER_NOT_FOUND",
            status_code=404,
            context={"order_id": order_id},
        )
        self.order_id = order_id


class OrderCreationError(OrderException):
    """Raised when order creation fails due to business rules or system errors."""

    def __init__(self, reason: str, context: dict[str, Any] | None = None) -> None:
        super().__init__(
            message=f"Failed to create order: {reason}",
            code="ORDER_CREATION_FAILED",
            status_code=400,
            context=context,
        )
        self.reason = reason


class OrderUpdateError(OrderException):
    """Raised when order update operation fails."""

    def __init__(
        self, order_id: str, reason: str, context: dict[str, Any] | None = None
    ) -> None:
        final_context = {"order_id": order_id, **(context or {})}
        super().__init__(
            message=f"Failed to update order '{order_id}': {reason}",
            code="ORDER_UPDATE_FAILED",
            status_code=400,
            context=final_context,
        )
        self.order_id = order_id
        self.reason = reason


class OrderValidationError(OrderException):
    """Raised when order data fails validation rules."""

    def __init__(
        self,
        field: str,
        reason: str,
        value: str | int | float | bool | None = None,
        context: dict[str, Any] | None = None,
    ) -> None:
        final_context = {
            "field": field,
            "value": value,
            **(context or {}),
        }
        super().__init__(
            message=f"Validation failed for '{field}': {reason}",
            code="ORDER_VALIDATION_FAILED",
            status_code=422,
            context=final_context,
        )
        self.field = field
        self.reason = reason
        self.value = value


class OrderStateTransitionError(OrderException):
    """Raised when an invalid state transition is attempted."""

    def __init__(self, current_state: str, target_state: str, order_id: str) -> None:
        super().__init__(
            message=f"Invalid state transition from '{current_state}' to '{target_state}'",
            code="INVALID_STATE_TRANSITION",
            status_code=409,
            context={
                "order_id": order_id,
                "current_state": current_state,
                "target_state": target_state,
            },
        )
        self.current_state = current_state
        self.target_state = target_state
        self.order_id = order_id


class InvalidTriggerError(OrderException):
    """Raised when an invalid trigger is attempted from the current state."""

    def __init__(
        self, trigger: str, current_state: str, order_id: str
    ) -> None:
        super().__init__(
            message=f"Trigger '{trigger}' is not valid from state '{current_state}'",
            code="INVALID_TRIGGER",
            status_code=400,
            context={
                "order_id": order_id,
                "current_state": current_state,
                "trigger": trigger,
            },
        )
        self.trigger = trigger
        self.current_state = current_state
        self.order_id = order_id


class OrderAlreadyExistsError(OrderException):
    """Raised when attempting to create an order that already exists."""

    def __init__(self, order_id: str, context: dict[str, Any] | None = None) -> None:
        final_context = {"order_id": order_id, **(context or {})}
        super().__init__(
            message=f"Order with id '{order_id}' already exists",
            code="ORDER_ALREADY_EXISTS",
            status_code=409,
            context=final_context,
        )
        self.order_id = order_id


class RepositoryError(OrderException):
    """
    Raised when repository/database operations fail.

    This is typically a 500 error as it indicates system-level issues.
    """

    def __init__(
        self, operation: str, reason: str, context: dict[str, Any] | None = None
    ) -> None:
        super().__init__(
            message=f"Repository operation '{operation}' failed: {reason}",
            code="REPOSITORY_ERROR",
            status_code=500,
            context={"operation": operation, **(context or {})},
        )
        self.operation = operation
        self.reason = reason


class OrderBusinessRuleViolation(OrderException):
    """Raised when a business rule is violated."""

    def __init__(
        self, rule: str, reason: str, context: dict[str, Any] | None = None
    ) -> None:
        super().__init__(
            message=f"Business rule '{rule}' violated: {reason}",
            code="BUSINESS_RULE_VIOLATION",
            status_code=422,
            context={"rule": rule, **(context or {})},
        )
        self.rule = rule
        self.reason = reason

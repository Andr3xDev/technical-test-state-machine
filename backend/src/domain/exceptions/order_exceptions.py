"""
Custom exceptions for Order domain
Following domain-driven design principles
"""


class OrderException(Exception):
    """Base exception for all order-related errors"""

    def __init__(self, message: str, code: str | None = None) -> None:
        self.message = message
        self.code = code or self.__class__.__name__
        super().__init__(self.message)


class OrderNotFoundError(OrderException):
    """Raised when an order is not found"""

    def __init__(self, order_id: str) -> None:
        super().__init__(
            message=f"Order with id '{order_id}' not found",
            code="ORDER_NOT_FOUND"
        )
        self.order_id = order_id


class OrderCreationError(OrderException):
    """Raised when order creation fails"""

    def __init__(self, reason: str) -> None:
        super().__init__(
            message=f"Failed to create order: {reason}",
            code="ORDER_CREATION_FAILED"
        )


class OrderUpdateError(OrderException):
    """Raised when order update fails"""

    def __init__(self, order_id: str, reason: str) -> None:
        super().__init__(
            message=f"Failed to update order '{order_id}': {reason}",
            code="ORDER_UPDATE_FAILED"
        )
        self.order_id = order_id


class OrderValidationError(OrderException):
    """Raised when order validation fails"""

    def __init__(self, field: str, reason: str) -> None:
        super().__init__(
            message=f"Validation failed for '{field}': {reason}",
            code="ORDER_VALIDATION_FAILED"
        )
        self.field = field


class RepositoryError(OrderException):
    """Raised when repository operations fail"""

    def __init__(self, operation: str, reason: str) -> None:
        super().__init__(
            message=f"Repository operation '{operation}' failed: {reason}",
            code="REPOSITORY_ERROR"
        )
        self.operation = operation

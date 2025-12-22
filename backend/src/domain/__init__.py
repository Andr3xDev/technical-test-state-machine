"""
Domain module - Centralized exports for all domain entities
Provides clean imports: from backend.src.domain import OrderModel, OrderStatus, etc.
"""
# Enums
from backend.src.domain.enums import OrderStatus, OrderTrigger

# Models
from backend.src.domain.models import OrderHistoryEntry, OrderModel

# Schemas (DTOs)
from backend.src.domain.schemas import OrderCreate, OrderEvent, OrderResponse

# Exceptions
from backend.src.domain.exceptions import (
    OrderCreationError,
    OrderException,
    OrderNotFoundError,
    OrderUpdateError,
    OrderValidationError,
    RepositoryError,
)

__all__ = [
    # Enums
    "OrderStatus",
    "OrderTrigger",
    # Models
    "OrderModel",
    "OrderHistoryEntry",
    # Input DTOs
    "OrderCreate",
    "OrderEvent",
    # Output DTOs
    "OrderResponse",
    # Exceptions
    "OrderException",
    "OrderNotFoundError",
    "OrderCreationError",
    "OrderUpdateError",
    "OrderValidationError",
    "RepositoryError",
]

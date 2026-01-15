"""Domain layer - Business entities, rules, and contracts."""

from src.domain.entities import OrderModel
from src.domain.enums import OrderStatus, OrderTrigger
from src.domain.exceptions import (
    InvalidTriggerError,
    OrderCreationError,
    OrderException,
    OrderNotFoundError,
    OrderStateTransitionError,
    OrderUpdateError,
    OrderValidationError,
    RepositoryError,
)
from src.domain.rules import (
    BaseRule,
    HighValueCancellationTicketRule,
    InternationalTariffRule,
    RuleConfiguration,
    RuleEngine,
)
from src.domain.value_objects import OrderHistoryEntry, TransitionResult

__all__ = [
    "OrderStatus",
    "OrderTrigger",
    "OrderModel",
    "OrderHistoryEntry",
    "TransitionResult",
    "OrderException",
    "OrderNotFoundError",
    "OrderCreationError",
    "OrderUpdateError",
    "OrderValidationError",
    "OrderStateTransitionError",
    "InvalidTriggerError",
    "RepositoryError",
    "BaseRule",
    "RuleEngine",
    "RuleConfiguration",
    "InternationalTariffRule",
    "HighValueCancellationTicketRule",
]

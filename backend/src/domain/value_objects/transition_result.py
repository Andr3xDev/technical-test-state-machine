from dataclasses import dataclass

from src.domain.enums import OrderStatus, OrderTrigger
from src.domain.value_objects.order_history import OrderHistoryEntry


@dataclass
class TransitionResult:
    """
    Result of a state transition attempt.
    """

    success: bool
    from_state: OrderStatus
    to_state: OrderStatus
    trigger: OrderTrigger
    history_entry: OrderHistoryEntry | None = None
    error_message: str | None = None

"""Value objects - Immutable objects without identity."""

from src.domain.value_objects.order_history import OrderHistoryEntry
from src.domain.value_objects.transition_result import TransitionResult

__all__ = ["OrderHistoryEntry", "TransitionResult"]

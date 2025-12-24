"""Order status filter strategy."""

from __future__ import annotations

from src.domain.enums import OrderStatus
from src.domain.models.order import OrderModel
from src.repositories.filters.base import OrderFilterStrategy


class StatusFilter(OrderFilterStrategy):
    """Filter orders by status."""

    def __init__(self, status: OrderStatus) -> None:
        """
        Initialize filter with target status.

        Args:
            status: Order status to filter by
        """
        self._status = status

    def apply(self, orders: list[OrderModel]) -> list[OrderModel]:
        """Filter orders matching the specified status."""
        return [order for order in orders if order.status == self._status]

"""Order ID filter strategy."""

from __future__ import annotations

from src.domain.models.order import OrderModel
from src.repositories.filters.base import OrderFilterStrategy


class OrderIdFilter(OrderFilterStrategy):
    """Filter orders by partial ID match (case-insensitive)."""

    def __init__(self, search_term: str) -> None:
        """
        Initialize filter with search term.

        Args:
            search_term: Partial order ID to search for
        """
        self._search_term = search_term.lower()

    def apply(self, orders: list[OrderModel]) -> list[OrderModel]:
        """Filter orders containing the search term in their ID."""
        return [
            order
            for order in orders
            if self._search_term in order.order_id.lower()
        ]

"""Base strategy for order filtering."""

from __future__ import annotations

from abc import ABC, abstractmethod

from src.domain.entities.order import OrderModel


class OrderFilterStrategy(ABC):
    """Abstract base class for order filtering strategies following Strategy Pattern."""

    @abstractmethod
    def apply(self, orders: list[OrderModel]) -> list[OrderModel]:
        """
        Apply filter to orders list.

        Args:
            orders: List of orders to filter

        Returns:
            Filtered list of orders
        """
        pass

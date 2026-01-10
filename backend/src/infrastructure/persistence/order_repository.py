"""Order Repository Interface."""

from abc import ABC, abstractmethod

from src.domain.entities.order import OrderModel


class IOrderRepository(ABC):
    """Repository interface for order persistence."""

    @abstractmethod
    def create(self, order: OrderModel) -> OrderModel:
        """
        Persist new order.

        Args:
            order: Order to persist

        Returns:
            Persisted order
        """

    @abstractmethod
    def get_by_id(self, order_id: str) -> OrderModel:
        """
        Retrieve order by ID.

        Args:
            order_id: Order identifier

        Returns:
            Found order
        """

    @abstractmethod
    def list(self, limit: int = 100) -> list[OrderModel]:
        """
        List all orders.

        Args:
            limit: Maximum results

        Returns:
            List of orders
        """

    @abstractmethod
    def update(self, order: OrderModel) -> OrderModel:
        """
        Update existing order.

        Args:
            order: Updated order

        Returns:
            Updated order
        """

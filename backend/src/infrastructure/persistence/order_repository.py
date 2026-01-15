"""Order Repository Interface."""

from abc import ABC, abstractmethod
from datetime import date

from src.domain.entities.order import OrderModel
from src.domain.enums import OrderStatus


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
    def list(
        self,
        limit: int = 100,
        status: OrderStatus | None = None,
        order_id_contains: str | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> list[OrderModel]:
        """
        List orders with optional filters applied at database level.

        Args:
            limit: Maximum results to return
            status: Filter by order status
            order_id_contains: Filter by partial order ID match
            date_from: Filter orders from this date (inclusive)
            date_to: Filter orders until this date (inclusive)

        Returns:
            List of filtered orders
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

"""
Order Repository Interface.

Defines the contract for order persistence operations following
the Repository Pattern and Dependency Inversion Principle.
"""

from abc import ABC, abstractmethod
from typing import Any

from src.domain.models.order import OrderModel
from src.domain.schemas.filter_dto import OrderFilters


class IOrderRepository(ABC):
    """
    Order Repository Interface.

    Defines the contract that all order repository implementations must follow.
    """

    @abstractmethod
    def create(self, order: OrderModel) -> OrderModel:
        """
        Persist a new order.

        Args:
            order: Order domain model to persist

        Returns:
            OrderModel: The persisted order

        Raises:
            RepositoryError: If persistence operation fails
        """

    @abstractmethod
    def get_by_id(self, order_id: str) -> OrderModel:
        """
        Retrieve an order by its unique identifier.

        Args:
            order_id: Unique order identifier

        Returns:
            OrderModel: The found order

        Raises:
            OrderNotFoundError: If order doesn't exist
            RepositoryError: If retrieval operation fails
        """

    @abstractmethod
    def list(
        self,
        filters: OrderFilters | None = None,
        last_evaluated_key: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        List orders with optional filtering and pagination support.

        Args:
            filters: Optional filter criteria for querying orders
            last_evaluated_key: Pagination cursor for next page

        Returns:
            Dictionary with 'items' (list of OrderModel) and optional
            'last_evaluated_key' for pagination

        Raises:
            RepositoryError: If list operation fails
        """

    @abstractmethod
    def update(self, order: OrderModel) -> OrderModel:
        """
        Update an existing order.

        Args:
            order: Order domain model with updated values

        Returns:
            OrderModel: The updated order

        Raises:
            OrderNotFoundError: If order doesn't exist
            RepositoryError: If update operation fails
        """

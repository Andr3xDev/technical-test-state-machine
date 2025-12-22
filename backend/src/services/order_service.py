"""
Order Service
Business logic for order management
"""
from datetime import UTC, datetime
from uuid import uuid4

from backend.src.domain import (
    OrderCreate,
    OrderCreationError,
    OrderModel,
    OrderResponse,
    OrderStatus,
)
from backend.src.repositories.dynamo_repository import DynamoDBRepository


class OrderService:
    """Service layer for order operations following single responsibility principle"""

    def __init__(self, repository: DynamoDBRepository) -> None:
        """
        Initialize the order service with repository dependency injection

        Args:
            repository: Order repository instance (injected dependency)
        """
        self.repository = repository

    def create_order(self, order_data: OrderCreate) -> OrderResponse:
        """
        Create a new order

        Args:
            order_data: Order creation data

        Returns:
            OrderResponse: Created order information

        Raises:
            OrderCreationError: If order creation fails
        """
        try:
            # Generate unique order ID
            order_id = str(uuid4())
            timestamp = datetime.now(UTC).isoformat()

            # Create order model using model_dump for cleaner mapping
            order = OrderModel(
                pk=f"ORDER#{order_id}",
                sk="METADATA",
                order_id=order_id,
                status=OrderStatus.PENDING,
                created_at=timestamp,
                updated_at=timestamp,
                history=[],
                **order_data.model_dump(),  # Extracts missing data
            )

            # Save to repository
            created_order = self.repository.create_order(order)

            # Return response DTO using Pydantic model_validate
            return OrderResponse.model_validate(created_order)
        except Exception as e:
            raise OrderCreationError(str(e)) from e

    def get_order_by_id(self, order_id: str) -> OrderResponse:
        """
        Get an order by its ID

        Args:
            order_id: The order ID to retrieve

        Returns:
            OrderResponse: Order information

        Raises:
            OrderNotFoundError: If order not found (raised by repository)
        """
        order = self.repository.get_order(order_id)
        return OrderResponse.model_validate(order)

    def get_all_orders(self, limit: int = 50) -> list[OrderResponse]:
        """
        Get all orders with pagination

        Args:
            limit: Maximum number of orders to return (default: 50)

        Returns:
            list[OrderResponse]: List of orders

        Raises:
            RepositoryError: If retrieval fails
        """
        result = self.repository.list_orders(limit=limit)
        orders = result.get("items", [])

        return [OrderResponse.model_validate(order) for order in orders]

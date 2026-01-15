"""
Unit tests for OrderService.
Tests business logic layer with mocked repository.
"""

from typing import Any
from unittest.mock import MagicMock

import pytest

from src.api.schemas import OrderCreate, OrderFilters
from src.domain import (
    InvalidTriggerError,
    OrderModel,
    OrderNotFoundError,
    OrderStatus,
    OrderTrigger,
)
from src.services import OrderService


class TestCreateOrder:
    """Test suite for order creation."""

    def test_create_order_success(
        self,
        order_service: OrderService,
        mock_repository: MagicMock,
        sample_order_data: dict[str, Any],
        sample_order_model: OrderModel,
    ) -> None:
        """Should create order with PENDING status and call repository."""
        # Arrange
        mock_repository.create.return_value = sample_order_model
        order_data = OrderCreate(**sample_order_data)

        # Act
        result = order_service.create_order(order_data)

        # Assert
        assert result.status == OrderStatus.PENDING
        assert float(result.amount) == sample_order_data["amount"]
        assert result.product_ids == sample_order_data["product_ids"]
        assert result.order_id is not None
        mock_repository.create.assert_called_once()

    def test_create_order_handles_repository_error(
        self,
        order_service: OrderService,
        mock_repository: MagicMock,
        sample_order_data: dict[str, Any],
    ) -> None:
        """Should raise OrderCreationError when repository fails."""
        # Arrange
        from src.domain.exceptions.order_exceptions import OrderCreationError

        mock_repository.create.side_effect = Exception("Database error")
        order_data = OrderCreate(**sample_order_data)

        # Act & Assert
        with pytest.raises(OrderCreationError) as exc_info:
            order_service.create_order(order_data)

        assert "Database error" in str(exc_info.value)


class TestGetOrderById:
    """Test suite for retrieving orders by ID."""

    def test_get_order_success(
        self,
        order_service: OrderService,
        mock_repository: MagicMock,
        sample_order_model: OrderModel,
    ) -> None:
        """Should retrieve order when exists."""
        # Arrange
        mock_repository.get_by_id.return_value = sample_order_model

        # Act
        result = order_service.get_order_by_id(sample_order_model.order_id)

        # Assert
        assert result.order_id == sample_order_model.order_id
        assert result.status == sample_order_model.status
        mock_repository.get_by_id.assert_called_once_with(
            sample_order_model.order_id
        )

    def test_get_order_not_found(
        self,
        order_service: OrderService,
        mock_repository: MagicMock,
    ) -> None:
        """Should raise OrderNotFoundError when order doesn't exist."""
        # Arrange
        mock_repository.get_by_id.side_effect = OrderNotFoundError(
            order_id="non-existent"
        )

        # Act & Assert
        with pytest.raises(OrderNotFoundError):
            order_service.get_order_by_id("non-existent")


class TestGetAllOrders:
    """Test suite for listing and filtering orders."""

    def test_get_all_orders_without_filters(
        self,
        order_service: OrderService,
        mock_repository: MagicMock,
        multiple_orders: list[OrderModel],
    ) -> None:
        """Should return all orders when no filters applied."""
        # Arrange
        mock_repository.list.return_value = multiple_orders

        # Act
        result = order_service.get_all_orders()

        # Assert
        assert len(result) == len(multiple_orders)
        mock_repository.list.assert_called_once()

    def test_get_all_orders_with_status_filter(
        self,
        order_service: OrderService,
        mock_repository: MagicMock,
        multiple_orders: list[OrderModel],
    ) -> None:
        """Should filter orders by status."""
        # Arrange - Mock should return only filtered orders
        pending_orders = [
            o for o in multiple_orders if o.status == OrderStatus.PENDING]
        mock_repository.list.return_value = pending_orders
        filters = OrderFilters(status=OrderStatus.PENDING)

        # Act
        result = order_service.get_all_orders(filters=filters)

        # Assert
        assert len(result) == 1
        assert result[0].status == OrderStatus.PENDING
        # Verify repository was called with status filter
        mock_repository.list.assert_called_once()
        call_kwargs = mock_repository.list.call_args.kwargs
        assert call_kwargs['status'] == OrderStatus.PENDING


class TestUpdateOrderStatus:
    """Test suite for order status transitions."""

    def test_update_order_status_valid_transition(
        self,
        order_service: OrderService,
        mock_repository: MagicMock,
        sample_order_model: OrderModel,
    ) -> None:
        """Should successfully transition order to new status."""
        # Arrange
        sample_order_model.status = OrderStatus.PENDING
        updated_order = sample_order_model.model_copy()
        updated_order.status = OrderStatus.PENDING_PAYMENT

        mock_repository.get_by_id.return_value = sample_order_model
        mock_repository.update.return_value = updated_order

        # Act
        result = order_service.update_order_status(
            order_id=sample_order_model.order_id,
            trigger=OrderTrigger.NO_VERIFICATION,
        )

        # Assert
        assert result.status == OrderStatus.PENDING_PAYMENT
        mock_repository.update.assert_called_once()

        # Verify history entry was created
        update_call = mock_repository.update.call_args[0][0]
        assert len(update_call.history) > 0
        assert update_call.history[-1].trigger == OrderTrigger.NO_VERIFICATION

    def test_update_order_status_invalid_transition(
        self,
        order_service: OrderService,
        mock_repository: MagicMock,
        sample_order_model: OrderModel,
    ) -> None:
        """Should raise InvalidTriggerError for invalid transition."""
        # Arrange
        sample_order_model.status = OrderStatus.PENDING
        mock_repository.get_by_id.return_value = sample_order_model

        # Act & Assert: Try invalid transition (deliver from pending)
        with pytest.raises(InvalidTriggerError) as exc_info:
            order_service.update_order_status(
                order_id=sample_order_model.order_id,
                trigger=OrderTrigger.DELIVER_ITEM,
            )

        assert sample_order_model.order_id in str(exc_info.value)

    def test_update_order_status_order_not_found(
        self,
        order_service: OrderService,
        mock_repository: MagicMock,
    ) -> None:
        """Should raise OrderNotFoundError when order doesn't exist."""
        # Arrange
        mock_repository.get_by_id.side_effect = OrderNotFoundError(
            order_id="missing-order"
        )

        # Act & Assert
        with pytest.raises(OrderNotFoundError):
            order_service.update_order_status(
                order_id="missing-order",
                trigger=OrderTrigger.NO_VERIFICATION,
            )

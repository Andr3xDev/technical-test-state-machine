"""
Test configuration and shared fixtures.
Provides reusable mocks and test data following DRY principles.
"""

from datetime import UTC, datetime
from decimal import Decimal
from typing import Any
from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.api.middleware import register_exception_handlers
from src.api.router import router
from src.core import get_order_service
from src.domain import (
    OrderHistoryEntry,
    OrderModel,
    OrderStatus,
    OrderTrigger,
    RuleEngine,
)
from src.infrastructure.persistence import IOrderRepository
from src.services import OrderService

# ========== Mock Repository ==========


@pytest.fixture
def mock_repository() -> MagicMock:
    """
    Create a mock repository for dependency injection.

    Returns:
        MagicMock: Mock implementation of IOrderRepository
    """
    mock = MagicMock(spec=IOrderRepository)
    return mock


# ========== Test Data Factories ==========


@pytest.fixture
def sample_order_data() -> dict[str, Any]:
    """
    Sample order creation data.

    Returns:
        dict: Valid order creation payload
    """
    return {
        "amount": 99.99,
        "product_ids": ["prod-001", "prod-002"],
        "origin_country": "USA",
        "destination_country": "MEX",
        "taxes": 16,
    }


@pytest.fixture
def sample_order_model() -> OrderModel:
    """
    Create a sample order model for testing.

    Returns:
        OrderModel: Complete order with default values
    """
    order_id = str(uuid4())
    timestamp = datetime.now(UTC).isoformat()

    return OrderModel(
        pk=f"ORDER#{order_id}",
        sk="METADATA",
        order_id=order_id,
        amount=Decimal("99.99"),
        product_ids=["prod-001", "prod-002"],
        origin_country="USA",
        destination_country="MEX",
        taxes=16,
        status=OrderStatus.PENDING,
        created_at=timestamp,
        updated_at=timestamp,
        history=[],
    )


@pytest.fixture
def sample_order_with_history() -> OrderModel:
    """
    Create an order with transition history.

    Returns:
        OrderModel: Order with status transitions
    """
    order_id = str(uuid4())
    base_time = datetime.now(UTC)

    history_entry = OrderHistoryEntry(
        trigger=OrderTrigger.NO_VERIFICATION,
        from_state=OrderStatus.PENDING.value,
        to_state=OrderStatus.PENDING_PAYMENT,
        metadata={"reason": "No biometric verification required"},
        actor="system",
        timestamp=base_time.isoformat(),
    )

    return OrderModel(
        pk=f"ORDER#{order_id}",
        sk="METADATA",
        order_id=order_id,
        amount=Decimal("150.00"),
        product_ids=["prod-003"],
        origin_country="USA",
        destination_country="CAN",
        taxes=10,
        status=OrderStatus.PENDING_PAYMENT,
        created_at=base_time.isoformat(),
        updated_at=base_time.isoformat(),
        history=[history_entry],
    )


@pytest.fixture
def multiple_orders() -> list[OrderModel]:
    """
    Create multiple orders with different statuses and dates.

    Returns:
        list[OrderModel]: Collection of diverse orders for filtering tests
    """
    base_date = datetime(2025, 12, 1, 12, 0, 0, tzinfo=UTC)

    orders = []
    statuses = [
        OrderStatus.PENDING,
        OrderStatus.PENDING_PAYMENT,
        OrderStatus.CONFIRMED,
        OrderStatus.PROCESSING,
        OrderStatus.SHIPPED,
    ]

    for i, status in enumerate(statuses):
        order_id = f"order-{i+1:03d}"
        created_at = base_date.replace(day=i + 1).isoformat()

        order = OrderModel(
            pk=f"ORDER#{order_id}",
            sk="METADATA",
            order_id=order_id,
            amount=Decimal(str(100.0 + i * 10)),
            product_ids=[f"prod-{i+1:03d}"],
            origin_country="USA",
            destination_country="MEX",
            taxes=16,
            status=status,
            created_at=created_at,
            updated_at=created_at,
            history=[],
        )
        orders.append(order)

    return orders


# ========== Service Fixtures ==========


@pytest.fixture
def order_service(mock_repository: MagicMock) -> OrderService:
    """
    Create OrderService instance with mocked repository.

    Args:
        mock_repository: Injected mock repository

    Returns:
        OrderService: Service ready for testing
    """
    # Create empty rule engines for testing to avoid side effects
    empty_creation_engine = RuleEngine([])
    empty_calculation_engine = RuleEngine([])
    empty_action_engine = RuleEngine([])

    return OrderService(
        repository=mock_repository,
        creation_engine=empty_creation_engine,
        calculation_engine=empty_calculation_engine,
        action_engine=empty_action_engine,
    )


# ========== FastAPI Test Client ==========


@pytest.fixture
def test_client(mock_repository: MagicMock) -> TestClient:
    """
    Create FastAPI test client with dependency overrides.

    Args:
        mock_repository: Mock repository to inject

    Returns:
        TestClient: Configured test client for endpoint testing
    """
    app = FastAPI()
    app.include_router(router)

    # Register exception handlers for proper error responses
    register_exception_handlers(app)

    # Override dependency injection
    def override_get_order_service() -> OrderService:
        return OrderService(repository=mock_repository)

    app.dependency_overrides[get_order_service] = override_get_order_service

    return TestClient(app)


# ========== Utility Helpers ==========


@pytest.fixture
def iso_timestamp() -> str:
    """
    Generate ISO format timestamp for testing.

    Returns:
        str: Current timestamp in ISO format
    """
    return datetime.now(UTC).isoformat()

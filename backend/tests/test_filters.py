"""
Unit tests for order filtering strategies.
Tests filter implementations following Strategy Pattern.
"""

from datetime import date
from decimal import Decimal
from zoneinfo import ZoneInfo

import pytest

from src.domain import OrderModel, OrderStatus
from src.services.filters import (
    DateRangeFilter,
    OrderIdFilter,
    StatusFilter,
)


@pytest.fixture
def sample_orders() -> list[OrderModel]:
    """Create sample orders with varied attributes for filter testing."""
    orders = [
        OrderModel(
            pk="ORDER#order-001",
            sk="METADATA",
            order_id="order-001",
            amount=Decimal("100.0"),
            product_ids=["prod-1"],
            status=OrderStatus.PENDING,
            created_at="2025-12-01T10:00:00+00:00",
            updated_at="2025-12-01T10:00:00+00:00",
            history=[],
        ),
        OrderModel(
            pk="ORDER#order-002",
            sk="METADATA",
            order_id="order-002",
            amount=Decimal("200.0"),
            product_ids=["prod-2"],
            status=OrderStatus.CONFIRMED,
            created_at="2025-12-05T14:30:00+00:00",
            updated_at="2025-12-05T14:30:00+00:00",
            history=[],
        ),
        OrderModel(
            pk="ORDER#order-003",
            sk="METADATA",
            order_id="order-003",
            amount=Decimal("150.0"),
            product_ids=["prod-3"],
            status=OrderStatus.PENDING,
            created_at="2025-12-10T08:15:00+00:00",
            updated_at="2025-12-10T08:15:00+00:00",
            history=[],
        ),
        OrderModel(
            pk="ORDER#special-order-004",
            sk="METADATA",
            order_id="special-order-004",
            amount=Decimal("300.0"),
            product_ids=["prod-4"],
            status=OrderStatus.SHIPPED,
            created_at="2025-12-15T16:45:00+00:00",
            updated_at="2025-12-15T16:45:00+00:00",
            history=[],
        ),
    ]
    return orders


class TestStatusFilter:
    """Test suite for status-based filtering."""

    def test_filter_by_pending_status(
        self, sample_orders: list[OrderModel]
    ) -> None:
        """Should filter only PENDING orders."""
        # Arrange
        filter_strategy = StatusFilter(status=OrderStatus.PENDING)

        # Act
        result = filter_strategy.apply(sample_orders)

        # Assert
        assert len(result) == 2
        assert all(order.status == OrderStatus.PENDING for order in result)
        assert result[0].order_id == "order-001"
        assert result[1].order_id == "order-003"

    def test_filter_no_matches(self, sample_orders: list[OrderModel]) -> None:
        """Should return empty list when no orders match status."""
        # Arrange
        filter_strategy = StatusFilter(status=OrderStatus.DELIVERED)

        # Act
        result = filter_strategy.apply(sample_orders)

        # Assert
        assert len(result) == 0


class TestOrderIdFilter:
    """Test suite for order ID search filtering."""

    def test_filter_by_partial_id_exact_match(
        self, sample_orders: list[OrderModel]
    ) -> None:
        """Should find order with exact ID substring."""
        # Arrange
        filter_strategy = OrderIdFilter(search_term="order-001")

        # Act
        result = filter_strategy.apply(sample_orders)

        # Assert
        assert len(result) == 1
        assert result[0].order_id == "order-001"

    def test_filter_case_insensitive(
        self, sample_orders: list[OrderModel]
    ) -> None:
        """Should perform case-insensitive search."""
        # Arrange
        filter_strategy = OrderIdFilter(search_term="SPECIAL")

        # Act
        result = filter_strategy.apply(sample_orders)

        # Assert
        assert len(result) == 1
        assert result[0].order_id == "special-order-004"


class TestDateRangeFilter:
    """Test suite for date range filtering."""

    def test_filter_with_timezone_conversion(self) -> None:
        """Should correctly handle timezone conversion for filtering."""
        # Arrange: Create order at 11 PM UTC (which is next day in some timezones)
        utc_order = OrderModel(
            pk="ORDER#test",
            sk="METADATA",
            order_id="test",
            amount=Decimal("100.0"),
            product_ids=["prod"],
            status=OrderStatus.PENDING,
            created_at="2025-12-01T23:00:00+00:00",  # 11 PM UTC
            updated_at="2025-12-01T23:00:00+00:00",
            history=[],
        )

        # Filter for Dec 2nd in Tokyo timezone (UTC+9)
        tokyo_tz = ZoneInfo("Asia/Tokyo")
        filter_strategy = DateRangeFilter(
            date_from=date(2025, 12, 2),
            date_to=date(2025, 12, 2),
            timezone=tokyo_tz,
        )

        # Act
        result = filter_strategy.apply([utc_order])

        # Assert: 11 PM UTC = 8 AM next day in Tokyo
        assert len(result) == 1

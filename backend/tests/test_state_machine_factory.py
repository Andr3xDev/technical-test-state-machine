"""Tests for State Machine Factory."""

from decimal import Decimal

import pytest

from src.domain.entities.order import OrderModel
from src.domain.enums import OrderStatus
from src.utils import (
    InternationalOrderStateMachine,
    OrderStateMachine,
    StateMachineFactory,
)


class TestStateMachineFactory:
    """Test state machine factory selection logic."""

    def test_creates_domestic_machine_for_same_country(self) -> None:
        """Should create domestic machine when countries match."""
        # Arrange
        order = OrderModel(
            pk="ORDER#123",
            sk="METADATA",
            order_id="123",
            amount=Decimal("100.00"),
            product_ids=["prod-1"],
            origin_country="USA",
            destination_country="USA",
            taxes=0,
            status=OrderStatus.PENDING,
            created_at="2025-01-01T00:00:00Z",
            updated_at="2025-01-01T00:00:00Z",
            history=[],
        )

        # Act
        machine = StateMachineFactory.create(order)

        # Assert
        assert isinstance(machine, OrderStateMachine)
        assert not isinstance(machine, InternationalOrderStateMachine)

    def test_creates_international_machine_for_different_countries(self) -> None:
        """Should create international machine when countries differ."""
        # Arrange
        order = OrderModel(
            pk="ORDER#123",
            sk="METADATA",
            order_id="123",
            amount=Decimal("100.00"),
            product_ids=["prod-1"],
            origin_country="USA",
            destination_country="MEX",
            taxes=16,
            status=OrderStatus.PENDING,
            created_at="2025-01-01T00:00:00Z",
            updated_at="2025-01-01T00:00:00Z",
            history=[],
        )

        # Act
        machine = StateMachineFactory.create(order)

        # Assert
        assert isinstance(machine, InternationalOrderStateMachine)

    def test_case_insensitive_country_comparison(self) -> None:
        """Should handle country codes case-insensitively."""
        # Arrange
        order = OrderModel(
            pk="ORDER#123",
            sk="METADATA",
            order_id="123",
            amount=Decimal("100.00"),
            product_ids=["prod-1"],
            origin_country="usa",
            destination_country="USA",
            taxes=0,
            status=OrderStatus.PENDING,
            created_at="2025-01-01T00:00:00Z",
            updated_at="2025-01-01T00:00:00Z",
            history=[],
        )

        # Act
        machine = StateMachineFactory.create(order)

        # Assert
        assert isinstance(machine, OrderStateMachine)
        assert not isinstance(machine, InternationalOrderStateMachine)

    def test_preserves_current_state(self) -> None:
        """Should create machine with correct current state."""
        # Arrange
        order = OrderModel(
            pk="ORDER#123",
            sk="METADATA",
            order_id="123",
            amount=Decimal("100.00"),
            product_ids=["prod-1"],
            origin_country="USA",
            destination_country="CAN",
            taxes=10,
            status=OrderStatus.PROCESSING,
            created_at="2025-01-01T00:00:00Z",
            updated_at="2025-01-01T00:00:00Z",
            history=[],
        )

        # Act
        machine = StateMachineFactory.create(order)

        # Assert
        assert machine.get_current_state() == OrderStatus.PROCESSING


class TestStateMachineFactoryFromCountries:
    """Test creating state machine directly from country codes."""

    def test_create_from_countries_domestic(self) -> None:
        """Should create domestic machine from country codes."""
        # Act
        machine = StateMachineFactory.create_from_countries(
            origin_country="USA",
            destination_country="USA",
            current_state=OrderStatus.PENDING,
        )

        # Assert
        assert isinstance(machine, OrderStateMachine)
        assert not isinstance(machine, InternationalOrderStateMachine)

    def test_create_from_countries_international(self) -> None:
        """Should create international machine from different country codes."""
        # Act
        machine = StateMachineFactory.create_from_countries(
            origin_country="USA",
            destination_country="JPN",
            current_state=OrderStatus.PENDING,
        )

        # Assert
        assert isinstance(machine, InternationalOrderStateMachine)


class TestIsInternationalOrder:
    """Test international order detection."""

    def test_identifies_domestic_order(self) -> None:
        """Should identify domestic orders correctly."""
        # Arrange
        order = OrderModel(
            pk="ORDER#123",
            sk="METADATA",
            order_id="123",
            amount=Decimal("100.00"),
            product_ids=["prod-1"],
            origin_country="MEX",
            destination_country="MEX",
            taxes=16,
            status=OrderStatus.PENDING,
            created_at="2025-01-01T00:00:00Z",
            updated_at="2025-01-01T00:00:00Z",
            history=[],
        )

        # Act
        is_international = StateMachineFactory.is_international_order(order)

        # Assert
        assert not is_international

    def test_identifies_international_order(self) -> None:
        """Should identify international orders correctly."""
        # Arrange
        order = OrderModel(
            pk="ORDER#123",
            sk="METADATA",
            order_id="123",
            amount=Decimal("100.00"),
            product_ids=["prod-1"],
            origin_country="USA",
            destination_country="ESP",
            taxes=21,
            status=OrderStatus.PENDING,
            created_at="2025-01-01T00:00:00Z",
            updated_at="2025-01-01T00:00:00Z",
            history=[],
        )

        # Act
        is_international = StateMachineFactory.is_international_order(order)

        # Assert
        assert is_international

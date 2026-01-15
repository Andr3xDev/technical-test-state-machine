"""Integration tests for rules engine in order service."""

from decimal import Decimal
from unittest.mock import MagicMock

import pytest

from src.api.schemas import OrderCreate
from src.domain import (
    OrderHistoryEntry,
    OrderModel,
    OrderStatus,
    OrderTrigger,
    RuleConfiguration,
    RuleEngine,
)
from src.infrastructure.persistence import IOrderRepository
from src.services import OrderService


class TestRulesInOrderCreation:
    """Test rules execution during order creation."""

    def test_calculation_rules_apply_on_create(self) -> None:
        """Should apply calculation rules when creating an order."""
        # Arrange
        mock_repo = MagicMock(spec=IOrderRepository)

        # Track the order state when save is called
        saved_order = None

        def capture_create(order):
            nonlocal saved_order
            saved_order = order
            return order

        mock_repo.create.side_effect = capture_create

        # Create service with actual calculation rules
        calculation_engine = RuleEngine(
            RuleConfiguration.get_calculation_rules())
        action_engine = RuleEngine([])

        service = OrderService(
            repository=mock_repo,
            calculation_engine=calculation_engine,
            action_engine=action_engine,
        )

        # Act - Create international order that triggers tariff rule
        order_data = OrderCreate(
            product_ids=["prod-1"],
            amount=Decimal("250.00"),
            origin_country="USA",
            destination_country="COL",
            taxes=10,
        )

        service.create_order(order_data)

        # Assert - Tariff should be applied before save
        assert saved_order is not None
        assert saved_order.taxes == 30  # 10 + 20% tariff

    def test_action_rules_execute_after_create(self) -> None:
        """Should execute action rules after creating order (if applicable)."""
        # Arrange
        mock_repo = MagicMock(spec=IOrderRepository)

        created_order = None

        def capture_create(order):
            nonlocal created_order
            created_order = order
            return order

        mock_repo.create.side_effect = capture_create

        # Create service with both engines
        calculation_engine = RuleEngine(
            RuleConfiguration.get_calculation_rules())
        action_engine = RuleEngine(RuleConfiguration.get_action_rules())

        service = OrderService(
            repository=mock_repo,
            calculation_engine=calculation_engine,
            action_engine=action_engine,
        )

        # Act - Create order
        order_data = OrderCreate(
            product_ids=["prod-1"],
            amount=Decimal("250.00"),
            origin_country="USA",
            destination_country="COL",
            taxes=10,
        )

        result = service.create_order(order_data)

        # Assert - Order was created with calculated taxes
        assert result.taxes == 30
        # Note: Action rules won't trigger on creation since order is not cancelled


class TestRulesIntegrationInService:
    """Test rules integration with order service."""

    def test_calculation_rules_execute_before_save(self) -> None:
        """Should execute calculation rules before saving order."""
        # Arrange - Create order that triggers tariff rule
        order = OrderModel(
            pk="ORDER#test-001",
            sk="METADATA",
            order_id="test-001",
            amount=Decimal("250.00"),
            product_ids=["prod-1"],
            origin_country="USA",
            destination_country="COL",
            taxes=10,
            status=OrderStatus.PENDING,
            created_at="2025-01-01T00:00:00Z",
            updated_at="2025-01-01T00:00:00Z",
            history=[],
        )

        mock_repo = MagicMock(spec=IOrderRepository)
        mock_repo.get_by_id.return_value = order
        mock_repo.update.return_value = order

        # Create service with actual calculation rules
        calculation_engine = RuleEngine(
            RuleConfiguration.get_calculation_rules())
        action_engine = RuleEngine([])  # No action rules for this test

        service = OrderService(
            repository=mock_repo,
            calculation_engine=calculation_engine,
            action_engine=action_engine,
        )

        # Act - Transition to pending payment (should trigger tariff calculation)
        service.update_order_status(
            order_id="test-001",
            trigger=OrderTrigger.NO_VERIFICATION,
        )

        # Assert - Tariff should be applied before save was called
        saved_order = mock_repo.update.call_args[0][0]
        assert saved_order.taxes == 30  # 10 + 20% tariff

    def test_action_rules_execute_after_save(self, capsys) -> None:
        """Should execute action rules after saving order."""
        # Arrange - Create order that triggers ticket creation rule
        history_entry = OrderHistoryEntry(
            trigger="cancel_order",
            from_state="Pending",
            to_state="Cancelled",
            metadata={},
            actor="admin",
            timestamp="2025-01-01T00:00:00Z",
        )

        order = OrderModel(
            pk="ORDER#test-002",
            sk="METADATA",
            order_id="test-002",
            amount=Decimal("2500.00"),
            product_ids=["prod-1"],
            origin_country="USA",
            destination_country="MEX",
            taxes=0,
            status=OrderStatus.PENDING,
            created_at="2025-01-01T00:00:00Z",
            updated_at="2025-01-01T00:00:00Z",
            history=[],
        )

        mock_repo = MagicMock(spec=IOrderRepository)
        mock_repo.get_by_id.return_value = order
        mock_repo.update.return_value = order

        # Create service with actual action rules
        calculation_engine = RuleEngine([])  # No calculation rules
        action_engine = RuleEngine(RuleConfiguration.get_action_rules())

        service = OrderService(
            repository=mock_repo,
            calculation_engine=calculation_engine,
            action_engine=action_engine,
        )

        # Act - Cancel high-value order (should create ticket after save)
        result = service.update_order_status(
            order_id="test-002",
            trigger=OrderTrigger.CANCEL_ORDER,
        )

        # Assert - Ticket should be printed to console
        captured = capsys.readouterr()
        assert "Support Ticket Created" in captured.out
        assert "Order #test-002" in captured.out

    def test_both_rule_groups_execute_in_correct_order(self, capsys) -> None:
        """Should execute calculation rules before save and actions after."""
        # Arrange - Create international order that will be cancelled
        order = OrderModel(
            pk="ORDER#test-003",
            sk="METADATA",
            order_id="test-003",
            amount=Decimal("2500.00"),
            product_ids=["prod-1"],
            origin_country="USA",
            destination_country="COL",
            taxes=10,
            status=OrderStatus.PENDING,
            created_at="2025-01-01T00:00:00Z",
            updated_at="2025-01-01T00:00:00Z",
            history=[],
        )

        mock_repo = MagicMock(spec=IOrderRepository)
        mock_repo.get_by_id.return_value = order

        # Track the order state when save is called
        saved_order_state = {}

        def capture_save_state(order):
            saved_order_state["taxes"] = order.taxes
            saved_order_state["status"] = order.status
            return order

        mock_repo.update.side_effect = capture_save_state

        # Create service with both rule engines
        calculation_engine = RuleEngine(
            RuleConfiguration.get_calculation_rules())
        action_engine = RuleEngine(RuleConfiguration.get_action_rules())

        service = OrderService(
            repository=mock_repo,
            calculation_engine=calculation_engine,
            action_engine=action_engine,
        )

        # Act - Cancel order (triggers tariff calculation, then ticket creation)
        result = service.update_order_status(
            order_id="test-003",
            trigger=OrderTrigger.CANCEL_ORDER,
        )

        # Assert - Tariff was applied before save
        assert saved_order_state["taxes"] == 30  # 10 + 20%
        assert saved_order_state["status"] == OrderStatus.CANCELLED

        # Assert - Ticket was printed to console after save
        captured = capsys.readouterr()
        assert "Support Ticket Created" in captured.out
        assert "Order #test-003" in captured.out

    def test_service_uses_default_rules_when_not_injected(self) -> None:
        """Should use default rule configuration when engines not provided."""
        # Arrange
        order = OrderModel(
            pk="ORDER#test-004",
            sk="METADATA",
            order_id="test-004",
            amount=Decimal("250.00"),
            product_ids=["prod-1"],
            origin_country="USA",
            destination_country="COL",
            taxes=10,
            status=OrderStatus.PENDING,
            created_at="2025-01-01T00:00:00Z",
            updated_at="2025-01-01T00:00:00Z",
            history=[],
        )

        mock_repo = MagicMock(spec=IOrderRepository)
        mock_repo.get_by_id.return_value = order
        mock_repo.update.return_value = order

        # Create service WITHOUT injecting engines (should use defaults)
        service = OrderService(repository=mock_repo)

        # Act
        service.update_order_status(
            order_id="test-004",
            trigger=OrderTrigger.NO_VERIFICATION,
        )

        # Assert - Default calculation rules should have been applied
        saved_order = mock_repo.update.call_args[0][0]
        assert saved_order.taxes == 30  # Tariff was applied

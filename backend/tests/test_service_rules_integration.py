"""Integration tests for rules engine in order service."""

from decimal import Decimal
from unittest.mock import MagicMock

from src.api.schemas import OrderCreate
from src.domain import (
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
        """Should apply creation rules when creating an order."""
        # Arrange
        mock_repo = MagicMock(spec=IOrderRepository)

        # Track what was saved
        saved_order: OrderModel | None = None

        def capture_create(order: OrderModel) -> OrderModel:
            nonlocal saved_order
            saved_order = order
            return order

        mock_repo.create.side_effect = capture_create

        # Create service with actual CREATION rules (not calculation)
        creation_engine = RuleEngine(RuleConfiguration.get_creation_rules())
        calculation_engine = RuleEngine([])
        action_engine = RuleEngine([])

        service = OrderService(
            repository=mock_repo,
            creation_engine=creation_engine,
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

        created_order: OrderModel | None = None

        def capture_create(order: OrderModel) -> OrderModel:
            nonlocal created_order
            created_order = order
            return order

        mock_repo.create.side_effect = capture_create

        # Create service with both engines
        creation_engine = RuleEngine(RuleConfiguration.get_creation_rules())
        calculation_engine = RuleEngine([])
        action_engine = RuleEngine(RuleConfiguration.get_action_rules())

        service = OrderService(
            repository=mock_repo,
            creation_engine=creation_engine,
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
        """Should NOT re-apply creation rules when updating order status."""
        # Arrange - Create order that already has tariff applied
        order = OrderModel(
            pk="ORDER#test-001",
            sk="METADATA",
            order_id="test-001",
            amount=Decimal("250.00"),
            product_ids=["prod-1"],
            origin_country="USA",
            destination_country="COL",
            taxes=Decimal("50.00"),  # Already has 20% tariff from creation
            status=OrderStatus.PENDING,
            created_at="2025-01-01T00:00:00Z",
            updated_at="2025-01-01T00:00:00Z",
            history=[],
        )

        mock_repo = MagicMock(spec=IOrderRepository)
        mock_repo.get_by_id.return_value = order
        mock_repo.update.return_value = order

        # Create service with EMPTY calculation rules (tariff moved to creation)
        creation_engine = RuleEngine([])  # Not used in updates
        calculation_engine = RuleEngine(
            RuleConfiguration.get_calculation_rules())
        action_engine = RuleEngine([])  # No action rules for this test

        service = OrderService(
            repository=mock_repo,
            creation_engine=creation_engine,
            calculation_engine=calculation_engine,
            action_engine=action_engine,
        )

        # Act - Transition to pending payment (should NOT re-apply tariff)
        service.update_order_status(
            order_id="test-001",
            trigger=OrderTrigger.NO_VERIFICATION,
        )

        # Assert - Tariff should NOT be re-applied (taxes stays at 50.00)
        saved_order = mock_repo.update.call_args[0][0]
        assert saved_order.taxes == Decimal("50.00")  # Still 50, not 60

    def test_action_rules_execute_after_save(self, capsys: object) -> None:
        """Should execute action rules after saving order."""
        # Arrange - Create order that triggers ticket creation rule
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
        creation_engine = RuleEngine([])  # Not used in updates
        calculation_engine = RuleEngine([])  # No calculation rules
        action_engine = RuleEngine(RuleConfiguration.get_action_rules())

        service = OrderService(
            repository=mock_repo,
            creation_engine=creation_engine,
            calculation_engine=calculation_engine,
            action_engine=action_engine,
        )

        # Act - Cancel high-value order (should create ticket after save)
        service.update_order_status(
            order_id="test-002",
            trigger=OrderTrigger.CANCEL_ORDER,
        )

        # Assert - Ticket should be printed to console
        captured = capsys.readouterr()
        assert "Support Ticket Created" in captured.out
        assert "Order #test-002" in captured.out

    def test_both_rule_groups_execute_in_correct_order(self, capsys: object) -> None:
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
            taxes=Decimal("500.00"),  # Already has 20% tariff from creation
            status=OrderStatus.PENDING,
            created_at="2025-01-01T00:00:00Z",
            updated_at="2025-01-01T00:00:00Z",
            history=[],
        )

        mock_repo = MagicMock(spec=IOrderRepository)
        mock_repo.get_by_id.return_value = order

        # Track the order state when save is called
        saved_order_state: dict[str, object] = {}

        def capture_save_state(order: OrderModel) -> OrderModel:
            saved_order_state["taxes"] = order.taxes
            saved_order_state["status"] = order.status
            return order

        mock_repo.update.side_effect = capture_save_state

        # Create service with both rule engines
        creation_engine = RuleEngine([])  # Not used in updates
        calculation_engine = RuleEngine(
            RuleConfiguration.get_calculation_rules())
        action_engine = RuleEngine(RuleConfiguration.get_action_rules())

        service = OrderService(
            repository=mock_repo,
            creation_engine=creation_engine,
            calculation_engine=calculation_engine,
            action_engine=action_engine,
        )

        # Act - Cancel order (should NOT re-apply tariff, but should create ticket)
        service.update_order_status(
            order_id="test-003",
            trigger=OrderTrigger.CANCEL_ORDER,
        )

        # Assert - Tariff was NOT re-applied (stays at 500.00)
        assert saved_order_state["taxes"] == Decimal("500.00")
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
            taxes=Decimal("50.00"),  # Already has 20% tariff from creation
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

        # Assert - Default calculation rules are EMPTY (tariff NOT re-applied)
        saved_order = mock_repo.update.call_args[0][0]
        assert saved_order.taxes == Decimal("50.00")  # Still 50, not 60

"""Tests for business rules engine."""

from decimal import Decimal

from src.domain.entities.order import OrderModel
from src.domain.enums import OrderStatus
from src.domain.rules import (
    BaseRule,
    HighValueCancellationTicketRule,
    InternationalTariffRule,
    RuleEngine,
)
from src.domain.value_objects import OrderHistoryEntry


class DummyRule(BaseRule):
    """Dummy rule for testing."""

    def __init__(self, should_match: bool = True) -> None:
        self.should_match = should_match
        self.executed = False

    def matches(self, context: object) -> bool:
        return self.should_match

    def execute(self, context: object) -> None:
        self.executed = True


class TestRuleEngine:
    """Test suite for RuleEngine."""

    def test_engine_creation_empty(self) -> None:
        """Should create engine with no rules."""
        engine = RuleEngine()
        assert len(engine.get_rules()) == 0

    def test_engine_creation_with_rules(self) -> None:
        """Should create engine with initial rules."""
        rules = [DummyRule(), DummyRule()]
        engine = RuleEngine(rules)
        assert len(engine.get_rules()) == 2

    def test_add_single_rule(self) -> None:
        """Should add a single rule."""
        engine = RuleEngine()
        rule = DummyRule()
        engine.add_rule(rule)
        assert len(engine.get_rules()) == 1

    def test_add_multiple_rules(self) -> None:
        """Should add multiple rules."""
        engine = RuleEngine()
        rules = [DummyRule(), DummyRule(), DummyRule()]
        engine.add_rules(rules)
        assert len(engine.get_rules()) == 3

    def test_run_executes_matching_rules(self) -> None:
        """Should execute only rules that match."""
        matching_rule = DummyRule(should_match=True)
        non_matching_rule = DummyRule(should_match=False)

        engine = RuleEngine([matching_rule, non_matching_rule])
        engine.run(context={})

        assert matching_rule.executed is True
        assert non_matching_rule.executed is False

    def test_run_returns_executed_rule_names(self) -> None:
        """Should return names of executed rules."""
        rule1 = DummyRule(should_match=True)
        rule2 = DummyRule(should_match=True)

        engine = RuleEngine([rule1, rule2])
        executed = engine.run(context={})

        assert len(executed) == 2
        assert all(name == "DummyRule" for name in executed)

    def test_clear_rules(self) -> None:
        """Should clear all rules."""
        engine = RuleEngine([DummyRule(), DummyRule()])
        engine.clear_rules()
        assert len(engine.get_rules()) == 0


class TestInternationalTariffRule:
    """Test suite for InternationalTariffRule."""

    def test_matches_international_order_above_threshold(self) -> None:
        """Should match international order with amount >= 200."""
        order = OrderModel(
            pk="ORDER#123",
            sk="METADATA",
            order_id="123",
            amount=Decimal("250.00"),
            product_ids=["prod-1"],
            origin_country="USA",
            destination_country="COL",
            taxes=0,
            status=OrderStatus.PENDING,
            created_at="2025-01-01T00:00:00Z",
            updated_at="2025-01-01T00:00:00Z",
            history=[],
        )

        rule = InternationalTariffRule()
        assert rule.matches(order) is True

    def test_does_not_match_domestic_order(self) -> None:
        """Should not match orders with same origin and destination."""
        order = OrderModel(
            pk="ORDER#123",
            sk="METADATA",
            order_id="123",
            amount=Decimal("300.00"),
            product_ids=["prod-1"],
            origin_country="USA",
            destination_country="USA",
            taxes=0,
            status=OrderStatus.PENDING,
            created_at="2025-01-01T00:00:00Z",
            updated_at="2025-01-01T00:00:00Z",
            history=[],
        )

        rule = InternationalTariffRule()
        assert rule.matches(order) is False

    def test_does_not_match_below_threshold(self) -> None:
        """Should not match orders below $200."""
        order = OrderModel(
            pk="ORDER#123",
            sk="METADATA",
            order_id="123",
            amount=Decimal("150.00"),
            product_ids=["prod-1"],
            origin_country="USA",
            destination_country="COL",
            taxes=0,
            status=OrderStatus.PENDING,
            created_at="2025-01-01T00:00:00Z",
            updated_at="2025-01-01T00:00:00Z",
            history=[],
        )

        rule = InternationalTariffRule()
        assert rule.matches(order) is False

    def test_does_not_match_non_tariff_countries(self) -> None:
        """Should not match countries outside tariff list."""
        order = OrderModel(
            pk="ORDER#123",
            sk="METADATA",
            order_id="123",
            amount=Decimal("300.00"),
            product_ids=["prod-1"],
            origin_country="MEX",
            destination_country="CAN",
            taxes=0,
            status=OrderStatus.PENDING,
            created_at="2025-01-01T00:00:00Z",
            updated_at="2025-01-01T00:00:00Z",
            history=[],
        )

        rule = InternationalTariffRule()
        assert rule.matches(order) is False

    def test_execute_adds_tariff(self) -> None:
        """Should add 20% tariff to taxes."""
        order = OrderModel(
            pk="ORDER#123",
            sk="METADATA",
            order_id="123",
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

        rule = InternationalTariffRule()
        rule.execute(order)

        assert order.taxes == 30  # 10 + 20

    def test_case_insensitive_country_matching(self) -> None:
        """Should match countries case-insensitively."""
        order = OrderModel(
            pk="ORDER#123",
            sk="METADATA",
            order_id="123",
            amount=Decimal("250.00"),
            product_ids=["prod-1"],
            origin_country="usa",
            destination_country="col",
            taxes=0,
            status=OrderStatus.PENDING,
            created_at="2025-01-01T00:00:00Z",
            updated_at="2025-01-01T00:00:00Z",
            history=[],
        )

        rule = InternationalTariffRule()
        assert rule.matches(order) is True


class TestHighValueCancellationTicketRule:
    """Test suite for HighValueCancellationTicketRule."""

    def test_matches_cancelled_high_value_order(self) -> None:
        """Should match cancelled orders >= 2000."""
        order = OrderModel(
            pk="ORDER#123",
            sk="METADATA",
            order_id="123",
            amount=Decimal("2500.00"),
            product_ids=["prod-1"],
            origin_country="USA",
            destination_country="MEX",
            taxes=0,
            status=OrderStatus.CANCELLED,
            created_at="2025-01-01T00:00:00Z",
            updated_at="2025-01-01T00:00:00Z",
            history=[],
        )

        rule = HighValueCancellationTicketRule()
        assert rule.matches(order) is True

    def test_does_not_match_non_cancelled_order(self) -> None:
        """Should not match non-cancelled orders."""
        order = OrderModel(
            pk="ORDER#123",
            sk="METADATA",
            order_id="123",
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

        rule = HighValueCancellationTicketRule()
        assert rule.matches(order) is False

    def test_does_not_match_low_value_cancelled_order(self) -> None:
        """Should not match cancelled orders below 2000."""
        order = OrderModel(
            pk="ORDER#123",
            sk="METADATA",
            order_id="123",
            amount=Decimal("1500.00"),
            product_ids=["prod-1"],
            origin_country="USA",
            destination_country="MEX",
            taxes=0,
            status=OrderStatus.CANCELLED,
            created_at="2025-01-01T00:00:00Z",
            updated_at="2025-01-01T00:00:00Z",
            history=[],
        )

        rule = HighValueCancellationTicketRule()
        assert rule.matches(order) is False

    def test_execute_adds_ticket_info_to_history(self, capsys: object) -> None:
        """Should print support ticket info to console."""
        order = OrderModel(
            pk="ORDER#123",
            sk="METADATA",
            order_id="123",
            amount=Decimal("2500.00"),
            product_ids=["prod-1"],
            origin_country="USA",
            destination_country="MEX",
            taxes=0,
            status=OrderStatus.CANCELLED,
            created_at="2025-01-01T00:00:00Z",
            updated_at="2025-01-01T00:00:00Z",
            history=[],
        )

        rule = HighValueCancellationTicketRule()
        rule.execute(order)

        # Assert - Should print ticket info
        captured = capsys.readouterr()
        assert "Support Ticket Created" in captured.out
        assert "Order #123" in captured.out
        assert "$2500.00" in captured.out


class TestRulesIntegration:
    """Integration tests for rules engine with actual rules."""

    def test_engine_applies_multiple_rules(self, capsys: object) -> None:
        """Should apply all matching rules to an order."""
        # Create order that matches both rules
        history_entry = OrderHistoryEntry(
            trigger="cancel_order",
            from_state="Pending",
            to_state="Cancelled",
            metadata={},
            actor="admin",
            timestamp="2025-01-01T00:00:00Z",
        )

        order = OrderModel(
            pk="ORDER#123",
            sk="METADATA",
            order_id="123",
            amount=Decimal("2500.00"),
            product_ids=["prod-1"],
            origin_country="USA",
            destination_country="COL",
            taxes=10,
            status=OrderStatus.CANCELLED,
            created_at="2025-01-01T00:00:00Z",
            updated_at="2025-01-01T00:00:00Z",
            history=[history_entry],
        )

        # Set up engine with both rules
        engine = RuleEngine([
            InternationalTariffRule(),
            HighValueCancellationTicketRule(),
        ])

        # Note: Tariff rule won't match because order is cancelled,
        # but ticket rule will match
        executed = engine.run(order)

        assert "HighValueCancellationTicketRule" in executed

        # Ticket rule should print to console
        captured = capsys.readouterr()
        assert "Support Ticket Created" in captured.out
        assert "Order #123" in captured.out

    def test_engine_with_no_matching_rules(self) -> None:
        """Should not execute any rules if none match."""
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

        engine = RuleEngine([
            InternationalTariffRule(),
            HighValueCancellationTicketRule(),
        ])

        executed = engine.run(order)

        assert len(executed) == 0

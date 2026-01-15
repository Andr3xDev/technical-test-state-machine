"""Support ticket rule for high-value cancelled orders."""

from decimal import Decimal

from src.domain.entities.order import OrderModel
from src.domain.enums import OrderStatus
from src.domain.rules.base_rule import BaseRule


class HighValueCancellationTicketRule(BaseRule):
    """
    Create support ticket for high-value cancelled orders.

    Creates a support ticket if:
    - Order status is CANCELLED
    - Order amount is >= 2000
    """

    MINIMUM_AMOUNT = Decimal("2000.00")

    def matches(self, context: OrderModel) -> bool:
        """
        Check if support ticket should be created.

        Args:
            context: The order to evaluate

        Returns:
            True if support ticket should be created
        """
        is_cancelled = context.status == OrderStatus.CANCELLED
        is_high_value = context.amount >= self.MINIMUM_AMOUNT

        return is_cancelled and is_high_value

    def execute(self, context: OrderModel) -> None:
        """
        Create support ticket for the cancelled order.

        In a real implementation, this would integrate with a ticketing system.
        For now, it prints a message to the console.

        Args:
            context: The cancelled order
        """
        print(
            f"🎫 Support Ticket Created: "
            f"Order #{context.order_id} "
            f"| Amount: ${context.amount} "
            f"| Reason: High-value order cancellation"
        )

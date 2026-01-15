"""Tariff rule for international orders between specific countries."""

from decimal import Decimal

from src.domain.entities.order import OrderModel
from src.domain.rules.base_rule import BaseRule


class InternationalTariffRule(BaseRule):
    """
    Apply tariff to international orders between specific countries.

    Applies a 20% tariff if:
    - Origin and destination countries are different
    - Countries are in the defined list (e.g., Colombia and USA)
    - Order amount is >= 200
    """

    TARIFF_COUNTRIES = {"COL", "USA"}
    TARIFF_PERCENTAGE = 20
    MINIMUM_AMOUNT = Decimal("200.00")

    def matches(self, context: OrderModel) -> bool:
        """
        Check if tariff rule applies.

        Args:
            context: The order to evaluate

        Returns:
            True if tariff should be applied
        """
        # Check if international order
        is_international = (
            context.origin_country.upper() != context.destination_country.upper()
        )
        if not is_international:
            return False

        # Check if both countries are in the tariff list
        origin_in_list = context.origin_country.upper() in self.TARIFF_COUNTRIES
        dest_in_list = context.destination_country.upper() in self.TARIFF_COUNTRIES

        if not (origin_in_list and dest_in_list):
            return False

        # Check if amount meets minimum
        return context.amount >= self.MINIMUM_AMOUNT

    def execute(self, context: OrderModel) -> None:
        """
        Apply tariff to the order.

        Increases the taxes field by the tariff percentage.

        Args:
            context: The order to apply tariff to
        """
        # Add tariff percentage to existing taxes
        context.taxes += self.TARIFF_PERCENTAGE

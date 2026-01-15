"""Rule configuration for order business rules."""

from src.domain.rules.base_rule import BaseRule
from src.domain.rules.support_ticket_rule import HighValueCancellationTicketRule
from src.domain.rules.tariff_rule import InternationalTariffRule


class RuleConfiguration:
    """
    Centralized configuration for business rules.

    Separates rules into calculation and action groups for proper execution order.
    """

    @staticmethod
    def get_calculation_rules() -> list[BaseRule]:
        """
        Get rules that perform calculations on order data.

        These rules should be executed BEFORE saving to database
        as they modify order attributes (taxes, amounts, etc.).

        Returns:
            List of calculation rules
        """
        return [
            InternationalTariffRule(),
        ]

    @staticmethod
    def get_action_rules() -> list[BaseRule]:
        """
        Get rules that perform business actions.

        These rules should be executed AFTER saving to database
        as they trigger external actions (tickets, notifications, etc.).

        Returns:
            List of action rules
        """
        return [
            HighValueCancellationTicketRule(),
        ]
